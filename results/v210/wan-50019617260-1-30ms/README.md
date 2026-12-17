# FTPDX v2.1.0 — 30 ms WAN validation

# WAN v0.5 GUI comparison / WAN再現GUI比較

**Added TCP stream latency: 30 ms — application echo calibrated, not packet RTT**

TCP接続確立やパケット損失を再現するものではありません。

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/50019617260

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 31.507 | 31.033 | 31.746 |
| FTPDX | download | 5/5 | 19.064 | 18.826 | 19.093 |
| FFFTP | upload | 5/5 | 91.100 | 90.922 | 91.833 |
| FFFTP | download | 5/5 | 66.261 | 66.036 | 66.473 |
| WinSCP | upload | 5/5 | 111.647 | 111.437 | 112.496 |
| WinSCP | download | 5/5 | 81.926 | 81.693 | 82.657 |
| FileZilla | upload | 5/5 | 37.929 | 37.919 | 38.011 |
| FileZilla | download | 5/5 | 25.396 | 25.317 | 25.417 |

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

Run: 50019617260

Harness commit: 2b92506bbfe5e53709cc25ee8518928fea34de96

Mode: fresh profiles; foreground native GUI; isolated FTP and binary

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : 9370F53366729455345DD45A08CBEEF1E84A440A977502AF5748251562D89565
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 7FECEA312DDAD3705B1ABEDD091435F659780397459CAC7EC510B126571915D2
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream-ffftp\Release\x64\ffftp.exe

**ffftp-compiler-mode.txt**

    /permissive (FFFTP compatibility retry)

**ffftp-source.txt**

    c0347d1d6cdeccc4a58d7b0600488a456bacb4d3

**ftpdx-source.txt**

    4af96c62939cfda75f2d6c757770b18065d61703

**harness-source.txt**

    1de0e576747ac3cb4274bd4f6b82baaf51bd136b


Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests.

## Comparison charts / 比較グラフ

![Upload median and range](upload.svg)

![Download median and range](download.svg)

Actual calibrated added delay median before/after 31.980/31.951 ms. Separate release cohort.
