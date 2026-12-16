# WAN v0.5 GUI comparison / WAN再現GUI比較

**Added TCP stream latency: 30 ms — application echo calibrated, not packet RTT**

TCP接続確立やパケット損失を再現するものではありません。

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49854357969

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 37.997 | 37.530 | 38.266 |
| FTPDX | download | 5/5 | 18.951 | 18.877 | 19.373 |
| FFFTP | upload | 5/5 | 90.830 | 90.742 | 90.863 |
| FFFTP | download | 5/5 | 66.085 | 65.925 | 66.168 |
| WinSCP | upload | 5/5 | 111.407 | 111.199 | 111.580 |
| WinSCP | download | 5/5 | 81.824 | 81.663 | 81.986 |
| FileZilla | upload | 5/5 | 37.922 | 37.901 | 37.957 |
| FileZilla | download | 5/5 | 25.326 | 25.283 | 25.356 |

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

Run: 49854357969

Harness commit: 1de0e576747ac3cb4274bd4f6b82baaf51bd136b

Mode: fresh profiles; foreground native GUI; isolated FTP and binary

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : 6F3B9C94C1758A46A31F3733FE32818512A0DDE0E148FC3619706B68FC007045
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 10FD2BFFABD54A51E6B417C55CF371E4480FB635ABCBA8D74E1A74D7B4CA5CFF
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)

**ffftp-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**ftpdx-source.txt**

    738ec0486cdcc4f51aadb77df403e3a47b092de3


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)

## Calibration and limitations

Added stream-delay target 30 ms. Before/after application-echo medians 31.969/31.963 ms; all 65 ports qualified before and after. No live Internet, packet RTT, bandwidth, jitter or loss emulation claim. FTPDX/FFFTP source builds; WinSCP 6.7.2/FileZilla 3.72.1 signed distribution builds.
