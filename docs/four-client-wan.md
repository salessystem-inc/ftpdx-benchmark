<!-- v2739-history-entry:start -->
# Latest results / 最新結果 — FTPDX v2.7.39

[Qualified v2.7.39 WAN GUI results / 最新の検証済み結果](../results/v2739/README.md) · [English overview](../README.md) · [日本語](../README.ja.md)

**The material below is older measurement and technical history.** References to “latest”, “qualified” or “unqualified” describe those historical releases and dates, not the current v2.7.39 publication. [Original document at the preserved historical commit](https://github.com/salessystem-inc/ftpdx-benchmark/blob/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/docs/four-client-wan.md).

**以下は旧版の測定履歴・技術履歴です。** 本文中の「最新」「成立」「未成立」等は過去時点の記録であり、現在のv2.7.39の公開状況を示すものではありません。旧数値・原本リンクは履歴として保持しています。

---
<!-- v2739-history-entry:end -->

# Four-client WAN-emulated comparison / 4製品WAN再現比較

The direct-loopback four-client results are no longer the headline product comparison. They remain unchanged in the [engineering archive](../results/four-client/windows-49759601032-1/README.md), including results unfavorable to FTPDX. Local loopback is a valid zero-network-cost test, not representative of remote server transfers.

## First calibrated profile

[Four-client WAN measurement, run 49765388747](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49765388747)

- FTPDX v1.9.0, WinSCP 6.7.2, FFFTP pinned source, FileZilla Client 3.72.1. Same Windows runner, same isolated FTP server, same 525 files / 18 MB.
- Toxiproxy 2.12.0 applies 30 ms target added TCP stream delay, split across both directions. All clients use the same calibrated control listener and 64 passive-data listeners. Before/after application-echo calibration and actual passive FTP smoke test are mandatory.
- Fresh profiles and destinations, native GUI operations, default concurrency, explicit passive plain FTP and binary mode. Eight preflights and forty scored trials; full path/size/SHA-256 integrity and visible GUI completion gate retained.
- This is a latency-emulated WAN profile, **not a live Internet measurement or complete packet-level emulation**. It does not reproduce TCP handshake RTT, shared access-link bandwidth, jitter or packet loss. Do not generalize the ranking to all real-world Internet conditions.
- The workflow supports 10, 30, 50, 100 and 200 ms nonzero latency targets. Start at 30 ms, predeclared before results; extend to additional profiles regardless of the winner. Separate cohorts, no cross-runner timing ratios.
- For a broader Internet-like comparison, use an isolated packet-level shaping gateway with aggregate bidirectional link rates, calibrated RTT/jitter/loss, then validate with authorized remote-server tests. The current Windows GitHub-hosted fixture does not establish those conditions. No external server access or actual Internet transfer is claimed.

日本語：直接ループバック比較を主比較から取り下げ、既存の全結果を技術資料として保持する。まず全4製品を追加TCPストリーム遅延30msで同一条件測定する。これは通信遅延の再現であり、帯域制限・パケット損失・ジッター・TCP接続確立を含む実回線全体の再現ではない。測定成立時は条件を明記したグラフを公開し、結果がどの製品に有利でも同じ基準で扱う。複数条件と実回線検証は別途必要。


## Failed first cohort and relay correction — 2026-12-17 JST

The original [run 49765388747](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49765388747) failed qualification, with 7/8 native GUI preflights verified and zero scored trials. Both calibrations passed 65/65 ports, median measured added stream delay 31.1332/31.1464 ms. Downloaded [artifact 16986635194](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49765388747/artifacts/16986635194), SHA-256 `f8061a3c37fe0ad49948dd5db9a14778c7b50eabee1f820dae09de4f25e690d5`, ZIP CRC and all seven available full manifests verified. FileZilla upload server log shows 24 unique successful STOR records, timeouts/reconnections, and the captured GUI shows a target-already-exists prompt for a zero-byte file. That is a real stalled transfer, not a mere terminal-marker error. The exact origin of the stall is not yet established; do not infer FileZilla product failure or rank from this unqualified cohort.

[Revised run 49843357735](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49843357735) uses a separate [ordered half-close relay](../wan/halfclose_proxy.py) for all four products, with unchanged 30 ms target and calibrated 65 loopback endpoints. Buffered data is delivered before forwarding EOF; independent reverse-direction traffic remains alive. Bounded queues apply backpressure; no bandwidth profile is claimed. The hypothesis is that the old TCP relay's interaction with data-connection shutdown contributed to the stall; the new run must establish whether the correction works.

The [driver](../wan/run_windows_four_client_v2.py) adds an 80-file concurrent STOR probe using two sessions, explicit send-half close, EOF and final FTP success checks, exact file-content verification and passive-port validation, before any product trials. No automatic acceptance of FileZilla overwrite prompts or relaxation of full manifest/GUI terminal-state requirements. The [publication validator](../tools/publish_four_client_wan.py) independently checks the stress evidence as well as before/after latency calibration, raw/aggregate records and all 48 trials. [Relay regression tests](../tests/test_halfclose_proxy.py) cover both directions of half-close and concurrent multi-chunk payloads. This is a new emulation revision, not numerically interchangeable with the old Toxiproxy cohorts; it remains TCP-stream delay, not real Internet or packet-level emulation.

日本語：FileZilla Upload事前試行の転送停滞、0バイト残存、上書き確認を特定。通信終了処理の影響を切り分けるため、全4製品共通の順序保持・半閉じ対応リレーへ変更し、80件の並列送信校正を追加して再実行。根本原因と修正の実測効果はまだ確定していない。正式比較の結果は未成立。FTPDX本体の変更なし。

## Second failure: late FileZilla startup dialog, not observed transfer failure — 2026-12-17 JST

[Run 49843357735](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49843357735): 65/65 ports qualified before and after (median added stream delay 31.1486 / 31.1570 ms); concurrent STOR integrity probe passed 80/80; seven native GUI preflights passed, zero scored trials. Downloaded [artifact 17025405245](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49843357735/artifacts/17025405245), SHA-256 `b87831bd4aac6c3d9d4a75ff50f9758b9482ce9202cda24673e9616e513f8f27`; ZIP CRC and all seven recorded actual manifests match all 525 expected paths/sizes/hashes. FileZilla upload server log shows one authenticated login, no STOR or MKD, then idle control timeout. Its selected.png visibly contains the Welcome to FileZilla modal; selected.json has "83 directories" rather than the successful "Selected 83 directories." marker. This identifies a startup/selection race in the harness. The first run's zero-byte/overwrite-prompt failure was a different observation; the exact cause of that earlier stall remains unproven.

[Selection correction](https://github.com/salessystem-inc/ftpdx-benchmark/commit/2c53dbbdd7139273e05cca8e3f43e53c7b31e75f) continues known startup-dialog handling after login, waits for enabled main window and both pane listings, verifies the source-side exact "Selected 83 directories." status before starting the clock and retains evidence. Unexpected late welcome dialog fails the trial; no blanket confirmation of overwrite or transfer-error dialogs. Missing transfer initiation fails early instead of waiting 25 minutes; failed trials retain partial manifests where possible. [Relay lifecycle correction](https://github.com/salessystem-inc/ftpdx-benchmark/commit/3f5e71986bebc5520c1736b909580aa5bdceab75) also addresses the relay log's pending-task destruction/GeneratorExit warnings by strongly retaining active tasks until completion; a separate forced-GC regression test was added. No causal claim tying those warnings to the FileZilla startup race.

[New run 49852425873](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49852425873), harness `14036b8ade4216c64f3773ce6a067398f9be5439`. Publication pinned to this revision and requires selection evidence for all 12 FileZilla trials in addition to the unchanged 48-trial integrity and GUI gate, 65-port calibrations and 80-file stress evidence. Same 30 ms target for all four products. No formal WAN four-client ranking yet; no FTPDX product changes.

日本語：今回は初回案内ダイアログがログイン後に遅れて現れ、選択・転送操作を阻害したことを画面とサーバーログで確認。通信校正・80件ストレス試験は成功。選択83フォルダの実表示を転送開始前の必須条件とし、リレーのタスク寿命も改善した。修正後の正式比較は再実行中。

## Third failure: pre-run latency calibration — 2026-12-17 JST

[Run 49852425873](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49852425873) stopped before any product trial. Downloaded [artifact 17025826898](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49852425873/artifacts/17025826898), SHA-256 `0c33bfbafe4b2c23eae33967168d3c629d5c9d563b3bd7ea13b281e0b1f02eae` matched, ZIP CRC passed. Target 30 ms, unchanged per-port median tolerance 24–36 ms. Actual min/median/max across 65 endpoints: 31.0882/34.9654/36.1385 ms; 61 passed, four failed (41000: 36.0015, 41005: 36.1385, 41011: 36.0118, 41029: 36.0877 ms). Some individual echo samples were around 18 ms, consistent with coarse/early timer wakeup; exact cause is not proven. No product transfer results or valid after-calibration exist.

[Precision-clock relay correction](https://github.com/salessystem-inc/ftpdx-benchmark/commit/aa445d5bc54c68c3065775d38b9806dad91e6daa) uses perf_counter for per-chunk deadlines, rechecks deadlines after wakeups, matches the Windows Proactor event-loop clock/resolution to perf_counter and requests 1 ms timer resolution in the relay process. No deliberate busy wait, no relaxed thresholds, no per-client tuning, no change to half-close or byte-integrity gates. The early-wakeup regression is [added here](https://github.com/salessystem-inc/ftpdx-benchmark/commit/55c24a8803152836ec912beb8b4ad5b70ae59d9c).

[New run 49854357969](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49854357969), harness `1de0e576747ac3cb4274bd4f6b82baaf51bd136b`. Publication pinned to this revision. [Regression checks](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49854357989). Both the precision-clock correction and the earlier FileZilla selection correction require live validation. No formal WAN ranking yet; no FTPDX product edits.

日本語：今回の停止は転送前の校正不成立。61/65ポート成功、4ポートが上限36msを僅かに超過。精度改善を実装し再実行、許容範囲は維持。製品の測定は未実施、修正効果は未確定。

## First qualified four-client WAN cohort — 2026-12-17 JST

[Run 49854357969](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49854357969) passed all 8 preflights and 40 scored trials. [Automatically published report](../results/four-client-wan/windows-49854357969-1/README.md) and both root READMEs verified on main at commit `d18de74254ecdd3ed36186598a88cb5788c0b1a1`. Downloaded artifact 17031833186: SHA-256 `f4edab767c5b3153a676d923eefbc796fcd0d4adc4f68e0cb616b57c4ef0585e`, ZIP CRC, all 48 full manifest records and raw/aggregate records, group medians/min/max, 12 FileZilla selection records, 80 stress file hashes and both 65-port calibration sets independently rechecked from archive.

| Client | Upload median s | Download median s | Upload data-ready s (diagnostic) | Download data-ready s (diagnostic) |
|---|---:|---:|---:|---:|
| FTPDX v1.9.0 | 37.997 | 18.951 | 36.459 | 17.671 |
| FileZilla Client | 37.922 | 25.326 | 37.471 | 24.861 |
| FFFTP | 90.830 | 66.085 | 90.830 | 66.084 |
| WinSCP | 111.407 | 81.824 | 110.358 | 80.785 |

Target 30 ms; before min/median/max 31.1835/31.9694/32.9891 ms, after 31.1984/31.9633/32.9799 ms. All 65 qualified at both stages. FileZilla's upload median is 0.075 s shorter; overlapping measured ranges mean no robust upload lead for FTPDX. FTPDX download median is shortest in this cohort, 25.2% less time than FileZilla. Data-ready is not scored timing. Paired GUI-minus-ready gaps for FTPDX upload/download 1.538/1.287 s and FileZilla 0.459/0.462 s; no subtraction or causal attribution.

Additional fixed 10/50/100/200 ms profiles use the same successful measurement code and versions in [matrix workflow](../.github/workflows/wan-four-client-matrix.yml), harness `e95b5fd201ba54218306d94c3da7f11ff829bd6f`. Each profile has its own same-runner cohort, 48 trials, identical gates and independent publication. The 30 ms headline stays fixed regardless of winners. No cross-runner causal scaling or universal Internet ranking. Results of the new profiles are not yet established.

日本語：30ms条件で全48試行成立、自動公開・両README・元ZIPを確認。UploadはFileZillaとほぼ同等、DownloadはFTPDX最短。10/50/100/200ms条件を追加。30msの主比較を維持し、有利不利による選別は行わない。

## 10 ms additional-profile calibration failure and isolated retry — 2026-12-17 JST

[Matrix run 49867555328](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49867555328), 10 ms job 153668726407 stopped before product trials. Downloaded [artifact 17033460055](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49867555328/artifacts/17033460055); SHA-256 `da4778f792b3724ff2c25338ed1b56986efdb1145140f5e16c62a0537384d228`, CRC passed. Target 10 ms, tolerance 7–13 ms. Across 65 ports, min/median/max 11.3273/11.9960/13.9562 ms; 63/65 passed. Port 41007 was 13.9562 ms and 41061 was 13.9303 ms. The relay's 1 ms timer request was recorded; residual scheduler/relay overhead is a plausible explanation, not a proven root cause.

[Dedicated 10 ms requalification run 49871811469](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49871811469) uses a fresh runner and unchanged delay implementation and thresholds. Before any product trials, allow at most three complete 65-port sweeps, with a two-second pause between failed sweeps. Preserve every attempt and independently validate the sequence and exact final sweep at publication. No per-port selection, no retries of failed product scores or post-measurement calibration, no changed target/tolerance. A broken fixture without a completed failed sweep is not retried. [Tests](../tests/test_precalibration.py). This is infrastructure requalification, not a claim that timer accuracy has been fixed. The 50/100/200 ms jobs of the original matrix continue independently; the verified 30 ms headline is unchanged. No FTPDX source changes.

日本語：10ms条件のみ校正不成立（63/65）。新規Runnerで測定前の全ポート校正を最大3回まで試行し、全試行を保存・公開検証する。測定後の校正や正式測定はやり直して成功値だけ選ばない。許容範囲は維持。30ms結果は変更なし。

## 50 and 100 ms qualified; remaining 10 and 200 ms — 2026-12-17 JST

[Additional matrix run 49867555328](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49867555328) successfully measured and automatically published the 50 and 100 ms cohorts in commit `67d712ee2ecedd1460e9ea1435baad86d588cfee`. The [combined index](../results/four-client-wan/README.md) now reports 3/5 qualified profiles. The 30 ms headline remains unchanged.

| Target | FTPDX upload/download s | FileZilla upload/download s | FFFTP upload/download s | WinSCP upload/download s |
|---|---:|---:|---:|---:|
| 50 ms | 49.183 / 26.553 | 59.822 / 39.578 | 145.605 / 106.427 | 181.233 / 130.720 |
| 100 ms | 79.102 / 43.099 | 113.414 / 74.055 | 280.713 / 205.591 | 339.940 / 251.918 |

Downloaded original 50 ms artifact 17040122818 (SHA-256 `110dd3b2b815df3613c7cbf145e81282c7c49656b5bf703de94d971af96bef19`) and 100 ms artifact 17045968327 (SHA-256 `55681609d23748f79cbb8c8ca9626db11c46e646613754d92bded4381d178dd7`). Both archive digests matched, ZIP CRC passed, all 48 raw/aggregate records and exact 525-file manifests matched in each archive, and all eight group median/min/max values recomputed exactly. Calibration median before/after: 51.8912/51.5409 ms and 101.6359/101.4205 ms respectively, all ports qualified. FTPDX has the shortest observed medians in both directions at both conditions; these are separate same-runner cohorts, not live Internet or all-use-case rankings.

### Remaining 10 ms

[Run 49871811469](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49871811469), artifact 17035659291, SHA-256 `6a6a74373d59cfef61f3d3fcdb2cd918dc19fdc024373c4cc96b9dcf992556a4`: CRC passed; all 48 GUI trials, raw records and exact manifests matched. Before calibration passed (median 11.9537 ms). After calibration failed at port 41022 (13.4149 ms, upper bound 13 ms); median 11.9606 ms. The entire cohort remains ineligible. No post-run resampling, no publication of its timings.

For a new independent run, fix the echo sample count to 21 per direct/proxied path at 10 ms, both before and after, using all observations and the same median-delta limits. Other targets keep five samples. The fixed count is chosen before any new trials; this reduces sensitivity to isolated scheduler outliers, not proof that the timing error itself is eliminated. Preserve every pre-sweep; recompute each raw sample median in publication validation. No change to tolerance, no per-port cherry-picking, single post-run sweep.

### Remaining 200 ms

Original 200 ms artifact 17045291452, SHA-256 `96aadbc06fecd7d75219007b0057651d567967affd985c18bc1fb79cad39ac60`: CRC passed, seven of eight preflights verified (all seven exact manifests), raw records matched; both 65-port calibrations passed (median 201.7566/201.6416 ms). WinSCP download failed before transfer initiation: screenshot shows an unmaximized Commander window with the remote `TUnixDirView` listing and `dir-0000` visible, but the harness's whole-window source-item lookup returned no candidate. Server log shows login then disconnect, no RETR. Exact UIA failure mechanism remains unproven.

The new native pane selector resolves the current enabled Commander and source pane by its verified class (`TDirView` / `TUnixDirView`), intersects the visible named row with the actual source pane, clicks within its name column, and requires native selection count 83 before timing. Selection is independently rechecked at publication. No change to product settings or scoring. Set 350-minute Windows job limit for the remaining high-latency cohort.

[Remaining profile run 49968062593](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49968062593), harness `121968837baf9f95a00f0729fe92a3dcd8075976`, measures only 10 and 200 ms. Automatic publication uses the pinned revision and independently qualified cohorts; the prior 30/50/100 ms archives remain unchanged. The new selection and calibration protocol need live validation. No FTPDX source edits.

日本語：50・100msが成立し、両方向ともFTPDXの中央値が最短。10msは全48試行成功したが測定後1ポート校正不成立のため非公開。200msはWinSCPのGUI選択失敗。残り2条件だけ再測定し、校正サンプル数固定とネイティブペイン選択を追加した。許容範囲・完全性基準を変更しない。
