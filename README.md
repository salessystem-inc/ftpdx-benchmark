# FTPDX Benchmark

[日本語](README.ja.md) | English

An open, reproducible comparison project commissioned by the FTPDX developer and designed with AI assistance. Not independent certification or an endorsement by OpenAI.

<!-- four-client-latest:start -->
## Latest four-client speed comparison — Windows

FTPDX v1.9.0, WinSCP 6.7.2, FFFTP (pinned source), and FileZilla Client 3.72.1. Same Windows runner, 525 files / 18 MB, direct loopback FTP. Median of five per client/direction; shorter is better. All 8 preflights and 40 scored trials verified.

![Upload — four clients](results/four-client/windows-49759601032-1/upload.svg)

![Download — four clients](results/four-client/windows-49759601032-1/download.svg)

FTPDX/FFFTP are source builds; WinSCP/FileZilla Client are signature-validated distribution builds. Not a claim about Internet speeds or all conditions.

[Full results and evidence](results/four-client/windows-49759601032-1/README.md) · [Actions measurement](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49759601032)
<!-- four-client-latest:end -->

## Fixed competitor coverage

Every FTPDX release-performance review accounts for [WinSCP](https://winscp.net/eng/index.php), [FFFTP](https://github.com/ffftp/ffftp), and [FileZilla Client](https://filezilla-project.org/). Missing or unqualified results remain explicit; historical measurements from other runners are not substitutes. [Comparison policy and qualification status](docs/competitor-comparison.md).

### Latest qualification checkpoint

- [Four-client comparison and qualification status](results/four-client/README.md): qualified Upload/Download charts are automatically featured at the top of this page.
- [WAN results and calibration evidence](docs/wan-v0.5-followup.md): six qualified conditions through 100 ms for the fixed v1.8.1 cohort. At 100 ms, upload 3.26x and download 4.68x vs FFFTP within the same runner. 200 ms running.


## v1.9.0 — Case B, 5,000-file verified comparison

![Upload](results/scaled/windows-49747063784-B-checkpoint/upload.svg)
![Download](results/scaled/windows-49747063784-B-checkpoint/download.svg)

Same Windows runner, 5,000 files / 180 MB: v1.9.0 vs FFFTP upload 60.632 vs 72.122 s; download 31.531 vs 59.618 s. Upload 18.7% shorter than v1.8.1. 30/30 scored verified. WinSCP/FileZilla not measured in this cohort. [Trials, observation costs and evidence](results/scaled/windows-49747063784-B-checkpoint/README.md).

## v1.9.0 — Case A direct-loopback three-build comparison

![Upload](results/scaled/windows-49747063784-A-checkpoint/upload.svg)
![Download](results/scaled/windows-49747063784-A-checkpoint/download.svg)

Same runner, 525 files: v1.9.0 vs FFFTP upload 7.361 vs 7.539 s, download 4.770 vs 6.525 s. 30/30 scored verified. WinSCP/FileZilla not measured. [Detailed results and GUI observer diagnostics](results/scaled/windows-49747063784-A-checkpoint/README.md).

## FTPDX v1.9.0 — verified 30 ms WAN comparison

![Upload](results/wan/windows-49744823044-1/upload.svg)
![Download](results/wan/windows-49744823044-1/download.svg)

Same Windows runner, 525 files / 18 MB, 30 ms added TCP stream delay: FTPDX vs FFFTP upload 36.002 vs 85.898 s (2.39x); download 17.652 vs 63.268 s (3.58x). All 20 scored trials verified. WinSCP and FileZilla not yet qualified. [Trials, calibration and evidence](results/wan/windows-49744823044-1/README.md). Earlier version WAN results use a different runner.

## FTPDX v1.9.0 — verified same-runner version comparison

![FTPDX v1.8.1 vs v1.9.0](results/version-ab/v190.svg)

Direct loopback FTP, same Windows runner, 525 files / 18 MB, five trials per version and direction: upload 10.718 to 8.819 s (17.7% shorter); download 5.270 to 5.341 s (1.3% longer; repeat needed). 20/20 scored trials verified. [Full results, trials and evidence](results/version-ab/README.md). No cross-run claim against historical FFFTP results.

## WAN v0.5 — verified Windows 30 ms added TCP stream delay

[Verified graphs and report](results/wan/windows-49720386854-1/README.md) · [Actions evidence](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49720386854)

![WAN upload](results/wan/windows-49720386854-1/upload.svg)

![WAN download](results/wan/windows-49720386854-1/download.svg)

FTPDX v1.8.1 versus FFFTP, same Windows runner, 525 files / 18 MB, five repetitions per client and direction, 20/20 verified scored trials. Upload 36.937 vs 87.038 s (2.36x); download 18.869 vs 64.408 s (3.41x). Calibrated Toxiproxy TCP stream delay, not packet RTT, actual Internet performance or a universal ranking. Retain direct-loopback results favoring FFFTP on upload. [Additional direct-loopback repeat](results/gui/windows-49720386808-1/README.md) · [Upload optimization research](docs/upload-performance-next.md)

## Latest verified GUI comparison — Windows, FTPDX v1.8.1

[Full report](results/gui/windows-49719124467-1/README.md) · [Original Actions evidence](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49719124467)

![Upload median](results/gui/windows-49719124467-1/upload.svg)

![Download median](results/gui/windows-49719124467-1/download.svg)

20/20 scored trials verified. FFFTP was faster on upload (6.967 vs 7.842 s); FTPDX was faster on download (4.210 vs 5.316 s). Separate runners were used for the earlier v1.7.11 and v1.8.1 comparisons; cross-run differences are not a controlled version comparison.

## First verified GUI comparison — Windows

[Read the full measured report and charts](results/gui/windows-49632399840-1/README.md) · [Evidence release](https://github.com/salessystem-inc/ftpdx-benchmark/releases/tag/gui-windows-49632399840-1)

![Windows upload median and range](results/gui/windows-49632399840-1/upload.svg)

![Windows download median and range](results/gui/windows-49632399840-1/download.svg)

Both source-built desktop GUIs completed all 20 scored trials with exact 525-file SHA-256 equality. In this loopback FTP cohort FFFTP was faster in both directions. These are factory-default GUI workflow timings (including ordinary confirmation), not a universal speed ranking. Other OS and product cohorts remain pending.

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
