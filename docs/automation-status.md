# Automation status / 自動化状況

- [Engineering pilot](engineering-pilot.md): real transfer testing in a separate Linux loopback Core adapter / lftp CLI cohort. Evidence publication is implemented through GitHub prereleases.
- [Desktop launch preflight](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/gui-preflight.yml): checks actual FTPDX Windows/Linux desktop source build and visible windows for FileZilla, FFFTP and WinSCP where applicable. FFFTP uses upstream v5.8 ZIP; FileZilla and WinSCP use distribution/package-manager binaries (not source builds). Package versions are discovered during preflight, not yet frozen for scored runs. Window existence is not transfer success. No GUI performance claims until automated transfer, completion detection and file integrity are proven.
- Remaining for formal desktop comparison: reproducible product acquisition/build, GUI connection and selection automation, transfer terminal-state detection, controlled timing and file verification, actual concurrency/resource measurement, encrypted-protocol and WAN cohorts, complete scored repetitions, bilingual public report. No certification claim.

日本語：技術比較と完成品GUIの起動確認を別のActionsで実行します。GUIの転送性能比較は起動確認だけでは成立しません。ソースからビルドしていない製品はその旨を開示し、正式測定前にバージョンを固定します。
