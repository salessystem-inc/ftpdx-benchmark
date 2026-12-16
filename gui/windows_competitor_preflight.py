"""Competitor native GUI adapter preflight, not a scored benchmark.
All transfers use newly generated synthetic files and a loopback-only fixture.
"""
import base64
import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path
from xml.etree import ElementTree as ET

import windows_measure as gui

ROOT=gui.ROOT
OUT=ROOT/"evidence-competitors"
WORK=ROOT/"work/competitors"

def snapshot(pid,ev,name):
    gui.screenshot(ev/(name+".png"))
    rows=[]
    for w in gui.windows(pid):
        for c in [w]+w.descendants():
            try:
                if not c.is_visible(): continue
                r=c.rectangle()
                rows.append(dict(name=c.element_info.name if c.element_info.control_type!="Edit" else "[edit]",
                    kind=c.element_info.control_type,cls=c.element_info.class_name,
                    enabled=c.is_enabled(),rect=[r.left,r.top,r.right,r.bottom]))
            except Exception:
                continue
    (ev/(name+".json")).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")

def fz_profile(root,port,password,local):
    root.mkdir(parents=True)
    doc=ET.Element("FileZilla3")
    sites=ET.SubElement(doc,"Servers")
    server=ET.SubElement(sites,"Server")
    for k,v in {"Host":"127.0.0.1","Port":str(port),"Protocol":"6","Type":"0",
                "User":"bench","Logontype":"1","Name":"Benchmark","LocalDir":str(local),
                "PasvMode":"MODE_PASSIVE","EncodingType":"Auto","SyncBrowsing":"0","DirectoryComparison":"0"}.items():
        ET.SubElement(server,k).text=v
    ET.SubElement(server,"Pass",{"encoding":"base64"}).text=base64.b64encode(password.encode()).decode()
    ET.ElementTree(doc).write(root/"sitemanager.xml",encoding="utf-8",xml_declaration=True)
    cfg=ET.Element("FileZilla3")
    settings=ET.SubElement(cfg,"Settings")
    ET.SubElement(settings,"Setting",{"name":"Ascii Binary mode"}).text="2"
    ET.ElementTree(cfg).write(root/"filezilla.xml",encoding="utf-8",xml_declaration=True)

def confirm_known(pid,product,port):
    # Native Win32 top-level dialogs: UIA may nest the modal inside the
    # disabled main window. Only accept exact enabled, process-owned dialogs.
    titles={"FileZilla":("Welcome to FileZilla","Insecure FTP connection"),
            "WinSCP":("Upload","Download")}
    for title in titles[product]:
        for w in gui.windows(pid,"win32"):
            if w.window_text().strip()!=title or not w.is_enabled():continue
            if title=="Insecure FTP connection":
                texts=[c.window_text().strip() for c in w.descendants()]
                if "127.0.0.1" not in texts or str(port) not in texts:continue
            matches=[b for b in w.descendants()
                     if b.is_visible() and b.is_enabled() and b.window_text().replace("&","")=="OK"]
            if len(matches)==1:
                w.set_focus()
                matches[0].click_input()
                return True
    return False

def source_item(w,direction):
    mid=(w.rectangle().left+w.rectangle().right)/2
    items=[]
    for c in w.descendants():
        try:
            if c.element_info.control_type not in ("ListItem","DataItem"): continue
            if c.element_info.name.strip()!="dir-0000" or not c.is_visible():continue
            r=c.rectangle()
            if (r.mid_point().x<mid)!=(direction=="upload"):continue
            if r.width()>0 and r.height()>0:items.append(c)
        except Exception:continue
    return items[0] if len(items)==1 else None

def run(product,exe,direction,source,expected):
    folder=WORK/(product+"-"+direction);folder.mkdir()
    ev=OUT/(product+"-"+direction);ev.mkdir()
    local=source if direction=="upload" else folder/"local"
    remote=folder/"remote"
    if direction=="upload":remote.mkdir()
    else:shutil.copytree(source,remote);local.mkdir()
    dest=remote if direction=="upload" else local
    with socket.socket() as s:
        s.bind(("127.0.0.1",0));port=s.getsockname()[1]
    password=secrets.token_hex(16)
    env=dict(os.environ,BENCHMARK_PASSWORD=password)
    # Save no real user credentials; only the temporary hosted runner profile.
    if product=="FileZilla":
        profile=Path(os.environ["APPDATA"])/"FileZilla"
        if profile.exists():shutil.move(str(profile),str(folder/"old-profile"))
        fz_profile(profile,port,password,local)
        args=[str(exe),"--site=0/Benchmark","--local="+str(local)]
    else:
        # WinSCP requires the explicitly specified INI file to exist.
        (folder/"winscp.ini").write_text("",encoding="utf-8")
        args=[str(exe),f"ftp://bench:{password}@127.0.0.1:{port}/",
              "/newinstance","/ini="+str(folder/"winscp.ini"),"/passive=on",
              "/rawsettings","LocalDirectory="+str(local),
              "/rawtransfersettings","TransferMode=0"]
    row=dict(product=product,direction=direction,status="automation_error",reason="",
             manifest_match=False,terminal_marker=None,scored=False)
    server=p=None
    log=ev/"server.log"
    try:
        with log.open("w",encoding="utf-8") as sl:
            server=subprocess.Popen([sys.executable,str(ROOT/"pilot/server.py"),str(remote),str(port)],
                                    env=env,stdout=sl,stderr=subprocess.STDOUT)
            gui.wait_for(lambda:gui.fixture_ready(server,port))
            p=subprocess.Popen(args,cwd=local)
            deadline=time.monotonic()+60
            while time.monotonic()<deadline and not gui.logged_in(log):
                if p.poll() is not None:raise RuntimeError("GUI exited")
                confirm_known(p.pid,product,port)
                time.sleep(.3)
            if not gui.logged_in(log):raise RuntimeError("Fixture login not observed")
            w=gui.main_window(p.pid,product)
            w.set_focus()
            try:w.maximize()
            except Exception:pass
            time.sleep(2)
            snapshot(p.pid,ev,"connected")
            item=gui.wait_for(lambda:source_item(w,direction),timeout=20)
            item.click_input()
            gui.send_keys("^a")
            snapshot(p.pid,ev,"selected")
            if product=="WinSCP":
                gui.send_keys("{F5}")
            else:
                # Use actual visible selected source row; drag to opposite pane.
                # Do not issue a transfer command through CLI or library.
                from pywinauto import mouse
                pt=item.rectangle().mid_point()
                rect=w.rectangle()
                dst=(int(rect.left+rect.width()*(.75 if direction=="upload" else .25)),pt.y+55)
                mouse.move(coords=(pt.x,pt.y))
                mouse.press(coords=(pt.x,pt.y))
                try:
                    mouse.move(coords=(pt.x+10,pt.y+3));time.sleep(.15)
                    mouse.move(coords=dst);time.sleep(.25)
                finally:mouse.release(coords=dst)
            deadline=time.monotonic()+120
            sizes={x["path"]:x["bytes"] for x in expected}
            while time.monotonic()<deadline:
                if p.poll() is not None:raise RuntimeError("GUI exited")
                confirm_known(p.pid,product,port)
                if gui.paths_and_sizes(dest)==sizes:
                    time.sleep(1)
                    actual=gui.manifest(dest)
                    (ev/"actual-manifest.json").write_text(json.dumps(actual,indent=2),encoding="utf-8")
                    row["manifest_match"]=actual==expected
                    row["status"]="verified_data_only" if actual==expected else "mismatch"
                    # Deliberately no completion inference from files alone.
                    snapshot(p.pid,ev,"data-ready")
                    break
                time.sleep(.25)
            else:raise RuntimeError("Expected destination layout not observed")
    except Exception as exc:
        row["reason"]=(type(exc).__name__+": "+str(exc)).replace(password,"[redacted]")
        if p and p.poll() is None:
            try:snapshot(p.pid,ev,"error")
            except Exception:pass
    finally:
        for proc in (p,server):
            if proc and proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=8)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()
        # Remove synthetic credential from all text evidence before upload.
        for path in ev.glob("*"):
            if path.suffix in (".json",".log"):
                path.write_text(path.read_text(errors="replace").replace(password,"[redacted]"),encoding="utf-8")
    (ev/"result.json").write_text(json.dumps(row,indent=2),encoding="utf-8")
    print(json.dumps(row),flush=True)
    return row

def main():
    if os.name!="nt" or os.environ.get("GITHUB_ACTIONS")!="true" or gui.WAN:
        raise SystemExit("Isolated Windows Actions fixture only")
    OUT.mkdir(exist_ok=True)
    WORK.mkdir(parents=True,exist_ok=False)
    source=WORK/"source";gui.generate("A",source);expected=gui.manifest(source)
    (OUT/"manifest.json").write_text(json.dumps(expected,indent=2),encoding="utf-8")
    rows=[]
    for product,arg in zip(("WinSCP","FileZilla"),sys.argv[1:]):
        exe=Path(arg).resolve(strict=True)
        for direction in ("upload","download"):
            rows.append(run(product,exe,direction,source,expected))
            (OUT/"results.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
    return 0 if len(rows)==4 and all(r["manifest_match"] for r in rows) else 1

if __name__=="__main__":
    raise SystemExit(main())
