"""Linux loopback engineering pilot, not desktop product ranking."""
import csv
import json
import os
import platform
import secrets
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from dataset import generate, manifest

def wait_ready(proc, port):
    for _ in range(100):
        if proc.poll() is not None:
            raise RuntimeError("Fixture exited")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=.1):
                return
        except OSError:
            time.sleep(.1)
    raise RuntimeError("Fixture did not start")

def main():
    work = ROOT / "work/pilot"
    out = ROOT / "evidence"
    work.mkdir(parents=True, exist_ok=False)
    out.mkdir(exist_ok=True)
    source = work / "source"
    generate("A", source)
    expected = manifest(source)
    (out / "manifest.json").write_text(json.dumps(expected, indent=2))
    lftp_version = subprocess.check_output(["dpkg-query", "-W", "-f=${Version}", "lftp"], text=True).strip()
    versions = {"FTPDX Core adapter": "1.7.11+b909200b199aaf571b9f6c3cc36029317c54b458", "lftp CLI": lftp_version}
    (out / "environment.json").write_text(json.dumps({"platform": platform.platform(), "cpu_count": os.cpu_count(),
        "cpu": Path("/proc/cpuinfo").read_text().split("model name",1)[-1].splitlines()[0],
        "memory": Path("/proc/meminfo").read_text().splitlines()[0], "runner_image": os.getenv("ImageVersion"),
        "run_id": os.getenv("GITHUB_RUN_ID"), "commit": os.getenv("GITHUB_SHA"),
        "protocol": "FTP on 127.0.0.1 only", "server": "pyftpdlib 2.0.1", "case": "A",
        "timing": "external monotonic clock, process startup, connection, transfer and exit included",
        "scope": "engineering adapter vs CLI; not desktop GUI product benchmark", "versions": versions}, indent=2))
    probe = ROOT / "pilot/bin/Release/net10.0/FTPDXProbe.dll"
    with (out / "runs.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["run_id","cohort","client","version","seconds","status","evidence"])
        for direction in ("upload", "download"):
            for workers in (1, 4):
                for repetition in range(5):
                    clients = list(versions)
                    if repetition % 2:
                        clients.reverse()
                    for client in clients:
                        slug = "ftpdx" if client.startswith("FTPDX") else "lftp"
                        name = f"{direction}-{workers}-{repetition+1}-{slug}"
                        run = work / name
                        run.mkdir()
                        remote, local, home = run/"remote", run/"local", run/"home"
                        home.mkdir()
                        if direction == "upload":
                            remote.mkdir()
                            local = source
                        else:
                            shutil.copytree(source, remote)
                            local.mkdir()
                        env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home/"config"),
                                   XDG_DATA_HOME=str(home/"data"), XDG_CACHE_HOME=str(home/"cache"))
                        password = secrets.token_hex(16)
                        env["BENCHMARK_PASSWORD"] = password
                        with socket.socket() as s:
                            s.bind(("127.0.0.1", 0))
                            port = s.getsockname()[1]
                        if slug == "ftpdx":
                            cmd = ["dotnet",str(probe),direction,str(port),str(local),str(workers),str(len(expected))]
                        else:
                            mirror = f"mirror {'-R ' if direction == 'upload' else ''}--parallel={workers} "
                            mirror += f'"{local}" /' if direction == "upload" else '/ .'
                            # Temporary fixture credentials are never stored in evidence.
                            script = f"set cmd:fail-exit yes; set net:max-retries 1; set net:timeout 20; set ftp:ssl-allow no; open -u bench,{password} ftp://127.0.0.1:{port}; {mirror}; bye"
                            cmd = ["lftp","-c",script]
                        status = "failed"
                        start = time.perf_counter()
                        seconds = 0.0
                        with (out/f"{name}-server.log").open("w") as server_log:
                            server = subprocess.Popen([sys.executable,str(ROOT/"pilot/server.py"),str(remote),str(port)], env=env, stdout=server_log, stderr=subprocess.STDOUT)
                            try:
                                wait_ready(server, port)
                                start = time.perf_counter()
                                try:
                                    p = subprocess.run(cmd,env=env,cwd=local if slug == 'lftp' and direction == 'download' else ROOT,capture_output=True,text=True,timeout=300)
                                    seconds = time.perf_counter()-start
                                    (out/f"{name}-client.log").write_text((p.stdout+p.stderr).replace(password,"[redacted]"))
                                    actual = manifest(remote if direction=="upload" else local)
                                    verified = actual == expected
                                    (out/f"{name}-actual-manifest.json").write_text(json.dumps(actual,indent=2))
                                    if not verified:
                                        (out/f"{name}-fixture-layout.txt").write_text("\\n".join(str(p.relative_to(run)) for p in sorted(run.rglob("*")) if p.is_file()))
                                    status = "failed" if p.returncode != 0 else "verified" if verified else "mismatch"
                                    (out/f"{name}-verify.json").write_text(json.dumps({"verified":verified,"exit_code":p.returncode,"expected_files":len(expected),"actual_files":len(actual)},indent=2))
                                except subprocess.TimeoutExpired:
                                    seconds = time.perf_counter()-start
                                    status = "timeout"
                            except Exception as exc:
                                seconds = time.perf_counter()-start
                                (out/f"{name}-error.log").write_text(type(exc).__name__)
                            finally:
                                server.terminate()
                                try: server.wait(timeout=5)
                                except subprocess.TimeoutExpired: server.kill(); server.wait()
                        writer.writerow([name,f"loopback-A-{direction}-requested{workers}",client,versions[client],max(seconds,1e-9),status,f"{name}-verify.json" if (out/f"{name}-verify.json").exists() else f"{name}-server.log"])
                        f.flush()
                        print(name,status,round(seconds,3),flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
