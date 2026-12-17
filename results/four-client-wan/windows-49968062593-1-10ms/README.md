# WAN v0.5 GUI comparison / WAN再現GUI比較

**Added TCP stream latency: 10 ms — application echo calibrated, not packet RTT**

TCP接続確立やパケット損失を再現するものではありません。

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49968062593

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 22.417 | 22.037 | 22.488 |
| FTPDX | download | 5/5 | 10.330 | 10.184 | 10.625 |
| FFFTP | upload | 5/5 | 37.467 | 37.260 | 37.592 |
| FFFTP | download | 5/5 | 26.879 | 26.787 | 27.052 |
| WinSCP | upload | 5/5 | 45.151 | 44.881 | 45.351 |
| WinSCP | download | 5/5 | 35.314 | 35.150 | 35.382 |
| FileZilla | upload | 5/5 | 16.594 | 16.525 | 16.633 |
| FileZilla | download | 5/5 | 11.595 | 11.574 | 11.703 |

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

Run: 49968062593

Harness commit: 121968837baf9f95a00f0729fe92a3dcd8075976

Mode: fresh profiles; foreground native GUI; isolated FTP and binary

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : 6F3B9C94C1758A46A31F3733FE32818512A0DDE0E148FC3619706B68FC007045
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : FF5FE8947EFE3C76497DB523BF1938D85BDCB95070FC5608E37D4FCF93358552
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

Added stream-delay target 10 ms. Before/after application-echo medians 11.993/12.015 ms; all 65 ports qualified before and after. No live Internet, packet RTT, bandwidth, jitter or loss emulation claim. FTPDX/FFFTP source builds; WinSCP 6.7.2/FileZilla 3.72.1 signed distribution builds.
