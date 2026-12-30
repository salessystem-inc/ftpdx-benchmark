"""Report only independently validated GUI runs with calibrated network conditions."""
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from gui_report import report
sys.path.insert(0,str(ROOT/"wan"))
from run_windows import PORTS,PROFILES,passes

def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))

def main(root):
    # Fail closed: the generic GUI renderer is only invoked on a complete
    # calibration record. Never publish unqualified speed numbers as WAN data.
    try:
        env=read(root/"environment.json")
        target=env["target_added_latency_ms"]
        assert target in (10,30,50,100,200) and env["network_profile"]=="TCP stream latency via half-close relay"
        for stage in ("before","after"):
            r=read(root/f"calibration-{stage}.json")
            assert r["qualified"] is True and r["target_added_stream_latency_ms"]==target
            assert sorted(x["port"] for x in r["ports"])==sorted(PORTS)
            assert all(x["qualified"] is True and passes(target,x["added_ms"]) for x in r["ports"])
        assert read(root/"calibration-ftp.json")["qualified"] is True
        from publish_four_client_wan import stress_gate
        stress_gate(root,target)
        assert report(root,["FTPDX","FFFTP","WinSCP","FileZilla"])
    except (AssertionError,KeyError,ValueError,TypeError,OSError):
        (root/"eligibility.json").write_text('{"eligible":false}',encoding="utf-8")
        for name in ("upload.svg","download.svg","index.html","summary.json"):
            (root/name).unlink(missing_ok=True)
        (root/"REPORT.md").write_text("# WAN v0.5 / Not qualified\n\nCalibration or GUI evidence did not pass. No speed comparison is published.\n\n校正またはGUI検証が不成立。速度比較は掲載しません。\n",encoding="utf-8")
        return 1
    label=f"Added TCP stream latency: {target} ms — application echo calibrated, not packet RTT"
    for filename in ("REPORT.md","index.html","upload.svg","download.svg"):
        p=root/filename
        t=p.read_text(encoding="utf-8")
        if filename=="REPORT.md":
            t=t.replace("# GUI benchmark / GUI性能比較",f"# WAN v0.5 GUI comparison / WAN再現GUI比較\n\n**{label}**\n\nTCP接続確立やパケット損失を再現するものではありません。")
        elif filename=="index.html":t=t.replace("<h1>FTPDX GUI Benchmark</h1>",f"<h1>FTPDX four-client WAN comparison</h1><p>{label}</p>")
        else:
            t=t.replace("Median seconds · thin line: min–max · shorter is better",f"{target} ms added stream delay · median seconds · shorter is better")
        p.write_text(t,encoding="utf-8")
    return 0
if __name__=="__main__":raise SystemExit(main(Path(sys.argv[1])))

