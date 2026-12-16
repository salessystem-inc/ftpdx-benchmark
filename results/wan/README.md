# WAN v0.5 / TCP stream latency comparisons

No qualified WAN GUI timing results yet. Results are published only after both calibration gates and all GUI integrity checks pass. Existing direct loopback results are separate.

- [Linux packet RTT calibration: all seven conditions passed](../calibration/linux-49719124488/README.md) (not product speeds)
- [Windows TCP stream GUI benchmark run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49719124485)
- [v1.8.1 direct-loopback GUI benchmark run](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49719124467)

通信遅延を校正済みのGUI実測値のみ公開します。Linux RTT校正は7条件で成功しましたが、WAN製品比較はまだ成立していません。

## First Windows 30 ms trial: calibration qualified, GUI comparison not qualified

Run [49719124485](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49719124485) passed all 65 ports both before and after the trial. The downloaded artifact [16962453726](https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/49719124485/artifacts/16962453726) was checked (ZIP CRC and both FTPDX manifests). Measured application echo added-delay medians across ports: before 31.5311 ms (range 31.0911–31.9045 ms), after 31.3563 ms (range 31.0089–31.7971 ms). These are **not packet RTT** measurements. FTPDX upload/download preflights both matched all 525 paths, sizes and SHA-256 hashes. FFFTP logged in but the harness started manipulating the GUI while initial remote listing was still in progress (captured remote path blank and transfer actions disabled); no scored trials. This is an automation-readiness issue, not a speed or stability verdict. The new harness waits for the actual remote path and enabled transfer action before timing. No official comparison bars are published for this run.
