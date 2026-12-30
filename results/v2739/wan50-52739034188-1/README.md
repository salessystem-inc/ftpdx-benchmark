# FTPDX v2.7.39 — target 50 ms GUI comparison

[All v2.7.39 latency cohorts](../README.md) · [Actions run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52739034188) · [Original artifact](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52739034188/artifacts/18241576960)

**追加TCPストリーム遅延の目標50ms。実GUIの正式40試行と事前確認8試行が成立しました。**
この遅延はネットワーク遅延を想定したモデルであり、実ユーザー回線の分布やパケットRTTを測定した値ではありません。

## Measured result

Median of five scored GUI-completion times per client and direction; brackets show the full observed minimum–maximum, not a confidence interval. Every scored attempt is retained.

| Client | Upload median [min–max], seconds | Download median [min–max], seconds |
| --- | ---: | ---: |
| FTPDX v2.7.39 | 47.714 [47.337–48.059]  | 27.065 [26.959–27.208]  |
| FileZilla 3.72.1 | 60.129 [60.099–60.179]  | 39.864 [39.754–39.927]  |
| FFFTP (c0347d1) | 145.806 [145.705–145.897]  | 106.535 [106.506–106.620]  |
| WinSCP 6.7.2 | 181.263 [181.083–181.590]  | 131.545 [131.451–131.744]  |

![FTPDX v2.7.39 upload comparison, target 50 ms](upload.svg)

![FTPDX v2.7.39 download comparison, target 50 ms](download.svg)

## Conditions / 条件

- Actual Windows desktop GUI clients in the same runner within this cohort; each latency cohort uses a separate runner.
- 525 deterministic files / 18,000,000 bytes (18 MB decimal), 83 nonempty directories, new destination and fresh profiles for every trial.
- Isolated plain FTP, passive mode, binary transfers. **FTPDX settings: Auto-Turbo ON, pre-upload backup OFF.** This compares product-specific GUI settings; clients are not forced to a common worker count or identical safety processing.
- FTPDX v2.7.39 and FFFTP are source-built from fixed commits. WinSCP 6.7.2 and FileZilla 3.72.1 are fixed signed-distribution installs, not independent source builds.
- The clock starts before the native transfer action and stops after data-ready and product-specific GUI terminal confirmation. Destination SHA-256 checks happen after the timed interval. GUI/automation polling is 0.1 s; observation work and UI confirmation are included. The data-ready timestamp is disclosed but is not substituted for GUI completion.
- Each client/direction has one preflight plus five scored trials: 48 total attempts, 40 scored. Full expected/actual path, size and SHA-256 manifests matched on all 48 attempts.
- Fresh profiles and a synthetic small-file workload do not establish real-network throughput, all-server reliability, overwrite/backup performance, FTPS/SFTP behavior, or resolution of long-running UI logging faults.

## Calibration / 校正

The target delay is split into 25 ms upstream and 25 ms downstream by the TCP stream relay. Each of 65 ports has five direct and five proxied application echo observations before and after the cohort. Added delay for a port is the difference between the two response medians.

| Stage | Median added delay across ports | Minimum–maximum across ports | Acceptance tolerance per port |
| --- | ---: | ---: | ---: |
| Before | 51.6125 ms | 51.0960–53.0796 ms | ±10.0 ms |
| After | 51.5762 ms | 50.5643–52.4542 ms | ±10.0 ms |

This is calibrated added stream latency, not packet RTT or a sample of real user connections. Data-channel calibration, FTP smoke checks and the two-session/80-file stress check passed. No interpolation or earlier-version numbers enter this cohort.

## Evidence / 証跡

- [All 48 raw attempts](results.json), [all 48 attempts as CSV](all-attempts.csv), [40 scored attempts as CSV](scored.csv), [raw summary](summary.json), [original eligibility](eligibility.json)
- [Expected 525-file manifest](manifest.json), [48 full per-trial manifest paths, SHA-256 and log summaries](individual-manifests.json)
- [Independent verification](independent-verification.json), [API artifact metadata](artifact-metadata.json), [publication validation](publication.json), [published-file SHA-256 list](SHA256SUMS.txt)
- [Before calibration](calibration-before.json), [after calibration](calibration-after.json), [FTP smoke](calibration-ftp.json), [stress check](calibration-stress.json), [relay configuration](relay-config.json), [relay log](relay.log)
- [Environment](environment.json), [CPU](cpu.json), [memory](memory.json), [installed distributions](provenance.json), [source-built executable hashes](binaries.sha256.txt)
- [Product source](ftpdx-source.txt), [FFFTP source](ffftp-source.txt), [harness source](harness-source.txt), [correction workflow source](harness-correction-source.txt)
- [Harness correction manifest](harness-corrections.json), [exact diff](harness-diff.patch), [corrected GUI helper](harness-corrected-files/gui/windows_measure.py)

The API archive URL is a stable unsigned endpoint. Signed download URLs and downloaded tool responses are excluded. All 48 full destination manifests are copied under their original trial paths here. Screenshots and complete per-trial server logs remain in the [original Actions artifact](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52739034188/artifacts/18241576960); log hashes are disclosed here. GitHub artifact retention applies.

Product commit: [43c182fe44fffebac7fc58a02e90d1da929a6b45](https://github.com/salessystem-inc/ftpdx/commit/43c182fe44fffebac7fc58a02e90d1da929a6b45). Workflow commit: [fca33ae6dedc31edfbb6a0670c2ef5f6550c239e](https://github.com/salessystem-inc/ftpdx-benchmark/commit/fca33ae6dedc31edfbb6a0670c2ef5f6550c239e). Original artifact SHA-256: `011b86bcba08b2047582e28392ab408d68935e14829ebdac9ebb4bfb73d2aecc`.

The harness-only confirmation-dialog correction leaves the product commit unchanged. The archived manifest's historical `wan30` key identifies the corrected helper bytes; the requested 50 ms target is verified separately. [Original setup attempt](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52690967097) and [corrected 30 ms attempt](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52693087299) remain visible. Failed setup is not interpreted as product transfer speed. CI-recorded executable signatures/hashes are provenance; the public evidence subset is not an independent signature verification.

## Interpretation / 解釈

The reported ranking applies to this workload, these client settings and this cohort. Different-latency cohorts use different runners, so their differences are not an isolated causal estimate of latency. All five scored observations, including the slower observations, are disclosed. No CLI/core-engine values, direct-loopback values or older product versions are mixed into these GUI graphs.
