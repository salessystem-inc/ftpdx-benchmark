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

## First observed fixture calibration — 2026-12-16

[Actions run 49720844798](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49720844798) completed successfully on Ubuntu 24.04. Harness commit: `193924a9811e92567b4b4ddada4d14fcb770f2f0`. The job log reports `Qualification: True`. Values below were transcribed from the completed job's calibration report; the artifact metadata and digest were confirmed, but the ZIP contents were not independently revalidated in this review.

| Configured cap (Mbps) | Observed TCP upload (Mbps) | Observed TCP download (Mbps) |
|---:|---:|---:|
| 10 | 9.395 | 9.436 |
| 50 | 46.688 | 46.966 |
| 100 | 92.870 | 93.319 |

| Configured one-way loss | Received / sent echoes | Observed echo loss |
|---:|---:|---:|
| 0.1% | 1000/1000 | 0.000% |
| 0.5% | 997/1000 | 0.300% |
| 1.0% | 989/1000 | 1.100% |

The configured 0.1% loss was not observed in this finite sample; the run does not establish exact loss reproduction at that profile. RTT variation: min 21.633 ms, mean 30.528 ms, max 38.782 ms, mdev 4.022 ms. Configured pauses of 3 and 10 seconds produced observed longest reply gaps of 3.319 and 10.385 seconds, respectively; post-pause echo replies 8/8.

- [Original calibration artifact (28 files)](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49720844798/artifacts/16964266367)
- Artifact SHA-256 as reported by Actions: `77ce36e747e74215140bd48332fc45053ee35e6409a760fb46a133865ffb915f`

These are isolated network fixture observations, **not product-level transfer, retry or reconnection results**. No GUI reliability ranking is established. Repeat low-loss calibration with additional samples before asserting the observed low-loss rate. v0.5 WAN GUI qualification remains a separate gate.

日本語：2026-12-16の校正ジョブは成功。帯域・ジッター・一時停止後の応答復帰を実測した。0.1%設定では1,000回中損失0件であり、低損失率の正確な再現を確認したわけではない。製品の速度・再接続性能としては公開しない。上記は完了済みActionsログからの転記で、ZIP内部の独立再検証は未実施。
