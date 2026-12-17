# FTPDX v2.1.0 — loopback engineering diagnostics

# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/50019624320

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 5.910 | 5.873 | 5.988 |
| FTPDX | download | 5/5 | 4.709 | 4.329 | 5.960 |
| FFFTP | upload | 5/5 | 6.885 | 6.775 | 6.908 |
| FFFTP | download | 5/5 | 5.579 | 5.358 | 5.690 |
| WinSCP | upload | 5/5 | 3.961 | 3.837 | 4.038 |
| WinSCP | download | 5/5 | 4.155 | 4.091 | 4.247 |
| FileZilla | upload | 5/5 | 3.601 | 3.576 | 3.683 |
| FileZilla | download | 5/5 | 3.611 | 3.601 | 3.663 |

## Preflight / 事前検証

- FTPDX upload: verified_gui; 
- FFFTP upload: verified_gui; 
- WinSCP upload: verified_gui; 
- FileZilla upload: verified_gui; 
- FTPDX download: verified_gui; 
- FFFTP download: verified_gui; 
- WinSCP download: verified_gui; 
- FileZilla download: verified_gui; 

## Environment and source provenance / 測定環境・ソース証跡

OS: Windows-2022Server-10.0.20348-SP0

Run: 50019624320

Harness commit: 8c5bb68b49ef009af6fa679b2fe8ace7de7b9b13

Mode: fresh profiles; foreground native GUI; isolated FTP and binary

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : 9370F53366729455345DD45A08CBEEF1E84A440A977502AF5748251562D89565
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : C13ECD5D5E309F352D7912E7335C00D7D0313DCE3013AAA889818B37F6DBDF41
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)

**ffftp-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**ftpdx-source.txt**

    4af96c62939cfda75f2d6c757770b18065d61703

**harness-source.txt**

    b313d7819cc9ac3777c935c4d88d002867582186


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)

Direct loopback diagnostic; not an Internet speed ranking.
