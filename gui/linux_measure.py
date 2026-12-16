"""Actual source-built Linux GUIs on a private loopback fixture, no CLI transfers."""
import base64
import zlib
import json
import os
import platform
import re
import secrets
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from dataset import generate,manifest
OUT=ROOT/"evidence-linux-gui"
WORK=ROOT/"work/linux-gui"
NETEM=os.getenv("BENCHMARK_NETEM")=="1"
HOST="192.0.2.2" if NETEM else "127.0.0.1"
if NETEM:
    OUT=ROOT/"evidence-linux-netem"
    WORK=ROOT/"work/linux-netem"

def cmd(*a, timeout=8, check=True):
    return subprocess.run(list(map(str,a)),capture_output=True,text=True,timeout=timeout,check=check).stdout.strip()

def xd(*a,check=True):
    return cmd("xdotool",*a,check=check)

def search(pattern):
    return xd("search","--onlyvisible","--name",pattern,check=False).splitlines()

def window(pattern):
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        for w in search(pattern):
            if re.search(pattern,xd("getwindowname",w),re.I):
                return w
        time.sleep(.2)
    raise RuntimeError("Expected visible window not found: "+pattern)

def geometry(w):
    data={}
    for line in xd("getwindowgeometry","--shell",w).splitlines():
        if "=" in line:
            k,v=line.split("=",1)
            if v.isdigit() or v.startswith("-") and v[1:].isdigit(): data[k]=int(v)
    return data["WIDTH"],data["HEIGHT"]

def click(w,x,y):
    xd("mousemove","--window",w,round(x),round(y),"click","1")

def key(*keys):
    xd("key","--clearmodifiers",*keys)

def field(w,x,y,value,enter=False):
    click(w,x,y)
    key("ctrl+a")
    xd("type","--clearmodifiers","--",value)
    if enter: key("Return")

def screen(path):
    cmd("import","-window","root",str(path),check=False)

def wait_log(log,text,timeout=25):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if log.exists() and text in log.read_text(errors="replace"): return
        time.sleep(.2)
    raise RuntimeError("Fixture login not observed")

def site_profile(home,port,password,local):
    # FileZilla's documented site launch connects only, and never initiates transfers.
    p=home/"config/filezilla"
    p.mkdir(parents=True)
    root=ET.Element("FileZilla3")
    sites=ET.SubElement(root,"Servers")
    server=ET.SubElement(sites,"Server")
    for k,v in {"Host":HOST,"Port":str(port),"Protocol":"6","Type":"0",
                "User":"bench","Logontype":"1","Name":"Benchmark","LocalDir":str(local),
                "PasvMode":"MODE_PASSIVE","EncodingType":"Auto","SyncBrowsing":"0","DirectoryComparison":"0"}.items():
        ET.SubElement(server,k).text=v
    ET.SubElement(server,"Pass",{"encoding":"base64"}).text=base64.b64encode(password.encode()).decode()
    ET.ElementTree(root).write(p/"sitemanager.xml",encoding="utf-8",xml_declaration=True)
    # Force binary transfer; preserve all unrelated defaults.
    cfg=ET.Element("FileZilla3")
    settings=ET.SubElement(cfg,"Settings")
    ET.SubElement(settings,"Setting",{"name":"Ascii Binary mode"}).text="2"
    ET.ElementTree(cfg).write(p/"filezilla.xml",encoding="utf-8",xml_declaration=True)

def read_clipboard(w,x,y):
    # Read the displayed GUI log, not an internal engine/API.
    # xclip forks a selection owner. Do not capture inherited pipes on input.
    subprocess.run(["xclip","-selection","clipboard","-i"],input="benchmark-empty",text=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=2,check=False)
    click(w,x,y)
    key("ctrl+a","ctrl+c")
    time.sleep(.08)
    try:
        text=cmd("xclip","-selection","clipboard","-o",timeout=2,check=False)
        if text and text!="benchmark-empty":return text
        return cmd("xclip","-selection","primary","-o",timeout=2,check=False)
    except subprocess.TimeoutExpired:
        return ""

def prepare_ftpdx(w,local,port,password,log,direction):
    # Coordinates derived from actual source-built 1280x800 window capture.
    width,height=geometry(w)
    if not (1260<=width<=1300 and 780<=height<=840):
        raise RuntimeError(f"Unexpected FTPDX GUI geometry {width}x{height}")
    xd("windowactivate","--sync",w)
    click(w,88,98)
    key("Home","Down","Return") # explicit Plain FTP, not Auto fallback
    field(w,260,98,HOST)
    field(w,376,98,str(port))
    field(w,518,98,"bench")
    field(w,645,98,password)
    click(w,991,98)
    wait_log(log,"logged in")
    # The connected Japanese v1.8.1 layout adds a host/status row. The
    # coordinates below are from the original NetEm capture (run 49720708966),
    # relative to the 1280x800 client window, not the disconnected layout.
    time.sleep(2)
    field(w,210,308,str(local),True)
    time.sleep(1)
    click(w,518 if direction=="upload" else 1153,343)
    def trigger():
        click(w,98 if direction=="upload" else 282,193)
    return trigger

def approve_ftpdx():
    for w in search(".*"):
        title=xd("getwindowname",w)
        if title.strip() in ("↑ アップロード (左→右)", "↑ アップロード（左→右）", "↑ Upload (Left→Right)") or ("アップロード" in title and "FTPDX v" not in title and "左" in title and "右" in title):
            width,height=geometry(w)
            # Known application confirmation window: 520x260, OK rightmost.
            if 480<=width<=560 and 220<=height<=320:
                xd("windowactivate","--sync",w)
                click(w,width*.883,height*.884)
                return

def prepare_filezilla(w,local,log,direction):
    # The preconfigured connection is explicitly plain FTP to the isolated
    # loopback-only test server. Confirm only this known warning and never persist.
    deadline=time.monotonic()+90
    while time.monotonic()<deadline:
        if log.exists() and "logged in" in log.read_text(errors="replace"): break
        # Match the modal itself, not the parent or an unrelated window.
        for title in ("Welcome to FileZilla","Insecure FTP connection"):
            for dialog in search("^"+title+"$"):
                width,height=geometry(dialog)
                if 250<=width<=800 and 120<=height<=800:
                    xd("windowactivate","--sync",dialog)
                    xd("windowfocus","--sync",dialog)
                    if title=="Welcome to FileZilla":
                        key("Return")
                    else:
                        # Explicit plain FTP is confined to the test fixture.
                        click(dialog,width-60,height-24)
                    time.sleep(.3)
        time.sleep(.2)
    wait_log(log,"logged in",2)
    time.sleep(1)
    xd("windowactivate","--sync",w)
    # Use the actual visible file list, not the directory tree. AT-SPI lookup is
    # required; if unavailable, the run is explicitly non-comparable.
    width,height=geometry(w)
    # The captured FileZilla window has a stable 1200x~925 client geometry.
    # Select the first folder row below the parent entry, never the tree.
    # A geometry mismatch invalidates the trial rather than guessing.
    if not (1100<=width<=1250 and 850<=height<=980):
        raise RuntimeError(f"FileZilla GUI geometry changed: {width}x{height}")
    x=65 if direction=="upload" else width//2+65
    y=330
    click(w,x,y)
    key("ctrl+a")
    # Native drag/drop into blank area of the opposite, empty file list.
    dst_x=width*0.75 if direction=="upload" else width*0.25
    def trigger():
        xd("mousemove","--window",w,x,y,"mousedown","1","mousemove","--window",w,x+12,y+3)
        time.sleep(.12)
        xd("mousemove","--window",w,round(dst_x),y+60)
        time.sleep(.18)
        xd("mouseup","1")
    return trigger

def sizes(root):
    try:
        return {p.relative_to(root).as_posix():p.stat().st_size for p in root.rglob("*") if p.is_file()}
    except (FileNotFoundError,PermissionError):
        return None

# Exact thresholded glyph templates from the two independently manifest-verified
# FileZilla 3.66.5 NetEm preflights in run 49720708966, artifact 16969823755.
# Both captures contain identical "Failed transfers" (no count),
# "Successful transfers (525)" and "Queue: empty" text. This is a restricted
# visual fallback for this pinned GUI/theme, not a general OCR or success guess.
# A different theme, layout or count must fail closed.
FZ_FOOTER_TEMPLATES = (
    (160, 19, 349, 17, "eNrtl1ESwyAIRHn3v3Q7yWgBJa2SJp2OfESjUddlBSOy7A7jbUM8lKuxMoHyGCZfJXaeXO7UAXIKTE7dIDhHRuRynQozRHOCvyontdgrfC0scJkI7yT37Tmekg12uqKjZ4mSOFtH/bpUtqK+lL7aNMoNRjVOQ27BMgA5AybHXifrJ1QDmmZzdmsPfa0z6PaG3Pa80D1EDbkpmMaFXnrj5JqYawhG68jW+/uSYOTI4aFLI6PkzsIkijIklAv1jFFeY3KbXuxETAZqQnJxOYVPyE3BJFhnPA9ohEhfBjSP3m6JJJAjN86vMbk5mKGmp8jVyhUfspolCVBLklwRGwjDDIO7xXUjwThMjrhlilzZU6y5LaDaxdbV14JPACp2DtwWXnfJssrBNcHMq8HkYbpVzAXj+r+kv//7X7Zs2bJlv2wPu6oB6A=="),
    (945, 44, 110, 19, "eNrtlOsOgCAIhfne/6VblhcUyTa7/JDN2NHwwAkSWbbsnwbMu2vknJfYSC7Tgk7jrJ0sxgGDKArsT5wCLDYbq/hIkxZG0Ahbz9fSN9mkzT6jwRasxUVTqXNpPTfYeulaF9sv0xVTC4XTYziB6A/rzFTUKbcTmFgHVLUVQReDwOw5Qx6lY3b642zw+d94AzF3AKw="),
)
def fz_footer_matches(raw,width,height):
    if width!=1200 or not 850<=height<=980 or len(raw)!=width*height:
        return False
    masks=[(x,y,w,h,zlib.decompress(base64.b64decode(encoded)))
           for x,y,w,h,encoded in FZ_FOOTER_TEMPLATES]
    # Both labels must match exactly at a common offset near the bottom.
    for dy in range(height-76,height-63):
        for dx in range(-3,4):
            ok=True
            for x,y,w,h,mask in masks:
                if x+dx<0 or x+dx+w>width or dy+y<0 or dy+y+h>height:
                    ok=False;break
                sample=b"".join(raw[(dy+y+j)*width+x+dx:(dy+y+j)*width+x+dx+w]
                                for j in range(h))
                if bytes(int(v<100) for v in sample)!=mask:
                    ok=False;break
            if ok:return True
    return False

def fz_visual_marker(w,ev):
    # Read the actual visible window. Do not derive completion from files or
    # server logs. Keep the exact screenshot which passed the text templates.
    try:
        capture=ev/"filezilla-terminal-candidate.png"
        cmd("import","-window",w,str(capture))
        width,height=map(int,cmd("identify","-format","%w %h",capture).split())
        raw=subprocess.run(["convert",str(capture),"-colorspace","gray","-depth","8","gray:-"],
                           capture_output=True,check=True,timeout=8).stdout
        if fz_footer_matches(raw,width,height):
            capture.rename(ev/"filezilla-terminal-verified.png")
            return "Successful transfers (525); Queue: empty [exact GUI footer match]"
    except (OSError,ValueError,subprocess.SubprocessError):
        pass
    return None

def marker(client,w,direction,ev):
    if client=="FTPDX":
        text=read_clipboard(w,420,715)
        name="アップロード" if direction=="upload" else "ダウンロード"
        m=re.search(r"Transfer finished: Completed=525, Skipped=0, Failed=0, Canceled=0(?:\D|$)",text) or re.search(name+r"完了:\s*成功 525 / スキップ 0 / 失敗 0",text)
        if m:
            (ev/"gui-log.txt").write_text(text,encoding="utf-8")
            return m.group(0)
    else:
        try:
            output=cmd(sys.executable,str(ROOT/"gui/linux_access.py"),"status",check=False)
        except subprocess.TimeoutExpired:
            output=""
        (ev/"accessibility.txt").write_text(output,encoding="utf-8")
        if re.search(r"Successful transfers\s*\(525\)",output,re.I) and re.search(r"Queue:\s*empty",output,re.I):
            if not re.search(r"Failed transfers\s*\([1-9]",output,re.I):
                return "Successful transfers (525); Queue: empty"
        return fz_visual_marker(w,ev)
    return None

def run_one(client,direction,n,scored,source,expected):
    name=f"{'score' if scored else 'preflight'}-{direction}-{n}-{client}"
    ev=OUT/name; ev.mkdir()
    run=WORK/name;run.mkdir()
    home=run/"home"; home.mkdir()
    remote=run/"remote"
    local=source if direction=="upload" else run/"local"
    if direction=="upload": remote.mkdir()
    else: shutil.copytree(source,remote);local.mkdir()
    dst=remote if direction=="upload" else local
    password=secrets.token_hex(16)
    if NETEM:
        port=40121
    else:
        with socket.socket() as s:
            s.bind(("127.0.0.1",0));port=s.getsockname()[1]
    env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/"config"),
             XDG_DATA_HOME=str(home/"data"),XDG_CACHE_HOME=str(home/"cache"),
             BENCHMARK_PASSWORD=password,LANG="C.UTF-8",GTK_MODULES="gail:atk-bridge")
    status="automation_error";reason="";data_t=None;done_t=None;done=None
    p=None;server=None
    log=ev/"server.log"
    with log.open("w",encoding="utf-8") as sl,(ev/"client.log").open("w",encoding="utf-8") as cl:
        try:
            args=[sys.executable,str(ROOT/"pilot/server.py"),str(remote),str(port)]
            if NETEM:
                import getpass
                ns=os.environ["BENCHMARK_NETEM_SERVER_NS"]
                if not re.fullmatch(r"ftpdx-server-\d+",ns):
                    raise RuntimeError("Invalid isolated server namespace")
                args=["sudo","-n","ip","netns","exec",ns,"runuser","-u",getpass.getuser(),"--",
                      "env","GITHUB_ACTIONS=true","BENCHMARK_NETEM=1","BENCHMARK_PASSWORD="+password,
                      sys.executable,str(ROOT/"wan/netem_server.py"),str(remote),str(port)]
            server=subprocess.Popen(args,env=env,stdout=sl,stderr=subprocess.STDOUT)
            deadline=time.monotonic()+10
            while True:
                if time.monotonic()>deadline or server.poll() is not None: raise RuntimeError("Fixture start failed")
                try:
                    with socket.create_connection((HOST,port),timeout=.5): break
                except OSError: time.sleep(.1)
            if client=="FileZilla":
                site_profile(home,port,password,local)
                args=["filezilla","--site=0/Benchmark","--local="+str(local)]
                title=r"^Benchmark - .*FileZilla$"
            else:
                args=["dotnet",str(ROOT/"upstream/src/FTPDX.Desktop/bin/Release/net10.0/FTPDX.dll")]
                title=r"^FTPDX v"
            p=subprocess.Popen(args,env=env,cwd=local,stdout=cl,stderr=subprocess.STDOUT)
            w=window(title)
            screen(ev/"launch.png")
            trigger=prepare_ftpdx(w,local,port,password,log,direction) if client=="FTPDX" else prepare_filezilla(w,local,log,direction)
            screen(ev/"before.png")
            start=time.perf_counter()
            trigger()
            terminal_deadline=None
            while time.perf_counter()-start<(1500 if NETEM else 120):
                if p.poll() is not None: raise RuntimeError("GUI exited")
                if client=="FTPDX" and direction=="upload": approve_ftpdx()
                if sizes(dst)=={x["path"]:x["bytes"] for x in expected}:
                    if data_t is None:
                        data_t=time.perf_counter()-start
                        terminal_deadline=time.perf_counter()+60
                    done=marker(client,w,direction,ev)
                    if done:
                        done_t=time.perf_counter()-start;break
                    if terminal_deadline is not None and time.perf_counter()>terminal_deadline:
                        reason="Destination ready; GUI terminal marker not observed within 60 seconds"
                        break
                time.sleep(.1)
            actual=manifest(dst)
            (ev/"actual-manifest.json").write_text(json.dumps(actual,indent=2))
            status="verified_gui" if done and actual==expected else "verified_data_ready" if actual==expected else "mismatch"
            screen(ev/"after.png")
        except Exception as exc:
            reason=type(exc).__name__+": "+str(exc).replace(password,"[redacted]")
            screen(ev/"error.png")
        finally:
            for proc in [p,server]:
                if proc and proc.poll() is None:
                    proc.terminate()
                    try: proc.wait(timeout=5)
                    except subprocess.TimeoutExpired: proc.kill();proc.wait()
    for path in ev.glob("*.log"):
        path.write_text(path.read_text(errors="replace").replace(password,"[redacted]"),encoding="utf-8")
    row=dict(run_id=name,client=client,direction=direction,phase="scored" if scored else "preflight",
             status=status,reason=reason,seconds_data_ready=data_t,seconds_gui_complete=done_t,
             terminal_marker=done,terminal_state_validated=bool(done),
             ranking_eligible=scored and status=="verified_gui")
    (ev/"result.json").write_text(json.dumps(row,ensure_ascii=False,indent=2))
    print(json.dumps(row,ensure_ascii=True),flush=True)
    return row

def main():
    if os.getenv("GITHUB_ACTIONS")!="true" or sys.platform!="linux":
        raise SystemExit("Isolated Linux Actions fixture only")
    OUT.mkdir(exist_ok=True); WORK.mkdir(parents=True,exist_ok=False)
    source=WORK/"source";generate("A",source);expected=manifest(source)
    (OUT/"manifest.json").write_text(json.dumps(expected,indent=2))
    (OUT/"environment.json").write_text(json.dumps(dict(os=platform.platform(),cpu=os.cpu_count(),
        run=os.getenv("GITHUB_RUN_ID"),commit=os.getenv("GITHUB_SHA"),poll_seconds=.1,
        mode="default concurrency, isolated passive FTP, binary" if NETEM else "default concurrency, explicit loopback FTP, binary",scope="source-built real GUI only",
        network_profile="Linux NetEm packet delay" if NETEM else "direct loopback",
        target_added_latency_ms=int(os.environ["BENCHMARK_LATENCY_MS"]) if NETEM else 0),indent=2))
    clients=["FTPDX","FileZilla"];rows=[]
    for direction in ["upload","download"]:
        for client in clients:
            rows.append(run_one(client,direction,0,False,source,expected))
            (OUT/"results.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    if all(r["status"]=="verified_gui" for r in rows):
        for direction in ["upload","download"]:
            for n in range(1,6):
                for client in clients if n%2 else clients[::-1]:
                    rows.append(run_one(client,direction,n,True,source,expected))
                    (OUT/"results.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    (OUT/"results.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
