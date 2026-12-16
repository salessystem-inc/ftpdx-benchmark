# Case B — 5,000 files / 180 MB, verified three-build comparison

[Original Actions run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49747063784) · [Case B artifact 16977718486](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49747063784/artifacts/16977718486)

![Upload](upload.svg)
![Download](download.svg)

| Client | Direction | Verified scored | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX v1.8.1 | Upload | 5/5 | 74.580 | 72.596 | 75.342 |
| FTPDX v1.9.0 | Upload | 5/5 | 60.632 | 60.192 | 61.139 |
| FFFTP | Upload | 5/5 | 72.122 | 70.349 | 73.012 |
| FTPDX v1.8.1 | Download | 5/5 | 31.405 | 31.026 | 32.335 |
| FTPDX v1.9.0 | Download | 5/5 | 31.531 | 30.679 | 32.037 |
| FFFTP | Download | 5/5 | 59.618 | 59.016 | 59.878 |

v1.9.0 upload elapsed time 18.70% shorter than v1.8.1, 15.93% shorter than FFFTP. All five candidate uploads faster than all five FFFTP uploads. Download 0.40% longer than v1.8.1 (overlapping ranges), 47.11% shorter than FFFTP. Same-runner relative throughput 1.19x upload and 1.89x download vs FFFTP. No all-four-product ranking.

## Observation costs — separate diagnostic metrics

| Client | Direction | Ready median s | Final marker query s | All marker queries s | Paired GUI-minus-ready s | All path scans s |
|---|---|---:|---:|---:|---:|---:|
| FTPDX v1.8.1 | Upload | 63.659 | 7.150 | 8.795 | 11.107 | 50.697 |
| FTPDX v1.9.0 | Upload | 49.273 | 7.160 | 9.072 | 11.349 | 39.131 |
| FFFTP | Upload | 72.121 | 0.001 | 0.001 | 0.001 | 54.467 |
| FTPDX v1.8.1 | Download | 24.562 | 6.843 | 6.843 | 6.843 | 17.605 |
| FTPDX v1.9.0 | Download | 24.726 | 6.804 | 6.804 | 6.805 | 17.690 |
| FFFTP | Download | 59.617 | 0.001 | 0.001 | 0.001 | 41.647 |

The repeated full destination-tree scans consume substantial elapsed time (v1.9.0 upload median cumulative 39.131 s). This is observer work concurrent with the application, not time that can be subtracted from GUI elapsed. Observer CPU/disk contention and GUI descendant enumeration may distort relative times as datasets grow. Optimize measurement via bounded/throttled observation and targeted native control lookup in a separately versioned comparison; preserve the existing results. Data ready is path/size observation, not SHA-256 completion.

## All scored GUI seconds (execution order within group)

- FTPDX v1.8.1 upload: 74.580002, 74.890794, 72.596299, 74.482165, 75.341504
- FTPDX v1.9.0 upload: 60.631508, 60.191959, 60.628218, 61.139102, 60.692022
- FFFTP upload: 70.348682, 72.122115, 72.707454, 73.011853, 72.086757
- FTPDX v1.8.1 download: 32.334532, 31.862851, 31.026344, 31.404773, 31.282317
- FTPDX v1.9.0 download: 31.832498, 31.444313, 31.531158, 30.679366, 32.036528
- FFFTP download: 59.016309, 59.689885, 59.317410, 59.878076, 59.617835

## Provenance and verification

Windows Server 2022, AMD64 Family 25 Model 1 Stepping 1, 4 logical CPUs. Direct loopback FTP; 5,000 files / 180,000,000 bytes / 500 folders. Fresh profiles and destinations, defaults except isolated FTP and binary. Baseline `14801340834c4c613c2d8e095e52c9e41c107231`, candidate `738ec0486cdcc4f51aadb77df403e3a47b092de3`, FFFTP `c0347d1d6cdeccc4a58d7b0600488a456bacb4d3`, harness `d1b5f3bdcd9b3a79bebe4722389941b67f637dba`. FFFTP /permissive compatibility retry. Six preflights and thirty scored transfers passed; downloaded archive SHA-256 `c7e5e932e27b55e9e5074cf613264f54ec2ec1154fca2e51a333c0ae362930d3` matches metadata, CRC passed, all 36 recorded manifests match exact paths/sizes/hashes, all terminal states and final query endpoints match. Original build and timing evidence in Actions (retention applies). Not independent certification. Separate runner from Case A; no causal file-count-only claim.

日本語：5,000ファイルでv1.9.0はv1.8.1比Upload 18.7%短縮、FFFTP比Upload 1.19倍・Download 1.89倍。観測処理負荷が増えるため、測定方式の改善も必要。WinSCP・FileZillaは本測定には含まれない。Case Eは進行中。本ページは全ケース終了前の個別公開。
