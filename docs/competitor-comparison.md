# Fixed competitor coverage / 固定比較対象

From 2026-12-16, every FTPDX release-performance review must account for all three requested competitors, not only the previous FTPDX version. A missing competitor is shown as not measured or not qualified, never silently omitted.

| Product | Source / official project | Windows | Linux | macOS |
|---|---|---|---|---|
| FTPDX | https://github.com/salessystem-inc/ftpdx | yes | yes | yes |
| WinSCP | https://winscp.net/eng/index.php | yes | not native | not native |
| FFFTP | https://github.com/ffftp/ffftp | yes | not native | not native |
| FileZilla Client | https://filezilla-project.org/ | yes | yes | yes |

## Comparison tracks

- Existing independent source-build results remain unchanged. WinSCP source build requires a legitimate supported Embarcadero toolchain; no substitute CLI or licensing workaround.
- New distribution-binary adapter preflight is a **separate** track, not a scored result. Pin WinSCP 6.7.2 and FileZilla 3.72.1 via the previously used Chocolatey acquisition path. Record actual version, executable SHA-256 and Authenticode signer/status; reject a missing/incorrect version or invalid signature. These are pinned comparator versions, not claims of newest releases. The package-manager acquisition is not an independent source build.
- To establish a four-product ranking, run all four actual desktop GUIs on the same Windows runner, same dataset, protocol, fresh destination, comparable disclosed settings, alternating order and five successful scored repeats per direction. Preserve all trials; exact manifest equality and validated visible GUI terminal state are mandatory. A separate distribution-based comparison must explicitly disclose the source-built vs distribution-build provenance and must not replace the original source-only track.
- Once both adapters are qualified, include them in direct and calibrated WAN cohorts and dataset A/B/E cohorts; rerun for each FTPDX release selected for testing. Do not compare CLI against GUI or treat a historical result from another runner as a current competitor result.
- Linux/macOS compare only native supported clients; WinSCP and FFFTP are not included there as native applications. Separate OS results.

## Execution checkpoint

- [New Windows WinSCP/FileZilla transfer adapter preflight, run 49748611134](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49748611134). The script uses actual GUI source selection and native transfer actions, private loopback FTP, and verifies full synthetic file manifests. It captures connected/selected/result GUI evidence. **No timing ranking or GUI terminal-state qualification yet**: WinSCP and FileZilla live automation has not been established. [Adapter](../gui/windows_competitor_preflight.py), [workflow](../.github/workflows/gui-competitor-preflight.yml).
- [Existing three-build scaled comparison](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49747063784): 525 and 5,000 file cohorts executing; 10,000 queued.
- [v1.9.0/FFFTP 30 ms](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49744823044): measuring.
- [Previously qualified source-built v1.8.1/FFFTP 30 ms](../results/wan/windows-49720386854-1/README.md), [v1.9.0 version A/B](../results/version-ab/README.md). Neither is a new four-product ranking.
- [Scaled-publication regression checks](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49747639192) passed; actual publication has not yet executed.

日本語：毎回の速度検証でWinSCP・FFFTP・FileZilla Clientを固定比較対象に含める。未成立の場合は未測定・検証不成立と明示する。独自ソースビルドと配布版の比較は区別し、同じRunnerで全対象の実GUI測定が成立するまで4製品ランキングは掲載しない。

## Preflight update (2026-12-16)

Run 49748611134 acquired both pinned executables. Authenticode status was Valid for both. WinSCP product version 6.7.2.0; FileZilla product version `3, 72, 1, 0`. The latter was rejected solely by the dot-only version gate before any transfers. The exact component normalization was corrected in commit 3a22ab9bc65295a7e5f23c766e36d657085edef0 without weakening signature or version checks. [Original provenance artifact](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49748611134/artifacts/16975471774). No competitor timing claim. [New v1.9.0/FFFTP qualified 30 ms results](../results/wan/windows-49744823044-1/README.md).
