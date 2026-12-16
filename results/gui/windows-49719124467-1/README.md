# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49719124467

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 7.842 | 7.762 | 7.980 |
| FTPDX | download | 5/5 | 4.210 | 3.990 | 4.707 |
| FFFTP | upload | 5/5 | 6.967 | 6.942 | 7.008 |
| FFFTP | download | 5/5 | 5.316 | 5.187 | 5.331 |

## Preflight / 事前検証

- FTPDX upload: verified_gui; 
- FFFTP upload: verified_gui; 
- FTPDX download: verified_gui; 
- FFFTP download: verified_gui; 

## Environment and source provenance / 測定環境・ソース証跡

OS: Windows-2022Server-10.0.20348-SP0

Run: 49719124467

Harness commit: 1bf84412a18cfccbf2dff2043633d74fe3c45154

Mode: factory defaults except explicit isolated FTP and binary transfer

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : 38345493C4ED09720804F6A0EF00BE91CF6BE38CEDEE18287CCF83CF8E7A95EC
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : CA04F05653C1B238069CBF36A3DB5D9AD3E9C89FE78C1B6B4DEC1A3DE4E29CE0
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)

**ffftp-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**ftpdx-source.txt**

    14801340834c4c613c2d8e095e52c9e41c107231


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)
