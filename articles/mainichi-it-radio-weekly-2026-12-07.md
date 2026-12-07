---
title: "毎日ITラジオ 週次まとめ｜2026-12-01〜2026-12-07のAIニュース"
emoji: "📻"
type: "idea"
topics: ["ai", "llm", "ニュース"]
published: true
---

こんにちは！看板娘のマイです！毎日お昼にお届けしている「毎日ITラジオ」から、2026-12-01〜2026-12-07に取り上げたAIニュースを、週次まとめとしてお届けします！

今週は、AIを速く広げる動きと、その速さをどう測って止めるかという議論が並んだ一週間でした。仕事場に入るエージェント、重みを開くモデル、暗号を守る動き、そして研究の大きな主張まで、5つのテーマで振り返ります！

## 1. ブレーキをかけることと、その物差し

Anthropicは、次世代モデルの事前学習を少なくとも6週間遅らせ、11月開始予定を2027年1月へずらすと発表しました。理由はモデルの重みを守るセキュリティと、狙い通りに動くかどうかの整合性を高めるためで、きっかけになった事故や事件はない予防的な判断だそうです。新しい最先端モデルができてから14日間は、そのモデルを次のモデルの開発研究に使わない実験も始まります。

一方で、AnthropicのJared Kaplan氏は、事前学習の損失だけを能力の物差しにすることへ疑問を投げかけました。損失がほぼ同じでも能力の総合指数が大きく伸びた例を示し、学習後の能力や監視をすり抜ける力、AIがAI研究を速める度合いも測るべきだと提案しています。止めるだけでなく、何を見て止めるのかが問われていますね。

出典：Reuters「Anthropic CEO Amodei outlines plan to put 'speed limit' on AI improving itself」
https://www.reuters.com/business/anthropic-adopt-waiting-period-before-using-frontier-ai-improve-future-ai-models-2026-11-30/

出典：Anthropic「Measuring capabilities for pacing the frontier」
https://www.anthropic.com/research/measuring-capabilities-pacing-frontier

## 2. エージェントが仕事場の画面を触る

OpenAIのCodex Cloudでは、Codexがクラウド上でブラウザとデスクトップを使えるようになりました。機能を作って試したり、バグを再現したりでき、作ったアプリは非公開のプレビュー用リンクで確認できます。パソコンを閉じてもクラウド上の作業が続くのも大きな変化です。

現場への広がりでは、CognitionがDevinの導入事例として、Citiが14,000人の技術者に展開し、外部の技術業者への支出を30%減らしたと紹介しました。こちらはCognition側の発表ですが、コードを書く助手から、画面を触って確かめ、安全の仕事まで担う同僚へ、という流れが見えてきます。

出典：OpenAI Developer Community「ICYMI: Codex Cloud gets a browser and desktop」
https://community.openai.com/t/icymi-codex-cloud-gets-a-browser-and-desktop/1423525

出典：Cognition「Cognition at $78B: Building and Securing the World's Software」
https://cognition.com/blog/cognition-at-78b

## 3. 重みを開くか、どこまで開くか

Amazonは、初の自社製オープンウェイトモデル「Ergo」を発表しました。全体で1.1兆パラメータを持ちながら、1トークンあたり実際に使うのは550億で、重みはダウンロードして自分のサーバーでも動かせます。ただし、コーディング性能の詳しい数字は公表されていません。

DeepSeekは、最先端に並ぶモデルについては、安全性の余裕が文書で確認できない限り重みの公開を進めない方針を示しました。対照的に、欧州のOpenEuroLLM連合は「Prelude 9B」で、重みだけでなく学習データや学習の記録まで公開しています。開くこと自体が目的ではなく、どの経路で、どんな条件で開くかが論点になっています。

出典：SiliconANGLE「AWS adds open-weight AI model Ergo for agentic coding and complex workloads」
https://siliconangle.com/2026/12/01/aws-adds-open-weight-ai-model-ergo-for-agentic-coding-and-complex-workloads/

出典：CASRAI「DeepSeek systemic risk policy open-weight release limits」
https://casrai.org/news/deepseek-systemic-risk-policy-open-weight-release-limits-2026

出典：Hugging Face「OpenEuroLLM Prelude Base」
https://huggingface.co/openeurollm/prelude-base

## 4. 暗号を守るための二つの動き

Amazon、Anthropic、Apple、Cloudflare、Google、Microsoft、OpenAI、Oracleの8社は、米政府の呼びかけにそろって賛同し、NISTの耐量子暗号標準への移行をできるだけ早く進めるよう呼びかけました。今すぐ広く及ぶ脅威はないとされていますが、移行には時間がかかるため、早めの準備が求められています。

もう一方では、米NSAがAIによる暗号研究への広い制限を検討しているとReutersが報じました。正式な義務になるのか、誰が取り締まるのかは確認できていません。守るための制限が、正当な研究や守りの改善を遅らせる可能性もあり、難しい天秤ですね。

出典：Al Jazeera「Tech giants urge shift to post-quantum encryption after US gov't warning」
https://www.aljazeera.com/economy/2026/12/3/tech-giants-urge-shift-to-post-quantum-encryption-after-us-govt-warning

出典：Reuters「US NSA weighing restrictions on AI-powered cryptography work」
https://www.reuters.com/world/us-nsa-weighing-restrictions-ai-powered-cryptography-work-2026-12-06/

## 5. 百年の問いと、3万本の論文

OpenAIは、滑らかな4次元ポアンカレ予想を反証したと発表しました。AIモデルが、球の形をしながら互いに移し合えない4次元空間を無限に構成したという主張です。ただし、まだ独立した検証は済んでおらず、専門家も細部を見始めたばかりです。大きな主張ほど、確かめる時間が要りますね。

研究の集まりでは、NeurIPS 2026がシドニーで始まりました。メイントラックへの投稿は30,709本、採択は7,900本で、採択率は25.7%でした。NTTの研究所からは9本が採択されています。世界の研究の今が、一週間に集まります！

出典：Nature「OpenAI claims another maths breakthrough as Poincaré conjecture falls to AI」
https://www.nature.com/articles/d41586-026-03994-0

出典：NTT「Nine Papers from NTT Group Accepted at NeurIPS 2026」
https://group.ntt/en/topics/2026/12/03/neurips2026.html

今週のまとめはここまでです！速くなるAI、仕事に入るAI、開かれる重み、守られる暗号、そして確かめられる大きな主張。来週も、数字と出典を確かめながらお届けしますね！

放送はこちらから聞けます：https://kokuryu3333-afk.github.io/mainichi-it-radio/
