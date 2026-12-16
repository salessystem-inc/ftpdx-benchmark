"""Synthetic evidence fixtures for the publication gate, not speed measurements."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from publish_four_client import qualify, CLIENTS, REVISIONS, VERSIONS, HARNESS

class FourClientPublicationTests(unittest.TestCase):
    def test_complete_gate_and_rejections(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def write(p,x):
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text(json.dumps(x),encoding="utf-8")
            write(root/"environment.json",dict(run="123",commit=HARNESS,
                 network_profile="direct loopback",target_added_latency_ms=0))
            for name,revision in REVISIONS.items():
                (root/name).write_text(revision,encoding="utf-8")
            provenance=[dict(client=c,version=v+".0",signature="Valid",signer="synthetic",
                             sha256="a"*64) for c,v in VERSIONS.items()]
            provenance[1]["version"]="3, 72, 1, 0"
            write(root/"provenance.json",provenance)
            q,r=divmod(18000000,525)
            expected=[dict(path=f"dir-{i%83:04d}/file-{i:06d}.bin",bytes=q+(i<r),
                           sha256="b"*64) for i in range(525)]
            write(root/"manifest.json",expected)
            rows=[]
            for c in CLIENTS:
                for d in ("upload","download"):
                    for n in range(6):
                        name=f"{c}-{d}-{n}"
                        marker={"WinSCP":"Commander foreground idle: both Refresh buttons enabled; no transfer dialog",
                                "FileZilla":"Queue: empty"}.get(c,"synthetic terminal")
                        row=dict(run_id=name,client=c,direction=d,phase="preflight" if n==0 else "scored",
                                 seconds_data_ready=2.0,seconds_gui_complete=3.0,status="verified_gui",
                                 terminal_marker=marker,terminal_state_validated=True,ranking_eligible=n>0)
                        rows.append(row)
                        write(root/name/"result.json",row)
                        write(root/name/"actual-manifest.json",expected)
            write(root/"results.json",rows)
            self.assertEqual(len(qualify(root,"123",HARNESS)[1]),48)
            for run,sha in (("124",HARNESS),("123","a"*40)):
                with self.assertRaises(ValueError):qualify(root,run,sha)
            bad=copy.deepcopy(provenance);bad[0]["signature"]="NotSigned"
            write(root/"provenance.json",bad)
            with self.assertRaises(ValueError):qualify(root,"123",HARNESS)
            write(root/"provenance.json",provenance)
            write(root/"results.json",rows[:-1])
            with self.assertRaises(ValueError):qualify(root,"123",HARNESS)
            write(root/"results.json",rows)
            write(root/rows[0]["run_id"]/"actual-manifest.json",expected[:-1])
            with self.assertRaises(ValueError):qualify(root,"123",HARNESS)

if __name__=="__main__":unittest.main()
