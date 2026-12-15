# GUI benchmark gate / 正式GUI比較の条件

1. Build actual desktop executables from pinned public source. Record compiler, source commit and binary hashes. Do not replace GUI with a library/CLI.
2. Same runner, OS, FTP loopback fixture and dataset A. All products perform the same upload and download operations through visible GUI controls, with fresh destination. Binary transfer, no overwrites or pre-existing files. Default concurrency mode reported separately from fixed concurrency.
3. GUI automation preflight is not a scored run. Record screenshots, control actions and failures. A failed automation is not a client defect.
4. For the initial GUI data-ready metric: external monotonic timing from GUI transfer command to first polling observation of exact destination paths and sizes, followed by full SHA-256 verification and GUI terminal-state evidence. Data-ready timing is not the same as GUI-completion timing; do not combine. Polling resolution is recorded. No ranking without five verified scored runs per client/direction, successful preflight, and a validated common completion condition.
5. Record all attempts and do not substitute a release binary after a build failure. No guessed times, no extrapolation, no universal claim.

## Build provenance
- FTPDX: public v1.7.11, b909200b199aaf571b9f6c3cc36029317c54b458, .NET 10 desktop project.
- FFFTP: v5.8 failed on current MSVC. Pinned upstream post-v5.8 commit c0347d1d6cdeccc4a58d7b0600488a456bacb4d3 and submodules built with MSBuild x64 Release and explicitly disclosed /permissive compiler compatibility flag. No tracked source edits. Actual GUI upload and download preflight verified.
- FileZilla: Ubuntu 24.04 public source package 3.66.5-2build2 successfully built and launched on the same runner as FTPDX. Exact source and binary hashes recorded. Linux GUI cohort separate from Windows. Windows upstream source build not yet established.
- WinSCP: upstream README requires Embarcadero C++Builder 11 Professional (Community Edition lacks some required includes). Standard GitHub runner availability not established; source-built comparison blocked until legitimate toolchain is available. No license bypass.
- Cyberduck: separate macOS/Windows source build and GUI validation not yet implemented.

日本語：正式測定は同じ環境の完成品GUI同士で行い、ビルド失敗や操作失敗を製品の低性能と扱わない。FTPDXとFFFTPのWindowsビルド・GUI操作を先行し、FileZillaはLinuxの公開ソースパッケージからビルドする。配布済みバイナリの起動結果は正式測定と区別する。
