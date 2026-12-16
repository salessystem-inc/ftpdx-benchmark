# Case A — verified three-build GUI comparison checkpoint

[Actions run 49747063784](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49747063784) · [Case A original artifact 16974743577](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49747063784/artifacts/16974743577)

![Upload](upload.svg)

![Download](download.svg)

| Client | Direction | Verified | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX v1.8.1 | Upload | 5/5 | 8.969 | 8.916 | 9.198 |
| FTPDX v1.9.0 | Upload | 5/5 | 7.361 | 7.262 | 7.405 |
| FFFTP | Upload | 5/5 | 7.539 | 7.531 | 7.730 |
| FTPDX v1.8.1 | Download | 5/5 | 4.761 | 4.694 | 4.850 |
| FTPDX v1.9.0 | Download | 5/5 | 4.770 | 4.685 | 4.842 |
| FFFTP | Download | 5/5 | 6.525 | 6.470 | 6.679 |

FTPDX v1.9.0 upload time is 17.93% shorter than v1.8.1 and 2.36% shorter than FFFTP. All five candidate upload observations are faster than all five FFFTP observations. Download median is 0.20% longer than v1.8.1 (overlapping ranges), 26.90% shorter than FFFTP. No four-product ranking.

## Observer diagnostics

| Client | Direction | Ready median s | Final marker query median s | Paired GUI-minus-ready median s | All path scan median s |
|---|---|---:|---:|---:|---:|
| FTPDX v1.8.1 | Upload | 7.154827 | 1.881804 | 1.881830 | 1.639149 |
| FTPDX v1.9.0 | Upload | 5.407857 | 1.871166 | 1.871193 | 1.197175 |
| FFFTP | Upload | 7.537968 | 0.001050 | 0.001077 | 1.651995 |
| FTPDX v1.8.1 | Download | 3.118533 | 1.644685 | 1.644712 | 0.615199 |
| FTPDX v1.9.0 | Download | 3.163513 | 1.628247 | 1.628274 | 0.651319 |
| FFFTP | Download | 6.524555 | 0.000690 | 0.000720 | 1.337182 |

The last positive GUI marker query covers virtually the entire median observed ready-to-marker gap in this cohort. FTPDX's current observer enumerates UIA Button/Text descendants, whereas FFFTP uses a direct native statusbar part read. Query duration overlaps possible product finalization; it is not an independently established product idle duration. Do not subtract it to change official scores. Next: optimize the observer with a validated targeted control lookup; separately correlate product finalization timestamps. Data-ready is path/size observation, not hash completion.

## Raw scored GUI seconds (order within group)

- FTPDX v1.8.1 Upload: 8.915655, 9.096521, 8.968803, 9.197662, 8.925987
- FTPDX v1.9.0 Upload: 7.262281, 7.361119, 7.405321, 7.388002, 7.325667
- FFFTP Upload: 7.538889, 7.685431, 7.729848, 7.534092, 7.530990
- FTPDX v1.8.1 Download: 4.694381, 4.770343, 4.850265, 4.721629, 4.760682
- FTPDX v1.9.0 Download: 4.811959, 4.766189, 4.770204, 4.841603, 4.685006
- FFFTP Download: 6.489991, 6.470391, 6.525225, 6.679338, 6.633190

## Evidence

Windows Server 2022, Intel64 Family 6 Model 207 Stepping 2, 4 logical CPUs. Same runner for all three builds. Direct loopback FTP; 525 files / 18,000,000 bytes, fresh profiles and destinations, default settings except isolated FTP and binary. Baseline `14801340834c4c613c2d8e095e52c9e41c107231`, candidate `738ec0486cdcc4f51aadb77df403e3a47b092de3`, FFFTP `c0347d1d6cdeccc4a58d7b0600488a456bacb4d3`, harness `d1b5f3bdcd9b3a79bebe4722389941b67f637dba`. Six preflights and thirty scored trials passed. Downloaded ZIP SHA-256 `c47559151657983fe824864f885068bdced3806506ee042e25a2642375a22107` matches metadata; CRC passed; all 36 recorded manifests exactly match expected paths, sizes, hashes; all 36 observation timelines rechecked. Original complete evidence is in Actions (retention policy applies). Not independent certification.

日本語：低遅延通常環境でも今回のv1.9.0はFFFTPよりUpload/Downloadとも短い中央値を記録。Upload差は小さいので再現性を継続確認する。完了検索に約1.6〜1.9秒を要する事実を確認したが、製品の終了時間と検索時間の重複は未確定。WinSCPとFileZillaは本コホート未測定。Case B/Eは別途実行中。このページは全ケース終了前の個別公開であり、後続の自動公開とは分ける。
