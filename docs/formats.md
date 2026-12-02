# JSON の決まり（この局のプレーヤーが読む形）

台本の形式は monoradio/news-1（ものラジオの形式を参考）。ここに書くのは、このリポジトリの `index.html` が実際に読む欄です。

## station.json（`myradio/station-1`）

`format`、`name`、`description`、`tagline`、`logo`、`url`、`repo`、`language`、`languages`、`schedule`（`{"every","time","timezone"}`）、`episodes`（一覧ファイル名）、`character`（`{"pack","thumbnail","note"}`）、`credits`、`caster`、`audio`（`{"dir","keep_days"}`）、`weather`。

## episodes.json

新しい順の一覧：`[{"date": "2026-12-02", "ja": {"title": "…", "seconds": 208.24}}, …]`

## episodes/<YYYY-MM-DD>-ja.json（`monoradio/news-1`）

- `format`、`date`、`lang`、`title`
- `opening`、`closing`：話す文の並び `{"say": 読み上げ用, "show": 字幕用}`
- `news[]`：`label`（見出し）、`points`（要点）、`lines`（話す文）、`url`（出典）、`link`（`{"url","title","site","description","image","icon"}`）
- `seconds`：声の長さ（秒）
- `lines_timed[]`：`{"start","end","show","part"}`（part は 0=opening、1..N=news、N+1=closing）
- `segments[]`：`{"kind": "opening"|"news"|"closing", "index", "start", "end"}`
- `audio`：声のパス（`audio/<日付>-ja.mp3`）
- `voice`、`speed`、`made_at`：生成条件と作成時刻
- `lines_timed` と `segments` は `build/synth_ep.py` が実音声に合わせて書き込む。手で変えない。

## character/character.json（`myradio/character-1`）

v1 は `"type": "clips"`：`{"idle": "base.png", "talk": [], "background": "#22392b"}`。静止画だけを表示する。口パク部品ができたら `"type": "sprites"` へ切り替える。
