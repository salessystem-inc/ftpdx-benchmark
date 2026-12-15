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
    def test_qualified_fixture_renders_bars_and_missing_row_hides_them(self):
        # Synthetic unit-test fixtures only, never published as measurements.
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            expected=[{"path":f"f{i}","bytes":34285+(i<375),"sha256":"0"*64} for i in range(525)]
            self.assertEqual(sum(x["bytes"] for x in expected),18000000)
            (root/"manifest.json").write_text(json.dumps(expected))
            (root/"environment.json").write_text(json.dumps({"run":"123","commit":"test-only"}))
            (root/"source-test.txt").write_text("unit-test-only")
            rows=[]
            for client in ["A","B"]:
                for direction in ["upload","download"]:
                    for n in range(6):
                        name=f"{client}-{direction}-{n}"
                        (root/name).mkdir()
                        (root/name/"actual-manifest.json").write_text(json.dumps(expected))
                        rows.append({"run_id":name,"client":client,"direction":direction,
                            "phase":"preflight" if n==0 else "scored","status":"verified_gui",
                            "terminal_state_validated":True,"terminal_marker":"test-only",
                            "ranking_eligible":n!=0,"seconds_gui_complete":n+1.0})
            (root/"results.json").write_text(json.dumps(rows))
            self.assertTrue(report(root,["A","B"]))
            page=(root/"index.html").read_text(encoding="utf-8")
            self.assertEqual(page.count('<div class="bar"'),4)
            self.assertIn("4.000 s",page)
            self.assertIn("4.000 s",(root/"upload.svg").read_text(encoding="utf-8"))
            self.assertIn("4.000 s",(root/"download.svg").read_text(encoding="utf-8"))
            self.assertIn("![Upload median and range](upload.svg)",(root/"REPORT.md").read_text(encoding="utf-8"))
            rows.pop()
            (root/"results.json").write_text(json.dumps(rows))
            self.assertFalse(report(root,["A","B"]))
            self.assertNotIn('<div class="bar"',(root/"index.html").read_text(encoding="utf-8"))
            self.assertFalse((root/"upload.svg").exists())
            self.assertFalse((root/"download.svg").exists())
if __name__=="__main__": unittest.main()
