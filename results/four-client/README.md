# Four-client comparison / 4製品速度比較

## Current qualification checkpoint — 2026-12-16

[Corrected four-client native Windows GUI benchmark, run 49759601032](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49759601032) is executing. **No qualified four-client ranking yet.**

| Client | Version / build | Initial same-runner upload | Initial same-runner download | Scored median |
|---|---|---|---|---|
| FTPDX | v1.9.0 source build | Full manifest + GUI terminal | Full manifest + GUI terminal | Pending |
| FFFTP | pinned source build | Full manifest + GUI terminal | Full manifest + GUI terminal | Pending |
| WinSCP | 6.7.2 signed distribution | Full manifest; terminal not detected | Full manifest; terminal not detected | Pending |
| FileZilla Client | 3.72.1 signed distribution | Full manifest + GUI terminal | Full manifest + GUI terminal | Pending |

Initial run [49757085090](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49757085090) completed eight preflights, zero scored trials. The downloaded [artifact 16980121129](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49757085090/artifacts/16980121129) SHA-256 `163ca3c05eaad9eb2e2ba748abd60825c1692ef2731ba8e21ced764747a23af5` matched metadata, CRC passed, all eight actual manifests exactly matched 525 paths, 18,000,000 bytes and SHA-256 values. Six of eight GUI terminal observations passed. Both WinSCP post-transfer inventories show enabled Commander form, two enabled Refresh buttons and two directory lists. The strict one-top-level-window condition or control lookup may have caused the missed terminal observations; exact live failing predicate was not recorded. Do not infer product malfunction or publish the preflight times as scored results.

[Harness correction b313d781](https://github.com/salessystem-inc/ftpdx-benchmark/commit/b313d7819cc9ac3777c935c4d88d002867582186) distinguishes non-interactive auxiliary windows from transfer dialogs, checks two enabled Refresh controls and directory panes, and retains the last terminal diagnostic. The revised terminal predicate requires live validation. Full file integrity and native terminal state are still mandatory; eight preflights and forty scored trials planned. No product code edits.

## Automatic publication

- [Initial unqualified cohort publication skip](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49758560029): correct.
- [Real archived evidence integration test](../publication-checks/49758833397.md): actual Case A/B records revalidated, rejected four-client evidence withheld, Git push and readback confirmed. This is not a new speed comparison.
- [Publication workflow](../../.github/workflows/publish-four-client.yml) and [validator](../../tools/publish_four_client.py) now pin the corrected revision. Actual successful four-client publication remains pending.

日本語：4製品の事前転送は全8件、525ファイル全件照合に成功。WinSCPのGUI完了検知のみ不成立のため正式40試行には未進行。判定を修正し再実行中。速度・順位は未確定。成功時のみ自動公開する。

[Fixed competitor policy](../../docs/competitor-comparison.md) · [Previously qualified FTPDX/FFFTP Case A](../scaled/windows-49747063784-A-checkpoint/README.md)
