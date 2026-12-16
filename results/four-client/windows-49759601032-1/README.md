# GUI benchmark / GUI性能比較

Validated / 検証成立

Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification.

同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。

Actions: https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49759601032

| Client | Direction | Verified/attempted | Median s | Min s | Max s |
|---|---|---:|---:|---:|---:|
| FTPDX | upload | 5/5 | 8.033 | 8.014 | 8.156 |
| FTPDX | download | 5/5 | 4.853 | 4.716 | 5.177 |
| FFFTP | upload | 5/5 | 7.297 | 7.296 | 7.642 |
| FFFTP | download | 5/5 | 6.113 | 6.096 | 6.151 |
| WinSCP | upload | 5/5 | 4.945 | 4.926 | 5.063 |
| WinSCP | download | 5/5 | 5.165 | 5.085 | 5.191 |
| FileZilla | upload | 5/5 | 4.333 | 4.242 | 4.366 |
| FileZilla | download | 5/5 | 4.251 | 4.228 | 4.363 |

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

Run: 49759601032

Harness commit: b313d7819cc9ac3777c935c4d88d002867582186

Mode: fresh profiles; foreground native GUI; isolated FTP and binary

The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.

**binaries.sha256.txt**

    Algorithm : SHA256
    Hash      : 6F3B9C94C1758A46A31F3733FE32818512A0DDE0E148FC3619706B68FC007045
    Path      : D:\a\ftpdx-benchmark\ftpdx-benchmark\upstream\bin\Release\net10.0-windows\FTPDX.exe
    
    Algorithm : SHA256
    Hash      : 5B071D510BC7CE9C83A5BE46E3328AC306237F0960C0E4C3F0C11CF4E00A5EDB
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

## Build provenance / 配布形態

FTPDX v1.9.0 and FFFTP: pinned source builds. WinSCP 6.7.2 and FileZilla 3.72.1: pinned Authenticode-valid distributions. Mixed provenance, separate from the source-only cohorts. WinSCP uses observed foreground idle and FileZilla uses queue-empty state, plus exact destination manifest verification. GUI observer costs differ between products. Full evidence: Actions artifact (retention applies).

- WinSCP: 6.7.2.0; SHA-256 `51311C0816EDDC972AD67C1F713A1CF208B8D8FEBF8EF92C3AE0F42B65F90F6C`; signer: CN=Martin Přikryl, O=Martin Přikryl, L=Praha, C=CZ, SERIALNUMBER=87331519, OID.2.5.4.15=Private Organization, OID.1.3.6.1.4.1.311.60.2.1.3=CZ
- FileZilla: 3, 72, 1, 0; SHA-256 `BB5BC155DA329683A1948EFDBB486DEAD294FFA2BDA87ED82AE36E03F978D436`; signer: CN=Tim Kosse, O=Tim Kosse, S=Nordrhein-Westfalen, C=DE
