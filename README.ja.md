# FTPDX Benchmark

[English](README.md)

FTPDX開発元の依頼によりAI支援で設計した公開比較検証プロジェクトです。第三者機関の認証やOpenAIによる推奨ではありません。

<!-- four-client-latest:start -->
## 最新の4製品速度比較 — Windows

FTPDX v1.9.0・WinSCP 6.7.2・FFFTP（固定ソース）・FileZilla Client 3.72.1。同一Windows Runner、525ファイル・18MB、直接ループバックFTP。各製品・各方向5回の中央値。短いほど高速。事前8試行・正式40試行の全件検証成立。

![Upload — four clients](results/four-client/windows-49759601032-1/upload.svg)

![Download — four clients](results/four-client/windows-49759601032-1/download.svg)

FTPDX・FFFTPはソースビルド、WinSCP・FileZilla Clientは署名検証済み配布版。実回線や全条件での速度を保証しません。

[詳細・全試行・証跡](results/four-client/windows-49759601032-1/README.md) ／ [Actions実測](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49759601032)
<!-- four-client-latest:end -->

## 固定比較対象

今後の各バージョンの性能検証では [WinSCP](https://winscp.net/eng/index.php)・[FFFTP](https://github.com/ffftp/ffftp)・[FileZilla Client](https://filezilla-project.org/) を固定比較対象とします。未成立の測定は明示し、別Runnerの過去値で代用しません。[比較方針・現在の成立状況](docs/competitor-comparison.md)。

### 最新の検証状況

- [4製品の正式比較・検証状況](results/four-client/README.md)：正式比較成立時に本ページ上部へUpload／Download比較グラフを自動掲載。
- [WAN追加測定・校正証跡](docs/wan-v0.5-followup.md)：v1.8.1固定比較で100msまで6条件成立。100msでUpload 3.26倍、Download 4.68倍（対FFFTP、同一Runner）。200msは実行中。


## v1.9.0 — 5,000ファイル・Case B正式比較

![Upload](results/scaled/windows-49747063784-B-checkpoint/upload.svg)
![Download](results/scaled/windows-49747063784-B-checkpoint/download.svg)

同一Windows Runner・5,000件・180MBでv1.9.0はUpload 60.632秒、FFFTP 72.122秒、Download 31.531秒対59.618秒。v1.8.1比Upload 18.7%短縮。全30正式試行成功。WinSCP・FileZillaは本コホート未測定。[全試行・測定負荷・証跡](results/scaled/windows-49747063784-B-checkpoint/README.md)。

## v1.9.0 — 通常環境3ビルド比較・Case A

![Upload](results/scaled/windows-49747063784-A-checkpoint/upload.svg)
![Download](results/scaled/windows-49747063784-A-checkpoint/download.svg)

同一Runner・525件でv1.9.0はUpload 7.361秒、FFFTP 7.539秒、Download 4.770秒対6.525秒。正式30試行成功。WinSCP・FileZillaは未測定。[詳細・GUI完了検索時間の実測](results/scaled/windows-49747063784-A-checkpoint/README.md)。

## FTPDX v1.9.0 — 30ms WAN正式比較

![Upload](results/wan/windows-49744823044-1/upload.svg)
![Download](results/wan/windows-49744823044-1/download.svg)

同一Windows Runner・525ファイル・18MB・追加TCPストリーム遅延30msで、FFFTPに対しUpload約2.39倍（36.002対85.898秒）、Download約3.58倍（17.652対63.268秒）。全20正式試行成功。WinSCP・FileZillaは未成立。[全試行・校正・証跡](results/wan/windows-49744823044-1/README.md)。旧版WAN測定とは別Runnerです。

## FTPDX v1.9.0 — 新旧バージョンの正式GUI比較

![FTPDX v1.8.1 vs v1.9.0](results/version-ab/v190.svg)

同一Windows runnerの通常FTP環境（525ファイル・18MB、各5回）で、v1.9.0のアップロードは10.718秒から8.819秒へ17.7%短縮。ダウンロードは5.270秒から5.341秒へ1.3%増加（要再測定）。正式20試行全件検証成功。[詳細・全試行・証跡](results/version-ab/README.md)。過去のFFFTP結果との別Runner比較で新版の優劣は判定しません。

## WAN v0.5 — Windows・追加TCPストリーム遅延30msの正式比較

[正式比較グラフ・レポート](results/wan/windows-49720386854-1/README.md) ／ [Actions実測証跡](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49720386854)

![WANアップロード](results/wan/windows-49720386854-1/upload.svg)

![WANダウンロード](results/wan/windows-49720386854-1/download.svg)

FTPDX v1.8.1とFFFTPの同一Windows runner比較。525ファイル・18MB、各方向各製品5回、正式20試行全件検証成功。アップロード36.937秒対87.038秒（FTPDX約2.36倍）、ダウンロード18.869秒対64.408秒（約3.41倍）。ToxiproxyによるTCPストリーム遅延の校正済み再現であり、パケットRTT・実回線速度や普遍的な順位ではありません。通常環境ではFFFTPがアップロードで優位だった測定も保持します。[追加の通常環境測定](results/gui/windows-49720386808-1/README.md) ／ [アップロード性能改善の技術調査](docs/upload-performance-next.md)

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
