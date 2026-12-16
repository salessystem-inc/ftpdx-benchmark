# FTPDX Benchmark

[English](README.md)

FTPDX開発元の依頼によりAI支援で設計した公開比較検証プロジェクトです。第三者機関の認証やOpenAIによる推奨ではありません。

## 最新の正式GUI比較 — Windows、FTPDX v1.8.1

[実測グラフ・詳細レポート](results/gui/windows-49719124467-1/README.md) ／ [Actions実測証跡](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49719124467)

![アップロード所要時間](results/gui/windows-49719124467-1/upload.svg)

![ダウンロード所要時間](results/gui/windows-49719124467-1/download.svg)

正式測定20回すべてで全件照合成功。アップロードはFFFTP（6.967秒対7.842秒）、ダウンロードはFTPDX（4.210秒対5.316秒）が高速でした。v1.7.11との比較は別runnerのため、厳密なバージョン間比較ではありません。初回結果も以下にそのまま保存しています。

## 初回の正式GUI比較 — Windows

[実測グラフ・詳細レポート](results/gui/windows-49632399840-1/README.md) ／ [全測定証跡のリリース](https://github.com/salessystem-inc/ftpdx-benchmark/releases/tag/gui-windows-49632399840-1)

![アップロード所要時間](results/gui/windows-49632399840-1/upload.svg)

![ダウンロード所要時間](results/gui/windows-49632399840-1/download.svg)

公開ソースからビルドしたFTPDXとFFFTPの完成品GUIを同一runnerで操作し、正式測定20回すべてで525ファイルのSHA-256が一致しました。今回の隔離ループバックFTP・標準設定ではFFFTPの方が高速でした。操作確認を含むGUIの所要時間であり、実回線速度や一般的な性能順位を意味しません。他OS・他製品の比較は未確定です。

## 検証資料

- [WAN v0.5通信遅延再現・校正](docs/wan-v0.5.md)
- [WAN実測結果](results/wan/README.md)
- [v0.6安定性試験の校正](docs/reliability-v0.6.md)

- [GUI validation status / GUI検証結果](results/gui-validation/README.md)
- [比較基準](docs/methodology.md)
- [再現手順](docs/reproduction.md)
- [データセット定義](datasets/cases.json)
- [技術比較パイロット](docs/engineering-pilot.md)
- [自動化の状況と範囲](docs/automation-status.md)
- [測定記録の基準](results/README.md)
- [GitHub Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions)
- [公開証跡・リリース](https://github.com/salessystem-inc/ftpdx-benchmark/releases)

## 正式比較の方針

公開ソースから独自ビルドした完成品GUI同士を、同一OS・同一runner・同一データ・同一通信条件で比較します。CLI版はFTPDX CLI公開後にCLI同士で別途測定します。以前のCore API対CLIの結果は開発資料としてのみ保存し、正式比較・宣伝には使用しません。

- [GUI専用比較条件](docs/gui-benchmark.md)
- [Windows GUI自動測定](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/gui-source-windows.yml)：GUIのアップロード・ダウンロード、全件SHA-256照合、完了表示を確認した場合のみ各条件5回の本測定と公開処理へ進む。
- [Linux GUI独自ビルド](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/gui-source-linux.yml)：FTPDX・FileZillaの公開ソースビルドと起動検証。
- [測定結果](results/README.md)：初回Windows GUIの正式比較結果を公開済みです。他の比較部門は未確定です。ビルドや自動操作の不成立を製品の低性能と扱いません。

ローカル補助ツールはPython 3.10以上（標準ライブラリのみ）で利用できます。架空の数値は掲載せず、不利な実測も保存します。
