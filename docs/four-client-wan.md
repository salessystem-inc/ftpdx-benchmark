# Four-client WAN-emulated comparison / 4製品WAN再現比較

The direct-loopback four-client results are no longer the headline product comparison. They remain unchanged in the [engineering archive](../results/four-client/windows-49759601032-1/README.md), including results unfavorable to FTPDX. Local loopback is a valid zero-network-cost test, not representative of remote server transfers.

## First calibrated profile

[Four-client WAN measurement, run 49765388747](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49765388747)

- FTPDX v1.9.0, WinSCP 6.7.2, FFFTP pinned source, FileZilla Client 3.72.1. Same Windows runner, same isolated FTP server, same 525 files / 18 MB.
- Toxiproxy 2.12.0 applies 30 ms target added TCP stream delay, split across both directions. All clients use the same calibrated control listener and 64 passive-data listeners. Before/after application-echo calibration and actual passive FTP smoke test are mandatory.
- Fresh profiles and destinations, native GUI operations, default concurrency, explicit passive plain FTP and binary mode. Eight preflights and forty scored trials; full path/size/SHA-256 integrity and visible GUI completion gate retained.
- This is a latency-emulated WAN profile, **not a live Internet measurement or complete packet-level emulation**. It does not reproduce TCP handshake RTT, shared access-link bandwidth, jitter or packet loss. Do not generalize the ranking to all real-world Internet conditions.
- The workflow supports 10, 30, 50, 100 and 200 ms nonzero latency targets. Start at 30 ms, predeclared before results; extend to additional profiles regardless of the winner. Separate cohorts, no cross-runner timing ratios.
- For a broader Internet-like comparison, use an isolated packet-level shaping gateway with aggregate bidirectional link rates, calibrated RTT/jitter/loss, then validate with authorized remote-server tests. The current Windows GitHub-hosted fixture does not establish those conditions. No external server access or actual Internet transfer is claimed.

日本語：直接ループバック比較を主比較から取り下げ、既存の全結果を技術資料として保持する。まず全4製品を追加TCPストリーム遅延30msで同一条件測定する。これは通信遅延の再現であり、帯域制限・パケット損失・ジッター・TCP接続確立を含む実回線全体の再現ではない。測定成立時は条件を明記したグラフを公開し、結果がどの製品に有利でも同じ基準で扱う。複数条件と実回線検証は別途必要。


## Failed first cohort and relay correction — 2026-12-17 JST

The original [run 49765388747](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49765388747) failed qualification, with 7/8 native GUI preflights verified and zero scored trials. Both calibrations passed 65/65 ports, median measured added stream delay 31.1332/31.1464 ms. Downloaded [artifact 16986635194](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49765388747/artifacts/16986635194), SHA-256 `f8061a3c37fe0ad49948dd5db9a14778c7b50eabee1f820dae09de4f25e690d5`, ZIP CRC and all seven available full manifests verified. FileZilla upload server log shows 24 unique successful STOR records, timeouts/reconnections, and the captured GUI shows a target-already-exists prompt for a zero-byte file. That is a real stalled transfer, not a mere terminal-marker error. The exact origin of the stall is not yet established; do not infer FileZilla product failure or rank from this unqualified cohort.

[Revised run 49843357735](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49843357735) uses a separate [ordered half-close relay](../wan/halfclose_proxy.py) for all four products, with unchanged 30 ms target and calibrated 65 loopback endpoints. Buffered data is delivered before forwarding EOF; independent reverse-direction traffic remains alive. Bounded queues apply backpressure; no bandwidth profile is claimed. The hypothesis is that the old TCP relay's interaction with data-connection shutdown contributed to the stall; the new run must establish whether the correction works.

The [driver](../wan/run_windows_four_client_v2.py) adds an 80-file concurrent STOR probe using two sessions, explicit send-half close, EOF and final FTP success checks, exact file-content verification and passive-port validation, before any product trials. No automatic acceptance of FileZilla overwrite prompts or relaxation of full manifest/GUI terminal-state requirements. The [publication validator](../tools/publish_four_client_wan.py) independently checks the stress evidence as well as before/after latency calibration, raw/aggregate records and all 48 trials. [Relay regression tests](../tests/test_halfclose_proxy.py) cover both directions of half-close and concurrent multi-chunk payloads. This is a new emulation revision, not numerically interchangeable with the old Toxiproxy cohorts; it remains TCP-stream delay, not real Internet or packet-level emulation.

日本語：FileZilla Upload事前試行の転送停滞、0バイト残存、上書き確認を特定。通信終了処理の影響を切り分けるため、全4製品共通の順序保持・半閉じ対応リレーへ変更し、80件の並列送信校正を追加して再実行。根本原因と修正の実測効果はまだ確定していない。正式比較の結果は未成立。FTPDX本体の変更なし。
