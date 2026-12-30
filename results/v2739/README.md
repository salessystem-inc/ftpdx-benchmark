# FTPDX v2.7.39 — measured WAN GUI cohorts

[English overview](../../README.md) · [日本語](../../README.ja.md)

Only qualified actual-GUI measurements with targets of at least 30 ms appear here. Target delay is an added TCP stream model, not actual user connection measurements or packet RTT. All times are GUI-completion medians of five scored trials; cohort reports show the full min–max ranges and all 48 attempts.

| Target added delay | FTPDX upload / download | FileZilla upload / download | FFFTP upload / download | WinSCP upload / download |
| --- | ---: | ---: | ---: | ---: |
| [30 ms](wan30-52693087299-1/README.md) | 34.702 / 18.886 s | 37.902 / 25.277 s | 90.828 / 66.003 s | 111.292 / 81.590 s |
| [50 ms](wan50-52739034188-1/README.md) | 47.714 / 27.065 s | 60.129 / 39.864 s | 145.806 / 106.535 s | 181.263 / 131.545 s |
| [100 ms](wan100-52739034188-1/README.md) | 75.947 / 44.001 s | 114.280 / 74.601 s | 281.958 / 206.898 s | 342.436 / 255.788 s |

![FTPDX v2.7.39 upload, measured cohorts](upload.svg)

![FTPDX v2.7.39 download, measured cohorts](download.svg)

## Cohort evidence

- [30 ms: all trials, graphs and calibration](wan30-52693087299-1/README.md) · [Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52693087299) · artifact 18219513467
- [50 ms: all trials, graphs and calibration](wan50-52739034188-1/README.md) · [Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52739034188) · artifact 18241576960
- [100 ms: all trials, graphs and calibration](wan100-52739034188-1/README.md) · [Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/52739034188) · artifact 18246167330

The deterministic workload is 525 files, 18,000,000 bytes and 83 nonempty directories. Each cohort has its own Windows runner and retains its own calibration and provenance. Plain FTP, binary transfers, fresh profiles/new destinations; FTPDX Auto-Turbo ON and backup OFF. GUI polling/observation overhead is included. Earlier versions, unmeasured targets and engine diagnostics are excluded.

## Provenance and reproduction

[Publication manifest](PUBLICATION_MANIFEST.json) lists every generated/copied file and SHA-256. [Source generator](../../tools/publish_v2739_latency.py) validates the complete explicit plan before writing. Invoke it with `--plan <local plan.json> --repo-root <checkout>`; a plan is an array of objects with `target_ms`, `evidence_dir`, `verification_path`, `artifact_metadata_path`. Paths are relative to the plan file. `--check-only` validates without generating files. It needs Python 3.10+ and matplotlib and does not contact GitHub or rerun transfers.

[Offline evidence revalidation guide and pinned scripts](../../tools/v2739/README.md) are included for checking the original artifact with Python's standard library.

The full original artifact is linked per cohort. The subset here copies raw tables/calibration/provenance, expected and all 48 individual destination manifests, independent verification, API metadata, corrected helper and diff. Per-trial log hashes refer back to the original artifact. No screenshots, large artifact ZIPs or signed download URLs are duplicated.

[Original historical README](https://github.com/salessystem-inc/ftpdx-benchmark/blob/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/README.md) · [Historical result tree](https://github.com/salessystem-inc/ftpdx-benchmark/tree/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/results)
