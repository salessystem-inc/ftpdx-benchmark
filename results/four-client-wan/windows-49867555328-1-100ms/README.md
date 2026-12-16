# WAN v0.5 GUI comparison / WAN再現GUI比較

**Added TCP stream latency: 100 ms — application echo calibrated, not packet RTT**

TCP接続確立やパケット損失を再現するものではありません。

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49867555328

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 79.102 | 78.718 | 81.167 |
| FTPDX | download | 5/5 | 43.099 | 43.019 | 43.205 |
| FFFTP | upload | 5/5 | 280.713 | 280.451 | 281.020 |
| FFFTP | download | 5/5 | 205.591 | 205.437 | 205.738 |
| WinSCP | upload | 5/5 | 339.940 | 339.549 | 340.056 |
| WinSCP | download | 5/5 | 251.918 | 251.493 | 252.299 |
| FileZilla | upload | 5/5 | 113.414 | 113.236 | 113.529 |
| FileZilla | download | 5/5 | 74.055 | 73.997 | 74.122 |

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

Run: 49867555328

Harness commit: e95b5fd201ba54218306d94c3da7f11ff829bd6f

Mode: fresh profiles; foreground native GUI; isolated FTP and binary

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : 6F3B9C94C1758A46A31F3733FE32818512A0DDE0E148FC3619706B68FC007045
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 379014F2A13B1A95DA828CCEAB31197E9C4EA50184AF76F1C37A161A312CAF95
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

Added stream-delay target 100 ms. Before/after application-echo medians 101.636/101.421 ms; all 65 ports qualified before and after. No live Internet, packet RTT, bandwidth, jitter or loss emulation claim. FTPDX/FFFTP source builds; WinSCP 6.7.2/FileZilla 3.72.1 signed distribution builds.
