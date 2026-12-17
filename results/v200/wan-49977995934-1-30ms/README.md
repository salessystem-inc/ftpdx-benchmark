# FTPDX v2.0.0 — 30 ms WAN validation

# WAN v0.5 GUI comparison / WAN再現GUI比較

**Added TCP stream latency: 30 ms — application echo calibrated, not packet RTT**

TCP接続確立やパケット損失を再現するものではありません。

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49977995934

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 32.527 | 32.318 | 32.836 |
| FTPDX | download | 5/5 | 18.678 | 18.580 | 18.748 |
| FFFTP | upload | 5/5 | 91.042 | 90.998 | 91.298 |
| FFFTP | download | 5/5 | 66.119 | 65.976 | 66.203 |
| WinSCP | upload | 5/5 | 111.821 | 111.556 | 112.314 |
| WinSCP | download | 5/5 | 81.807 | 81.717 | 81.858 |
| FileZilla | upload | 5/5 | 37.947 | 37.875 | 37.996 |
| FileZilla | download | 5/5 | 25.310 | 25.256 | 25.376 |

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

Run: 49977995934

Harness commit: 44417e37925ea78a2ce6eeae527ce0b0e0c2853e

Mode: fresh profiles; foreground native GUI; isolated FTP and binary

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : BE8274389311E6C3BB86FFEEB981265625F96D872584B8975F1605675CAEB12D
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 951BFB3EEE50957739CC608FDD95ED7D4EB8AF59754ECA65E2DC774D1B5C6A15
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)

**ffftp-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**ftpdx-source.txt**

    7ce605882ce3a1cd97fe8bd6df0d65506484392a

**harness-source.txt**

    1de0e576747ac3cb4274bd4f6b82baaf51bd136b


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)

Actual calibrated added delay median before/after 31.976/31.971 ms. Separate release cohort.
