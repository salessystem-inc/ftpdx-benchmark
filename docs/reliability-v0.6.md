# v0.6 preparation — network reliability calibration / 安定性比較の準備

Separate from v0.5 speed ranking. No product reliability or reconnect measurement is claimed by fixture calibration alone.

| Condition | Calibration |
|---|---|
| Added packet RTT | 30 ms, private two-namespace NetEm link |
| Link rate | 10, 50, 100 Mbps in both directions; iperf3 measured TCP payload upload/download |
| Loss | 0.1%, 0.5%, 1% in one direction; 1,000 echo samples; publish observed loss and sample count |
| Delay variation | 15 ms ± 5 ms configured per direction; report measured RTT variation |
| Temporary pause | 3 and 10 seconds of 100% loss on client egress; record timestamped echo reply gap and post-pause recovery |

No external server, no host-wide packet impairment, no product transfer or credentials. The rate limit is not measured throughput; configured random loss is not measured loss; ping recovery is not product recovery. Qualification checks evidence collection, bidirectional throughput upper cap and restored connectivity, not exact equality for random packet loss.

[GitHub Actions calibration](https://github.com/salessystem-inc/ftpdx-benchmark/actions/workflows/reliability-calibration.yml).

Next product-level protocol: use actual source-built GUI clients only, identical isolated fixture and dataset, same OS/runner, separate baseline and fault scenarios. Record fault trigger and observed time, transfer progress, retries, reconnection/recovery time, success/timeout/user intervention, all original files and SHA-256 manifests. Never discard an unsuccessful product trial; distinguish a failed harness from a failed product. Test connection limits separately, including actual observed simultaneous connection counts. No official product stability ranking until the GUI action and fault-triggering evidence are validated.

日本語：v0.6は通信障害の校正を先行し、実測した帯域・損失・応答停止と製品側の復旧性能を混同しない。接続制限、GUI転送中の故障注入、自動再接続、完全性・成功率の比較は次の検証段階とする。
