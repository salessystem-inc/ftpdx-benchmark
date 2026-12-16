"""Synthetic calibration gate tests; not product performance data."""
import json
import hashlib
import copy
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from publish_four_client_wan import calibration, PORTS, stress_gate

class WanCalibrationTests(unittest.TestCase):
    def test_accept_and_reject(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            def write(name,data):
                (root/name).write_text(json.dumps(data),encoding="utf-8")
            data=dict(qualified=True,target_added_stream_latency_ms=30,
                      ports=[dict(port=p,qualified=True,added_ms=30.5) for p in sorted(PORTS)])
            for stage in ("before","after"):
                write(f"calibration-{stage}.json",data)
            write("calibration-ftp.json",dict(qualified=True,target=30,passive_ports_observed=[41000]))
            self.assertEqual(calibration(root,30),[30.5,30.5])
            data["ports"][0]["added_ms"]=0
            write("calibration-after.json",data)
            with self.assertRaises(ValueError):calibration(root,30)
            data["ports"][0]["added_ms"]=30.5
            data["ports"].pop()
            write("calibration-after.json",data)
            with self.assertRaises(ValueError):calibration(root,30)

    def test_stress_evidence_rejects_partial_duplicate_corrupt_or_unproxied_files(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            cfg=dict(profile="TCP stream latency via half-close relay",target=30,
                     ports=sorted(PORTS),upstream_ms=15,downstream_ms=15)
            (root/"relay-config.json").write_text(json.dumps(cfg),encoding="utf-8")
            rows=[]
            for i in range(2):
                for j in range(40):
                    name=f"worker-{i}-{j}.bin"
                    n=34286 if j%2 else 34285
                    rows.append(dict(file=name,bytes=n,
                        sha256=hashlib.sha256(hashlib.shake_256(name.encode()).digest(n)).hexdigest(),
                        port=41000+(i*40+j)%64))
            evidence=dict(qualified=True,target=30,sessions=2,files=80,records=rows)
            def write(data):
                (root/"calibration-stress.json").write_text(json.dumps(data),encoding="utf-8")
            write(evidence)
            stress_gate(root,30)
            for kind in ("missing","duplicate","hash","size","port","sessions"):
                bad=copy.deepcopy(evidence)
                if kind=="missing":bad["records"].pop()
                elif kind=="duplicate":bad["records"][0]=bad["records"][1]
                elif kind=="hash":bad["records"][0]["sha256"]="0"*64
                elif kind=="size":bad["records"][0]["bytes"]+=1
                elif kind=="port":bad["records"][0]["port"]=40121
                else:bad["sessions"]=1
                write(bad)
                with self.subTest(kind=kind),self.assertRaises(ValueError):
                    stress_gate(root,30)
            write(evidence)
            cfg["ports"][-1]=cfg["ports"][0]
            (root/"relay-config.json").write_text(json.dumps(cfg),encoding="utf-8")
            with self.assertRaises(ValueError):stress_gate(root,30)

if __name__=="__main__":unittest.main()
