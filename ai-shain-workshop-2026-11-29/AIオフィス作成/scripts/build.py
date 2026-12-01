#!/usr/bin/env python3
"""AIオフィス：スキルを「AI社員」、エージェントを「チームの係」として並べたオフィスのページを作る。

使い方（どちらも、スキルを使っている作業フォルダで実行する）
  python3 build.py scan                    今あるスキル・エージェントの一覧をJSONで出す（名簿を書く材料）
  python3 build.py build --office <フォルダ>  <フォルダ>/roster.json を読んで、オフィスのページを書き出す

読み取る場所: <作業フォルダ>/ と ~/ の .claude・.agents・.codex（Codex用）の {skills,commands,prompts,agents}
  python3 build.py bundle --office <フォルダ>  受け渡し用に、スキルごとの中身を <フォルダ>/_bundles/ に書き出す

書き出すもの: <フォルダ>/ai-office.html（公開用） と <フォルダ>/ai-office_ローカル用.html（ダブルクリックで開ける）
"""
import argparse
import base64
import hashlib
import json
import time
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "template.html"
# 体験用のサンプル社員（このフォルダごと消せば出なくなる。--only-root の時は読まない）
SAMPLES = HERE.parent / "サンプル社員"

# 受け渡し用の中身に入れないもの（再インストールできる部品・作業の残り・鍵になりそうなもの）
SKIP_DIRS = {"node_modules", "venv", ".venv", "__pycache__", ".git", ".cache", "_bundles"}
SKIP_FILE = re.compile(r"(^\.DS_Store$|\.pyc$|^\.env|\.pem$|\.key$|secret|credential|token)", re.I)
MAX_FILE = 2 * 1024 * 1024
MAX_TOTAL = 10 * 1024 * 1024

DEFAULT_DEPTS = {
    "strategy":  {"label": "戦略企画チーム",       "en": "STRATEGY",    "room": "執務室"},
    "creative":  {"label": "クリエイティブチーム", "en": "CREATIVE",    "room": "執務室"},
    "ops":       {"label": "業務推進チーム",       "en": "OPERATIONS",  "room": "執務室"},
    "dev":       {"label": "開発チーム",           "en": "ENGINEERING", "room": "執務室"},
    "newcomer":  {"label": "新人席",               "en": "NEW HIRES",   "room": "執務室"},
    "library":   {"label": "ナレッジチーム",       "en": "KNOWLEDGE",   "room": "資料室"},
    "seminar":   {"label": "研修チーム",           "en": "ACADEMY",     "room": "セミナールーム"},
    "oneonone":  {"label": "ピープルチーム",       "en": "PEOPLE",      "room": "1on1ブース"},
    "meeting":   {"label": "営業チーム",           "en": "SALES",       "room": "商談スペース"},
    "lounge":    {"label": "伴走チーム",           "en": "MENTORS",     "room": "ラウンジ"},
    "reception": {"label": "受付・広報",           "en": "FRONT DESK",  "room": "エントランス"},
}

# エージェントの英語名の部品 → 日本語の係名（説明文から取れなかった時の予備）
ROLE_WORDS = {
    "planner": "設計係", "eval": "審査係", "builder": "制作係", "integrator": "統合係",
    "generator": "案出し係", "score": "採点係", "contract": "契約係", "tester": "試運転係",
    "designer": "設計係", "extractor": "抜き出し係", "writer": "執筆係", "critic": "批判役",
    "researcher": "調査係", "editor": "編集係", "architect": "構成係", "scribe": "清書係",
    "synthesizer": "統合係", "checker": "確認係", "coach": "コーチ係", "director": "司令塔",
    "reviewer": "レビュー係", "analyst": "分析係",
}


def frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    out, key = {}, None
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if km:
            key = km.group(1)
            val = km.group(2).strip()
            out[key] = "" if val in ("|", ">", "|-", ">-") else val.strip("'\"")
        elif key and line.startswith((" ", "\t")):
            out[key] = (out[key] + " " + line.strip()).strip()
    return out


def body_summary(text):
    body = re.sub(r"^---.*?---", "", text, count=1, flags=re.S)
    return " ".join(l.strip() for l in body.splitlines() if l.strip() and not l.lstrip().startswith(("#", "|", "```")))


def first_sentence(text, limit=70):
    text = re.sub(r"\s+", " ", text).strip()
    s = re.split(r"(?<=。)", text)[0]
    return s if len(s) <= limit else s[:limit] + "…"


ONLY_ROOT = False  # True: 作業フォルダ（共有リポジトリなど）だけを読み、~/.claude は読まない


def bases(root):
    seen, out = set(), []
    homes = (root,) if ONLY_ROOT else (root, Path.home())
    for b in [h / d for h in homes for d in (".claude", ".agents", ".codex")] + ([] if ONLY_ROOT else [SAMPLES]):
        r = b.resolve()
        if r not in seen and b.is_dir():
            seen.add(r)
            out.append(b)
    return out


def read(p):
    return p.read_text(encoding="utf-8", errors="ignore")


def sample_members(skills):
    """サンプル社員の配属（名簿に書かなくても自動で席につく）。同じ名前の自分のスキルがあれば、そちらを優先する。"""
    p = SAMPLES / "roster.json"
    pre = {} if ONLY_ROOT or not p.is_file() else json.loads(read(p)).get("members", {})
    return {n: r for n, r in pre.items() if n in skills and Path(skills[n]["path"]).resolve().is_relative_to(SAMPLES)}


def load_skills(root):
    skills, real = {}, set()
    for b in bases(root):
        # スキル（フォルダ/SKILL.md）と、昔ながらのコマンド（commands/*.md や commands/フォルダ/SKILL.md）
        cands = []
        for kind in ("skills", "commands", "prompts"):  # prompts は Codex のコマンド
            d = b / kind
            if not d.is_dir():
                continue
            for p in sorted(d.iterdir()):
                if p.name.startswith(("_", ".")):
                    continue
                if p.is_dir() and (p / "SKILL.md").is_file():
                    cands.append((p.name, p / "SKILL.md", p))
                elif kind != "skills" and p.suffix == ".md" and p.is_file():
                    cands.append((p.stem, p, None))
        for name, f, folder in cands:
            if name in skills or f.resolve() in real:  # 同じスキルへのリンクは1人と数える
                continue
            real.add(f.resolve())
            text = read(f)
            fm = frontmatter(text)
            desc = fm.get("description") or body_summary(text)
            corpus = text + "".join(read(x) for x in folder.rglob("*.md") if x != f and SAMPLES not in x.resolve().parents) if folder else text
            skills[name] = {"desc": desc, "corpus": corpus, "path": str(f), "file": f, "folder": folder}
    return skills


def role_label(stem, name, desc):
    if re.search(r"[ぁ-んァ-ヶ一-龠]", name):
        return re.sub(r"(エージェント)?(（.*?）)?$", "", name) + "係"
    m = re.search(r"の([^、。「」（）()\s・をで]{1,12}?(担当|(?<!関)係|役))", desc)
    if m:
        label = re.sub(r"^[①-⑳0-9]+", "", m.group(1))
        if label:
            return label
    for part in reversed(stem.split("-")):
        if part in ROLE_WORDS:
            return ROLE_WORDS[part]
    return "メンバー"


def load_agents(root):
    agents, seen = [], set()
    for b in bases(root):
        d = b / "agents"
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.md")):
            if f.stem in seen:
                continue
            seen.add(f.stem)
            fm = frontmatter(read(f))
            name = fm.get("name", f.stem)
            agents.append({"stem": f.stem, "name": name, "label": role_label(f.stem, name, fm.get("description", "")), "file": f})
    return agents


def assign_teams(skills, agents):
    """エージェントは、名前が一番多く出てくるスキルのチームに入れる（同数なら兼務）。"""
    teams = {n: [] for n in skills}
    files = {n: [] for n in skills}
    orphans = []
    for a in agents:
        hits = {n: s["corpus"].count(a["stem"]) + (s["corpus"].count(a["name"]) if a["name"] != a["stem"] else 0) for n, s in skills.items()}
        top = max(hits.values(), default=0)
        owners = [n for n, c in hits.items() if top and c == top]
        for n in owners:
            teams[n].append(a["label"])
            files[n].append(a["file"])
        if not owners:
            orphans.append(a["stem"])
    return teams, orphans, files


def key_of(name):
    return hashlib.sha1(name.encode("utf-8")).hexdigest()[:10]


def bundle_of(name, s, agent_files):
    """受け渡し用の中身（ファイル一覧）。大きすぎて渡せない時は ok=False。"""
    entries, skipped, total = [], [], 0
    if s["folder"]:
        base = s["folder"]
        paths = [p for p in sorted(base.rglob("*")) if p.is_file()]
    else:
        base = s["file"].parent
        paths = [s["file"]]
    for p in paths:
        rel = p.relative_to(base)
        if any(part in SKIP_DIRS for part in rel.parts[:-1]) or SKIP_FILE.search(p.name):
            continue
        size = p.stat().st_size
        if size > MAX_FILE:
            skipped.append(str(rel))
            continue
        total += size
        entries.append(("skill", f"{name}/{rel.as_posix()}" if s["folder"] else f"{name}.md", p))
    for f in agent_files:
        total += f.stat().st_size
        entries.append(("agent", f"agents/{f.name}", f))
    return {"entries": entries, "skipped": skipped, "total": total, "ok": total <= MAX_TOTAL,
            "kind": "skill" if s["folder"] else "command"}


def encode_file(p):
    raw = p.read_bytes()
    try:
        return {"enc": "utf8", "data": raw.decode("utf-8")}
    except UnicodeDecodeError:
        return {"enc": "base64", "data": base64.b64encode(raw).decode("ascii")}


def cmd_scan(args):
    root = Path(args.root).resolve()
    skills = load_skills(root)
    teams, orphans, _ = assign_teams(skills, load_agents(root))
    roster = {}
    if args.office:
        rp = Path(args.office) / "roster.json"
        if rp.is_file():
            roster = json.loads(read(rp)).get("members", {})
    samples = sample_members(skills)
    out = {
        "skills": [{"name": n, "desc": re.sub(r"\s+", " ", s["desc"]).strip()[:300], "file": s["path"], "team": teams[n], "in_roster": n in roster or n in samples, **({"sample": True} if n in samples and n not in roster else {})} for n, s in skills.items()],
        "orphan_agents": orphans,
        "gone_from_roster": [n for n in roster if n not in skills],
    }
    print(json.dumps(out, ensure_ascii=False, indent=1))


def cmd_build(args):
    root = Path(args.root).resolve()
    office_dir = Path(args.office).resolve()
    rp = office_dir / "roster.json"
    if not rp.is_file():
        sys.exit(f"roster.json がありません: {rp}")
    roster = json.loads(read(rp))
    office = {"name": "AI OFFICE", "owner": "", "tagline": "", **roster.get("office", {})}
    depts = {**DEFAULT_DEPTS, **roster.get("depts", {})}
    rmembers = roster.get("members", {})

    skills = load_skills(root)
    agents = load_agents(root)
    teams, orphans, team_files = assign_teams(skills, agents)
    share = bool(office.get("share"))

    samples = sample_members(skills)
    members, newcomers, too_big = [], [], []
    order = list(rmembers)
    for name, s in sorted(skills.items(), key=lambda kv: order.index(kv[0]) if kv[0] in order else len(order)):
        r = rmembers.get(name) or samples.get(name)
        if r and r.get("hidden"):
            continue
        if not r:
            r = {"dept": "newcomer", "title": "新入社員", "line": first_sentence(s["desc"]), "doing": ["オンボーディング中", "先輩の仕事を見学中"], "new": True}
            newcomers.append(name)
        elif r.get("dept") not in depts:
            r = {**r, "dept": "newcomer"}
        m = {"id": name, "name": name, **r, "team": teams[name], "k": key_of(name)}
        if share and r.get("share", True) and not r.get("new"):
            ok = bundle_of(name, s, team_files[name])["ok"]
            m["share"] = ok
            if not ok:
                too_big.append(name)
        members.append(m)

    data = {"office": office, "depts": depts, "members": members,
            "stats": {"skills": len(members), "agents": len(agents) - len(orphans)}}
    page = read(TEMPLATE).replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
    title = office["name"].replace("&", "&amp;").replace("<", "&lt;")
    page = page.replace("<title>AI OFFICE</title>", f"<title>{title}</title>", 1)
    (office_dir / "ai-office.html").write_text(page, encoding="utf-8")
    local = ('<!doctype html><html lang="ja"><head><meta charset="utf-8">'
             '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
             '<style>body{margin:0}</style></head><body>' + page + '</body></html>')
    (office_dir / "ai-office_ローカル用.html").write_text(local, encoding="utf-8")

    print(f"在籍: AI社員 {len(members)}名 / チームの係 {len(agents) - len(orphans)}名")
    print(f"書き出し: {office_dir / 'ai-office.html'}")
    gone = [n for n in rmembers if n not in skills]
    if newcomers:
        print("新人席に入社（roster.json に説明文を書くと正式配属）:", "、".join(newcomers))
    if gone:
        print("退職扱い（スキルが見つからない）:", "、".join(gone))
    if orphans:
        print(f"所属チームが見つからないエージェント {len(orphans)}名（表示しない）:", "、".join(orphans))
    if too_big:
        print("大きすぎて受け渡しボタンを出さないスキル:", "、".join(too_big))


def cmd_bundle(args):
    """受け渡し用の中身をスキルごとに1ファイルへまとめる。

    ページの置き場（アセット）へ25件ずつまとめて上げられるよう、拡張子は .js にしている。
    中身は `window.AIOFFICE_BUNDLE=` に続くJSONで、ページは読み込んで解析するだけ（実行はしない）。
    """
    root = Path(args.root).resolve()
    office_dir = Path(args.office).resolve()
    roster = json.loads(read(office_dir / "roster.json"))
    rmembers = roster.get("members", {})
    owner = roster.get("office", {}).get("owner", "")
    skills = load_skills(root)
    _, _, team_files = assign_teams(skills, load_agents(root))
    out = office_dir / "_bundles"
    if out.exists():
        for old in out.glob("b_*.js"):
            old.unlink()
    out.mkdir(exist_ok=True)
    index = {}
    for name, s in skills.items():
        r = rmembers.get(name)
        if not r or r.get("hidden") or not r.get("share", True):
            continue
        b = bundle_of(name, s, team_files[name])
        if not b["ok"]:
            continue
        doc = {"name": name, "kind": b["kind"], "from": owner, "made": time.strftime("%Y-%m-%d"),
               "skipped": b["skipped"], "files": [{"to": kind, "path": path, **encode_file(p)} for kind, path, p in b["entries"]]}
        fn = f"b_{key_of(name)}.js"
        (out / fn).write_text("window.AIOFFICE_BUNDLE=" + json.dumps(doc, ensure_ascii=False) + ";", encoding="utf-8")
        index[key_of(name)] = {"name": name, "file": fn, "bytes": (out / fn).stat().st_size}
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"受け渡し用の中身: {len(index)}件 → {out}")
    print("次：b_*.js を25件ずつアセットへ上げ、返ってきた id を vault/bundles に書き込む")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("scan", "build", "bundle"):
        p = sub.add_parser(c)
        p.add_argument("--root", default=".", help="スキルを使っている作業フォルダ（既定: 今いるフォルダ）")
        p.add_argument("--office", required=(c != "scan"), help="roster.json とページを置くフォルダ")
        p.add_argument("--only-root", action="store_true", help="作業フォルダだけを読む（チームの共有リポジトリから作る時）")
    args = ap.parse_args()
    global ONLY_ROOT
    ONLY_ROOT = args.only_root
    {"scan": cmd_scan, "build": cmd_build, "bundle": cmd_bundle}[args.cmd](args)


if __name__ == "__main__":
    main()
