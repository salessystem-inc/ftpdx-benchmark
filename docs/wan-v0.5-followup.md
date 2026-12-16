# WAN v0.5 follow-up — 2026-12-16

## Windows profile matrix

[Matrix run 49742457320](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49742457320) uses fixed FTPDX v1.8.1 commit 14801340834c4c613c2d8e095e52c9e41c107231 and FFFTP commit c0347d1d6cdeccc4a58d7b0600488a456bacb4d3. Same runner within each cohort, different runners across cohorts. TCP stream latency only, not packet RTT; 0 ms is still proxied.

| Target added delay | FTPDX upload median s | FFFTP upload median s | FTPDX download median s | FFFTP download median s | Before / after median added ms |
|---:|---:|---:|---:|---:|---:|
| 0 ms | 11.417 | 7.185 | 5.596 | 6.329 | 0.1240 / 0.1347 |
| 1 ms | 12.483 | 8.934 | 5.934 | 6.922 | 1.5952 / 1.5890 |
| 30 ms (previous cohort) | 36.937 | 87.038 | 18.869 | 64.408 | 31.1002 / 31.0124 |

0 and 1 ms: both measurement jobs passed; original ZIPs downloaded, archive SHA-256 matched GitHub metadata, CRC checks passed, all 24 trial manifests per cohort matched the expected 525 paths, sizes and hashes (18,000,000 bytes), all terminal markers valid, 65/65 calibration ports before and after. This is a recheck of recorded manifests, not a new transfer. The matrix publication job has not yet run; results above are evidence-backed, not an assertion of published matrix graphs.

- [0 ms artifact 16972843220](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49742457320/artifacts/16972843220), SHA-256 `713cbf69731e6d78ffbf4b77cda1d6b6e034268fee7c9c1518fae62a2518d7f4`
- [1 ms artifact 16973134188](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49742457320/artifacts/16973134188), SHA-256 `f2cf92cb69d50b28833523cfa7a2f6b6748a8fab50a8acddde3332f`
- [30 ms published cohort](../results/wan/windows-49720386854-1/README.md)

## Linux failed preflight diagnosis and correction

[Run 49720708966](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49720708966) and [original artifact 16969823755](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49720708966/artifacts/16969823755): downloaded ZIP SHA-256 `45256749375749045c9007746d2411e1ed65f463ac3077295d46a4f8c794f94f` matched metadata; CRC passed. Before/after ICMP RTT averages 30.094/30.097 ms. FTPDX both directions had zero destination files and zero STOR/RETR log entries; login succeeded. Before screenshots showed the local pane still at home and, for download, the unintended remote-new-folder dialog. FileZilla both directions matched all 525 manifests, but AT-SPI output omitted visible footer labels. No scored trials: no Linux ranking.

Harness commit 673119874160ec0e1b741d8a9caa0dd67b8a7343 corrects the post-connect Japanese layout coordinates and adds a strict visual footer fallback based on the two archived FileZilla captures. Exact glyph masks for Failed transfers (no count), Successful transfers (525), Queue: empty must match at the same offset; unknown layout/theme/count fails closed. Full manifest validation remains mandatory. Offline replay of the two original before and two after captures: both before rejected and both after accepted using grayscale threshold masks (PIL and ImageMagick conversion). Actual live capture validation remains pending; screenshot matching is intentionally limited to the pinned layout. A bounded 60-second terminal-marker wait after data readiness avoids waiting the full WAN timeout solely for an unobservable marker.

- [Corrected Linux direct loopback run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744142109)
- [Corrected Linux 30 ms NetEm run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744355816)
- [Harness tools checks](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744142058) passed; not product tests.

No product source changes, no bypass of GUI terminal or manifest gates. New source versions should be measured in separately identified cohorts; preserve the v1.8.1 baseline.

## Additional 10 ms cohort (verified 2026-12-16)

| Target | FTPDX upload median (min–max) s | FFFTP upload median (min–max) s | FTPDX download median (min–max) s | FFFTP download median (min–max) s |
|---:|---:|---:|---:|---:|
| 10 ms | 19.002 (18.894–19.183) | 31.405 (31.256–31.534) | 7.716 (7.651–7.774) | 23.168 (23.024–23.318) |

FTPDX v1.8.1 upload ~1.65x, download ~3.00x FFFTP within this cohort. Before/after median added stream delay 10.7380/10.7281 ms, 65/65 calibrated both times. 4/4 preflight and 20/20 scored successful; ZIP SHA-256 `319ab21febd809131764f9b115e12dc9ad77739145a5a5c266bfca417caac749` matched artifact metadata, CRC passed, all 24 recorded actual manifests match 525 files and 18 MB including SHA-256 records. [Original artifact 16974077439](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49742457320/artifacts/16974077439). Matrix publication still pending. No cross-run scaling claim.

Linux corrected direct loopback run [49744142109](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744142109) did not qualify: FTPDX both directions mismatched, FileZilla upload login not observed, FileZilla download data ready but GUI marker not observed within 60 seconds. No scored trials. [Evidence artifact](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744142109/artifacts/16973663941). Prior offline screenshot recognition did not establish live automation reliability. Further diagnosis required; not a product speed ranking. Linux NetEm rerun and Windows 50/100/200 ms remain incomplete at this checkpoint.

[Separate verified version A/B report (v1.8.2, v1.9.0)](../results/version-ab/README.md).

## Verified 50 ms cohort — 2026-12-16

| Target | FTPDX v1.8.1 upload median (min–max) s | FFFTP upload median (min–max) s | FTPDX download median (min–max) s | FFFTP download median (min–max) s |
|---:|---:|---:|---:|---:|
| 50 ms | 50.302 (50.283–50.683) | 140.832 (140.777–140.937) | 26.145 (26.130–26.353) | 103.961 (103.641–104.150) |

FTPDX v1.8.1 upload 2.800x and download 3.976x FFFTP within this cohort. Before/after median added stream echo delay 51.1050/51.1728 ms; all 65 ports qualified both times. All 4 preflights and 20 scored attempts verified. Original ZIP [artifact 16976123025](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49742457320/artifacts/16976123025) SHA-256 `801153ec08ac87cf6c4387536c4128d5c5c928c78815603f6cd69c1530798172` matched metadata; CRC passed; all 24 actual manifest records equal the 525-file, 18,000,000-byte expected manifest (paths, bytes and hashes). Windows Server 2022, Intel64 Family 6 Model 106 Stepping 6, 4 logical CPUs; source FTPDX `14801340834c4c613c2d8e095e52c9e41c107231`, FFFTP `c0347d1d6cdeccc4a58d7b0600488a456bacb4d3`, harness `d5a429c72d4aa845334ba8297178cb3ade0ffeb8`. [Matrix run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49742457320) still executing 100/200 ms. Not a packet RTT or Internet speed claim. This is the old fixed-version matrix, not a v1.9.0 measurement. The separate [v1.9.0 30 ms report](../results/wan/windows-49744823044-1/README.md) remains unchanged.

## Verified 100 ms cohort — 2026-12-16

| Target | FTPDX v1.8.1 upload median (min–max) s | FFFTP upload median (min–max) s | FTPDX download median (min–max) s | FFFTP download median (min–max) s |
|---:|---:|---:|---:|---:|
| 100 ms | 84.900 (84.107–86.378) | 276.556 (276.343–276.622) | 43.533 (43.439–44.024) | 203.736 (203.621–203.850) |

FTPDX v1.8.1 upload 3.257x and download 4.680x FFFTP within this cohort. All 4 preflight and 20 scored trials verified. Before/after median added TCP stream echo delay 101.1903/101.1361 ms; all 65 ports qualified both times. Downloaded [artifact 16977649711](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49742457320/artifacts/16977649711) SHA-256 `76f239e7fa9c2b6f8aeb8469229145e5888321bf34d6ddbe2fda6afec900c8da` matches metadata, CRC passed, all 24 actual manifests equal expected 525 paths, sizes and SHA-256 values. Windows Server 2022, AMD64 Family 25 Model 1 Stepping 1, 4 logical CPUs; FTPDX `14801340834c4c613c2d8e095e52c9e41c107231`, FFFTP `c0347d1d6cdeccc4a58d7b0600488a456bacb4d3`, harness `d5a429c72d4aa845334ba8297178cb3ade0ffeb8`. This is the fixed v1.8.1 matrix, not v1.9.0. Added stream delay is not packet RTT; no real Internet or universal ranking claim.

All scored GUI seconds (within each group, execution order):

- FTPDX upload: 84.107216, 86.377557, 84.899908, 84.939531, 84.132975
- FTPDX download: 43.474997, 44.024156, 43.439179, 43.532760, 43.702135
- FFFTP upload: 276.556446, 276.600687, 276.342600, 276.622250, 276.496190
- FFFTP download: 203.850011, 203.736090, 203.745291, 203.695295, 203.621296

Six of seven latency cohorts qualified; 200 ms remains in progress at this checkpoint. [Matrix run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49742457320).
