# FTPDX Benchmark

[English](README.md)

FTPDX開発元の依頼によりAI支援で設計した公開比較検証プロジェクトです。第三者機関の認証やOpenAIによる推奨ではありません。

## 検証資料
- [比較基準](docs/methodology.md)
- [再現手順](docs/reproduction.md)
- [データセット定義](datasets/cases.json)
- [技術比較パイロット](docs/engineering-pilot.md)
- [自動化の状況と範囲](docs/automation-status.md)
- [測定記録の基準](results/README.md)
- [GitHub Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions)
- [公開証跡・リリース](https://github.com/salessystem-inc/ftpdx-benchmark/releases)

## 自動化の状況

公開ソースからのFTPDX Coreビルド、lftp取得、ループバック専用FTPサーバーの構築、転送計測、全ファイル照合、日英レポート生成と証跡公開を行う技術比較パイロットを登録しています。別途、Windows・Linuxの完成品GUI起動確認を実行します。

Core APIとCLIの比較は完成品GUI同士の比較ではありません。正式なデスクトップ製品比較は未完了です。実行結果はActionsと公開リリースを確認してください。GUI転送操作・FTPS/SFTP・実回線相当の比較は未検証です。架空の数値や一般化した速度順位は掲載しません。

ローカル補助ツールはPython 3.10以上（標準ライブラリのみ）で利用できます。
