# FTPDX Benchmark

[English](README.md)

FTPDX開発元の依頼によりAI支援で設計・実施した公開比較検証です。第三者機関の認証やOpenAIによる推奨ではありません。

## 最新結果 — FTPDX v2.7.39

実GUIによる、**30ms以上の追加TCPストリーム遅延**を対象とした測定結果です。ネットワーク遅延を想定したモデルであり、実ユーザー回線の分布・実回線速度・パケットRTTを測定したものではありません。以下には、この版の実測・校正・全試行検証を完了した条件だけを掲載しています。

同一条件内は同じWindows Runner、525ファイル・18,000,000 bytes（18MB）・83フォルダ、各製品/方向5回。数値はGUI完了までの秒数の中央値、小さいほど短時間です。各グラフのひげは全5回の最小–最大であり、信頼区間ではありません。

| 目標追加遅延 | FTPDX upload / download | FileZilla upload / download | FFFTP upload / download | WinSCP upload / download |
| --- | ---: | ---: | ---: | ---: |
| [30 ms](results/v2739/wan30-52693087299-1/README.md) | 34.702 / 18.886 秒 | 37.902 / 25.277 秒 | 90.828 / 66.003 秒 | 111.292 / 81.590 秒 |
| [50 ms](results/v2739/wan50-52739034188-1/README.md) | 47.714 / 27.065 秒 | 60.129 / 39.864 秒 | 145.806 / 106.535 秒 | 181.263 / 131.545 秒 |
| [100 ms](results/v2739/wan100-52739034188-1/README.md) | 75.947 / 44.001 秒 | 114.280 / 74.601 秒 | 281.958 / 206.898 秒 | 342.436 / 255.788 秒 |

![FTPDX v2.7.39 measured upload cohorts](results/v2739/upload.svg)

![FTPDX v2.7.39 measured download cohorts](results/v2739/download.svg)

### 30 ms

![FTPDX v2.7.39 upload, target 30 ms](results/v2739/wan30-52693087299-1/upload.svg)

![FTPDX v2.7.39 download, target 30 ms](results/v2739/wan30-52693087299-1/download.svg)

[全試行・校正・来歴](results/v2739/wan30-52693087299-1/README.md)

### 50 ms

![FTPDX v2.7.39 upload, target 50 ms](results/v2739/wan50-52739034188-1/upload.svg)

![FTPDX v2.7.39 download, target 50 ms](results/v2739/wan50-52739034188-1/download.svg)

[全試行・校正・来歴](results/v2739/wan50-52739034188-1/README.md)

### 100 ms

![FTPDX v2.7.39 upload, target 100 ms](results/v2739/wan100-52739034188-1/upload.svg)

![FTPDX v2.7.39 download, target 100 ms](results/v2739/wan100-52739034188-1/download.svg)

[全試行・校正・来歴](results/v2739/wan100-52739034188-1/README.md)

## 条件と読み方

平文FTP・受動モード・バイナリ転送、新規転送先・新規プロファイル。FTPDXはAuto-Turbo ON・事前バックアップOFFです。FTPDX/FFFTPは固定ソースからビルド、WinSCP 6.7.2/FileZilla 3.72.1は固定配布版を使用します。比較製品の実際の設定も含む完成品GUI比較で、並列数を同一値へ揃えたエンジン比較ではありません。

目標30msの校正値は約32msです。各条件の前後校正値は詳細ページと画像内に表示しています。遅延条件ごとにRunnerが異なります。GUI/自動操作の観測負荷と0.1秒ポーリングを含み、時刻を補正して順位を作り直していません。全48試行（事前8・正式40）の記録、SHA-256・GUI終端・FileZilla選択・校正の確認結果、原本Actionsへのリンクを条件別ページで公開しています。

順位や倍率はこのデータ・設定・方向の範囲です。FTPS/SFTP、上書き・バックアップ、大容量転送、実機の長時間ログ停止や外部サーバーの失敗解消まで証明する測定ではありません。

## 証跡・再生成

- [v2.7.39全採用条件と証跡](results/v2739/README.md)
- [固定製品コミット](https://github.com/salessystem-inc/ftpdx/commit/43c182fe44fffebac7fc58a02e90d1da929a6b45) · [GitHub Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions)
- [独立した公開生成処理](tools/publish_v2739_latency.py) — 明示planの合格済みGUI cohortだけから再計算します。Python 3.10+、matplotlibを使用します。
- [証跡の再検証手順と検証スクリプト](tools/v2739/README.md) — Python標準ライブラリで原本を読み直せます。

## 過去の測定

[更新前README原本（日）](https://github.com/salessystem-inc/ftpdx-benchmark/blob/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/README.ja.md) · [更新前README原本（英）](https://github.com/salessystem-inc/ftpdx-benchmark/blob/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/README.md) · [保存snapshot（日）](README.ja.pre-v2739.md) · [保存snapshot（英）](README.pre-v2739.md)

[旧版v2.4.10](https://github.com/salessystem-inc/ftpdx-benchmark/tree/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/results/v2410) · [旧版WAN履歴](https://github.com/salessystem-inc/ftpdx-benchmark/tree/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/results/four-client-wan) · [過去の全結果](https://github.com/salessystem-inc/ftpdx-benchmark/tree/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/results)

旧版、direct/0ms、core-engine診断は履歴・技術資料として保存し、上の最新GUIグラフには混ぜていません。不利な結果や自動操作不成立の原本も保持します。
