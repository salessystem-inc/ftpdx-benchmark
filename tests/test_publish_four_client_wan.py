"""Synthetic calibration gate tests; not product performance data."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from publish_four_client_wan import calibration, PORTS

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
if __name__=="__main__":unittest.main()
