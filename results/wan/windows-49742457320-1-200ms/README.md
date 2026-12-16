# WAN v0.5 GUI comparison / WAN再現GUI比較

**Added TCP stream latency: 200 ms — application echo calibrated, not packet RTT**

TCP接続確立やパケット損失を再現するものではありません。

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49742457320

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 145.071 | 144.984 | 146.986 |
| FTPDX | download | 5/5 | 72.927 | 72.517 | 73.015 |
| FFFTP | upload | 5/5 | 547.263 | 547.189 | 547.389 |
| FFFTP | download | 5/5 | 402.824 | 402.690 | 402.856 |

## Preflight / 事前検証

- FTPDX upload: verified_gui; 
- FFFTP upload: verified_gui; 
- FTPDX download: verified_gui; 
- FFFTP download: verified_gui; 

## Environment and source provenance / 測定環境・ソース証跡

OS: Windows-2022Server-10.0.20348-SP0

Run: 49742457320

Harness commit: d5a429c72d4aa845334ba8297178cb3ade0ffeb8

Mode: factory defaults except explicit isolated FTP and binary transfer

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : 38345493C4ED09720804F6A0EF00BE91CF6BE38CEDEE18287CCF83CF8E7A95EC
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 436A8DAC79C2F01B93005E657EDC64A9536BE0B9CF99DAE6C7E391FEA72FBAED
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)

**ffftp-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**ftpdx-source.txt**

    14801340834c4c613c2d8e095e52c9e41c107231

**toxiproxy-binary.sha256.txt**

    E32F4CB58E62E844D4B5D47613525A5BDEEA15C39FA22C9F413C756275AC0BA8


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)

[Full Actions evidence](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49742457320)
