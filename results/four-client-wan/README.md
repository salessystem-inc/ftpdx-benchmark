# Qualified four-client WAN latency cohorts / 4製品WAN比較

525 files / 18 MB; Windows; five scored trials per product/direction. Each row is a separate same-runner cohort. TCP stream delay, not packet RTT or live Internet. No pooling, interpolation, or selection of the fastest repeat.

各行は独立した同一Runner比較。短いほど高速。未成立・未公開の条件は数値を表示しません。

**Qualified profiles / 成立済み条件: 1/5**

| Target | Qualified cohorts |
|---:|---:|
| 10 ms | Not published / 未公開 |
| 30 ms | 1 |
| 50 ms | Not published / 未公開 |
| 100 ms | Not published / 未公開 |
| 200 ms | Not published / 未公開 |

## Upload median seconds / 中央値（秒）

| Target | Cohort | FTPDX | FileZilla Client | FFFTP | WinSCP |
|---:|---|---:|---:|---:|---:|
| 30 ms | [windows-49854357969-1](windows-49854357969-1/README.md) | 37.997 | 37.922 | 90.830 | 111.407 |

## Download median seconds / 中央値（秒）

| Target | Cohort | FTPDX | FileZilla Client | FFFTP | WinSCP |
|---:|---|---:|---:|---:|---:|
| 30 ms | [windows-49854357969-1](windows-49854357969-1/README.md) | 18.951 | 25.326 | 66.085 | 81.824 |

## Reports and charts / 詳細・グラフ

- 30 ms — [windows-49854357969-1](windows-49854357969-1/README.md) · [Upload](windows-49854357969-1/upload.svg) · [Download](windows-49854357969-1/download.svg)

[Measurement policy and failed attempts](../../docs/four-client-wan.md) · [Direct-loopback engineering archive](../four-client/README.md)
