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

