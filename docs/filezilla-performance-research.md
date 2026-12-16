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
