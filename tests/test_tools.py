import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class ToolTests(unittest.TestCase):
    def test_dataset(self):
        with tempfile.TemporaryDirectory() as temp:
            t = Path(temp)
            def run(*args):
                return subprocess.run([sys.executable, str(ROOT / "tools/dataset.py"), *map(str,args)], capture_output=True)
            self.assertEqual(run("generate","A",t/"source").returncode,0)
            self.assertEqual(run("manifest",t/"source",t/"manifest.json").returncode,0)
            shutil.copytree(t/"source",t/"copy")
            self.assertEqual(run("verify",t/"copy",t/"manifest.json").returncode,0)
            (t/"copy"/"extra").write_text("unexpected")
            self.assertEqual(run("verify",t/"copy",t/"manifest.json").returncode,1)
    def test_summary(self):
        sys.path.insert(0,str(ROOT/"tools"))
        from summarize import summarize
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/"runs.csv"
            with p.open("w",newline="") as f:
                w=csv.writer(f)
                w.writerow(["run_id","cohort","client","version","seconds","status","evidence"])
                for i in range(5):
                    w.writerow([i,"synthetic","fixture","1",i+1,"verified","test-only"])
            self.assertEqual(summarize(p)[0]["median_seconds"],3)
            self.assertTrue(summarize(p)[0]["eligible_for_comparison"])
            with p.open("a") as f:
                f.write("6,synthetic,fixture,1,6,failed,test-only\n")
            self.assertFalse(summarize(p)[0]["eligible_for_comparison"])

if __name__ == "__main__":
    unittest.main()
