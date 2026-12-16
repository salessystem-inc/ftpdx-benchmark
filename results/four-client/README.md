# Four-client comparison / 4製品速度比較

## Current qualification checkpoint — 2026-12-16

[Actual same-runner Windows GUI measurement, run 49757085090](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49757085090) is executing. **No qualified four-client speed results yet.** Do not substitute historical numbers from different runners.

| Client | Build / version | Native GUI upload & download preflight evidence | Four-client upload median | Four-client download median |
|---|---|---|---|---|
| FTPDX | v1.9.0 source build | Previously qualified | Pending | Pending |
| FFFTP | pinned upstream source build | Previously qualified | Pending | Pending |
| WinSCP | 6.7.2 signed distribution | Both complete, 525/525 exact file records each | Pending | Pending |
| FileZilla Client | 3.72.1 signed distribution | Both complete, 525/525 exact file records each | Pending | Pending |

Case A: 525 files, 18,000,000 bytes, same Windows runner, direct loopback FTP, five scored trials per direction per client after eight preflights. Full destination manifests and native completion predicates are mandatory. This is a mixed source/distribution-build cohort, separate from previous source-only comparisons.

## Rechecked competitor preflight evidence

[Run 49751910724](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49751910724) / [artifact 16977411715](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49751910724/artifacts/16977411715). Archive SHA-256: `5716b8bd12996f011e810fca8dd0bdd02264b7d338f5d9308bde971051cd25bb`. CRC passed. All four recorded actual manifests exactly equal the original 525-file path/size/SHA-256 manifest. Each WinSCP post-transfer control inventory contains two enabled Refresh buttons; each FileZilla inventory contains Queue: empty. These snapshots are not timed terminal-state observations, and preflight contains no scored timing.

| Client | Recorded executable SHA-256 | Authenticode |
|---|---|---|
| WinSCP 6.7.2 | `51311c0816eddc972ad67c1f713a1cf208b8d8febf8ef92c3ae0f42b65f90f6c` | Valid |
| FileZilla Client 3.72.1 | `bb5bc155da329683a1948efdbb486deAD294ffa2bda87ed82ae36e03f978d436` | Valid |

[Publication regression checks, run 49757985848](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49757985848): 13 tests passed on each of Windows, Ubuntu and macOS. Synthetic validator tests, not product performance. [Gated publication workflow](../../.github/workflows/publish-four-client.yml) is configured for the active pinned measurement revision; actual publication not yet demonstrated.

日本語：WinSCP・FileZillaの実GUI転送事前検証は両方向とも成立。4製品同一Runnerの正式速度比較は実行中。全48試行の検証成立まで速度・順位は未確定。過去の別環境結果を代用しない。FTPDX本体は変更していない。

[Fixed competitor policy](../../docs/competitor-comparison.md) · [Previously qualified FTPDX/FFFTP Case A](../scaled/windows-49747063784-A-checkpoint/README.md)
