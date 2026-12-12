---
title: "Zero-App OSをVMware＋QEMU（TCG）で試したら、AI推論が進まなかった — 公式手順のKVMとの差を切り分ける"
emoji: "🧪"
type: "tech"
topics: ["ai", "llm", "qemu", "os", "検証"]
published: true
---

# Zero-App OSをVMware＋QEMU（TCG）で試したら、AI推論が進まなかった

NEXDOOR Worksの荒井龍起です。

アプリもファイルシステムも持たず、欲しいプログラムをその場でAIに生成させる実験OS「Zero-App OS v2.1」を、2026年12月11日に実機で試しました。結論を先に書きます。

- OSの起動、モデルの認識、既成ゲームの実行表示、意図的なページフォルトの捕捉までは確認できました。
- AIによる生成・修復は、観測した範囲では `PREFILL 0%` のまま完遂を確認できませんでした。
- ただし今回の構成は、開発元が案内する QEMU KVM ではなく、VMware上のUbuntu VMの中で QEMU TCG（ソフトウェアエミュレーション）を使う二重の仮想化でした。したがって、この結果から「Zero-App OSが壊れている」とも「TCGが犯人だ」とも断定しません。KVMでの比較は未実施です。

成功した部分と未完遂の部分を、同じ重さで記録します。

## Zero-App OSとは

開発元の説明では、Zero-App OS v2.1は約113KBのx86-64 NASMカーネルで、Linuxもファイルシステムも事前インストールされたアプリも持たず、MiniCPM5-2BのQ8_0モデルをNVDIMM経由でメモリにマップし、生成したx86-64アセンブリをRing 3で実行する実験的なOSです。生成物がページフォルト等で落ちた場合は、Ring 0が例外を捕捉し、モデルに修復パッチを生成させる設計だとされています。

開発元が案内するQEMUでの起動方法は、KVMを有効化し `-cpu host` を使う構成です。

- 開発元: https://github.com/alesha-pro/llm.asm
- 配布モデル: https://huggingface.co/alesha-pro/I-Deleted-Linux-ZeroApp-2B

上記の性能値や修復成功率などは開発元の報告であり、本稿では再検証していません。

## 実験環境

今回は、業務環境のセキュリティ設定を変更しない方針で、次の構成にしました。

| 項目 | 構成 |
|---|---|
| ホスト | Windows、VMware Workstation |
| ゲスト | Ubuntu 24.04.4 LTS |
| QEMU | 8.2.2、TCG multi-thread、`-cpu max` |
| マシン | `pc,nvdimm=on`、基本メモリ3GiB、ネットワークなし、仮想HDDなし |
| Zero-App OS | v2.1配布物、MiniCPM5-2B Q8_0、表示2560MiB |
| モデル | `model.zappm`、2,684,620,800 bytes、読み取り専用でマップ |

起動コマンドの骨格は次のとおりです。モデルとISOは公式配布元から取得しました。

```bash
qemu-system-x86_64 \
  -accel tcg,thread=multi \
  -cpu max \
  -machine pc,nvdimm=on \
  -smp 8 \
  -m 3G,slots=2,maxmem=8G \
  -vga std \
  -nic none \
  -object memory-backend-file,id=zmodel,mem-path=model.zappm,size=2684620800,readonly=on \
  -device nvdimm,id=nv1,memdev=zmodel,unarmed=on \
  -cdrom zero-app-os.iso \
  -boot d
```

VMware側では、ネスト仮想化を有効にした状態で警告と起動失敗があり、無効化してUbuntuを起動しました。VMwareの抽出ログにはHyper-V検出、ULM、WHP、サイドチャネル緩和が有効である記録がありましたが、それらと推論未完遂との因果関係は未検証です。

## 結果

| 試験 | 観測 | 判定 |
|---|---|---|
| 起動（8 vCPU） | モデルready、8/8 AVX2 | 起動PASS |
| デモ1：ページフォルト修復（8 vCPU） | `#PF`をRing 0で捕捉、PATCH 1/6、`0/1068`。約9分後の画面でも0 | 捕捉PASS、修復未完遂 |
| デモ1（2ソケット×6コア） | 6/6 AVX2と表示、`0/1068` | 認識差あり、推論未完遂 |
| デモ1（1ソケット×16コア） | 16/16認識、`0/1068` | 認識PASS、推論未完遂 |
| デモ1（16 vCPU、threads 1） | 1/16ワーカー、`0/1068` | 推論未完遂 |
| デモ7：既成Arkanoid | RUNNING Ring 3、LIVE 60Hz表示、ゲーム画面 | 実行表示PASS |
| デモ4：通常生成 | `0/418` | 通常生成未完遂 |
| `pong`（1 vCPU） | 1/1 AVX2、`0/124` | 観測時点で未完遂 |
| ZAPPMのSHA-256 | ローカルとHugging Face APIの値が一致 | 照合PASS |

ここでいうPASSは、上記の限定した観測のみです。UI表示の内部処理の真正性、Ring 3の安全性、生成物の実行成功を独立検証した意味ではありません。各ケースに統一したタイムアウト測定も行っていません。

![Zero-App OS起動画面。8/8 AVX2、モデルready表示](/images/zeroapp-20261211-E15.png)
*起動画面。モデルready、8/8 AVX2と表示された。*
![ページフォルト捕捉画面。PREFILL 0/1068](/images/zeroapp-20261211-E16.png)
*ページフォルトは捕捉されたが、AI修復のPREFILLは0/1068のままだった。*
![既成Arkanoidの実行表示。LIVE 60Hz](/images/zeroapp-20261211-E28.png)
*既成ArkanoidはRing 3で実行中、LIVE 60Hzと表示された。*

## モデルファイルは壊れていなかったか

転送時の破損を疑い、`model.zappm` のSHA-256をHugging Face APIの配布元情報と照合しました。両者は一致しました。

```text
26aa8cdfbf9337be7cd187ce3044d05b6a0346519ef0736496c5062111dd6511
```

これにより、ファイル転送破損の疑いは下がりました。ただしISOのハッシュは採取しておらず、配布元データ自体の欠陥まで除外できるものではありません。

![model.zappmのSHA-256と配布元情報の一致](/images/zeroapp-20261211-E30.png)
*ローカルのmodel.zappmとHugging Face APIのSHA-256が一致した。プロンプト部分はマスク済み。*

## GGUF版はWindowsホストで出力した

同じ系列のGGUF版をWindowsホスト上のLM Studioで読み込んだところ、`pong` への文章応答と、x86-64アセンブリを出力する様子を観測しました。設定画面ではGPU Offload 0、Context 2048、CPU Threads 8でした。

ただし、生成されたアセンブリの正確性や動作は未検証です。プロンプト、ランタイム、モデル形式、CPU設定、計時方法がZero-App OS側と異なるため、速度の倍率も算出しません。言えるのは「同系列のGGUF版が、別の実行環境では出力を返した」ことまでです。

![LM StudioでGGUF版が出力したアセンブリの抜粋](/images/zeroapp-20261211-V01_assembly_excerpt.png)
*LM Studio実動作動画（79秒）から切り出した、生成アセンブリの抜粋。正確性・動作は未検証。*

## 切り分けの現在地

| 候補 | 現在の評価 |
|---|---|
| 転送時のモデル破損 | SHA-256一致により疑い低下。ISO未照合 |
| 物理CPUの性能不足 | GGUF版はWindowsで出力可能。ただしZero-App OS独自処理を同じ性能で処理できる証明ではない |
| マルチコア同期だけが原因 | 1 vCPUでも停滞を観測し、単独原因とする根拠は弱くなった |
| QEMU TCGの性能・互換性 | 有力仮説。ただしネイティブKVM比較は未実施 |
| VMwareのULM・WHP・緩和策 | 有効であることはログで確認。因果関係は未検証 |
| 独自推論エンジン、ZAPPM変換・読込 | 有力仮説。実装解析・対照試験なし |
| メモリ圧迫 | ゲストには余裕があったが、ホスト側は一時的に使用率が高かった。原因として未確定 |
| UI更新・割り込み・キャンセル | 推論中にESCが反応しなかったという報告がある。内部原因は未確定 |

2ソケット構成で6コアのみ認識された点も、1構成での観測です。一般的なマルチソケット非対応を証明するものではありません。

高CPU使用率は処理が進んでいる証明にはなりません。逆に、PREFILL表示が更新されないことも、推論が全く行われていないことを直ちに証明しません。

## 次回実験案（未実施）

次は、同じ配布ISOとZAPPM、同じ入力、同じCPU数、同じ時間上限で、次の3構成を比較したいと考えています。

- A: 現行のVMware＋Ubuntu＋QEMU TCG（基準）
- B: 物理Ubuntu＋QEMU TCG
- C: 物理Ubuntu＋QEMU KVM

Cで動いた場合も、Bがなければ、外側のVMとTCGのどちらの寄与かは分離できません。ブートメディア作成とディスク選択は人間が確認し、ホストのデータディスクは変更しない前提です。

## まとめ

今回確認できたのは、VMware＋QEMU TCGという二重仮想化の構成では、Zero-App OSが起動し、既成ゲームを表示し、ページフォルトを捕捉するところまでは進んだ一方、AI生成・修復の推論完遂は確認できなかった、ということです。

公式手順はKVM構成です。だからこそ次は、条件をそろえたKVM比較で切り分けます。アプリが使い捨てになるほど、生成されたものをどう検証し、権限をどう切り、記録をどう残すかが重要になる。その問いを持って、実験を続けます。

