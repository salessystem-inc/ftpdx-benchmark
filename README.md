# FTPDX Benchmark

[日本語](README.ja.md) | English

An open, reproducible comparison project commissioned by the FTPDX developer and designed with AI assistance. Not independent certification or an endorsement by OpenAI.

<!-- four-client-latest:start -->
## Four-client WAN latency comparison — 30 ms

Same Windows runner; 525 files / 18 MB; 30 ms added TCP stream delay. FTPDX v1.9.0, WinSCP 6.7.2, FFFTP pinned source, FileZilla Client 3.72.1. Five scored trials per direction, all 48 trials verified, 65 ports calibrated before and after. Not a full Internet emulation with bandwidth, loss or jitter.

![Upload](results/four-client-wan/windows-49854357969-1/upload.svg)

![Download](results/four-client-wan/windows-49854357969-1/download.svg)

[Full report / 詳細](results/four-client-wan/windows-49854357969-1/README.md) · [Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49854357969)
<!-- four-client-latest:end -->

## Fixed competitor coverage

Every FTPDX release-performance review accounts for [WinSCP](https://winscp.net/eng/index.php), [FFFTP](https://github.com/ffftp/ffftp), and [FileZilla Client](https://filezilla-project.org/). Missing or unqualified results remain explicit; historical measurements from other runners are not substitutes. [Comparison policy and qualification status](docs/competitor-comparison.md).

### Latest qualification checkpoint

- [Qualified four-client WAN results](results/four-client-wan/README.md): 30 ms cohort automatically published. [10/50/100/200 ms additional matrix](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49867555328). [Direct-loopback engineering archive](results/four-client/README.md) retained separately.
- [WAN results and calibration evidence](results/wan/matrix-windows-49742457320-1/README.md): six qualified v1.8.1 conditions through 200 ms (30 ms is a [separate cohort](results/wan/windows-49720386854-1/README.md)). At 200 ms, upload 3.77x and download 5.52x vs FFFTP within the same runner.


## FTPDX v1.9.0 — verified 30 ms WAN comparison

![Upload](results/wan/windows-49744823044-1/upload.svg)
![Download](results/wan/windows-49744823044-1/download.svg)

Same Windows runner, 525 files / 18 MB, 30 ms added TCP stream delay: FTPDX vs FFFTP upload 36.002 vs 85.898 s (2.39x); download 17.652 vs 63.268 s (3.58x). All 20 scored trials verified. WinSCP and FileZilla not yet qualified. [Trials, calibration and evidence](results/wan/windows-49744823044-1/README.md). Earlier version WAN results use a different runner.

## WAN v0.5 — verified Windows 30 ms added TCP stream delay

[Verified graphs and report](results/wan/windows-49720386854-1/README.md) · [Actions evidence](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49720386854)

![WAN upload](results/wan/windows-49720386854-1/upload.svg)

![WAN download](results/wan/windows-49720386854-1/download.svg)

FTPDX v1.8.1 versus FFFTP, same Windows runner, 525 files / 18 MB, five repetitions per client and direction, 20/20 verified scored trials. Upload 36.937 vs 87.038 s (2.36x); download 18.869 vs 64.408 s (3.41x). Calibrated Toxiproxy TCP stream delay, not packet RTT, actual Internet performance or a universal ranking. Retain direct-loopback results favoring FFFTP on upload. [Additional direct-loopback repeat](results/gui/windows-49720386808-1/README.md) · [Upload optimization research](docs/upload-performance-next.md)

## Local engineering diagnostics (not headline comparisons)

[Four clients, direct loopback](results/four-client/windows-49759601032-1/README.md) · [525/5,000/10,000 files](results/scaled/windows-49747063784-1/README.md) · [Version comparison](results/version-ab/README.md) · [Earlier GUI comparisons](results/gui/README.md). All original results, including unfavorable ones, are retained.

## Resources

- [WAN v0.5 method and calibration](docs/wan-v0.5.md)
- [WAN GUI results](results/wan/README.md)
- [v0.6 reliability calibration](docs/reliability-v0.6.md)

- [GUI validation status / GUI検証結果](results/gui-validation/README.md)

- [Benchmark methodology](docs/methodology.md)
- [Reproduction guide](docs/reproduction.md)
- [Synthetic datasets](datasets/cases.json)
- [Engineering pilot](docs/engineering-pilot.md)
- [Automation status and scope](docs/automation-status.md)
- [Results and evidence requirements](results/README.md)
- [GitHub Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions)
- [Published evidence releases](https://github.com/salessystem-inc/ftpdx-benchmark/releases)

## Official comparison policy

Actual desktop GUI vs actual desktop GUI, source-built, same OS and same GitHub-hosted runner. CLI vs CLI is deferred until the public FTPDX CLI exists. Core adapter vs CLI measurements are historical engineering diagnostics and excluded from product comparisons and marketing.

- [Strict GUI benchmark method](docs/gui-benchmark.md)
- [Windows source-built GUI transfer benchmark workflow](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/gui-source-windows.yml): first validate GUI upload/download and full SHA-256 equality, then perform five scored repetitions per product/direction only if GUI terminal markers are confirmed. Release publishing is gated on eligible scored results.
- [Linux GUI source build workflow](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/gui-source-linux.yml): builds FTPDX and FileZilla from public source, then verifies application launch. GUI transfer validation remains separate.
- [Results](results/README.md): the first Windows GUI comparison is published. Other cohorts remain pending. Failed setup/automation is not product failure.

## Local tools

Python 3.10+ (standard library only).

```sh
python -m unittest discover -s tests -v
python tools/dataset.py generate A work/source
python tools/dataset.py manifest work/source work/source.json
python tools/summarize.py results/runs.csv
```

All scored attempts must be disclosed, including unsuccessful and unfavorable results. A client must never be declared faster on the basis of simulated or missing measurements.
