# FTPDX version A/B — v1.9.0 retest (2026-12-16)

The product source remains unchanged by this benchmark project. Revisions pinned:
- baseline v1.8.1: 14801340834c4c613c2d8e095e52c9e41c107231
- intermediate v1.8.2: 15737b23f8c2de0332ba53ed0d219a5847c27887
- candidate v1.9.0: 738ec0486cdcc4f51aadb77df403e3a47b092de3
- FFFTP comparator: c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

## Executed workflow registrations

- [v1.8.1 vs v1.8.2 direct GUI A/B](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744742976)
- [v1.8.1 vs v1.9.0 direct GUI A/B](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744796061)
- [v1.9.0 vs FFFTP, calibrated 30 ms TCP stream delay](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744823044)

All three were in progress when recorded; no new performance number or improvement rate is claimed. Native GUI only, separate fresh profiles and destinations per trial, dataset A, 525 files / 18,000,000 bytes. Four successful preflights and twenty scored transfers with terminal marker and full manifest equality required. A/B alternates both actual source-built versions on one Windows runner; the WAN comparison is a separate cohort from the original v1.8.1 WAN run, so do not treat their elapsed-time ratio as a controlled version speedup. Artifacts and step reports are retained; these new workflows do not replace prior published charts.

## Review priorities after measurement

1. Evaluate low-delay upload versus baseline, download regressions and GUI completion versus observed path/size readiness (diagnostic only).
2. Compare fresh and overwrite/backup workloads separately; dataset A alone does not establish overwrite or recovery performance.
3. Measure WAL appends/compactions and lock time, and test abrupt process termination and recovery on isolated fixture before making durability claims. Do not reduce recovery guarantees to improve timing.
4. Add large-file and 5,000/10,000-file workloads after validating the dataset-specific harness and report gates; include fixed concurrency versus default Auto-Turbo.
5. Run a same-runner calibrated WAN version A/B as a separate future cohort; present new/old product results independently from the FFFTP comparison.

Product source inspection confirms the three pre-scan call sites now pass reusable connections, the WAL append path exists, and the integrated metadata operation exists. Changelog also describes GUI finalization and upload-specific Auto-Turbo changes. These are implementation observations, not proof of the performance or safety claims.
