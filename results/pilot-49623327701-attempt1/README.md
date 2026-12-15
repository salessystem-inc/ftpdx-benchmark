# Engineering pilot evidence / 技術比較の実測記録

Run 49623327701, attempt 1, measured on 2026-12-15 UTC (2026-12-16 JST). Developer-commissioned, AI-authored harness, executed by GitHub Actions; not independent certification. **Not a formal GUI desktop product comparison.**

- [Actions run and logs](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49623327701)
- [Original evidence artifact 16919727440](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49623327701/artifacts/16919727440) (retention applies)
- [All 40 timing rows](runs.csv) (transcribed from the retrieved artifact, line endings normalized)
- Harness commit: e3a11c5027a224c1ab70e4044b2d92254c5fd0d4
- FTPDX public source commit: b909200b199aaf571b9f6c3cc36029317c54b458 (v1.7.11)
- lftp: Ubuntu package 4.9.2-2ubuntu1.1, not source-built
- Ubuntu 24.04 GitHub-hosted runner, AMD EPYC 7763, 4 logical CPUs, 16 GB RAM; image 20261129.29.1; pyftpdlib 2.0.1 on loopback only.
- 525 synthetic files, 18,000,000 bytes, 83 folders; requested concurrency 1 and 4; actual concurrency was not measured.
- External monotonic timing includes process startup, connection, transfer and exit. Five repetitions each. Full file manifest equality required for verified status.

| Direction / requested workers | FTPDX Core median (s) | Verified | lftp CLI median (s) | Verified |
|---|---:|---:|---:|---:|
| Upload / 1 | 10.042 | 5/5 | 0.945 | 5/5 |
| Upload / 4 | 7.672 | 5/5 | 0.690 | 5/5 |
| Download / 1 | 2.688 | 5/5 | N/A | 0/5 |
| Download / 4 | 2.008 | 5/5 | N/A | 0/5 |

The verified upload observations favor lftp in this exact engineering cohort. They do not establish a universal product ranking, equivalence of safety behavior, actual concurrency, or Internet performance. The lftp download logs recorded RETR but the expected destination contained zero files. The cause is unconfirmed; the harness destination handling is being corrected. No product defect or download speed claim is inferred. All attempted timings are retained.

アップロードではこの限定条件においてlftpが速かった実測結果をそのまま公開します。GUI製品比較、実回線での速度、同等の保護処理を保証する比較ではありません。ダウンロードは指定先で全件照合が成立しなかったため比較対象外です。lftpの不具合とは断定しません。測定は成功しましたがRelease公開処理はHTTP 403となったため、この記録は取得済みActions証跡をもとにGitHubへ直接登録しています。

The first, invalid pilot remains separately annotated. Do not combine different runs or attempts.
