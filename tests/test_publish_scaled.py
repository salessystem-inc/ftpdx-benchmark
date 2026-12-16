"""Synthetic unit fixtures only; no measured product performance."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from publish_scaled import observations_valid, qualify, CLIENTS

class ScaledPublicationTests(unittest.TestCase):
    def test_observation_timeline(self):
        row=dict(seconds_data_ready=2.0,seconds_gui_complete=4.0,path_scan_count=4,
                 path_scan_total_s=.3,gui_marker_queries=[
                     dict(start_s=2.1,end_s=2.3,duration_s=.2,marker_found=False),
                     dict(start_s=3.0,end_s=4.0,duration_s=1.,marker_found=True)])
        self.assertTrue(observations_valid(row))
        for field,value in (("seconds_data_ready",5),("path_scan_total_s",-1),
                            ("path_scan_count",0),("seconds_gui_complete",float("inf"))):
            invalid=copy.deepcopy(row);invalid[field]=value
            self.assertFalse(observations_valid(invalid))
        for field,value in (("start_s",1.5),("duration_s",99),("marker_found",False)):
            invalid=copy.deepcopy(row);invalid["gui_marker_queries"][-1][field]=value
            self.assertFalse(observations_valid(invalid))
        invalid=copy.deepcopy(row);invalid["gui_marker_queries"][0]["marker_found"]=True
        self.assertFalse(observations_valid(invalid))

    def test_full_gate_rejects_invalid_evidence(self):
        with tempfile.TemporaryDirectory() as scratch:
            root=Path(scratch)
            def write(p,data):
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text(json.dumps(data),encoding="utf-8")
            revs=dict(zip(CLIENTS,("14801340834c4c613c2d8e095e52c9e41c107231",
                 "738ec0486cdcc4f51aadb77df403e3a47b092de3","c0347d1d6cdeccc4a58d7b0600488a456bacb4d3")))
            sha="a"*40
            env=dict(run="123",commit=sha,dataset_case="A",network_profile="direct loopback",
                     target_added_latency_ms=0,source_revisions=revs)
            write(root/"environment.json",env)
            for client,rev in revs.items():
                (root/(client+"-source.txt")).write_text(rev,encoding="utf-8")
            # Only test fixture records; these are not actual transferred bytes.
            q,r=divmod(18000000,525)
            expected=[dict(path=f"dir-{i%83:04d}/file-{i:06d}.bin",
                           bytes=q+(i<r),sha256="b"*64) for i in range(525)]
            write(root/"manifest.json",expected)
            rows=[]
            for client in CLIENTS:
                for direction in ("upload","download"):
                    for n in range(6):
                        name=f"{client}-{direction}-{n}"
                        row=dict(run_id=name,client=client,direction=direction,
                                 phase="preflight" if n==0 else "scored",
                                 status="verified_gui",terminal_state_validated=True,
                                 terminal_marker="synthetic unit fixture",
                                 ranking_eligible=n>0,source_commit=revs[client],
                                 seconds_data_ready=2.,seconds_gui_complete=3.,
                                 path_scan_count=5,path_scan_total_s=.2,
                                 gui_marker_queries=[dict(start_s=2.,end_s=3.,duration_s=1.,marker_found=True)])
                        rows.append(row)
                        write(root/name/"actual-manifest.json",expected)
            write(root/"results.json",rows)
            self.assertEqual(len(qualify(root,"A","123",sha)),36)
            with self.assertRaises(ValueError):
                qualify(root,"B","123",sha)
            with self.assertRaises(ValueError):
                qualify(root,"A","124",sha)
            wrong=copy.deepcopy(rows);wrong[0]["gui_marker_queries"][0]["duration_s"]=2.
            write(root/"results.json",wrong)
            with self.assertRaises(ValueError):
                qualify(root,"A","123",sha)
            write(root/"results.json",rows[:-1])
            with self.assertRaises(ValueError):
                qualify(root,"A","123",sha)
            write(root/"results.json",rows)
            # Remove one manifest entry, then ensure the report fails closed.
            write(root/rows[0]["run_id"]/"actual-manifest.json",expected[:-1])
            import subprocess
            with self.assertRaises(subprocess.CalledProcessError):
                qualify(root,"A","123",sha)
            self.assertFalse((root/"upload.svg").exists())
            self.assertFalse((root/"download.svg").exists())

if __name__=="__main__":
    unittest.main()
