"""Synthetic archive tests: no invented data is published."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from four_client_wan_index import render,collect,CLIENTS,DIRS

class IndexTests(unittest.TestCase):
    def test_only_qualified_and_all_repeats(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def fixture(run,target,eligible=True,missing=False):
                p=root/f"windows-{run}-1-{target}ms"
                p.mkdir()
                rows=[dict(client=c,direction=d,attempts=5,verified=5,min_seconds=1.,
                           median_seconds=2.,max_seconds=3.) for c in CLIENTS for d in DIRS]
                env=dict(run=str(run),target_added_latency_ms=target,
                         network_profile="TCP stream latency via half-close relay")
                (p/"summary.json").write_text(json.dumps(dict(eligible=eligible,environment=env,summary=rows)))
                (p/"eligibility.json").write_text(json.dumps(dict(eligible=eligible,preflight_attempts=8,scored_attempts=40)))
                for n in ("README.md","upload.svg","download.svg"):
                    if not (missing and n=="download.svg"):(p/n).write_text("synthetic")
                return p
            fixture(101,30)
            fixture(102,30)
            fixture(103,10,False)
            fixture(104,50,missing=True)
            p=fixture(105,100)
            s=json.loads((p/"summary.json").read_text())
            s["summary"][0]["verified"]=4
            (p/"summary.json").write_text(json.dumps(s))
            self.assertEqual(len(collect(root)),2)
            doc=render(root)
            self.assertIn("1/5",doc)
            self.assertIn("windows-101-1-30ms",doc)
            self.assertIn("windows-102-1-30ms",doc)
            for n in (103,104,105):self.assertNotIn(f"windows-{n}",doc)
            self.assertIn("| 10 ms | Not published / 未公開 |",doc)

if __name__=="__main__":unittest.main()
