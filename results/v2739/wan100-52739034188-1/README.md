# FTPDX v2.7.39 — target 100 ms GUI comparison

[All v2.7.39 latency cohorts](../README.md) · [Actions run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52739034188) · [Original artifact](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52739034188/artifacts/18246167330)

**追加TCPストリーム遅延の目標100ms。実GUIの正式40試行と事前確認8試行が成立しました。**
この遅延はネットワーク遅延を想定したモデルであり、実ユーザー回線の分布やパケットRTTを測定した値ではありません。

## Measured result

Median of five scored GUI-completion times per client and direction; brackets show the full observed minimum–maximum, not a confidence interval. Every scored attempt is retained.

| Client | Upload median [min–max], seconds | Download median [min–max], seconds |
| --- | ---: | ---: |
| FTPDX v2.7.39 | 75.947 [75.513–76.251]  | 44.001 [43.838–44.120]  |
| FileZilla 3.72.1 | 114.280 [114.258–114.435]  | 74.601 [74.553–74.663]  |
| FFFTP (c0347d1) | 281.958 [281.841–282.204]  | 206.898 [206.869–207.044]  |
| WinSCP 6.7.2 | 342.436 [342.024–342.877]  | 255.788 [255.744–255.879]  |

![FTPDX v2.7.39 upload comparison, target 100 ms](upload.svg)

![FTPDX v2.7.39 download comparison, target 100 ms](download.svg)

## Conditions / 条件

- Actual Windows desktop GUI clients in the same runner within this cohort; each latency cohort uses a separate runner.
- 525 deterministic files / 18,000,000 bytes (18 MB decimal), 83 nonempty directories, new destination and fresh profiles for every trial.
- Isolated plain FTP, passive mode, binary transfers. **FTPDX settings: Auto-Turbo ON, pre-upload backup OFF.** This compares product-specific GUI settings; clients are not forced to a common worker count or identical safety processing.
- FTPDX v2.7.39 and FFFTP are source-built from fixed commits. WinSCP 6.7.2 and FileZilla 3.72.1 are fixed signed-distribution installs, not independent source builds.
- The clock starts before the native transfer action and stops after data-ready and product-specific GUI terminal confirmation. Destination SHA-256 checks happen after the timed interval. GUI/automation polling is 0.1 s; observation work and UI confirmation are included. The data-ready timestamp is disclosed but is not substituted for GUI completion.
- Each client/direction has one preflight plus five scored trials: 48 total attempts, 40 scored. Full expected/actual path, size and SHA-256 manifests matched on all 48 attempts.
- Fresh profiles and a synthetic small-file workload do not establish real-network throughput, all-server reliability, overwrite/backup performance, FTPS/SFTP behavior, or resolution of long-running UI logging faults.

## Calibration / 校正

The target delay is split into 50 ms upstream and 50 ms downstream by the TCP stream relay. Each of 65 ports has five direct and five proxied application echo observations before and after the cohort. Added delay for a port is the difference between the two response medians.

| Stage | Median added delay across ports | Minimum–maximum across ports | Acceptance tolerance per port |
| --- | ---: | ---: | ---: |
| Before | 101.6096 ms | 100.7255–102.5745 ms | ±20.0 ms |
| After | 101.5281 ms | 100.8306–102.8735 ms | ±20.0 ms |

This is calibrated added stream latency, not packet RTT or a sample of real user connections. Data-channel calibration, FTP smoke checks and the two-session/80-file stress check passed. No interpolation or earlier-version numbers enter this cohort.

## Evidence / 証跡

- [All 48 raw attempts](results.json), [all 48 attempts as CSV](all-attempts.csv), [40 scored attempts as CSV](scored.csv), [raw summary](summary.json), [original eligibility](eligibility.json)
- [Expected 525-file manifest](manifest.json), [48 full per-trial manifest paths, SHA-256 and log summaries](individual-manifests.json)
- [Independent verification](independent-verification.json), [API artifact metadata](artifact-metadata.json), [publication validation](publication.json), [published-file SHA-256 list](SHA256SUMS.txt)
- [Before calibration](calibration-before.json), [after calibration](calibration-after.json), [FTP smoke](calibration-ftp.json), [stress check](calibration-stress.json), [relay configuration](relay-config.json), [relay log](relay.log)
- [Environment](environment.json), [CPU](cpu.json), [memory](memory.json), [installed distributions](provenance.json), [source-built executable hashes](binaries.sha256.txt)
- [Product source](ftpdx-source.txt), [FFFTP source](ffftp-source.txt), [harness source](harness-source.txt), [correction workflow source](harness-correction-source.txt)
- [Harness correction manifest](harness-corrections.json), [exact diff](harness-diff.patch), [corrected GUI helper](harness-corrected-files/gui/windows_measure.py)

The API archive URL is a stable unsigned endpoint. Signed download URLs and downloaded tool responses are excluded. All 48 full destination manifests are copied under their original trial paths here. Screenshots and complete per-trial server logs remain in the [original Actions artifact](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52739034188/artifacts/18246167330); log hashes are disclosed here. GitHub artifact retention applies.

Product commit: [43c182fe44fffebac7fc58a02e90d1da929a6b45](https://github.com/salessystem-inc/ftpdx/commit/43c182fe44fffebac7fc58a02e90d1da929a6b45). Workflow commit: [fca33ae6dedc31edfbb6a0670c2ef5f6550c239e](https://github.com/salessystem-inc/ftpdx-benchmark/commit/fca33ae6dedc31edfbb6a0670c2ef5f6550c239e). Original artifact SHA-256: `987bdcf0f26378ca1e9d8595b0c22c2e8d7e8c01ee84eb604b2370cf175583d3`.

The harness-only confirmation-dialog correction leaves the product commit unchanged. The archived manifest's historical `wan30` key identifies the corrected helper bytes; the requested 100 ms target is verified separately. [Original setup attempt](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52690967097) and [corrected 30 ms attempt](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52693087299) remain visible. Failed setup is not interpreted as product transfer speed. CI-recorded executable signatures/hashes are provenance; the public evidence subset is not an independent signature verification.

## Interpretation / 解釈

The reported ranking applies to this workload, these client settings and this cohort. Different-latency cohorts use different runners, so their differences are not an isolated causal estimate of latency. All five scored observations, including the slower observations, are disclosed. No CLI/core-engine values, direct-loopback values or older product versions are mixed into these GUI graphs.
