---
title: "公式CLIサブスク＋BYOK全19種で複数AIを自律協業させる仕事場を作った（pip不要・ゼロCookie・MIT）"
emoji: "🚀"
type: "tech"
topics: ["ai", "python", "claudecode", "gemini", "oss"]
published: true
---

![MAGI Business Core Hero](/images/magi-business-core-hero.jpg)

NEXDOOR Worksの荒井龍起です。

> 本稿は、これまで連載してきた「[異種AI協働の実験報告（4）](https://zenn.dev/nexdoor_works/articles/hetero-ai-verification-cycle-04)」の裏側で培ってきた **MAGI Project** の安全設計・運用コアから、**誰でも自分のPCで30秒で試せる業務向け最小構成をオープンソース（MIT）として切り出した公開報告**です。

複数のAI（Claude / ChatGPT / Gemini / ローカルLLM）を並べて使うツールは増えていますが、業務でいざ使おうとすると次の壁にぶつかります。

- **「Web版のCookieを抜き取って貼る」非公式ラッパーは、規約・BAN・業務コンプラ的に使えない**
- **かといって全社の従量課金APIをバラバラに契約するとコストが重い（すでに払っているサブスクを活かしたい）**
- **1つのAIが `401 / 429` エラーで落ちた瞬間に処理全体が止まる／同じ条件を毎回言い直す羽目になる**
- **個人情報や機密（PII）がそのまま別AIのプロンプトへ流れてしまうリスクがある**

そこで、**Python 3.10+ の標準ライブラリのみ（`pip install` 一切不要）** で動くマルチAI協業ウィンドウ **MAGI Business Core v0.1** を MIT ライセンスで公開しました。

- **GitHub リポジトリ**：https://github.com/shironenana-ops/magi-business-core
- **1クリック起動 ZIP（Releases v0.1.0）**：https://github.com/shironenana-ops/magi-business-core/releases/tag/v0.1.0

![MAGI Business Core v0.1 UI](/images/magi-business-core-preview.jpg)
*図：MAGI Business Core v0.1 のローカルWeb UI（日英バイリンガル・ダーク／ライト切替・1〜12席可変編成）*

---

## 何ができるのか（5つの特徴）

### 1. 全19プロバイダ対応：公式サブスクCLI ＋ 正規BYOK API ＋ ローカルLLM
Cookie抜き取りやログイン自動化は**完全ゼロ**です。

- **公式サブスクCLI連携（Read-Only / ツール無効）**
  - `Claude Code CLI`（`claude -p --tools ""`）
  - `OpenAI Codex CLI`（`codex exec -s read-only`）
  - `Google Gemini CLI`（`gemini -p "" --approval-mode plan`）
  - 手元PCに公式CLIが入ってログイン済みなら自動検出し、空の一時フォルダ・`shell=False`・ツール無効のテキスト専用で安全に呼び出します。
- **正規API（BYOK・12社＋Custom互換）**
  - Google Gemini / OpenAI / Anthropic Claude / xAI Grok / DeepSeek / Mistral / Groq / Perplexity / OpenRouter / Alibaba Qwen / Moonshot Kimi / Cohere / Custom OpenAI互換
  - APIキーはローカル `.env` にのみ保存し、画面やAPI応答には一切返しません。
- **完全無料ローカルLLM ＆ APIキー不要Mock**
  - `Ollama` / `LM Studio` / ゼロキー `Offline Mock`

### 2. 1〜12席の可変編成 ＆ 「自律バトン協業」＋「エラー時フェイルオーバー診断」
ゴールを1行投げるだけで、各席のAI（例：Planner / Reviewer / Executor、席数・名称・モデルIDは自由に変更可能）が `NEXT: @seat` / `NEXT: DONE` で自律的にバトンを繋ぎます。

特徴的なのがエラー耐性です。**1つの席で `401 / 429 / 404` 等のエラーが起きたときに全体が盲目停止・盲目再送せず、正常な仲間AIへバトンを渡してエラー原因の診断とオーナーのゴール引き継ぎを行います。**

また、他AIの回答を見ずに独立比較・反証監査を行う **「隔壁（ブラインド）モード」** もワンクリックで切り替えられます。

### 3. ローカルVault PII隔離 ＆ 送信前カナリア漏洩遮断ゲート
個人情報や秘密にしたい値はローカルの **Vault** に留め、下流のAIへは構造化された「制約条件（`constraint + scope + revocation_trigger`）」だけを最小開示で引き継ぎます。

万が一プロンプトや応答にVault内の機密パターンが混入した場合は、**外部へ1バイトも送信する前に `HOLD_CANARY_LEAK_DETECTED` で即停止**します。

### 4. 単調リビジョン管理 ＆ 二重実行防止（Fail-Closed `HOLD`）
途中で制約条件が更新されたあとに古い通知が遅れて再到着しても、旧版リビジョンを `BLOCKED_STALE_REVISION` で遮断します。また、永続SQLite台帳と一意制約により通信断や二重通知時の二重実行を防ぎます。

### 5. `pip install` ゼロ・30秒で動く（日英バイリンガルUI）
Python 3.10+ さえ入っていれば依存パッケージのインストールは一切不要です。

---

## 30秒クイックスタート

### 方法A：ZIPで1クリック起動（Windows）
1. [Releases (v0.1.0)](https://github.com/shironenana-ops/magi-business-core/releases/tag/v0.1.0) から `magi-business-core-v0.1.0.zip` をダウンロードして解凍
2. **`start_magi.bat`** をダブルクリック
3. 自動で開く `http://127.0.0.1:8787` で、APIキーゼロのまま Mock や手元の公式CLI／Ollamaですぐ試せます

### 方法B：git clone で起動（Windows / Mac / Linux）
```bash
git clone https://github.com/shironenana-ops/magi-business-core.git
cd magi-business-core
python magi_window_app.py
```

### 自己検証テストも同梱
```bash
python 03_cleanroom_canary_gate.py
python 04_ab_chaos_benchmark.py
python test_providers_mock.py
python test_window_e2e.py
```

---

## おわりに（フィードバック募集中！）
まだ v0.1.0 の第一歩ですが、**「業務で胸を張って使える複数AI協業コア」**を目指してオープンソース（MIT）で育てています。

- 「このプロバイダ・公式CLIにも対応してほしい」
- 「こういう業務ガードや監査ログが欲しい」

など、GitHub の Issue やコメント、Star をいただけるとめちゃくちゃ励みになります！

https://github.com/shironenana-ops/magi-business-core
