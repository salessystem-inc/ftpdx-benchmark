# FTPDX v2.1.0 performance validation

Product revision: `4af96c62939cfda75f2d6c757770b18065d61703` (unmodified source).
Baseline v2.0.0: `7ce605882ce3a1cd97fe8bd6df0d65506484392a`.

## Previous qualified results
[Version 2.0.0 archive](../results/v200/README.md) contains all three scaled cohorts and the 30 ms four-client cohort, published by the independently gated release publisher. [30 ms report](../results/v200/wan-49977995934-1-30ms/README.md): FTPDX 32.527/18.678 s, FileZilla 37.947/25.310 s, FFFTP 91.042/66.119 s, WinSCP 111.821/81.807 s (upload/download medians). The FTPDX medians were shortest in that cohort. [Case E](../results/v200/scaled-49978261134-1-E/README.md): v1.9.0 upload 122.004 s vs v2.0.0 146.977 s; observed ranges overlap. No causal inference or cross-runner version ranking.

## New runs
| Track | Conditions | Actions |
|---|---|---|
| Scaled version comparison | Direct loopback; A 525/18 MB, B 5000/180 MB, E 10000/1 GB; v2.0.0, v2.1.0, FFFTP | [50019567682](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/50019567682) |
| Four-client WAN | 30 ms added TCP stream delay, 525 files/18 MB, FTPDX v2.1.0, FileZilla 3.72.1, WinSCP 6.7.2, fixed FFFTP | [50019617260](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/50019617260) |
| Four-client loopback | Same four products and dataset, engineering diagnostics only | [50019624320](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/50019624320) |

Native GUI, fresh profiles, original product settings, same runner within each cohort, five scored repetitions per direction, preflights, exact full SHA-256 manifests. WAN retains the prior qualified 30 ms harness and strict calibration/stress gates. Direct loopback is not an Internet performance claim. Scaled cases 36 trials each, four-client cohorts 48 trials each (204 total planned). Original artifact and failed attempts retained. Versioned publication to results/v210 is gated and does not overwrite previous reports or fixed historical headline. No v2.1.0 timings claimed before successful qualification. The known v2.1.0 diagnostic-counter limitations are not used for scoring; actual GUI elapsed time and file integrity are authoritative. The earlier v1.9.0 200 ms job remains failed, not a ranked cohort. No product edits.

日本語：v2.1.0は新旧比較3ケース、4製品のループバック、30ms WANを別々に実測。既存の正式結果と混在させず、完全性・校正・固定コミットの検証後のみ別バージョンのアーカイブへ公開する。今回の測定では診断カウンターを採点に使用しない。
