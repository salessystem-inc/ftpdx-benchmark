# Platform coverage / OS別比較の対象

Only real desktop GUI vs real desktop GUI qualifies. Comparisons are separate by OS, architecture, source-build cohort, dataset, protocol and runner. No pooled Windows/Linux/macOS ranking. Public source-build recipes are allowed only with full patch/build provenance; package-maintainer patches must be reviewed before scored comparison. No benchmark-only modifications to product transfer behavior.

| Product | Windows | macOS | Linux |
|---|---|---|---|
| FTPDX | Native source build and real GUI | Native source-build preflight | Native source build and real GUI |
| FFFTP | Pinned official source commit | N/A | N/A |
| FileZilla | MSYS2 pinned public recipe build preflight | MacPorts forced source build preflight | Ubuntu source package build |
| Cyberduck | Official Maven build preflight | Official Maven build preflight | N/A (CLI excluded) |
| WinSCP | Licensed C++Builder required; no source-built result yet | N/A | N/A |

The Windows FTPDX/FFFTP and Linux FTPDX/FileZilla scored workflows remain separate. Additional build preflights verify source acquisition, actual compilation and GUI launch. They do not provide transfer timings or qualify for official rankings. macOS GUI automation requires a usable desktop and authorized accessibility permissions; no permission bypass. All source builds must be validated before adding a product to the scored runner. Windows Cyberduck may require authorized access to cross-repository package registries; no credentials are added or requested by the workflow.

- [MacOS source-build preflight](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/gui-macos-source-preflight.yml)
- [Windows additional products source-build preflight](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/gui-windows-extra-source-preflight.yml)
- [Official GUI reports](../results/gui/README.md)

日本語：Windows・macOS・Linuxを別部門として測定する。追加製品は公開ソース・正規ビルド手順・GUI起動・実操作・完全性検証が成立してから本測定へ移行する。WinSCPは正規の専用コンパイラーが必要。CyberduckのLinux CLIやFTPDX CoreをGUI比較に混ぜない。公開されたパッケージレシピのパッチも記録し、性能に影響する改変をしていないことを本測定前に確認する。
