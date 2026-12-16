import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"wan"))
from precalibration import qualify_before

class PrecalibrationTests(unittest.TestCase):
    def test_full_sweep_retry_before_measurement(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            calls=[]
            def fake(target,stage):
                calls.append(stage)
                record=dict(stage=stage,target_added_stream_latency_ms=target,qualified=len(calls)==2,ports=[1,2])
                (root/f"calibration-{stage}.json").write_text(json.dumps(record),encoding="utf-8")
                if not record["qualified"]:raise RuntimeError("outside tolerance")
                return record
            result=qualify_before(root,10,fake,pause_seconds=0)
            self.assertTrue(result["qualified"])
            self.assertEqual(result["stage"],"before")
            self.assertEqual(calls,["before-attempt-1","before-attempt-2"])
            self.assertEqual([r["qualified"] for r in json.loads((root/"calibration-before-history.json").read_text())],[False,True])
    def test_never_qualifies_failed_sweeps(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            def fake(target,stage):
                (root/f"calibration-{stage}.json").write_text('{"qualified":false}',encoding="utf-8")
                raise RuntimeError("outside tolerance")
            with self.assertRaises(RuntimeError):
                qualify_before(root,10,fake,pause_seconds=0)
            self.assertFalse((root/"calibration-before.json").exists())
            self.assertEqual(len(json.loads((root/"calibration-before-history.json").read_text())),3)
    def test_unrecorded_fixture_error_not_retried(self):
        with tempfile.TemporaryDirectory() as d:
            calls=[]
            def fake(target,stage):
                calls.append(stage)
                raise RuntimeError("fixture broken")
            with self.assertRaises(RuntimeError):
                qualify_before(Path(d),10,fake,pause_seconds=0)
            self.assertEqual(len(calls),1)

if __name__=="__main__":unittest.main()
