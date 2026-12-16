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
