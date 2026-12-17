"""Same-runner TCP-stream latency benchmark. No external destinations."""
import contextlib
import ftplib
import io
import json
import os
import secrets
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"evidence-wan"
PORTS=[40121]+list(range(41000,41064))
PROFILES=(0,1,10,30,50,100,200)
API="http://127.0.0.1:8474"

def request(method,path,obj=None):
    req=urllib.request.Request(API+path,data=None if obj is None else json.dumps(obj).encode(),
        headers={"Content-Type":"application/json"},method=method)
    with urllib.request.urlopen(req,timeout=5) as r:
        raw=r.read()
        return json.loads(raw) if raw else None

def wait_until(fn,timeout=20):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:
            if fn(): return
        except OSError: pass
        time.sleep(.15)
    raise RuntimeError("Fixture readiness check failed")

def stop(p):
    if p.poll() is None:
        p.terminate()
        try: p.wait(timeout=8)
        except subprocess.TimeoutExpired: p.kill();p.wait()

def echo_measure(port,samples=5):
    if samples not in (5,21):raise ValueError("Unsupported fixed sample count")
    # Test the actual control/data proxy listeners individually, with a temporary
    # local echo endpoint. No scored FTP clients or remote systems are involved.
    with socket.socket() as server:
        server.settimeout(5)
        server.bind(("127.0.0.2",port))
        server.listen(2)
        err=[]
        def serve():
            try:
                for _ in range(2):
                    conn,_=server.accept()
                    with conn:
                        conn.settimeout(5)
                        conn.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
                        for _ in range(samples):
                            b=conn.recv(1)
                            if b!=b"x": raise RuntimeError("Echo payload mismatch")
                            conn.sendall(b)
            except Exception as exc: err.append(str(exc))
        t=threading.Thread(target=serve,daemon=True);t.start()
        times={}
        for label,addr in (("direct","127.0.0.2"),("proxied","127.0.0.1")):
            values=[]
            with socket.create_connection((addr,port),timeout=5) as c:
                c.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
                for _ in range(samples):
                    start=time.perf_counter_ns()
                    c.sendall(b"x")
                    if c.recv(1)!=b"x":raise RuntimeError("Echo mismatch")
                    values.append((time.perf_counter_ns()-start)/1e6)
            times[label+"_samples_ms"]=values
        t.join(6)
        if t.is_alive() or err:raise RuntimeError("Echo fixture failed")
    # Delay is a measured *application echo* round-trip delta, not TCP RTT.
    d=statistics.median(times["direct_samples_ms"])
    p=statistics.median(times["proxied_samples_ms"])
    return dict(port=port,direct_median_ms=d,proxied_median_ms=p,added_ms=p-d,**times)

def passes(target,delta):
    if target==0:return abs(delta)<=2
    if target==1:return .5<=delta<=2
    return abs(delta-target)<=max(3,target*.2)

def calibrate(target,stage,samples=5):
    ports=[]
    for port in PORTS:
        r=echo_measure(port,samples)
        r["qualified"]=passes(target,r["added_ms"])
        ports.append(r)
    record={"stage":stage,"target_added_stream_latency_ms":target,
            "upstream_ms":target//2,"downstream_ms":target-target//2,
            "metric":"application echo round-trip delta, not packet or handshake RTT",
            "samples_per_path":samples,"ports":ports,"qualified":all(x["qualified"] for x in ports)}
    (OUT/f"calibration-{stage}.json").write_text(json.dumps(record,indent=2))
    print(stage,"qualified",record["qualified"],"ports",len(ports),flush=True)
    if not record["qualified"]:raise RuntimeError("Latency calibration outside tolerance")
    return record

def ftp_smoke(target):
    # FTP calibration only, not a scored client transfer. Verify passive STOR,
    # RETR and LIST via the same proxied control and passive data paths.
    password=secrets.token_hex(16)
    with tempfile.TemporaryDirectory() as d,(OUT/"calibration-ftp-server.log").open("w",encoding="utf-8") as log:
        env=dict(os.environ,BENCHMARK_PASSWORD=password,BENCHMARK_WAN="1")
        p=subprocess.Popen([sys.executable,str(ROOT/"wan/server.py"),d,"40121"],env=env,stdout=log,stderr=subprocess.STDOUT)
        try:
            def ready():
                if p.poll() is not None:raise RuntimeError("Server exited")
                with socket.create_connection(("127.0.0.2",40121),timeout=.5):return True
            wait_until(ready)
            payload=bytes(range(256))*16
            result=[]
            with ftplib.FTP() as c:
                c.connect("127.0.0.1",40121,timeout=20)
                c.login("bench",password)
                c.set_pasv(True)
                c.trust_server_pasv_ipv4_address=True
                original=c.makepasv
                def checked():
                    host,port=original()
                    if host!="127.0.0.1" or port not in PORTS[1:]:
                        raise RuntimeError("Passive endpoint outside calibrated fixture")
                    result.append(port)
                    return host,port
                c.makepasv=checked
                c.storbinary("STOR calibration.bin",io.BytesIO(payload))
                sink=io.BytesIO()
                c.retrbinary("RETR calibration.bin",sink.write)
                names=c.nlst()
                if sink.getvalue()!=payload or (Path(d)/"calibration.bin").read_bytes()!=payload or "calibration.bin" not in names:
                    raise RuntimeError("FTP calibration content mismatch")
            (OUT/"calibration-ftp.json").write_text(json.dumps({"qualified":True,"target":target,"passive_ports_observed":result,"bytes":len(payload)},indent=2))
        finally:stop(p)
    path=OUT/"calibration-ftp-server.log"
    path.write_text(path.read_text(errors="replace").replace(password,"[redacted]"),encoding="utf-8")

def main():
    if os.name!="nt" or os.getenv("GITHUB_ACTIONS")!="true":raise SystemExit("Windows Actions fixture only")
    target=int(os.environ["BENCHMARK_LATENCY_MS"])
    if target not in PROFILES:raise SystemExit("Unsupported profile")
    OUT.mkdir(exist_ok=True)
    exe=Path(sys.argv[1]).resolve(strict=True)
    with (OUT/"toxiproxy.log").open("w",encoding="utf-8") as log:
        p=subprocess.Popen([str(exe),"-host","127.0.0.1","-port","8474"],stdout=log,stderr=subprocess.STDOUT)
        try:
            wait_until(lambda: request("GET","/version"))
            for port in PORTS:
                name=f"ftp-{port}"
                request("POST","/proxies",{"name":name,"listen":f"127.0.0.1:{port}","upstream":f"127.0.0.2:{port}","enabled":True})
                for direction,ms in (("upstream",target//2),("downstream",target-target//2)):
                    if ms:request("POST",f"/proxies/{name}/toxics",{"name":direction,"type":"latency","stream":direction,"toxicity":1,"attributes":{"latency":ms,"jitter":0}})
            (OUT/"proxy-config.json").write_text(json.dumps(request("GET","/proxies"),indent=2))
            calibrate(target,"before")
            ftp_smoke(target)
            env=dict(os.environ,BENCHMARK_WAN="1",BENCHMARK_LATENCY_MS=str(target))
            code=subprocess.run([sys.executable,str(ROOT/"gui/windows_measure.py"),*sys.argv[2:]],env=env).returncode
            calibrate(target,"after")
            return code
        finally:stop(p)
if __name__=="__main__":raise SystemExit(main())
