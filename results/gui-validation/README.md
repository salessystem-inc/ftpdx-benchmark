# Desktop GUI validation / 完成品GUI検証

This is a **validation status report, not a speed benchmark**. No comparison timing is published until both actual GUI applications pass upload and download preflights and five verified scored trials for each direction in the same runner.

## Confirmed source builds

| Product | Source | Environment | Verified observation |
|---|---|---|---|
| FTPDX | v1.7.11, b909200b199aaf571b9f6c3cc36029317c54b458 | Ubuntu 24.04 | Source build and GUI window launch |
| FileZilla | Ubuntu source package 3.66.5-2build2 | Same Ubuntu runner | Independent dpkg-buildpackage build, installation and GUI launch |
| FTPDX | v1.7.11, b909200b199aaf571b9f6c3cc36029317c54b458 | Windows 2022 | Source build and GUI launch |
| FFFTP | upstream c0347d1d6cdeccc4a58d7b0600488a456bacb4d3 (post-v5.8 source) | Same Windows runner | Source build with MSVC /permissive compatibility flag; actual GUI upload and download, full 525-file SHA-256 manifest match |

- [Linux build and launch evidence, run 49626132663](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49626132663)
- [Windows source-build and transfer preflight, run 49627892110](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49627892110)
- [Windows original evidence archive](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49627892110/artifacts/16922037497)

The initial Windows source build of FFFTP v5.8 failed due to compiler compatibility. The current upstream commit contains fixes to standard-library argument use; the remaining compilation issue was resolved using /permissive, without changing tracked FFFTP source. The actual FFFTP GUI preflight passed both directions. FTPDX's GUI selector automation failed before transfer; this is a harness issue, not a product performance result. The selector and Windows UTF-8 reporting were corrected, and new trials were dispatched.

## Formal results

Not qualified yet. All speed fields are N/A; no ranking. See the new gated workflows:
- [Windows GUI](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/gui-source-windows.yml)
- [Linux GUI](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/gui-source-linux.yml)

日本語：Linuxでは両製品のソースビルド・起動を確認。WindowsではFTPDX・FFFTPの独自ビルドに成功し、FFFTPは実際のGUIでアップロード・ダウンロードの全件照合に成功しました。FTPDXは自動操作側のプルダウン選択処理で転送開始前に停止。修正後の事前検証・本測定の全条件成立まで比較速度は掲載しません。以前のCore/CLI測定は正式比較から除外します。

## Additional executed verification (run 49629046449)

The revised native protocol selector passed, but the harness could not identify the Host edit by its GUI name; FTPDX transfers did not begin. FFFTP again verified both upload and download. No scored attempts were made. The independent report validator generated Markdown, HTML and summary JSON with all speed cells set to N/A, and correctly withheld publication of a speed comparison.

- [Actual run summary](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49629046449)
- [Actual report HTML and evidence artifact](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49629046449/artifacts/16922665850)
- [Revised Windows UI label/geometry automation, new run 49629889001](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49629889001)
- [Source-built Linux GUI transfer run 49628871941](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49628871941)

日本語：前処理でHost欄の特定に失敗したため正式測定は0件。実際のMarkdown・HTMLレポートは生成済みで、比較速度はN/A。入力欄の識別を修正した新しい試験を登録しています。製品性能の優劣はまだ判定しません。

## Run 49629889001 and Linux run 49628871941

Windows: both actual desktop builds succeeded. FTPDX successfully connected and selected the source pane. Upload stopped at its ordinary confirmation dialog; download reached actual RETR operations but the measurement harness attempted to stat a temporary file just as FTPDX renamed it. FFFTP again completed both preflights. No scored comparison occurred. These are harness failures, not speed or integrity conclusions about the products.

Linux: FTPDX login succeeded, but the native transfer controls were not triggered correctly; FileZilla paused at the explicit plain-FTP connection prompt for the isolated fixture. The captured GUI screenshots and fixture logs are retained. No scored comparison occurred.

Corrected Windows native confirmation handling and transient file observation in commit 2dd6ec1f771eb8233d884b330ccae6cce58802f8. Corrected Linux control geometry and fixture-only connection dialog handling in 98ab2c9bbd4a9a127e5024c5de0cfb6845ded495.

- [Windows failed preflight evidence](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49629889001/artifacts/16921599084)
- [Linux failed preflight evidence](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49628871941/artifacts/16922881460)
- [Windows corrected run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49631477435)
- [Linux corrected run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49631627211)
- [Verified graph reports](../gui/README.md)

日本語：Windowsのアップロード確認画面とダウンロード中の一時ファイルの読み取り競合、LinuxのGUI操作と隔離環境の接続確認を修正。旧試行は正式比較対象外。正式な速度グラフは全条件成立時のみ公開します。

## Run 49631477435 — both Windows GUI upload preflights passed

Both source-built products performed native GUI uploads to the same local fixture. The recorded actual manifests were independently compared with the expected manifest: 525 files, 18,000,000 bytes, exact path/size/SHA-256 equality for FTPDX and FFFTP. Both GUI completion markers were observed. The next preflight was interrupted by a harness-only cross-volume profile move error (C: to D:), before download measurement. These single preflights are not scored results.

The harness now uses cross-volume-safe profile rotation and persists each trial immediately (commit 4681fa4a5c471814ceefdd50d42ba5d38b766131).

- [Executed upload preflight](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49631477435)
- [Original manifests and screenshots](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49631477435/artifacts/16924165671)
- [Corrected full Windows run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49632399840)

日本語：同一Windows runner上で両製品の実GUIアップロードと525件全件SHA-256照合が成立。次の設定フォルダの移動がドライブをまたぐため失敗し、正式測定には進めませんでした。測定基盤を修正しました。単発の事前検証は正式グラフに使用しません。

## Linux run 49631627211 and macOS run 49633770203

Linux: downloaded original artifact 16922598794. FTPDX upload stopped at the actual GUI confirmation. Its download reached the expected destination paths and sizes but the xclip input subprocess held captured pipes open and timed out before final verification. FileZilla displayed a welcome dialog or failed the accessibility-based list selection. No scored attempts. Corrected the GUI harness in 506dac7c2f83d92944db92e5229a91d4f296b337; [new run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49635116806).

macOS: independent FTPDX ARM64 builds succeeded; captured screen in artifact 16924587630 showed an Avalonia unexpected-quit dialog. No GUI speed result. Added direct application launch output and crash collection, without changing product source or bypassing accessibility controls. [New run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49635119461).

## First qualified Windows GUI benchmark

Run [49632399840](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49632399840) passed all four preflights and twenty scored trials. All 24 actual manifests were independently rechecked against the original 525-file, 18,000,000-byte manifest retrieved from artifact 16923283825. Both release publishing and [graph publication](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49635314062) succeeded. [Verified graphs](../gui/windows-49632399840-1/README.md). This result favors FFFTP in the specified loopback/default-GUI cohort. Other cohorts remain pending.

## Additional verified Windows loopback measurement — run 49720386808 (2026-12-16)

The same-runner measurement job completed successfully: four GUI preflights and all twenty scored trials passed the GUI-completion and full-manifest validator (525 files, 18,000,000 bytes). FTPDX v1.8.1 source `14801340834c4c613c2d8e095e52c9e41c107231`, FFFTP upstream `c0347d1d6cdeccc4a58d7b0600488a456bacb4d3`, harness commit `30a0cd68b9b536009a5e501bfc66b757c34c8654`. Direct loopback FTP, not a WAN test.

| Product | Direction | Verified | GUI median (s) | Min (s) | Max (s) | Destination paths/sizes first observed complete, median (s; diagnostic) |
|---|---|---:|---:|---:|---:|---:|
| FTPDX | Upload | 5/5 | 10.581 | 10.538 | 10.835 | 8.322 |
| FFFTP | Upload | 5/5 | 7.565 | 7.381 | 7.772 | 7.564 |
| FTPDX | Download | 5/5 | 5.360 | 5.259 | 5.460 | 3.275 |
| FFFTP | Download | 5/5 | 6.640 | 6.584 | 6.830 | 6.637 |

GUI medians/ranges transcribed from the completed validator log; diagnostic medians calculated from its twenty original trial records. FFFTP had the shorter GUI upload time and FTPDX the shorter GUI download time. Destination path/size readiness is not independent SHA-256 completion time; it is not the official ranking metric. FTPDX has a roughly two-second median difference between the observed readiness and GUI marker timestamps; this can include both product finalization and UI automation inspection latency. Do not attribute the gap solely to the product or subtract it from the official metric. Future harness work should measure marker-query overhead separately before changing timing definitions. Cross-run comparisons are not controlled version or network comparisons.

The publish job downloaded the artifact and logged the same SHA-256 digest; its eligibility assertion succeeded, but release creation failed with HTTP 403 (Resource not accessible by integration). This is a publication failure, not a failed transfer or integrity test. No release or replacement headline chart is claimed here. The artifact ZIP was not independently inspected outside the Actions jobs in this review.

- [Measurement and publication jobs](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49720386808)
- [Original evidence ZIP](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49720386808/artifacts/16964655472)
- Artifact SHA-256 reported at upload and download: `51a33c8158c6b788ddfd959d08154628d12f6b3755d69b5c24c51efc8b4ea787`

日本語：通常環境の追加比較は20/20成立。公開処理だけが権限エラーで失敗。転送失敗とは区別する。上表の到達時刻はパス・サイズの観測時刻で、正式順位には使用しない。WANの正式測定とは分離し、既存のグラフや製品ソースは変更しない。
