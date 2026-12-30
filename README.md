# FTPDX Benchmark

[日本語](README.ja.md)

A public comparison project commissioned by the FTPDX developer and designed/executed with AI assistance. It is not an independent certification or an endorsement by OpenAI.

## Latest measured results — FTPDX v2.7.39

Actual desktop GUI comparisons with **target added TCP stream delays of at least 30 ms**. This is a model of network latency, not a measurement of real user connection distributions, Internet performance or packet RTT. Only completed, calibrated and fully qualified cohorts for this product version appear below.

Within each cohort: one Windows runner, 525 files / 18,000,000 bytes (18 MB decimal), 83 directories, five scored trials per client/direction. Values are median seconds to GUI completion; lower is faster. Chart whiskers show all five observations' minimum–maximum, not confidence intervals.

| Target added delay | FTPDX upload / download | FileZilla upload / download | FFFTP upload / download | WinSCP upload / download |
| --- | ---: | ---: | ---: | ---: |
| [30 ms](results/v2739/wan30-52693087299-1/README.md) | 34.702 / 18.886 s | 37.902 / 25.277 s | 90.828 / 66.003 s | 111.292 / 81.590 s |
| [50 ms](results/v2739/wan50-52739034188-1/README.md) | 47.714 / 27.065 s | 60.129 / 39.864 s | 145.806 / 106.535 s | 181.263 / 131.545 s |
| [100 ms](results/v2739/wan100-52739034188-1/README.md) | 75.947 / 44.001 s | 114.280 / 74.601 s | 281.958 / 206.898 s | 342.436 / 255.788 s |

![FTPDX v2.7.39 measured upload cohorts](results/v2739/upload.svg)

![FTPDX v2.7.39 measured download cohorts](results/v2739/download.svg)

### 30 ms

![FTPDX v2.7.39 upload, target 30 ms](results/v2739/wan30-52693087299-1/upload.svg)

![FTPDX v2.7.39 download, target 30 ms](results/v2739/wan30-52693087299-1/download.svg)

[All trials, calibration and provenance](results/v2739/wan30-52693087299-1/README.md)

### 50 ms

![FTPDX v2.7.39 upload, target 50 ms](results/v2739/wan50-52739034188-1/upload.svg)

![FTPDX v2.7.39 download, target 50 ms](results/v2739/wan50-52739034188-1/download.svg)

[All trials, calibration and provenance](results/v2739/wan50-52739034188-1/README.md)

### 100 ms

![FTPDX v2.7.39 upload, target 100 ms](results/v2739/wan100-52739034188-1/upload.svg)

![FTPDX v2.7.39 download, target 100 ms](results/v2739/wan100-52739034188-1/download.svg)

[All trials, calibration and provenance](results/v2739/wan100-52739034188-1/README.md)

## Conditions and interpretation

Plain FTP, passive/binary transfer, fresh profiles and a new destination per trial. FTPDX uses Auto-Turbo ON and pre-upload backup OFF. FTPDX/FFFTP are built from pinned source; WinSCP 6.7.2/FileZilla 3.72.1 use fixed distributions. This compares complete GUI products with their measured settings, not engines forced to a common worker count.

The target 30 ms cohort calibrated to approximately 32 ms; exact before/after calibration appears in each chart and cohort report. Different latency cohorts use different runners. GUI/automation observation overhead and 0.1-second polling are included without subtracting estimated overhead. All 48 attempts (8 preflight + 40 scored), manifest/GUI/selection/calibration gates and original Actions links are disclosed.

Rankings and ratios apply to these measured settings, directions and workload. They do not establish FTPS/SFTP, overwrite/backup, large-file or all-server performance, nor resolution of device-specific transfer failures or long-running UI log stalls.

## Evidence and regeneration

- [All accepted v2.7.39 cohorts and evidence](results/v2739/README.md)
- [Pinned product commit](https://github.com/salessystem-inc/ftpdx/commit/43c182fe44fffebac7fc58a02e90d1da929a6b45) · [GitHub Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions)
- [Independent publication generator](tools/publish_v2739_latency.py) — recomputes only explicitly listed qualified GUI cohorts. Python 3.10+ and matplotlib.
- [Evidence revalidation guide and scripts](tools/v2739/README.md) — recheck the original evidence with Python's standard library.

## Historical measurements

[Original pre-update English README](https://github.com/salessystem-inc/ftpdx-benchmark/blob/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/README.md) · [Original Japanese README](https://github.com/salessystem-inc/ftpdx-benchmark/blob/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/README.ja.md) · [English snapshot](README.pre-v2739.md) · [Japanese snapshot](README.ja.pre-v2739.md)

[Earlier v2.4.10](https://github.com/salessystem-inc/ftpdx-benchmark/tree/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/results/v2410) · [Earlier WAN cohorts](https://github.com/salessystem-inc/ftpdx-benchmark/tree/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/results/four-client-wan) · [All historical results](https://github.com/salessystem-inc/ftpdx-benchmark/tree/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/results)

Earlier versions, direct/0 ms and core-engine diagnostics remain historical evidence and do not enter the latest GUI graphs. Unfavorable results and unsuccessful setup attempts remain preserved.
