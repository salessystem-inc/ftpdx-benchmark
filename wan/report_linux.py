"""Publish a separate Linux packet-delay cohort only if calibrated and verified."""
import json
import sys
from pathlib import Path
from packet_calibration import passes,PROFILES
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from gui_report import report
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def main(root):
    try:
        env=read(root/"environment.json")
        target=env["target_added_latency_ms"]
        assert target in PROFILES and env["network_profile"]=="Linux NetEm packet delay"
        for stage in ("before","after"):
            r=read(root/f"calibration-{stage}.json")
            assert r["qualified"] is True and r["target_added_ms"]==target
            assert passes(target,r["baseline"],r["measured"])
        assert "dev va0" in (root/"client-route.txt").read_text()
        assert "dev vb0" in (root/"server-route.txt").read_text()
        for r in read(root/"results.json"):
            log=(root/r["run_id"]/"server.log").read_text(errors="replace")
            assert "192.0.2.1:" in log and "logged in" in log
        assert report(root,["FTPDX","FileZilla"])
    except (AssertionError,KeyError,TypeError,ValueError,OSError):
        (root/"eligibility.json").write_text('{"eligible":false}',encoding="utf-8")
        for n in ("upload.svg","download.svg","index.html","summary.json"):
            (root/n).unlink(missing_ok=True)
        (root/"REPORT.md").write_text("# Linux NetEm GUI / Not qualified\n\nPacket calibration or GUI integrity did not pass. No comparison speeds published.\n",encoding="utf-8")
        print("Linux NetEm GUI comparison not qualified")
        return 1
    label=f"Linux NetEm packet delay: {target} ms added round-trip delay; measured ICMP calibration before and after"
    for n in ("REPORT.md","index.html"):
        p=root/n
        t=p.read_text(encoding="utf-8").replace("loopback FTP","isolated NetEm FTP")
        if n=="REPORT.md":t=t.replace("# GUI benchmark / GUI性能比較",f"# Linux NetEm GUI comparison\n\n**{label}**")
        else:t=t.replace("<h1>FTPDX GUI Benchmark</h1>",f"<h1>FTPDX NetEm GUI Benchmark</h1><p>{label}</p>")
        p.write_text(t,encoding="utf-8")
    return 0
if __name__=="__main__":raise SystemExit(main(Path(sys.argv[1])))
