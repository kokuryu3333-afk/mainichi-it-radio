# AGENTS.md — 毎日ITラジオの局を開く・運用する AI へ

このフォルダは「毎日ITラジオ」の局です。`index.html`（プレーヤー）が `station.json`、`episodes.json`、`episodes/`、`character/`、音声を読んで、HTML の番組として再生します。ビルドの仕組みはありません。

## ブランドの決まり（最重要）

- 毎日ITラジオは**対外公開**ブランド。案内役は看板娘**マイ**。記事・音声・ページは全文マイの声色（元気なラジオパーソナリティ口調）で書く。
- **「荒井ラジオ」の名前とURL、ペイオースの姿・声・お嬢様口調を、この局の成果物に絶対に混ぜない。**
- キャラクターはマイの確定ベースアート（`~/workspace/note-radio-brand/char-c-analog-v2.png`）だけを使う。

## 声

- マイの声は **Meta AI ボイス `avocado_v2:Caitlin`**、速度 **100**、ピッチ変更なし。
  `/opt/hatch/bin/tts speak --voice avocado_v2:Caitlin --language ja --speed 100`
- 声優ご本人の声の模倣・クローンはしない。

## 毎日の回

1. ニュースと出典は、その日の荒井ラジオ台本（`~/workspace/arai-radio/episodes/<日付>-ja.json`）と同じ3本・同じ出典を使う。事実は出典に書いてあることだけ。
2. 台本 `episodes/<日付>-ja.json` をマイの声色で書き直す（形式は monoradio/news-1：`opening` / `news[]`（label・points・lines・url・link）/ `closing`、`say` は TTS が読み間違えない形、`show` は通常表記）。
   - 導入の定型：「こんにちは！看板娘のマイです！毎日お昼にお届けしている「毎日ITラジオ」。」＋日付と曜日（曜日は `date` で検証）
   - 締めの定型：「毎日ITラジオは、毎日お昼にお届けしています。また明日も聞いてくださいね！」
   - 回数（第○回）は付けない。
3. `python3 build/synth_ep.py <日付>` で音声合成し、`lines_timed`・`segments`・`seconds` を台本へ書き戻し、`episodes.json` を更新する（音声は `audio/<日付>-ja.mp3`）。
4. 共有カードは `python3 build/make_share.py <日付>`。
5. 公開は GitHub Pages（リポジトリ `kokuryu3333-afk/mainichi-it-radio` の `gh-pages`）。**既存の arai-radio リポジトリには絶対に公開しない。** 音声を main にコミットしない。

## キャラクター

- v1 は静止画のみ（`character/character.json` は `"type": "clips"`、`idle` = `base.png`、`talk` は空）。
- 口パク・まばたき部品を作るときは、確定ベースアートから差分を作り、`"type": "sprites"` に切り替える。低品質な部品を無理に作らない。

## やってはいけないこと

- 台本に個人の予定・家族・私事を入れない（台本は公開される）。
- 出典のない事実を書かない。検証できない数字や未確認の噂はニュースにしない。
- 秘密の情報（API キー、メールアドレス等）を JSON やツールに書かない。
