<!-- v2739-history-entry:start -->
# Latest results / 最新結果 — FTPDX v2.7.39

[Qualified v2.7.39 WAN GUI results / 最新の検証済み結果](../results/v2739/README.md) · [English overview](../README.md) · [日本語](../README.ja.md)

**The material below is older measurement and technical history.** References to “latest”, “qualified” or “unqualified” describe those historical releases and dates, not the current v2.7.39 publication. [Original document at the preserved historical commit](https://github.com/salessystem-inc/ftpdx-benchmark/blob/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/docs/competitor-comparison.md).

**以下は旧版の測定履歴・技術履歴です。** 本文中の「最新」「成立」「未成立」等は過去時点の記録であり、現在のv2.7.39の公開状況を示すものではありません。旧数値・原本リンクは履歴として保持しています。

---
<!-- v2739-history-entry:end -->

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

## GUI login diagnosis — 2026-12-16

[Run 49749385520](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49749385520) passed exact version and Authenticode validation for both distributions, but none of the four GUI preflights reached authenticated FTP login. Downloaded [artifact 16976033450](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49749385520/artifacts/16976033450), SHA-256 `18a95ff2fddc24e535e2392c6b61d2ef96c1b354c6378407bf04fde7fe07147e` matched metadata and CRC passed. Screenshots and native control inventory identify the specific blockers: WinSCP's error dialog states that the explicitly specified winscp.ini does not exist; FileZilla's initial Welcome dialog overlays its disabled Insecure FTP connection dialog. FileZilla connected to the loopback socket but did not authenticate. No product speed or reliability conclusion.

Harness commit `4c70ab6db00094422b39f248664da8057f0663ff` creates the empty per-trial WinSCP INI before launch and handles enabled process-owned top-level native Win32 dialogs in order, checking the exact loopback host and test port before accepting the isolated fixture's plain FTP prompt. The signature gate remains unchanged. Workflow commit `f068f04e6b48f86dfc311da965a2e10222cfef97` triggers [corrected preflight run 49751910724](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49751910724). Live transfer and terminal-state qualification remain pending. No FTPDX product changes.

## Successful native GUI transfer preflight — 2026-12-16

[Run 49751910724](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49751910724) succeeded. WinSCP 6.7.2 and FileZilla 3.72.1 each transferred all 525 files (18 MB) in both directions through actual Windows GUI controls. Downloaded [artifact 16977411715](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49751910724/artifacts/16977411715), SHA-256 `5716b8bd12996f011e810fca8dd0bdd02264b7d338f5d9308bde971051cd25bb`, CRC and all four recorded full manifests verified. This is data-only preflight, no scored timings. Successful FileZilla snapshots show queue empty and Successful transfers (525); WinSCP returns to its Commander main window with both refresh buttons enabled. The new harness explicitly checks terminal GUI state rather than relying on a file match alone.

[First four-client Windows cohort, run 49757085090](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49757085090) launched with v1.9.0 and FFFTP source builds and signed pinned WinSCP/FileZilla distributions. Case A, 8 preflights and 40 scored trials planned, same runner, default concurrency, foreground GUI, full manifest verification. [Harness](../gui/windows_four_client.py), [workflow](../.github/workflows/gui-four-client.yml). The terminal-state predicates have not yet passed live timed qualification; WinSCP uses the foreground-idle observation, FileZilla exact queue-empty text, with full manifest equality required. Inspect evidence before any publication. The distribution/source provenance is mixed and separately identified, not an all-source-build result. No ranking until the complete gate passes. Existing [Case B result](../results/scaled/windows-49747063784-B-checkpoint/README.md) remains a three-build cohort; no substitutes for absent competitors.

## Publication checkpoint — 2026-12-16

Four-client run [49757085090](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49757085090) has entered actual GUI measurement after acquisition/build steps. No qualified four-client numbers yet. The separate [publication workflow](../.github/workflows/publish-four-client.yml) and [validator](../tools/publish_four_client.py) are now registered for this exact measurement revision. Publication requires the successful workflow, 48 unique raw/aggregate-matching trials, full path/size/SHA-256 equality, GUI terminal validation, exact source revisions and valid pinned distribution provenance. Regression fixtures are synthetic and do not represent product performance. The current workflow is pinned to the current harness SHA; future release runs need explicit revision updates. Actual publication remains untested until the measurement finishes. 

The fixed-v1.8.1 WAN matrix has six qualified latency conditions; 200 ms remains in progress. [100 ms evidence and all scored times](wan-v0.5-followup.md#verified-100-ms-cohort--2026-12-16). Case A/B published; 10,000-file Case E remains running. No FTPDX product changes.

## WinSCP terminal observation correction — 2026-12-16

The initial four-client run completed all eight exact manifests, but WinSCP's two GUI completion predicates failed; six other preflights passed. [Detailed current qualification checkpoint and evidence](../results/four-client/README.md). The corrected measurement [49759601032](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49759601032) is in progress. Production publication is pinned to its harness commit; the prior unsuccessful cohort correctly skipped publication. The integration test with real archived data and Git push passed. No official four-client timing ranking yet.

## Qualified four-client results and automatic homepage publication — 2026-12-16

[Measurement run 49759601032](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49759601032) and [publication run 49762804858](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49762804858) both succeeded. The automated commit [bd3f9238](https://github.com/salessystem-inc/ftpdx-benchmark/commit/bd3f9238a6cacc38bf743df7c0b270f5ec5fe9ee) published both root README charts and the [full report](../results/four-client/windows-49759601032-1/README.md). Both READMEs and both chart labels/values were read back from main.

| Product | Upload GUI median s | Download GUI median s | Upload path/size-ready median s (diagnostic) | Download path/size-ready median s (diagnostic) |
|---|---:|---:|---:|---:|
| FTPDX v1.9.0 | 8.033 | 4.853 | 6.024 | 3.049 |
| WinSCP 6.7.2 | 4.945 | 5.165 | 3.854 | 3.906 |
| FFFTP | 7.297 | 6.113 | 7.296 | 6.112 |
| FileZilla Client 3.72.1 | 4.333 | 4.251 | 3.761 | 3.639 |

Same Windows runner, 525 files, 18 MB, direct loopback FTP. All 8 preflights and 40 scored trials passed. Downloaded [original ZIP](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49759601032/artifacts/16980368785), verified SHA-256 `37954717c73c549896e75ff83e40fef58fa22b5cb229b592038da0954cbe0598`, ZIP CRC, all 48 full manifest records, raw/aggregate trial equality, and every group's median/min/max. No independently repeated transfer is claimed. The path/size-ready observation is diagnostic, not hash-completion timing. Paired median GUI-minus-ready gaps for FTPDX are 2.003/1.878 s, WinSCP 1.083/1.203 s, FileZilla 0.572/0.601 s, FFFTP approximately 0.001 s (upload/download). Do not subtract observer time to re-rank. In this cohort FTPDX is fourth on official upload and second on official download. FileZilla is first in both. Mixed source/distribution provenance and version pins are disclosed. Future observer optimization and WAN/large-file four-client tests should preserve this baseline.

The separate [10,000-file Case E](../results/scaled/windows-49747063784-1/E/README.md) also qualified and was automatically published in commit [350f922b](https://github.com/salessystem-inc/ftpdx-benchmark/commit/350f922b6c72d5e2bd37f3cce8ea28ca8c630cd7). FTPDX v1.9.0 upload 103.983 s versus v1.8.1 128.490 s and FFFTP 183.514 s; download 66.624 s versus 66.841 s and 113.750 s. Downloaded original artifact 16981946684: SHA-256 `bb53cbdde48680e9a4f43075bdd1acb2dab15ce77edc901e6bede0d4064f8e31`, CRC, all 36 full recorded manifests and all medians/ranges verified. This is a separate three-build cohort, not a four-client ranking.

日本語：4製品の正式比較とトップページ自動公開が成立。通常環境ではFileZillaが両方向で最速、FTPDXはUpload 4位・Download 2位。測定値は補正せず公開。10,000件の3ビルド比較も自動公開成功。今後はWinSCP・FileZillaを含むWAN・大量ファイル比較と測定側負荷の改善が課題。
