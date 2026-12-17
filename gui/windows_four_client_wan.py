"""Four-client native GUI benchmark over calibrated private WAN proxy."""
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
OUT=ROOT/"evidence-wan"
WORK=ROOT/"work/four-client-wan"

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

def fz_unblocked(pid,w):
    """Native main-window readiness; never click through an unknown modal."""
    if not w.is_enabled():return False
    for win in gui.windows(pid,"win32"):
        if win.handle==w.handle or not win.is_visible():continue
        rect=win.rectangle()
        if rect.width()>100 and rect.height()>30 and win.class_name().lower() not in (
                "tooltips_class32","thintwindow","ttbxhintwindow"):
            return False
    return not any(c.is_visible() and c.element_info.name.strip() in (
        "Welcome to FileZilla","Insecure FTP connection")
        for c in w.descendants(control_type="Window"))

def fz_pane_status(w,direction,expected_text):
    """Verify exact status in source pane, not just a visible first row."""
    mid=(w.rectangle().left+w.rectangle().right)/2
    matches=[]
    for c in w.descendants(control_type="Text"):
        if not c.is_visible() or not c.is_enabled():continue
        if c.element_info.name.strip()!=expected_text:continue
        if (c.rectangle().mid_point().x<mid)!=(direction=="upload"):continue
        matches.append(c)
    return len(matches)==1

def fz_prepare_selection(pid,w,direction,port,ev):
    # Welcome may be posted AFTER server login, even after listing completes.
    # Startup acknowledgements and selection remain outside the measured interval.
    deadline=time.monotonic()+60
    stable=None
    selected_text="Selected 83 directories."
    while time.monotonic()<deadline:
        if confirm_known(pid,"FileZilla",port):
            stable=None
            time.sleep(.25)
            continue
        if not fz_unblocked(pid,w):
            stable=None
            time.sleep(.25)
            continue
        if stable is None:stable=time.monotonic()
        if time.monotonic()-stable<2:
            time.sleep(.25)
            continue
        item=source_item(w,direction)
        if item is None or not item.is_enabled():
            time.sleep(.25)
            continue
        if not fz_pane_status(w,direction,"83 directories") and not fz_pane_status(w,direction,selected_text):
            time.sleep(.25)
            continue
        # Check the opposite pane has completed its empty destination listing.
        other="download" if direction=="upload" else "upload"
        if not fz_pane_status(w,other,"Empty directory."):
            time.sleep(.25)
            continue
        w.set_focus()
        item.click_input()
        gui.send_keys("^a")
        time.sleep(.25)
        if confirm_known(pid,"FileZilla",port) or not fz_unblocked(pid,w):
            stable=None
            continue
        if not fz_pane_status(w,direction,selected_text):
            stable=None
            continue
        snapshot(pid,ev,"selected")
        # The screenshot/inventory may take time; verify again immediately.
        if fz_unblocked(pid,w) and fz_pane_status(w,direction,selected_text):
            item=source_item(w,direction)
            if item is not None and item.is_enabled():
                return item
        stable=None
    raise RuntimeError("FileZilla setup: source selection or modal readiness not validated")

def winscp_pane_selection(pid,direction,ev):
    """Resolve the current real directory control, not whole-window geometry."""
    import ctypes
    from ctypes import wintypes
    user32=ctypes.WinDLL("user32",use_last_error=True)
    send=user32.SendMessageTimeoutW
    send.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM,
                   wintypes.UINT,wintypes.UINT,ctypes.POINTER(ctypes.c_size_t)]
    send.restype=wintypes.LPARAM
    def query(handle,message):
        result=ctypes.c_size_t()
        if not send(handle,message,0,0,2,2000,ctypes.byref(result)):
            raise RuntimeError("WinSCP native directory list query timed out")
        return result.value
    target_class="TDirView" if direction=="upload" else "TUnixDirView"
    deadline=time.monotonic()+120
    last={}
    while time.monotonic()<deadline:
        try:
            mains=[w for w in gui.windows(pid) if w.element_info.class_name=="TScpCommanderForm" and w.is_enabled()]
            if len(mains)!=1:
                last={"reason":"main not uniquely enabled","count":len(mains)}
                time.sleep(.3);continue
            w=mains[0]
            panes=[c for c in w.descendants(control_type="List") if c.element_info.class_name==target_class and c.is_visible() and c.is_enabled()]
            if len(panes)!=1:
                last={"reason":"source pane not unique","count":len(panes)}
                time.sleep(.3);continue
            pane=panes[0]
            rect=pane.rectangle()
            items=[]
            for c in w.descendants(control_type="ListItem"):
                if c.element_info.name.strip()!="dir-0000" or not c.is_visible() or not c.is_enabled():continue
                rr=c.rectangle()
                if rr.top>=rect.top and rr.bottom<=rect.bottom and rect.left<=rr.left<rect.right:
                    items.append(c)
            if len(items)!=1:
                last={"reason":"visible row not unique in source pane","count":len(items)}
                time.sleep(.3);continue
            # Native common-control list item count includes the parent entry.
            count=query(pane.handle,0x1004)
            last={"reason":"source listing count","item_count":count,"class":target_class}
            if count not in (83,84):
                time.sleep(.3);continue
            item=items[0]
            rr=item.rectangle()
            # Click the name column inside the actual pane, even if UIA reports
            # a row extending beyond the clipped window. No coordinate guessing.
            x=min(rect.right-3,max(rect.left+3,rr.left+18))
            y=(rr.top+rr.bottom)//2
            w.set_focus()
            from pywinauto import mouse
            mouse.click(coords=(x,y))
            gui.send_keys("^a")
            time.sleep(.25)
            selected=query(pane.handle,0x1032)
            last={"reason":"native selected count","selected":selected,"item_count":count,"class":target_class}
            if selected==83 and w.is_enabled():
                snapshot(pid,ev,"selected")
                if query(pane.handle,0x1032)==83 and w.is_enabled():
                    (ev/"selection-evidence.json").write_text(json.dumps(last,indent=2),encoding="utf-8")
                    return w
        except Exception as exc:
            last={"reason":type(exc).__name__+": "+str(exc)}
        time.sleep(.3)
    (ev/"selection-evidence.json").write_text(json.dumps(last,indent=2),encoding="utf-8")
    raise RuntimeError("WinSCP native source pane selection not validated: "+str(last))


def terminal_state(pid,w,product,diagnostic=None):
    # Observe actual controls; a filesystem match alone is never sufficient.
    info={} if diagnostic is None else diagnostic
    try:
        if not w.is_enabled():
            info["reason"]="main window disabled";return None
        top=gui.windows(pid,"win32")
        # WinSCP may expose auxiliary top-level windows (including a zero-area
        # application owner). Exclude only non-interactive or tooltip windows.
        # A visible non-tooltip auxiliary window with a meaningful rectangle
        # remains a blocker even when disabled.
        windows=[]
        for x in top:
            rect=x.rectangle()
            windows.append(dict(handle=x.handle,title=x.window_text(),
                cls=x.class_name(),visible=x.is_visible(),enabled=x.is_enabled(),
                width=rect.width(),height=rect.height()))
        info["top_windows"]=windows
        blockers=[x for x in windows if x["handle"]!=w.handle and x["visible"]
                  and x["width"]>100 and x["height"]>30
                  and x["cls"].lower() not in ("tooltips_class32","thintwindow","ttbxhintwindow")]
        if blockers:
            info["reason"]="other visible window";return None
        if product=="FileZilla":
            for bar in w.descendants(control_type="StatusBar"):
                if any(c.is_visible() and c.element_info.name.strip()=="Queue: empty" for c in bar.descendants()):
                    info["reason"]="queue empty";return "Queue: empty"
            info["reason"]="queue-empty text absent";return None
        if w.element_info.class_name!="TScpCommanderForm":
            info["reason"]="unexpected main class";return None
        refresh=[c for c in w.descendants(control_type="Button")
                 if c.element_info.name.strip()=="Refresh" and c.is_visible() and c.is_enabled()]
        info["refresh_count"]=len(refresh)
        # One enabled refresh in each pane, both actual directory lists enabled.
        mid=(w.rectangle().left+w.rectangle().right)/2
        panes=[c for c in w.descendants(control_type="List") if c.is_visible() and c.is_enabled()
               and c.rectangle().width()>200 and c.rectangle().height()>200]
        info["list_count"]=len(panes)
        sides=lambda items: {c.rectangle().mid_point().x<mid for c in items}
        if len(refresh)==2 and sides(refresh)=={True,False} and len(panes)==2 and sides(panes)=={True,False}:
            info["reason"]="foreground idle"
            return "Commander foreground idle: both Refresh buttons enabled; no transfer dialog"
        info["reason"]="foreground controls not ready"
    except Exception as exc:
        info["reason"]=type(exc).__name__+": "+str(exc)
    return None

def run(product,exe,direction,source,expected,n,scored):
    tag=f"{'score' if scored else 'preflight'}-{direction}-{n}-{product}"
    folder=WORK/tag;folder.mkdir()
    ev=OUT/tag;ev.mkdir()
    local=source if direction=="upload" else folder/"local"
    remote=folder/"remote"
    if direction=="upload":remote.mkdir()
    else:shutil.copytree(source,remote);local.mkdir()
    dest=remote if direction=="upload" else local
    port=40121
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
    row=dict(run_id=tag,client=product,direction=direction,phase="scored" if scored else "preflight",
             status="automation_error",reason="",seconds_data_ready=None,seconds_gui_complete=None,
             terminal_marker=None,terminal_state_validated=False,ranking_eligible=False,gui_marker_queries=[])
    server=p=None
    log=ev/"server.log"
    try:
        with log.open("w",encoding="utf-8") as sl:
            server=subprocess.Popen([sys.executable,str(ROOT/"wan/server.py"),str(remote),str(port)],
                                    env=env,stdout=sl,stderr=subprocess.STDOUT)
            gui.wait_for(lambda:gui.fixture_ready(server,port))
            p=subprocess.Popen(args,cwd=local)
            deadline=time.monotonic()+120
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
            if product=="FileZilla":
                item=fz_prepare_selection(p.pid,w,direction,port,ev)
                row["selection_validated"]=True
                row["selection_marker"]="Selected 83 directories."
            else:
                w=winscp_pane_selection(p.pid,direction,ev)
                row["selection_validated"]=True
                row["selection_marker"]="WinSCP native selected count: 83"
            start=time.perf_counter()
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
            deadline=start+1500
            sizes={x["path"]:x["bytes"] for x in expected}
            while time.perf_counter()<deadline:
                if p.poll() is not None:raise RuntimeError("GUI exited")
                if product=="FileZilla" and any(
                    win.is_visible() and win.window_text().strip()=="Welcome to FileZilla"
                    for win in gui.windows(p.pid,"win32")):
                    raise RuntimeError("FileZilla startup modal appeared after timer start")
                confirm_known(p.pid,product,port)
                observed=gui.paths_and_sizes(dest)
                if product=="FileZilla" and not observed and time.perf_counter()-start>60:
                    # Distinguish a trigger failure from a long active transfer.
                    traffic=log.read_text(encoding="utf-8",errors="replace")
                    if not any(" "+cmd+" " in traffic for cmd in ("MKD","STOR","RETR")):
                        raise RuntimeError("FileZilla transfer initiation not observed in 60 seconds")
                if observed==sizes:
                    if row["seconds_data_ready"] is None:
                        row["seconds_data_ready"]=time.perf_counter()-start
                    q0=time.perf_counter()
                    diagnostic={}
                    marker=terminal_state(p.pid,w,product,diagnostic)
                    q1=time.perf_counter()
                    row["last_terminal_diagnostic"]=diagnostic
                    row["gui_marker_queries"].append(dict(start_s=q0-start,end_s=q1-start,duration_s=q1-q0,marker_found=bool(marker)))
                    if marker:
                        row["seconds_gui_complete"]=q1-start
                        row["terminal_marker"]=marker
                        row["terminal_state_validated"]=True
                        break
                time.sleep(gui.POLL)
            if row["seconds_data_ready"] is None:
                raise RuntimeError("Expected destination layout not observed")
            time.sleep(1)
            actual=gui.manifest(dest)
            (ev/"actual-manifest.json").write_text(json.dumps(actual,indent=2),encoding="utf-8")
            row["status"]=("verified_gui" if row["terminal_state_validated"] else "verified_data_ready") if actual==expected else "mismatch"
            row["ranking_eligible"]=scored and row["status"]=="verified_gui"
            snapshot(p.pid,ev,"data-ready")
    except Exception as exc:
        row["reason"]=(type(exc).__name__+": "+str(exc)).replace(password,"[redacted]")
        try:
            partial=gui.manifest(dest)
            (ev/"partial-manifest.json").write_text(json.dumps(partial,indent=2),encoding="utf-8")
            row["partial_file_count"]=len(partial)
        except Exception:
            pass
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
    if os.name!="nt" or os.environ.get("GITHUB_ACTIONS")!="true" or not gui.WAN:
        raise SystemExit("Isolated Windows Actions fixture only")
    import platform
    OUT.mkdir(exist_ok=True)
    WORK.mkdir(parents=True,exist_ok=False)
    gui.OUT=OUT
    gui.WORK=WORK
    source=WORK/"source";gui.generate("A",source);expected=gui.manifest(source)
    (OUT/"manifest.json").write_text(json.dumps(expected,indent=2),encoding="utf-8")
    env=dict(os=platform.platform(),cpu=platform.processor(),logical_cpus=os.cpu_count(),
             run=os.environ["GITHUB_RUN_ID"],commit=os.environ["GITHUB_SHA"],
             poll_seconds=gui.POLL,mode="fresh profiles; foreground native GUI; isolated FTP and binary",
             scope="source-built FTPDX/FFFTP; pinned signed distribution WinSCP/FileZilla; GUI only",
             network_profile="TCP stream latency via half-close relay",target_added_latency_ms=int(os.environ["BENCHMARK_LATENCY_MS"]))
    (OUT/"environment.json").write_text(json.dumps(env,indent=2),encoding="utf-8")
    clients=("FTPDX","FFFTP","WinSCP","FileZilla")
    exes=[Path(arg).resolve(strict=True) for arg in sys.argv[1:]]
    if len(exes)!=4:raise SystemExit("Four executables required")
    rows=[]
    def execute(i,direction,n,scored):
        client=clients[i];exe=exes[i]
        row=gui.run_one(client,exe,direction,source,expected,n,scored) if i<2 else run(client,exe,direction,source,expected,n,scored)
        rows.append(row)
        (OUT/"results.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
    for d in ("upload","download"):
        for i in range(4):execute(i,d,0,False)
    if all(r["status"]=="verified_gui" for r in rows):
        for d in ("upload","download"):
            for n in range(1,6):
                k=(n-1)%4
                order=list(range(4))[k:]+list(range(4))[:k]
                if n%2==0:order.reverse()
                for i in order:execute(i,d,n,True)
    # No report until the proxy driver has measured post-run calibration.
    return 0 if len(rows)==48 and all(r["status"]=="verified_gui" for r in rows) else 1

if __name__=="__main__":
    raise SystemExit(main())
