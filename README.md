# FTPDX Benchmark

[日本語](README.ja.md) | English

An open, reproducible FTP client comparison project commissioned by the FTPDX developer and designed with AI assistance. This is not independent certification or an endorsement by OpenAI.

## Resources

- [Bilingual benchmark methodology](docs/methodology.md)
- [Reproduction guide](docs/reproduction.md)
- [Synthetic datasets](datasets/cases.json)
- [Results and evidence requirements](results/README.md)
- [Tool checks](https://github.com/salessystem-inc/ftpdx-benchmark/actions)

## Quick start

Requires Python 3.10+ (standard library only).

```sh
python -m unittest discover -s tests -v
python tools/dataset.py generate A work/source
python tools/dataset.py manifest work/source work/source.json
python tools/summarize.py results/runs.csv
```

## Scope and status

No cross-product timing results have been collected yet. The initial implementation provides deterministic synthetic fixtures, external manual GUI or CLI timing, file verification and CSV aggregation. GUI automation, a provisioned test server and automated product builds are not included yet. CI checks the tools, not the FTP client performance. An empty result list is intentional.

Windows cohort: FTPDX, FileZilla, WinSCP and FFFTP. Cyberduck and lftp are planned for separate supported-platform cohorts. Actual versions, binary hashes, exact settings and execution environment must be fixed before collecting scored results.

All scored attempts must be disclosed, including unsuccessful and unfavorable results. A client must never be declared faster on the basis of simulated or missing measurements.
