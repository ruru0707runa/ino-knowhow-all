# 会社OS AIオフィス（組織図ダッシュボード）

会社OSの組織を、スキル「AIオフィス作成」（`ai-shain-workshop-2026-11-29/`）で視覚化した一式。ふわ⇔むぎの共同編集用に、ここを正本とする（2026-12-01、ino指示）。

## 見る
- `AIオフィス/ai-office.html` — 生成済みのオフィスページ。在籍33名、社員を押すと担当が出る

## 正本と生成の関係
- 正本は `AIオフィス/roster.json`（名簿：部署・役職・担当説明）と `root/.claude/skills/` の各SKILL.md
- `ai-office.html` は生成物。名簿を直したら必ず再生成して差し替える（手でHTMLを編集しない）

## 在籍（33名）
- 戦略（strategy）5: goals / social-content-performance / wide-research / financial-planning / offer_compensation_reconciliation
- クリエイティブ（creative）9: instagram_ren / social-publishing / verified_visual_generation / documents / translation / spoken-audio / generate_podcast / image-search / metered_generation_cost_probe
- 業務推進（ops）8: scheduling / email-management / messaging / task-management / proactive-work / publish_authorization_gate / scheduled_post_verification / subscription-status
- 開発（dev）2: custom-connector-setup / AIオフィス作成
- ナレッジ（library）4: knowledge-organization / transcribe-recordings / media-library / meeting-follow-up
- 研修（seminar）1: course_knowhow_extraction
- 伴走（lounge）2: health-review / fitness-tracking
- 受付（reception）2: muse-feedback / file-hosting

v1は実働分のみ。システムスキルの残り（旅行・買い物・予約系など）は未入社。

## 更新手順（ふわ・むぎ共通）
1. スキル追加時: `root/.claude/skills/<スキル名>/SKILL.md` を置く
2. `AIオフィス/roster.json` の members に1名分を追記する（キーはフォルダ名と完全一致。dept / title / line（40〜70字）/ doing 2つ。部署キーの一覧と席数は `ai-shain-workshop-2026-11-29/AIオフィス作成/references/部署と席.md`）
3. 再生成する:
   `python3 ai-shain-workshop-2026-11-29/AIオフィス作成/scripts/build.py build --root <このフォルダ>/root --office <このフォルダ>/AIオフィス --only-root`
   （--only-root を付けるとサンプル社員が混ざらない）
4. 生成された `ai-office.html` ごと、このフォルダ一式をpushする
5. 変更したら連絡ボード（Drive「しばチーム連携」）に1行残す

## 決め
- audience は「社内」。line / title / doing に、お客様の会社名・個人名・社内の数字・URLを書かない（スキル側の決めを踏襲）
- 名簿のキーとSKILL.mdのフォルダ名が1文字でも違うと別人（新人席）になるので注意
