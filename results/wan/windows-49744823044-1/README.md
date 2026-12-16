# FTPDX v1.9.0 vs FFFTP — 30 ms WAN GUI comparison

Validated / 検証成立 (2026-12-16)

[Actions run 49744823044](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744823044) · [Original evidence artifact 16975252058](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744823044/artifacts/16975252058)

![Upload median and range](upload.svg)

![Download median and range](download.svg)

| Client | Direction | Verified scored | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX v1.9.0 | Upload | 5/5 | 36.002 | 35.517 | 36.160 |
| FFFTP | Upload | 5/5 | 85.898 | 85.638 | 86.472 |
| FTPDX v1.9.0 | Download | 5/5 | 17.652 | 17.561 | 17.741 |
| FFFTP | Download | 5/5 | 63.268 | 63.178 | 63.589 |

FTPDX upload speed ratio 2.386x, download 3.584x vs FFFTP (equal bytes). Elapsed time reductions 58.1% and 72.1%.

## Trial records and diagnostics

| Client | Direction | Scored GUI seconds (execution order) | Median ready s | Median paired GUI-minus-ready s |
|---|---|---|---:|---:|
| FTPDX v1.9.0 | Upload | 36.001943, 36.054336, 36.159874, 35.517008, 35.604296 | 34.733509 | 1.025174 |
| FFFTP | Upload | 85.810318, 86.252769, 86.472053, 85.898353, 85.637513 | 85.897782 | 0.000571 |
| FTPDX v1.9.0 | Download | 17.561151, 17.642293, 17.652334, 17.741417, 17.673325 | 16.767292 | 0.885042 |
| FFFTP | Download | 63.245350, 63.177784, 63.267716, 63.360089, 63.589334 | 63.267216 | 0.000509 |

Ready means first observation of destination paths and sizes, not a hash completion timestamp. The gap may include product finalization, polling and observer cost. No adjusted score.

## Provenance and verification

- Windows Server 2022, AMD64 Family 26 Model 2 Stepping 1, 4 logical CPUs. Same runner for both clients in this cohort; fresh profile/destination, factory defaults except explicit isolated FTP and binary transfer.
- FTPDX `738ec0486cdcc4f51aadb77df403e3a47b092de3`; FFFTP `c0347d1d6cdeccc4a58d7b0600488a456bacb4d3`; benchmark `679da2b90db667fcca39e767061a1f81199a4278`.
- 525 files, 18,000,000 bytes; 4/4 preflights and 20/20 scored verified. Archive downloaded and independently checked: SHA-256 `9bd885303741428bdca07e32568abe65a89c46894e5a2bc0856f5a390510ae98` matches artifact metadata, CRC passed, all 24 actual-manifest records equal expected paths, sizes and hashes, every trial terminal state verified.
- 65/65 calibration ports passed before and after; median measured added TCP stream echo latency 31.1375 / 31.3793 ms. Configured target 30 ms. Not packet RTT, actual Internet speed or an all-product ranking.
- Developer-commissioned AI-authored test, not independent certification.

## 日本語まとめ

v1.9.0は今回の同一RunnerでFFFTPに対してアップロード約2.39倍、ダウンロード約3.58倍。旧v1.8.1の30ms結果とはCPU・Runnerが異なるため、直接のバージョン間改善率は算出しない。WinSCP・FileZillaは正式測定未成立。両製品を含む比較は別途検証する。全試行の元証跡はActionsに保存（保存期限あり）。
