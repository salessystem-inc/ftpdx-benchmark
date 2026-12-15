# FTPDX Benchmark

[日本語](README.ja.md) | English

An open, reproducible comparison project commissioned by the FTPDX developer and designed with AI assistance. Not independent certification or an endorsement by OpenAI.

## Resources

- [Benchmark methodology](docs/methodology.md)
- [Reproduction guide](docs/reproduction.md)
- [Synthetic datasets](datasets/cases.json)
- [Engineering pilot](docs/engineering-pilot.md)
- [Automation status and scope](docs/automation-status.md)
- [Results and evidence requirements](results/README.md)
- [GitHub Actions](https://github.com/salessystem-inc/ftpdx-benchmark/actions)
- [Published evidence releases](https://github.com/salessystem-inc/ftpdx-benchmark/releases)

## Automated work

The engineering pilot builds the pinned FTPDX Core source, acquires lftp, starts a temporary loopback-only FTP fixture, measures transfers, checks every file and generates a bilingual evidence report. It is an engineering comparison of a Core adapter and a CLI, not a desktop product ranking. The separate desktop preflight builds FTPDX's actual GUI and tests window launch for the supported competitor packages. A launched window is not proof of successful transfer.

The official desktop benchmark has not yet been completed. Check the Actions logs and releases for actual execution outcomes, rather than assuming the workflows succeeded. GUI transfer automation, encrypted protocol and WAN cohorts remain to be validated. No invented timing results or universal speed claims.

## Local tools

Python 3.10+ (standard library only).

```sh
python -m unittest discover -s tests -v
python tools/dataset.py generate A work/source
python tools/dataset.py manifest work/source work/source.json
python tools/summarize.py results/runs.csv
```

All scored attempts must be disclosed, including unsuccessful and unfavorable results. A client must never be declared faster on the basis of simulated or missing measurements.
