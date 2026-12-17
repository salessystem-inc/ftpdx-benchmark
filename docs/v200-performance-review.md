# FTPDX v2.0.0 — performance verification / 性能検証

## Scope and qualification

FTPDX v1.9.0: `738ec0486cdcc4f51aadb77df403e3a47b092de3`; v2.0.0: `7ce605882ce3a1cd97fe8bd6df0d65506484392a`. [Actual scaled native GUI run 49978261134](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49978261134), harness `1b583e6e96996b594a63093d2a4e3bbadd5c95de`. Fresh profiles, direct loopback FTP, same Windows runner per case, five scored repetitions per client/direction, six preflights. Different runners between cases. Engineering diagnostics, not WAN headline comparisons.

| Dataset | Client | Upload median (min–max) s | Download median (min–max) s |
|---|---|---:|---:|
| A: 525 files / 18 MB | FTPDX v1.9.0 | 8.916 (8.878–8.945) | 5.302 (5.240–5.343) |
| A | FTPDX v2.0.0 | 8.541 (8.467–8.672) | 5.254 (5.209–5.296) |
| A | FFFTP | 7.549 (7.336–7.556) | 6.616 (6.420–6.649) |
| B: 5,000 files / 180 MB | FTPDX v1.9.0 | 42.453 (41.314–45.720) | 30.198 (27.511–36.349) |
| B | FTPDX v2.0.0 | 41.749 (39.973–44.221) | 27.417 (25.042–35.308) |
| B | FFFTP | 65.335 (65.188–66.454) | 48.491 (47.681–50.969) |

A: upload elapsed time reduced 4.2%, download 0.9%. B: upload 1.7%, download 9.2%. Only A upload has nonoverlapping old/new observed ranges; remaining changes are descriptive median differences, not established repeatable effects. A upload remains slower than FFFTP. FileZilla and WinSCP were not measured in these cohorts; historical timings are not substitute results.

Independent artifact inspection: [A 17083031116](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49978261134/artifacts/17083031116), SHA-256 `3ae7045d29bfe40e6928429018361e7fe4ffdd9eefc26e9d1fbe47df57067957`; [B 17082664685](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49978261134/artifacts/17082664685), SHA-256 `a9a976965d96ab08788e9db9d8c4d914dba046fe1f8ff5cbddff78c13e96b6f6`. ZIP CRC, unique 36 trials per case, all exact full manifests, GUI markers and medians/min/max independently checked. Per-trial result records match aggregates after excluding the aggregate-only source_commit annotation, which matches the pinned environment revision. A: AMD64 Family 25 Model 1 Stepping 1; B: AMD64 Family 25 Model 17 Stepping 1; each four logical CPUs, Windows Server 2022.

## Observer diagnostics

| Case | Direction | v1.9.0 path/size ready s | v2.0.0 path/size ready s | v1.9.0 paired GUI-ready gap s | v2.0.0 paired GUI-ready gap s |
|---|---|---:|---:|---:|---:|
| A | Upload | 6.533 | 6.273 | 2.370 | 2.283 |
| A | Download | 3.231 | 3.220 | 2.036 | 2.033 |
| B | Upload | 34.638 | 33.542 | 7.666 | 8.024 |
| B | Download | 25.707 | 22.744 | 4.762 | 4.602 |

Path/size ready is not content verification or pure engine time. Final GUI query medians for v2.0.0: A upload/download 2.283/2.033 s, B 4.466/4.602 s. Observer work overlaps application work; do not subtract it from ranked elapsed times or attribute the entire gap to application finalization. Fresh profiles and separate process launches do not quantify the benefit of the new cross-transfer idle pool. Next diagnostic should separately test repeated transfers in one connected session and phase-level telemetry, including idle expiry, reconnect, cancellation and cleanup, without changing default scoring or safety policy.

## Remaining v1.9.0 WAN validation

[10 ms job in run 49968062593](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49968062593) succeeded. [Original artifact 17079430851](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49968062593/artifacts/17079430851), SHA-256 `bf4383a39d7a9736dc51b56874ce094cf9e124b922498ff4a393b3ba898ff5b5`. CRC, 48 unique GUI trials, full actual manifests and raw records, group statistics, 80-file stress hashes and all 65 ports' fixed 21-sample median deltas independently checked. Before min/median/max 11.9437/11.9934/12.9373 ms; after 11.9398/12.0154/12.9312 ms. All within unchanged 7–13 ms gate.

| Client | Upload s | Download s |
|---|---:|---:|
| FTPDX v1.9.0 | 22.417 | 10.330 |
| FileZilla Client | 16.594 | 11.595 |
| FFFTP | 37.467 | 26.879 |
| WinSCP | 45.151 | 35.314 |

The matrix publication workflow runs after the whole run completes. This checkpoint records verified evidence without claiming that automatic publication has occurred. No FTPDX product source changes.

## Pending

- Case E, 10,000 files / 1 GB: [same scaled run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49978261134).
- v2.0.0 30 ms four-client GUI comparison: [run 49977995934](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49977995934), proven measurement harness checkout `1de0e576747ac3cb4274bd4f6b82baaf51bd136b`; workflow revision `44417e37925ea78a2ce6eeae527ce0b0e0c2853e`. No results yet.
- v1.9.0 200 ms: [remaining profile run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49968062593).

日本語：新旧比較A/Bの全72試行と旧版10ms全48試行の完全性を確認。AのUploadは全5回で新版が速いが、Bの新旧範囲は重なる。低遅延Uploadは依然改善余地あり。新規接続プールの効果は同一セッション内の連続転送で別途確認が必要。旧版のWAN結果と新版を混在させない。
