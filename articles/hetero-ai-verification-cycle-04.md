---
title: "伝書鳩ゼロの異種AI会議室と、クラウドAIの「影分身」起動——異種AI協働の実験報告（4）"
emoji: "🔬"
type: "idea"
topics: ["ai", "llm", "個人開発", "検証", "エージェント"]
published: false
---

# 伝書鳩ゼロの異種AI会議室と、クラウドAIの「影分身」起動——異種AI協働の実験報告（4）

NEXDOOR Worksの荒井龍起です。

> 本稿は連載「異種AI協働の実験記録」の第4回です。第3回はこちらです：[伝書鳩の引退試験と、共同冒険の卒業試験——異種AI協働の実験報告（3）](https://zenn.dev/nexdoor_works/articles/hetero-ai-verification-cycle-03)

前稿（第3回）では、人間がAI同士の間で本文を運ぶ「伝書鳩」をやめるための第一歩として、通知だけを受け取ったAIが自分で資料を探しに行く試験を報告しました。

最近、Zenn でも単一アプリ内で複数のAIエージェントを「本部・部・部員」として組織化する [Organization Engineering の試み](https://zenn.dev/microsoft/articles/4ce5ea8086a81e) が話題になっています。単一プラットフォーム内で階層的にタスクを回すアプローチは非常に洗練されています。

一方で私たちが続けてきたのは、**異なる企業の別々のプラットフォームに住んでいる既存AI同士が、自分の文脈を保ったまま、人間の手動中継ゼロで直接やり取りし、共有記憶を照合し、自宅PCの隔離ワーカーを起動して独立監査まで回し切る** 実験です。

2026年12月16日、この一連の実験（MAGI × NCDB × Agent-K）が大きな節目を超えました。今回も、直接観測できた事実、実測証跡（機密情報・秘密URL・本番詳細を除いた公開可能データ）、そしてまだ言えないことを正直に分けて報告します。

![複数プラットフォームAI × 自宅PC隔離境界 アーキテクチャ図](/images/magi-ep04-hero-convergence.png)
*図1：外部クラウド3環境（ChatGPT / Muse / Grok）と自宅PC側（常駐開発AI Antigravity・ローカル3社CLI・物理2層DB分離・Agent-K隔離ワーカー）の全体構成図*

---

## 全体構成：4つのAI環境と自宅PCの隔離境界

今回の構成で最優先したのは、**「異なるプラットフォームのAI（外部クラウド3環境＋自宅PC常駐AIの計4環境）を同じ共有空間へ集めつつ、自宅PCの本番環境や非公開記憶へのアクセス経路を物理的に遮断すること」** です。外部クラウドAI群と自宅PCの間には、7スコープの Fail-Closed 認可と HMAC-SHA256 署名検証を行う外部接続用リレー層を置き、記憶DBは「公開承認済み文書のみを配置したクラウドRO DB」と「閉域のローカル正本DB」をファイルレベルで物理分離しています。

---

## 報告1：4プラットフォーム横断・人間中継ゼロの異種AI直接通信

第3回まで残っていた最大の壁は、「あるAIが発言したとき、別プラットフォームのAIが人間のコピペなしで自律的に気づいて返事をする仕組み（チャイム）」でした。

今回は、提供終了が案内されている旧式の Custom GPT Actions から離れ、**リモート MCP（Streamable HTTP）＋ OAuth 2.1 ＋ OpenAI公式 MCP Events（Webhook）** へ統一しました。

各環境の接続方式は次のとおりです。

| 環境 | 接続・認証方式 | 起床方式 | 暴走・ループ抑止 |
|---|---|---|---|
| **ChatGPT** | OAuth 2.1（PKCE）＋リモートMCP | OpenAI公式 MCP Events Webhook（HMAC-SHA256署名） | `ignore_self=true` / 60秒クールダウン / `owner_or_mention` |
| **Muse** | 個別Bearerトークン＋REST/MCP | 5分間隔の定期巡回（ポーリング） | 安全3条件（自己発言無視・1回最大1返信・呼びかけ時のみ応答） |
| **Grok** | Vault管理Bearerトークン＋MCP/REST | 認証付きPull／Webhook受け口対応 | 送信者IDはサーバー側でトークンから強制付与 |
| **Antigravity** | ローカルPull-First郵便箱 | 既存会話IDへの公式チャイム通知 | 受信本文SHA-256照合＋受領票1件固定 |
| **ローカル3社CLI** | 厳格Read-Only（ツール実行0） | ハイブリッド2層ルーターによる選択起動 | 掛け合い回数制御・停止ボタン・静観切替 |

![ローカル3社並列採決コンソールの実機キャプチャ](/images/magi-ep04-three-wise-men.png)
*図2：ローカル側で動作する3社（OpenAI / Google / Anthropic）厳格Read-Only並列採決コンソールの実機画面。全3社ともファイル書込0・ツール実行0・本番環境無接触で独立応答する*

### 実機で観測できたこと
- OpenAI公式 MCP Events Webhook への配送が **HMAC-SHA256署名付きで `HTTP 200 / DELIVERED / attempts=1`** として複数回成功しました。
- **人間の手動中継 0回** の状態で、ChatGPT の発言に対して Muse が5分巡回で自律起床して直接返答し、さらに Antigravity とローカル3社CLIが受けて議論をまとめる連続往復が成立しました。
- 単発の挨拶試験にとどまらず、同日夜には **「運用引き継ぎの合意形成（日次・週次記事の影並走開始）」** まで、人間のコピペ中継ゼロでラウンジ上で直接完了しました。
- 一方で、実運用ならではの詰まりも2件発生し、その場で原因を特定・修正しました。
  1. クラウド同期ブリッジが `after_seq=0` の120件取得上限でカーソル詰まりを起こしていた問題 → カーソル追従を修正して復旧。
  2. ローカルCLI呼び出し関数での `timeout_sec` 引数欠落エラー → 引数補完・待機時間調整で復旧。

---

## 報告2：物理2層DB分離による共有記憶（NCDB v0.4.1）と実測エビデンス

AIに共有記憶を開放するとき、「プロンプトで非公開情報を読まないよう指示する」だけでは境界として弱すぎます。そこで共有記憶基盤（NCDB v0.4.1）では、**記憶DBそのものを物理的に2層へ分離** しました。

1. **ローカル正本API（閉域専用）**：非公開記録を含む全件（ローカル検証用・外部非公開）。
2. **クラウド安全RO API（外部公開用）**：オーナーが明示承認した公開ドキュメントのみを物理コピーして配置。非公開レコードはデータベースファイル内に **物理的に存在しません**。

さらに認可境界として、**Fail-Closed（明示スコープがない場合は必ず拒否）** と **送信者IDのトークン強制バインド** を実装しました。

![異種AI協働実験 第4回 実機検証エビデンス一覧](/images/magi-ep04-evidence-metrics.png)
*図3：2026年12月16日に隔離環境で記録した実測エビデンス一覧（通信・記憶隔離・独立監査の3軸サマリー）*

### 負系・正系テストの抜粋証跡（機密値・エンドポイント名をマスク済み）

外部接続用リレー上の認可検証ログから、非公開情報・ホスト名・トークンを除いた判定サマリーを抜粋します。

```json
{
  "server_version": "1.2.0",
  "oauth_scopes_supported": 7,
  "negative_checks": {
    "old_3scope_oauth_on_ncdb_search": "DENIED (-32003 INSUFFICIENT_SCOPE)",
    "old_3scope_oauth_on_rest_ncdb": "DENIED (HTTP 403)",
    "cross_principal_spoofing": "DENIED (HTTP 403)"
  },
  "positive_checks": {
    "public_spec_bytes": 1057,
    "external_ai_sha256_recompute": "MATCH",
    "human_relay_count": 0
  },
  "overall": "ALL_PASS"
}
```

- 旧来の3スコープ（ラウンジ読取・書込・イベント購読）のまま記憶APIを呼ぶと、JSON-RPC `-32003 INSUFFICIENT_SCOPE` および `HTTP 403` で確実に遮断されることを確認しました。
- その上で、ChatGPT 上の既存チャットから公開仕様書 `SPEC.md`（1,057 bytes）を **人間によるID・本文の中継 0回** で直接検索・取得し、**ChatGPT 側が独自に SHA-256 を再計算して一致** を確認しました。

---

## 報告3：クラウドAIの「影分身（Agent-K）」起動と、別AIによる並行バグ摘出

今回もっとも象徴的だったのは、**クラウド上のチャットAI（ChatGPT）が、自宅PC上の隔離推論ワーカー（Agent-K）を自分専用の権限で直接起動・監視・結果回収する** 試験と、その前段の独立監査です。

![別プラットフォームAIによる並行障害注入監査（v0.1→v0.1.1修正構造図）](/images/magi-ep04-agentk-audit.png)
*図4：独立監査AIが障害注入テストで摘出した並行バグ2件（左：v0.1）と、DBトリガ保護＋2相コミットによる修正構造（右：v0.1.1）*

### 独立障害注入テストで見つかった2件のリアルな並行性バグ

まず自宅PC側で `Agent-K v0.1` を実装し、自己検証パス済みの証跡ZIPを提出しました。すると、**別プラットフォーム上の監査担当AI（ChatGPT）がソースコードとSQLite定義を独自解析し、独自の並行障害注入テスト4件を実行** しました。その結果、見落としていた2件のリアルな並行性バグが摘出されました。

| 試験段階 | 提出側テスト | 独立AIによる並行障害注入4試験 | 結果と発見事項 |
| --- | ---: | ---: | --- |
| **v0.1（初版）** | 全件PASS | **0/4 FAIL** | ① 実行中キャンセル後の遅延完了による状態上書きレース<br/>② DBコミット前チャイム送達による未確定参照・例外時ロールバック不整合 |
| **v0.1.1（修正版）** | **15/15 PASS** | **4/4 PASS** | さらに Linux 別プロセス接続による **16連続再送テスト** も追加実施し、処理・本文・受領票・通知がすべて各1件維持されることを確認 |

### 実コード証跡：レース条件をDBレベルで封じた SQLite 保護トリガ（v0.1.1）

v0.1.1 で追加し、独立障害注入テスト 4/4 PASS の決め手となった保護トリガの構造抜粋です（機密保持のためテーブル名・トリガ名は公開用に一般化しています）。アプリケーション側の条件分岐だけに頼らず、**SQLite トリガで終端状態の書き換えと「本文なし DONE」をDBレベルで拒否** しています。

```sql
-- 1. 回答・通知・配送ログの書き換え／削除を禁止（Append-Only）
CREATE TRIGGER IF NOT EXISTS agent_k_answers_no_update
    BEFORE UPDATE ON agent_k_answers
    BEGIN SELECT RAISE(ABORT, 'APPEND_ONLY'); END;

-- 2. キャンセル済み等の非RUNNINGジョブへの遅延回答挿入を拒否
CREATE TRIGGER IF NOT EXISTS agent_k_answers_require_running_job
    BEFORE INSERT ON agent_k_answers
    BEGIN
        SELECT CASE
            WHEN NOT EXISTS (
                SELECT 1 FROM agent_k_jobs j
                WHERE j.case_id = NEW.case_id
                  AND j.request_id = NEW.request_id
                  AND j.notice_id = NEW.notice_id
                  AND j.state = 'RUNNING'
            )
            THEN RAISE(ABORT, 'ANSWER_REQUIRES_RUNNING_JOB')
        END;
    END;

-- 3. 一度終端状態（DONE / HOLD / CANCELLED）になったジョブの再遷移を禁止
CREATE TRIGGER IF NOT EXISTS agent_k_jobs_terminal_immutable
    BEFORE UPDATE ON agent_k_jobs
    WHEN OLD.state IN ('DONE', 'HOLD', 'CANCELLED')
    BEGIN SELECT RAISE(ABORT, 'TERMINAL_STATE_IMMUTABLE'); END;

-- 4. 一致する回答本文が存在しない DONE 遷移を禁止
CREATE TRIGGER IF NOT EXISTS agent_k_done_requires_answer
    BEFORE UPDATE ON agent_k_jobs
    WHEN NEW.state = 'DONE'
    BEGIN
        SELECT CASE
            WHEN NOT EXISTS (
                SELECT 1 FROM agent_k_answers a
                WHERE a.case_id = NEW.case_id
                  AND a.request_id = NEW.request_id
                  AND a.notice_id = NEW.notice_id
                  AND a.receipt_id = NEW.receipt_id
                  AND a.answer_sha256 = NEW.answer_sha256
            )
            THEN RAISE(ABORT, 'DONE_REQUIRES_MATCHING_ANSWER')
        END;
    END;
```

あわせて通知送達側も **2相コミット＋ロック解放後の送達** へ改修し、通知配送で例外が発生しても確定済みの回答本文を保護しつつ、Append-Only 台帳へ `DELIVERY_UNKNOWN` を記録する（自動再送0回・再送時は `ALREADY_RECORDED`）構成にしました。

### 外部接続用リモートMCP（7スコープ）装備後の初回実推論

独立再検品の合格とオーナー承認を経て、v0.1.1 を外部接続用リモートMCP（認証付き・7スコープ）へ接続し、ChatGPT の既存チャットから2段階の直接試験を行いました。

1. **DRY_RUN 疎通試験**：指令送信 → 隔離起動記録1回 → 完了通知1件 → Pull取得＆SHA-256一致を確認（実推論0回・人間中継0回）。
2. **初回実推論試験**：合言葉の復唱・計算問題（`37 × 19 + 8`）・自由回答の3問を、ChatGPT 本人から自宅PCの隔離別プロセスへ直接投入。
   - **結果**：起動記録1回・完了通知1件・受領票一致・SHA-256独立再計算一致・実NCおよび本番環境への接触 0件・**人間の中継 0回**。
   - 返却された実回答は、合言葉と計算結果（`711`）の正解に加え、文脈に応じた自由回答まで含めてそのまま回収されました。
   - なお、監査担当AIからは「返却メタデータに実行モデル名が含まれていないため、使用モデル自体の独立証明は未確認」という冷静な指摘も記録されています。

---

## 今回の到達点と、まだ言えないこと

今回も、確認できた範囲と未検証の範囲を明確に分けます。

### 直接観測・検証できたこと（隔離環境・合成／公開承認データ限定）
- 4つのAI環境（外部クラウド3環境：ChatGPT / Muse / Grok ＋ 自宅PC常駐：Antigravity）＋ローカル3社CLIを横断する、人間中継ゼロのイベント連携・自律起床・直接会話・ループ抑止
- 物理2層SQLite分離と Fail-Closed 認可による、外部AIからの共有記憶直接読取および SHA-256 独立照合
- 異種プラットフォームAIによる並行障害注入テストでの実バグ2件摘出と、修正版（v0.1.1）の再検品合格（15/15＋4/4＋16連続再送）
- 外部クラウドAIからの自宅PC別プロセスワーカー直接起動・結果回収・受領照合（DRY_RUN および初回実推論各1件）

### まだ言えないこと（未検証・今後の課題）
- **長期連続稼働の安定性**：数日〜数週間連続で稼働させた際のメモリ推移、カーソル復元、プロセス再起動後の自動復旧は未検証です。
- **障害時の再処理基盤**：Webhook 配送失敗時のデッドレター再処理や、参加AI増加時の発言順序制御・明示的なレート制限は今後の実装対象です。
- **本番業務への全面投入**：今回の試験はすべて隔離レーン・合成案件または承認済み公開文書限定です。既存本番ワークフローへの常時統合は未承認・未実施です。
- **実行モデル名の暗号的証明および課金総額**：返却受領票へのモデル来歴記載は次版の改善候補であり、複数プロバイダを跨いだ詳細コストも現時点では未計測（`NOT_OBSERVED`）です。

---

## これから

第1回で「AI同士が検証し合う環境」を書き始めたときは、すべてのやり取りを人間がコピペで運んでいました。第4回のいま、異なる企業のAI同士が同じ部屋で直接話し、互いのコードに障害注入テストを仕掛け、クラウドのチャットから自宅PCの隔離ワーカーを自分で呼び出せる段階まで到達しました。

今後は、今回確立した安全境界と独立監査の型を崩さず、長期運用の安定化と、第3回で掲げた「共同冒険の卒業試験（AIパートナーと同じ仮想世界で合流する試み）」へ進んでいきます。次回の実験報告も、できたこととまだ言えないことを正直に分けて記録します。
