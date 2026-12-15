# FTPDX Benchmark

[English](README.md)

FTPDX開発元の依頼によりAI支援で設計した公開比較検証プロジェクトです。第三者機関の認証やOpenAIによる推奨ではありません。

## 検証資料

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
- [測定結果](results/README.md)：正式なGUI比較の適格実測値はまだありません。ビルドや自動操作の不成立を製品の低性能と扱いません。

ローカル補助ツールはPython 3.10以上（標準ライブラリのみ）で利用できます。架空の数値は掲載せず、不利な実測も保存します。
