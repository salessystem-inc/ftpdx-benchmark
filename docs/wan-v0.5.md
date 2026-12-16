# Benchmark v0.5 / WAN環境再現

## Scope / 対象

The initial Windows cohort uses the actual source-built FTPDX v1.8.1 GUI and FFFTP pinned official commit on the same hosted runner. Toxiproxy v2.12.0 is a TCP-stream emulator, **not a packet-level WAN emulator**. Local control and all 64 configured passive data ports are proxied in both directions. The backend is 127.0.0.2; the public-facing fixture remains loopback-only at 127.0.0.1. No external FTP server or production data. Active FTP is disabled for both products in this cohort.

Profiles: 0, 1, 10, 30, 50, 100, 200 ms added bidirectional stream delay. At 1 ms the configured split is asymmetric (0/1 ms). Each port is calibrated with direct and proxied echo measurements before and after GUI trials. The 0 ms profile is a proxy baseline, not the original direct local benchmark. Echo median delta tolerance: 0 ms ±2 ms, 1 ms 0.5–2 ms, others ±max(3 ms, 20%). Failed calibration suppresses speed publication. FTP passive upload/download/list smoke checks are not scored. GUI comparisons require preflight and five verified runs per product/direction; 1,500-second per-trial timeout. All trial evidence is retained. Real packet RTT, packet retransmissions, TCP congestion, bandwidth and loss are not reproduced by this initial profile.

日本語：Windowsの完成品GUI同士を対象に、Toxiproxyで制御接続・全64パッシブポートの双方向ストリーム遅延を再現する。目標値を設定しただけでは測定成立とせず、事前・事後校正とFTPデータ経路の疎通を必須とする。1ms条件は非対称設定。0msはプロキシ経由の基準で、従来の直接ループバックとは別。パケットRTT・再送・帯域制限・損失は未再現。各条件は別runnerで実行され得るため、OS・runnerごとの比較のみ正式扱いとする。

[Windows workflow](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/wan-windows.yml)

The initial push dispatches the 30 ms profile. Other profiles are selectable in workflow_dispatch. The Windows runner must actually support the two distinct loopback bindings and calibrated timing; failure is a fixture failure, not client performance. Linux packet-level calibration is separate. macOS/WinDivert and other GUI products are not yet validated.

## Linux packet calibration

[NetEm workflow](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/wan-linux-calibration.yml): two isolated namespaces, symmetric delay and measured ICMP RTT for all seven profiles. Calibration only; no GUI transfer speed results. No global runner interface modifications. Windows reports use the separate [WAN results index](../results/wan/README.md).
## Linux GUI packet-delay cohort

The new [Linux NetEm GUI workflow](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/wan-linux-gui.yml) builds FTPDX v1.8.1 and FileZilla, then runs actual GUI clients as the runner user in a dedicated client network namespace. The FTP fixture is bound only inside a separate server namespace at 192.0.2.2. Both directions traverse a private veth with symmetric delay; no default routes or host qdisc changes. ICMP calibration before and after, route evidence, passive-only FTP and full GUI/SHA-256 eligibility are mandatory. This cohort is separate from Windows TCP stream emulation. Initial run is 30 ms; other profiles are selectable. Implementation is not a verified product result until Actions passes.
