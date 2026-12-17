"""Calibrated private WAN relay with FTP close-semantics qualification."""
import concurrent.futures
import ftplib
import hashlib
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
from pathlib import Path
from run_windows import ROOT, OUT, PORTS, calibrate, ftp_smoke, wait_until, stop
from precalibration import qualify_before

def stress_upload(target):
    # More than one complete passive-port pool of small files, two sessions,
    # explicit send-half close, no retry/overwrite, then byte/hash verification.
    password=secrets.token_hex(16)
    with tempfile.TemporaryDirectory() as d,(OUT/"calibration-stress-server.log").open("w",encoding="utf-8") as log:
        root=Path(d)
        env=dict(os.environ,BENCHMARK_PASSWORD=password,BENCHMARK_WAN="1")
        p=subprocess.Popen([sys.executable,str(ROOT/"wan/server.py"),d,"40121"],env=env,stdout=log,stderr=subprocess.STDOUT)
        def ready():
            if p.poll() is not None:raise RuntimeError("FTP fixture exited")
            with socket.create_connection(("127.0.0.2",40121),timeout=.5):return True
        def worker(i):
            records=[]
            with ftplib.FTP() as c:
                c.connect("127.0.0.1",40121,timeout=20)
                c.login("bench",password)
                c.set_pasv(True)
                c.trust_server_pasv_ipv4_address=True
                original=c.makepasv
                ports=[]
                def checked():
                    host,port=original()
                    if host!="127.0.0.1" or port not in PORTS[1:]:
                        raise RuntimeError("Passive endpoint not calibrated")
                    ports.append(port)
                    return host,port
                c.makepasv=checked
                c.voidcmd("TYPE I")
                for j in range(40):
                    name=f"worker-{i}-{j}.bin"
                    data=hashlib.shake_256(name.encode()).digest(34286 if j%2 else 34285)
                    with c.transfercmd("STOR "+name) as s:
                        s.sendall(data)
                        s.shutdown(socket.SHUT_WR)
                        # The sender's FIN must reach the server without
                        # discarding queued bytes, and its EOF must return.
                        if s.recv(1)!=b"":raise RuntimeError("Unexpected STOR response payload")
                    c.voidresp()
                    actual=(root/name).read_bytes()
                    if actual!=data:raise RuntimeError("STOR content mismatch")
                    records.append(dict(file=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),port=ports[-1]))
            return records
        try:
            wait_until(ready)
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                rows=[r for future in [pool.submit(worker,i) for i in range(2)] for r in future.result()]
            if len(rows)!=80 or len(list(root.iterdir()))!=80:raise RuntimeError("Incomplete stress dataset")
            (OUT/"calibration-stress.json").write_text(json.dumps(dict(qualified=True,target=target,sessions=2,files=80,records=rows),indent=2),encoding="utf-8")
            print("Concurrent half-close STOR stress: 80/80 exact files",flush=True)
        finally:stop(p)

def main():
    if os.name!="nt" or os.environ.get("GITHUB_ACTIONS")!="true":raise SystemExit("Isolated Windows Actions fixture only")
    target=int(os.environ["BENCHMARK_LATENCY_MS"])
    if target not in (10,30,50,100,200):raise SystemExit("Invalid target")
    OUT.mkdir(exist_ok=True)
    ready=OUT/"relay-ready.txt"
    ready.unlink(missing_ok=True)
    with (OUT/"relay.log").open("w",encoding="utf-8") as log:
        p=subprocess.Popen([sys.executable,str(ROOT/"wan/halfclose_proxy.py"),str(target),str(ready)],stdout=log,stderr=subprocess.STDOUT)
        try:
            def started():
                if p.poll() is not None:raise RuntimeError("Relay exited")
                return ready.is_file()
            wait_until(started)
            (OUT/"relay-config.json").write_text(json.dumps(dict(profile="TCP stream latency via half-close relay",target=target,ports=PORTS,upstream_ms=target//2,downstream_ms=target-target//2),indent=2),encoding="utf-8")
            samples=21 if target==10 else 5
            def fixed_sweep(t,stage):return calibrate(t,stage,samples=samples)
            qualify_before(OUT,target,fixed_sweep,attempts=3)
            ftp_smoke(target)
            stress_upload(target)
            env=dict(os.environ,BENCHMARK_WAN="1",BENCHMARK_LATENCY_MS=str(target))
            code=subprocess.run([sys.executable,str(ROOT/"gui/windows_four_client_wan.py"),*sys.argv[1:]],env=env).returncode
            fixed_sweep(target,"after")
            return code
        finally:stop(p)
if __name__=="__main__":raise SystemExit(main())
