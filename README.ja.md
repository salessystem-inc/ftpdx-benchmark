# FTPDX Benchmark

[English](README.md)

FTPDX開発元の依頼によりAI支援で設計した公開比較検証プロジェクトです。第三者機関の認証やOpenAIによる推奨ではありません。

<!-- four-client-latest:start -->
## 最新の4製品WAN速度比較 — FTPDX v2.4.10・30ms

同一Windows Runner、525件・18MB、追加TCPストリーム遅延30ms。FTPDX v2.4.10、WinSCP 6.7.2、FFFTP（固定ソース）、FileZilla Client 3.72.1。各方向5回のGUI完了時間の中央値。全48試行のSHA-256・GUI完了と前後65ポート校正を確認。既定設定の比較で、実回線やパケットRTTを完全再現するものではありません。

![Upload 30ms](results/v2410/wan30-51563509037-1/upload.svg)

![Download 30ms](results/v2410/wan30-51563509037-1/download.svg)

[詳細 / Full report](results/v2410/wan30-51563509037-1/README.md) · [Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/51563509037)

[直接ループバック比較 / Direct loopback](results/v2410/direct-51563509037-1/README.md)

[全 v2.4.10 結果 / All v2.4.10 results](results/v2410/README.md)
<!-- four-client-latest:end -->

## WAN遅延別の4製品比較 — 50ms・100ms

30msの主比較に加え、50ms・100msでも全48試行が成立しました。両条件でFTPDX v1.9.0はアップロード・ダウンロードともに4製品中最短の中央値を記録しました。

| 追加遅延 | FTPDX Upload / Download | FileZilla Client | FFFTP | WinSCP |
|---:|---:|---:|---:|---:|
| 30ms | 37.997 / 18.951秒 | 37.922 / 25.326秒 | 90.830 / 66.085秒 | 111.407 / 81.824秒 |
| 50ms | **49.183 / 26.553秒** | 59.822 / 39.578秒 | 145.605 / 106.427秒 | 181.233 / 130.720秒 |
| 100ms | **79.102 / 43.099秒** | 113.414 / 74.055秒 | 280.713 / 205.591秒 | 339.940 / 251.918秒 |

### 50ms
![Upload 50ms](results/four-client-wan/windows-49867555328-1-50ms/upload.svg)
![Download 50ms](results/four-client-wan/windows-49867555328-1-50ms/download.svg)

### 100ms
![Upload 100ms](results/four-client-wan/windows-49867555328-1-100ms/upload.svg)
![Download 100ms](results/four-client-wan/windows-49867555328-1-100ms/download.svg)

100ms条件でのFTPDXの相対速度：FileZilla比 Upload 1.43倍 / Download 1.72倍、FFFTP比 3.55倍 / 4.77倍、WinSCP比 4.30倍 / 5.85倍。

各条件内は同一Runner・525件・18MB・各方向5回の中央値。条件間ではRunnerが異なります。TCPストリーム遅延再現であり、実回線速度や全環境での順位を保証しません。30msのUploadではFileZillaが僅差で最短です。

[50msの証跡](results/four-client-wan/windows-49867555328-1-50ms/README.md) ／ [100msの証跡](results/four-client-wan/windows-49867555328-1-100ms/README.md) ／ [全条件の比較](results/four-client-wan/README.md) ／ [残り10・200msの検証](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49968062593)

## 固定比較対象

今後の各バージョンの性能検証では [WinSCP](https://winscp.net/eng/index.php)・[FFFTP](https://github.com/ffftp/ffftp)・[FileZilla Client](https://filezilla-project.org/) を固定比較対象とします。未成立の測定は明示し、別Runnerの過去値で代用しません。[比較方針・現在の成立状況](docs/competitor-comparison.md)。

### 最新の検証状況

- [4製品のWAN正式比較結果](results/four-client-wan/README.md)：30・50・100ms成立・自動公開済み。[10・50・100・200ms追加測定](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49867555328)。[ループバック技術資料](results/four-client/README.md)は別途保存。
- [WAN追加測定・校正証跡](results/wan/matrix-windows-49742457320-1/README.md)：v1.8.1固定比較で0～200msの6条件成立（30msは[別測定](results/wan/windows-49720386854-1/README.md)）。200msでUpload約3.77倍、Download約5.52倍（対FFFTP、同一Runner）。


## FTPDX v1.9.0 — 30ms WAN正式比較

![Upload](results/wan/windows-49744823044-1/upload.svg)
![Download](results/wan/windows-49744823044-1/download.svg)

同一Windows Runner・525ファイル・18MB・追加TCPストリーム遅延30msで、FFFTPに対しUpload約2.39倍（36.002対85.898秒）、Download約3.58倍（17.652対63.268秒）。全20正式試行成功。この旧測定にはWinSCP・FileZillaは含まれません。[全試行・校正・証跡](results/wan/windows-49744823044-1/README.md)。旧版WAN測定とは別Runnerです。

## WAN v0.5 — Windows・追加TCPストリーム遅延30msの正式比較

[正式比較グラフ・レポート](results/wan/windows-49720386854-1/README.md) ／ [Actions実測証跡](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49720386854)

![WANアップロード](results/wan/windows-49720386854-1/upload.svg)

![WANダウンロード](results/wan/windows-49720386854-1/download.svg)

FTPDX v1.8.1とFFFTPの同一Windows runner比較。525ファイル・18MB、各方向各製品5回、正式20試行全件検証成功。アップロード36.937秒対87.038秒（FTPDX約2.36倍）、ダウンロード18.869秒対64.408秒（約3.41倍）。ToxiproxyによるTCPストリーム遅延の校正済み再現であり、パケットRTT・実回線速度や普遍的な順位ではありません。通常環境ではFFFTPがアップロードで優位だった測定も保持します。[追加の通常環境測定](results/gui/windows-49720386808-1/README.md) ／ [アップロード性能改善の技術調査](docs/upload-performance-next.md)

## ローカル環境の技術検証（主比較対象外）

[v2.0.0の性能検証・新旧比較（525件・5,000件）](docs/v200-performance-review.md)：ループバックの実測、測定範囲、証跡、旧版10ms WAN成立記録。v2.0.0のWAN正式比較は検証後、別バージョンの結果として扱います。

[4製品・ループバック](results/four-client/windows-49759601032-1/README.md) ／ [525件・5,000件・10,000件](results/scaled/windows-49747063784-1/README.md) ／ [新旧バージョン](results/version-ab/README.md) ／ [過去のGUI比較](results/gui/README.md)。不利な結果も含め、測定記録は保持します。

## 検証資料

- [FileZillaとの高速化ロジック分析（技術資料）](docs/filezilla-performance-research.md)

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
