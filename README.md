# FTPDX Benchmark

[日本語](README.ja.md) | English

An open, reproducible comparison project commissioned by the FTPDX developer and designed with AI assistance. Not independent certification or an endorsement by OpenAI.

## Resources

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
- [Results](results/README.md): no eligible official GUI results yet. Failed setup/automation is not product failure.

## Local tools

Python 3.10+ (standard library only).

```sh
python -m unittest discover -s tests -v
python tools/dataset.py generate A work/source
python tools/dataset.py manifest work/source work/source.json
python tools/summarize.py results/runs.csv
```

All scored attempts must be disclosed, including unsuccessful and unfavorable results. A client must never be declared faster on the basis of simulated or missing measurements.
