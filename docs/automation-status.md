# Automation status / 自動化状況

Official comparison is GUI-only, source-built, same-runner. Core/CLI diagnostics are archived and excluded. See [strict GUI method](gui-benchmark.md).

- Previous actual desktop window launch checks succeeded for the four Windows products and two Linux products, using source-built FTPDX and competitor distribution binaries. These checks are **not** official transfer timings.
- [First Windows source-build attempt](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49626132681): FTPDX build succeeded; FFFTP v5.8 compilation failed with MSVC C2760/C3878 at common.h:1297. No speed test was run. The workflow now tries the upstream Windows 2022 environment and an explicitly logged compiler compatibility flag without modifying tracked competitor source.
- [Gated Windows GUI benchmark](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/gui-source-windows.yml): actual GUI controls and source-built executable only. Five scored runs per direction/client and release publication require successful preflight, complete SHA-256 match and observed terminal GUI state. No speed results if these gates fail.
- [Linux public-source builds](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/gui-source-linux.yml): FTPDX desktop and Ubuntu FileZilla source package. Launch preflight only; no formal Linux speed results until real GUI transfers are implemented and validated.
- WinSCP source compilation requires a legitimate C++Builder toolchain; Cyberduck source build remains pending. Do not substitute binaries or CLI in the formal source-built cohort.

日本語：Windowsでは初回FTPDXビルド成功、FFFTPはコンパイラー構文エラーにより未成立。公開ソース自体は変更せず公式CIに近い環境を再試行する。LinuxのFileZilla独自ビルドも別途検証中。正式なGUI比較は全条件成立後のみ掲載する。

## Subsequent verified progress

- [Current source-build and GUI validation report](../results/gui-validation/README.md)
- Windows: source build succeeded for both products; FFFTP real GUI transfer preflight verified both directions, FTPDX GUI selector automation corrected after preflight failure.
- Linux: both source builds and GUI launches succeeded. Actual GUI-transfer workflow is now registered separately with evidence-gated reports.
- HTML report and independent manifest validation are implemented; no GUI speed ranking without all eligibility conditions.
