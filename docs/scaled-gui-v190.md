# Windows scaled GUI & observation-cost comparison (v1.9.0)

2026-12-16. [New Actions matrix 49747063784](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49747063784). Builds and measures actual desktop GUIs from pinned FTPDX v1.8.1, FTPDX v1.9.0 and FFFTP source revisions on the same Windows runner within each case. No product-source changes.

| Case | Files | Bytes | Parent directories |
|---|---:|---:|---:|
| A | 525 | 18,000,000 | 83 |
| B | 5,000 | 180,000,000 | 500 |
| E | 10,000 | 1,000,000,000 | 1,000 |

All use deterministic mixed synthetic file content; B and E differ in size as well as count, so do not interpret them as a pure file-count scaling experiment. Six preflight trials plus thirty scored transfers per case (five per client/direction); alternating/rotating order, fresh profiles and destinations, native GUI operation, default settings except explicit fixture FTP and binary mode. The existing harness and previously published results are unchanged. Each cohort has its own runner; no absolute cross-run ranking.

## Observer-cost diagnosis

The scaled harness records the start/end/duration/result of each existing native terminal-marker query and aggregate path/size scan time. It preserves the original GUI-to-observed-completion endpoint and records all SHA-256 manifests separately. The gap between data readiness and GUI completion can include real product finalization, GUI polling and observer calls; the measured duration of the final positive marker query is observer elapsed time, not proof the product had already finished at query start. Do not subtract observer durations from the official benchmark to create a faster result. A product-side finalization trace correlated to the same monotonic timeline would be needed to determine the exact residual.

The report gate checks case-specific file and byte counts, folder counts, path shape, unique paths, SHA-256 format and equality of all recorded per-trial manifests, distinct trial identifiers, terminal marker and query endpoint, exact source provenance and complete preflight/scored groups. A failed cohort produces no performance bars. Original artifact reports are retained; publication after completed verification is a separate step. Scratch payload is removed only after per-trial evidence is saved, to bound disk usage. 900 seconds maximum per trial; 300 minutes per case job; timeout or UI mismatch is not a product speed ranking.

## Current status

A/B case jobs started; E is queued. No new scaled performance result yet. [Harness](../gui/windows_scaled_compare.py), [case-aware reporter](../tools/gui_report_cases.py), [workflow](../.github/workflows/gui-scaled-windows.yml).

Previous Windows v1.9.0 vs FFFTP 30 ms run [49744823044](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744823044) still measuring; v1.8.1 WAN matrix 0/1/10 ms successful, 50/100 ms measuring, 200 ms queued; 30 ms previously published.

Linux 30 ms rerun [49744355816](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744355816) completed without qualified ranking. Before/after ICMP average RTT 30.087/30.117 ms. All four preflights reported complete file-manifest equality (FTPDX download also terminal marker verified; other three only data-ready), but no scored trials. Original [artifact 16974269885](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744355816/artifacts/16974269885). These observations are from Actions logs, not an independently rechecked ZIP in this turn. Improvement over the preceding NetEm run: FTPDX data transfers now reported successful in both directions. Remaining blocker is terminal marker observation, not a demonstrated product failure.

日本語：v1.8.1/v1.9.0/FFFTPを同一Runnerで比較する525・5,000・10,000件の測定を登録。GUI完了検索の所要時間は別記録し、公式所要時間の恣意的な補正を禁止。Linux WAN再測定は全方向でデータ照合成功の記録があるが、GUI完了検知が3件不成立のため順位なし。新規測定値は未確定。
