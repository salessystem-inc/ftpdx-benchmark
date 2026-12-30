<!-- v2739-history-entry:start -->
# Latest results / 最新結果 — FTPDX v2.7.39

[Qualified v2.7.39 WAN GUI results / 最新の検証済み結果](../../results/v2739/README.md) · [English overview](../../README.md) · [日本語](../../README.ja.md)

**The material below is older measurement and technical history.** References to “latest”, “qualified” or “unqualified” describe those historical releases and dates, not the current v2.7.39 publication. [Original document at the preserved historical commit](https://github.com/salessystem-inc/ftpdx-benchmark/blob/a9eda2a8c6f6d3e1916c65beafc66ab9645c89c7/results/four-client-wan/README.md).

**以下は旧版の測定履歴・技術履歴です。** 本文中の「最新」「成立」「未成立」等は過去時点の記録であり、現在のv2.7.39の公開状況を示すものではありません。旧数値・原本リンクは履歴として保持しています。

---
<!-- v2739-history-entry:end -->

# Qualified four-client WAN latency cohorts / 4製品WAN比較

525 files / 18 MB; Windows; five scored trials per product/direction. Each row is a separate same-runner cohort. TCP stream delay, not packet RTT or live Internet. No pooling, interpolation, or selection of the fastest repeat.

各行は独立した同一Runner比較。短いほど高速。未成立・未公開の条件は数値を表示しません。

**Qualified profiles / 成立済み条件: 4/5**

| Target | Qualified cohorts |
|---:|---:|
| 10 ms | 1 |
| 30 ms | 1 |
| 50 ms | 1 |
| 100 ms | 1 |
| 200 ms | Not published / 未公開 |

## Upload median seconds / 中央値（秒）

| Target | Cohort | FTPDX | FileZilla Client | FFFTP | WinSCP |
|---:|---|---:|---:|---:|---:|
| 10 ms | [windows-49968062593-1-10ms](windows-49968062593-1-10ms/README.md) | 22.417 | 16.594 | 37.467 | 45.151 |
| 30 ms | [windows-49854357969-1](windows-49854357969-1/README.md) | 37.997 | 37.922 | 90.830 | 111.407 |
| 50 ms | [windows-49867555328-1-50ms](windows-49867555328-1-50ms/README.md) | 49.183 | 59.822 | 145.605 | 181.233 |
| 100 ms | [windows-49867555328-1-100ms](windows-49867555328-1-100ms/README.md) | 79.102 | 113.414 | 280.713 | 339.940 |

## Download median seconds / 中央値（秒）

| Target | Cohort | FTPDX | FileZilla Client | FFFTP | WinSCP |
|---:|---|---:|---:|---:|---:|
| 10 ms | [windows-49968062593-1-10ms](windows-49968062593-1-10ms/README.md) | 10.330 | 11.595 | 26.879 | 35.314 |
| 30 ms | [windows-49854357969-1](windows-49854357969-1/README.md) | 18.951 | 25.326 | 66.085 | 81.824 |
| 50 ms | [windows-49867555328-1-50ms](windows-49867555328-1-50ms/README.md) | 26.553 | 39.578 | 106.427 | 130.720 |
| 100 ms | [windows-49867555328-1-100ms](windows-49867555328-1-100ms/README.md) | 43.099 | 74.055 | 205.591 | 251.918 |

## Reports and charts / 詳細・グラフ

- 10 ms — [windows-49968062593-1-10ms](windows-49968062593-1-10ms/README.md) · [Upload](windows-49968062593-1-10ms/upload.svg) · [Download](windows-49968062593-1-10ms/download.svg)
- 30 ms — [windows-49854357969-1](windows-49854357969-1/README.md) · [Upload](windows-49854357969-1/upload.svg) · [Download](windows-49854357969-1/download.svg)
- 50 ms — [windows-49867555328-1-50ms](windows-49867555328-1-50ms/README.md) · [Upload](windows-49867555328-1-50ms/upload.svg) · [Download](windows-49867555328-1-50ms/download.svg)
- 100 ms — [windows-49867555328-1-100ms](windows-49867555328-1-100ms/README.md) · [Upload](windows-49867555328-1-100ms/upload.svg) · [Download](windows-49867555328-1-100ms/download.svg)

[Measurement policy and failed attempts](../../docs/four-client-wan.md) · [Direct-loopback engineering archive](../four-client/README.md)
