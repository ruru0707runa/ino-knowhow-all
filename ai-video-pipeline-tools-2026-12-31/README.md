# AI動画パイプライン OSSツール集（Claude Code用）

- 登録日: 2026-12-31
- 登録者: むぎ（ino指示「クロウドコード用としてアップして」）
- 状態: 全8リポジトリの実在をGitHubで確認済み（2026-12-31時点、全てPublic）。中身の動作検証は未実施。各ツールの主張・性能は未検証として扱うこと

## パイプライン

アイデア → スクリプト → アニメーション → ボイスオーバー → 音楽 → 編集 → 公開

## アイデアとビデオ作成

| ツール | リポジトリ | 概要（リポジトリ説明より） | 確認時スター |
|---|---|---|---|
| Rea Video | https://github.com/JuneYaooo/rea-video | バイラルビデオをショットごと分解。撮影・AI生成・コードのどれかを判定し、再現方法をVIDEO.md形式で出す | 23,145 |
| Popost | https://github.com/PopostAI/popost | バイラル投稿を自分のコンテンツに変換。TikTok・Instagram・YouTube等10以上のプラットフォームのリンクを編集可能なプロジェクト化。Claude Code対応を明記 | 13,773 |
| Cinecode | https://github.com/sarpstar/cinecode | アイデアを短編映画に。AIコーディングエージェントが台本・全フレームをコードで作り、音も設計してMP4を渡す | 3,732 |
| Explainer Video | https://github.com/doorlessai/explainer-video | アニメーション解説ビデオ作成。Vox・Kurzgesagt等の100以上のチャンネルの視覚スタイルをThree.jsとCanvasコードで再現。Claude Code用スキル | 8,074 |

## ボイス＆ミュージック

| ツール | リポジトリ | 概要（リポジトリ説明より） | 確認時スター |
|---|---|---|---|
| Voicebox | https://github.com/jamiepine/voicebox | スクリプトからボイスオーバー生成。オープンソースのAIボイススタジオ（クローン・ディクテーション・作成） | 64,163 |
| ACE Music | https://github.com/ACE-Music/ACE-Music-V1-Flash | AIボーカルで曲を生成。テキストから丸ごと1曲を自分のPCで生成 | 8,701 |

## 編集・仕上げ

| ツール | リポジトリ | 概要（リポジトリ説明より） | 確認時スター |
|---|---|---|---|
| NeonClipping | https://github.com/iamajmeena/neonclipping | 長い動画を字幕付き9:16ショート動画に変換。ローカル動作のクリッピングエンジン | 3,920 |
| FFmpeg | https://github.com/FFmpeg/FFmpeg | すべてを完成した動画にまとめる基盤。動画・音声処理の定番 | 71,282 |

## Claude Codeへの指示

1. 使う前に各リポジトリのREADMEとライセンスを読み、商用利用可否と必要なAPIキー・GPU・課金を確認してから導入すること
2. inoの運用前提: Gensparkのクレジット消費は絶対NG、Runwayは使わない。課金が発生する経路は事前にinoへ確認すること
3. 投稿・予約・公開はinoの明示承認なしに行わないこと
4. 優先候補（むぎ見立て）: Rea Video（リール解剖の自動化）、Popost（バズ投稿の転用）、Explainer Video（解説系）。VoiceboxとACE Musicはローカル実行の重さ（GPU要否）を先に確認すること
5. 導入したら、実際に1本作って再生・品質を測ってから本採用を判断すること。スター数や説明文だけで採用を決めないこと
