import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from gui_report import report

class GUIReportTests(unittest.TestCase):
    def test_missing_results_never_shows_speed(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            self.assertFalse(report(root,["A","B"]))
            self.assertFalse(json.loads((root/"eligibility.json").read_text(encoding="utf-8"))["eligible"])
            self.assertIn("N/A",(root/"REPORT.md").read_text(encoding="utf-8"))
    def test_fake_complete_flag_without_manifests_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            rows=[]
            for c in ["A","B"]:
                for direction in ["upload","download"]:
                    for n in range(6):
                        rows.append({"run_id":f"{c}-{direction}-{n}","client":c,"direction":direction,"phase":"preflight" if n==0 else "scored","status":"verified_gui","terminal_state_validated":True,"terminal_marker":"done","ranking_eligible":n!=0,"seconds_gui_complete":1.0})
            (root/"results.json").write_text(json.dumps(rows))
            self.assertFalse(report(root,["A","B"]))
            self.assertNotIn("| 1.000 |",(root/"REPORT.md").read_text(encoding="utf-8"))
if __name__=="__main__": unittest.main()
