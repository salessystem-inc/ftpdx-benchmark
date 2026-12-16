# Verified NetEm calibration / 通信遅延校正結果

This is measured ICMP RTT, **not FTP client throughput**. Two isolated Linux network namespaces on a single Ubuntu 24.04 GitHub-hosted runner; symmetric configured delay; eight ping samples per profile. Run completed successfully. The values below were independently checked against the downloaded original Actions artifact (ZIP CRC passed).

- [Actions run 49719124488](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49719124488)
- [Original evidence artifact 16961904444](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49719124488/artifacts/16961904444)
- [Measured data](calibration.json)
- Harness commit: 1bf84412a18cfccbf2dff2043633d74fe3c45154

| Added delay (ms) | Measured ICMP RTT avg (ms) | Qualification |
|---:|---:|---|
| 0 | 0.045 | Pass |
| 1 | 1.068 | Pass |
| 10 | 10.118 | Pass |
| 30 | 30.106 | Pass |
| 50 | 50.125 | Pass |
| 100 | 100.127 | Pass |
| 200 | 200.151 | Pass |

All seven calibration conditions passed. This establishes controllable packet delay on the Linux runner; it does not establish GUI transfer timings or Windows Toxiproxy calibration. No product rankings are derived from these measurements.

日本語：7条件の実測RTT校正に成功。Linux上のパケット遅延再現の証跡であり、FTP製品の速度比較ではありません。
