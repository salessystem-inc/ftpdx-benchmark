# FileZilla performance research / FileZilla高速化要因の調査

## Purpose

WAN-emulated, same-runner measurements are the primary user-facing comparisons; direct-loopback measurements remain engineering diagnostics, irrespective of who wins. This investigation must identify performance opportunities without silently weakening FTPDX's safe-upload, overwrite, recovery or integrity guarantees.

## Verified initial evidence (2026-12-16)

[Four-client direct-loopback report](../results/four-client/windows-49759601032-1/README.md), [run 49759601032](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49759601032), [artifact 16980368785](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49759601032/artifacts/16980368785). Downloaded ZIP SHA-256 `37954717c73c549896e75ff83e40fef58fa22b5cb229b592038da0954cbe0598`, CRC and all 48 full manifest records rechecked. Same Windows runner, 525 files / 18 MB, fresh destinations; FTPDX v1.9.0 source build, FileZilla Client 3.72.1 signed distribution.

| Client | Upload GUI median s | Upload path/size-ready median s | Paired median GUI-minus-ready s | Download GUI median s | Download path/size-ready median s |
|---|---:|---:|---:|---:|---:|
| FTPDX | 8.033 | 6.024 | 2.003 | 4.853 | 3.049 |
| FileZilla | 4.333 | 3.761 | 0.572 | 4.251 | 3.639 |

Path/size-ready is not a hash-completion or pure engine time. GUI observer cost overlaps application execution. Never subtract the gap to manufacture a ranking.

### Server log operation counts

Counts below are identical in every one of the five scored upload logs for each client. Count only explicitly logged command names after the authenticated session marker; authenticated logins counted separately. Login totals cover the whole trial, including initial browsing, and do not establish peak simultaneous transfers.

| Logged operation | FTPDX | FileZilla |
|---|---:|---:|
| Authenticated logins | 6 | 3 |
| STOR | 525 | 525 |
| MKD | 83 | 83 |
| CWD | 83 | 333 |
| RNFR | 525 | 0 |
| RNTO | 525 | 0 |

FTPDX uploaded to temporary .ftpdxtmp paths and renamed to the final names; FileZilla uploaded directly to the final names in this fresh-destination cohort. These are observations, not proof that rename cost explains the entire time difference. Default pyftpdlib logs do not expose all FTP commands (e.g. every metadata query); this table is not a complete command trace. No general claim about FileZilla overwrite or recovery behavior.

## Detailed analysis to follow

1. Obtain the exact corresponding public FileZilla 3.72.1 source, verify release identity and licensing; inspect queue scheduling, asynchronous event handling, connection reuse, directory listing cache, per-file transfer state, filesystem buffering, GUI log and queue updates. Compare with the pinned FTPDX v1.9.0 source. Distinguish measured facts from implementation hypotheses. Do not copy incompatible licensed code.
2. Add comparable monotonic, per-phase observations in a separate benchmark revision: queue preparation, connection readiness, first/last successful data transfer, safe commit, GUI completion. Record control commands in the isolated test fixture, without credentials or user paths; observer work and application work must be distinguished.
3. Re-run four products on the same runner with the existing default settings, then separate matched-concurrency and explicitly equivalent safety-policy engineering experiments. Never call a direct-write test equivalent to a safe-commit test. Include overwrite, interruption and recovery regression cases to guard data integrity.
4. Investigate safe opportunities first: fewer allocations, avoid redundant metadata round trips, cached directory readiness, connection reuse, bounded queue processing, journal batching while retaining durable recovery boundaries, and targeted GUI observation. Do not remove atomic/safe replacement or weaken integrity just to improve speed.
5. Prioritize by measured effect, provide source references and implementation proposal, and remeasure under predeclared WAN and local profiles, including unfavorable outcomes.

日本語：ループバックは開発用の重要な性能診断として残す。FileZillaの高速化要因は、今回の実測で確認した直接送信とFTPDXの安全確定処理の差に加え、接続再利用、非同期キュー、キャッシュ、UI更新、永続化などをソースと実測で照合する。安全性を低下させる変更は前提としない。本資料は初期ログ分析であり、FileZillaのソース精査や原因別の高速化効果の実測は未完了。

## Source comparison checkpoint — 2026-12-17 JST

### Version scope and evidence

The measured FileZilla binary is 3.72.1. The exact corresponding source archive was identified in public package metadata (https://slackbuilds.org/repository/15.0/network/filezilla/), but archive retrieval and exact-version source browsing did not succeed in this session. The following FileZilla source observations are from the publicly indexed **3.71.1** source, not a claim of exact 3.72.1 implementation identity. FTPDX source references below are to the exact benchmark revision `738ec0486cdcc4f51aadb77df403e3a47b092de3`. No FileZilla code is copied into the MIT FTPDX codebase; use independent implementation and verify license requirements.

### Measured baselines (official GUI median, seconds)

| Condition | FTPDX upload/download | FileZilla upload/download |
|---|---:|---:|
| [Direct loopback](../results/four-client/windows-49759601032-1/README.md) | 8.033 / 4.853 | 4.333 / 4.251 |
| [30 ms](../results/four-client-wan/windows-49854357969-1/README.md) | 37.997 / 18.951 | 37.922 / 25.326 |
| [50 ms](../results/four-client-wan/windows-49867555328-1-50ms/README.md) | 49.183 / 26.553 | 59.822 / 39.578 |
| [100 ms](../results/four-client-wan/windows-49867555328-1-100ms/README.md) | 79.102 / 43.099 | 113.414 / 74.055 |

Each row is a separate same-runner cohort of 525 files / 18 MB. Do not infer a universal crossover latency or subtract independently computed medians to assert causal phase durations. The 10 ms cohort is not yet qualified. Loopback FileZilla is about 1.85x faster on upload; the observed gap is about 3.700 seconds. Its path/size-ready median is about 2.263 seconds shorter, while the paired GUI-minus-ready median is about 1.431 seconds shorter. These are diagnostic differences, not a decomposition of causality.

### FileZilla 3.71.1 queue implementation: confirmed in indexed source

- [QueueView.cpp](https://fossies.org/dox/FileZilla_3.71.1_src/QueueView_8cpp_source.html), lines 544–602 (CanStartTransfer), 604 onward (TryStartNextTransfer), 2261–2300 (GetIdleEngine), 2452–2494 (AdvanceQueue): fills free transfer slots up to configured limits; prefers an idle connected engine on the same site; creates an engine only if capacity permits; uses a 60-second idle-disconnect timer; advances the queue and then refreshes the list. The observed three FTP logins in the benchmark are consistent with connection reuse, not proof of peak concurrency. The source excerpt shows an event-driven queue, not proof of FTP command pipelining.
- [Local recursive operation](https://fossies.org/dox/FileZilla_3.71.1_src/classCLocalRecursiveOperation.html): indexed references show listing results being handed to QueueFiles and QueueFile_Finish. Investigate scan/queue overlap and batch size in the exact version; no claim that the entire traversal is parallel.
- [Engine cache lookup](https://fossies.org/linux/FileZilla/src/engine/engineprivate.cpp), CacheLookup: directory-cache access is present. The benchmark has not traced all metadata commands, cache hits or invalidation paths; exact per-transfer cache savings remain unmeasured.

### FTPDX v1.9.0 exact-source comparison

- [FtpTransferEngine.cs 16566–16675](https://github.com/salessystem-inc/ftpdx/blob/738ec0486cdcc4f51aadb77df403e3a47b092de3/src/FTPDX.Core/FtpTransferEngine.cs#L16566-L16675): verifies temporary object type and size before final swap, reevaluates overwrite approval, records pending swap in recovery journal and renames. The observed 525 RNFR + 525 RNTO operations are an intentional safety-policy difference. Preserve these checks, backup, and rollback guarantees. Standard FTP cannot make the existence check and rename a single atomic no-clobber operation across unrelated writers; do not claim otherwise.
- [FtpTransferEngine.cs 18915–18940](https://github.com/salessystem-inc/ftpdx/blob/738ec0486cdcc4f51aadb77df403e3a47b092de3/src/FTPDX.Core/FtpTransferEngine.cs#L18915-L18940) and [18949](https://github.com/salessystem-inc/ftpdx/blob/738ec0486cdcc4f51aadb77df403e3a47b092de3/src/FTPDX.Core/FtpTransferEngine.cs#L18949): already returns connected scan clients to a reuse queue and borrows an existing connection for directory creation. Avoid reimplementing reuse blindly. Measure handoff, live idle slots, reconnects and directory affinity.
- [TransferPerformanceEngine.cs 416–450](https://github.com/salessystem-inc/ftpdx/blob/738ec0486cdcc4f51aadb77df403e3a47b092de3/src/FTPDX.Core/TransferPerformanceEngine.cs#L416-L450): initial Auto-Turbo workers = 5; directory-locality grouping exists. Study low-delay startup cost and adaptive initial worker selection, rather than merely increasing maximum concurrency.
- [UploadRecoveryJournal.cs 1386–1403](https://github.com/salessystem-inc/ftpdx/blob/738ec0486cdcc4f51aadb77df403e3a47b092de3/src/FTPDX.Core/UploadRecoveryJournal.cs#L1386-L1403), [2230–2325](https://github.com/salessystem-inc/ftpdx/blob/738ec0486cdcc4f51aadb77df403e3a47b092de3/src/FTPDX.Core/UploadRecoveryJournal.cs#L2230-L2325): UpsertStrict is serialized under a lock; WAL fast path checks risky entries, creates hash-chain record, serializes, opens/appends/closes a file for each record, updates cache stat. Risky states/threshold use full-document save. WAL already exists, so measure remaining mutex waits, append/open costs, compaction and fallback frequency; do not claim each WAL append fsyncs or that changing durability is safe.
- [FtpTransferEngine.cs 12890–12929](https://github.com/salessystem-inc/ftpdx/blob/738ec0486cdcc4f51aadb77df403e3a47b092de3/src/FTPDX.Core/FtpTransferEngine.cs#L12890-L12929): upload finalization reconciles backup summaries, saves transfer-result metadata when applicable and emits performance report. Quantify actual contribution in profile; GUI observer time is separate.

### Implementation recommendations (not yet measured or implemented)

| Priority | Change | Required validation |
|---|---|---|
| 1 | Separate product-finalization and benchmark observation with monotonic phase events and targeted GUI queries; measure queue preparation, first/last STOR, safe swap, journal wait/append/compact, backup reconciliation, GUI terminal observation. | Same untouched binary comparisons; raw GUI timing remains authoritative; no subtraction. |
| 2 | Optimize journal allocations/serialization and file-handle lifecycle; investigate maintained risky-state count under existing lock instead of repeated scan, and durable batching only with explicit state barriers. | Crash/power-loss semantics, cross-process lock, hash chain, compaction, recovery and existing P1/P2 tests; no missing recovery state before remote mutation. |
| 3 | Measure initial 2/3/5/6 workers in a separate engineering track; evaluate bounded ready queue, connected-session handoff and directory affinity. | Identical safety and defaults for official comparisons, connection caps, zero deadlocks/starvation, low-delay and high-delay regressions. |
| 4 | Quantify redundant remote metadata requests; coalesce safe shared directory preparation/cache work, preserve fresh target approval/type/size checks and error handling. | Concurrent replacement, overwrite approval, backup, interruption and rollback tests. No unsupported server-specific command pipelining. |
| 5 | Stream eligible discovered jobs into bounded ready queue where the complete conflict/approval preview permits it; coalesce GUI updates, preserve final visible results. | Path collisions, duplicate selections, symlinks, cancellation and transfer order constraints. |

A new engineering cohort should retain the existing default comparison and separately test matched concurrency and equivalent safety policies. Fix the cases before measurement: A (525/18 MB), B (5,000/180 MB), E (10,000/1 GB); local diagnostic and qualified 10/30/100 ms latency profiles; fresh and existing destinations; include interruption/recovery. Do not remove atomic-style temporary upload or offer a fast mode that silently weakens default safety. Acceptance goals are predeclared targets, not measured speedups: lower local upload median, no material download/WAN regression beyond repeat variability, full manifests, and zero newly introduced P1/P2 safety defects. Exact 3.72.1 source and phase-level profiling are still open work.

日本語：FileZilla 3.71.1の公開コードで、空き接続の再利用、イベント駆動キュー、アイドル接続維持、キュー処理後の画面更新を確認。3.72.1のソースは取得未成功のため同版の確証ではない。FTPDX v1.9.0固定ソースを確認した結果、接続再利用・フォルダ局所性・WALは既に実装済み。新たな改善候補は、復旧ジャーナルのロック/ファイル追記/コンパクションの実測、初期並列数の低遅延最適化、冗長な通信・画面更新の削減、安全な探索と転送の重複実行。安全確定・上書き保護・バックアップは維持する。ソースの直接移植は行わない。原因別の速度向上量は未測定。
