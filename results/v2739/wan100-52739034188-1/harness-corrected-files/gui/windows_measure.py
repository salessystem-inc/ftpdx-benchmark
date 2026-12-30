"""Actual GUI only. Isolated GitHub-hosted Windows runner. No Core/CLI transfers."""
import csv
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

from pywinauto import Desktop
from pywinauto.keyboard import send_keys
from PIL import ImageGrab

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from dataset import generate, manifest

OUT = ROOT / "evidence-windows-gui"
WORK = ROOT / "work/windows-gui"
POLL = .1
WAN = os.environ.get("BENCHMARK_WAN") == "1"
if WAN:
    OUT = ROOT / "evidence-wan"
    WORK = ROOT / "work/wan"

def wait_for(fn, timeout=30):
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        try:
            obj = fn()
            if obj:
                return obj
        except Exception as ex:
            last = type(ex).__name__
        time.sleep(.2)
    raise RuntimeError("UI/fixture condition not observed: " + str(last))

def windows(pid, backend="uia"):
    return Desktop(backend=backend).windows(process=pid, visible_only=True)

def main_window(pid, pattern, backend="uia"):
    return wait_for(lambda: next((w for w in windows(pid, backend)
        if re.search(pattern, w.window_text(), re.I) and w.rectangle().width() > 400), None))

def one(w, title, kind):
    xs = [x for x in w.descendants(control_type=kind) if x.is_visible() and (x.element_info.name == title or x.window_text() == title)]
    if len(xs) != 1:
        raise RuntimeError("Expected unique GUI control: " + title)
    return xs[0]

def screenshot(path):
    try:
        ImageGrab.grab().save(path)
    except Exception:
        pass

def enter_edit(edit, value):
    edit.set_focus()
    native=Desktop(backend="win32").window(handle=edit.handle).wrapper_object()
    native.set_edit_text(str(value))
    native.type_keys("{ENTER}", set_foreground=True)

def fixture_ready(proc, port):
    if proc.poll() is not None:
        raise RuntimeError("FTP fixture stopped")
    try:
        with socket.create_connection(("127.0.0.2" if WAN else "127.0.0.1", port), timeout=.2):
            return True
    except OSError:
        return False

def logged_in(log):
    return log.exists() and "logged in" in log.read_text(errors="replace")

def approve_upload(pid, main_handle, evidence):
    # Only the exact process-owned confirmation on the isolated test fixture.
    # WinForms buttons have WindowsForms10.Button.app.* native class names.
    # Keep this acknowledgement inside the timed transfer interval.
    dialogs=[w for w in windows(pid,"win32")
             if w.handle!=main_handle and w.process_id()==pid
             and w.is_visible() and w.is_enabled()
             and w.window_text() in ("FTPDX - アップロード確認","FTPDX - Upload Confirmation")]
    if len(dialogs)!=1:
        return False
    w=dialogs[0]
    buttons=[b for b in w.descendants()
             if (b.class_name()=="Button" or re.fullmatch(r"WindowsForms10\.Button(?:\..+)?",b.class_name()))
             and b.process_id()==pid and b.is_visible() and b.is_enabled()
             and b.window_text()=="OK"]
    if len(buttons)!=1:
        return False
    w.set_focus()
    buttons[0].click_input()
    evidence.append("Confirmed explicit upload to isolated fixture")
    return True

def ftpdx_prepare(proc, local, direction, password, port, log, actions):
    w = main_window(proc.pid, r"FTPDX v")
    w.set_focus()
    try: w.maximize()
    except Exception: pass
    combo = one(w, "暗号化:", "ComboBox")
    native_combo=Desktop(backend="win32").window(handle=combo.handle).wrapper_object()
    native_combo.select(1)  # native GUI ComboBox selection, explicit plain FTP
    if native_combo.selected_index()!=1:
        raise RuntimeError("Plain FTP GUI selection not confirmed")
    for label,value in (("Host:","127.0.0.1"),("Port:",port),("User:","bench"),("Pass:",password)):
        label_control=one(w,label,"Text")
        lr=label_control.rectangle()
        edits=[x for x in w.descendants(control_type="Edit") if x.is_visible()
               and x.rectangle().left>=lr.right-4 and abs((x.rectangle().top+x.rectangle().bottom)-(lr.top+lr.bottom))<28]
        if not edits: raise RuntimeError("Input field not observed beside "+label)
        field=min(edits,key=lambda x:x.rectangle().left)
        if field.rectangle().left-lr.right>40: raise RuntimeError("Input field geometry mismatch: "+label)
        native=Desktop(backend="win32").window(handle=field.handle).wrapper_object()
        native.set_edit_text(str(value))
        if label!="Pass:" and native.window_text()!=str(value):
            raise RuntimeError("GUI input value not confirmed: "+label)
    one(w, "接続", "Button").click_input()
    wait_for(lambda: logged_in(log))
    wait_for(lambda: one(w,"切断","Button").is_enabled())
    # Path edit is the uppermost unnamed edit on the left pane, above its Select All button.
    buttons = sorted([x for x in w.descendants(control_type="Button")
                      if x.window_text()=="全選択" and x.is_visible()],key=lambda x:x.rectangle().left)
    if len(buttons)!=2:
        raise RuntimeError("Expected two pane Select All controls")
    browse=one(w,"参照...","Button").rectangle()
    edits=[x for x in w.descendants(control_type="Edit") if x.is_visible()
           and x.rectangle().right<=browse.left+3
           and abs((x.rectangle().top+x.rectangle().bottom)-(browse.top+browse.bottom))<20
           and x.rectangle().width()>100]
    if len(edits)!=1: raise RuntimeError("Local path selector ambiguous")
    enter_edit(edits[0], local)
    time.sleep(.7)
    buttons[0 if direction=="upload" else 1].click_input()
    name = "↑ アップロード (左→右)" if direction=="upload" else "↓ ダウンロード (右→左)"
    button = wait_for(lambda: (b if (b:=one(w,name,"Button")).is_enabled() else None))
    actions.append("Actual FTPDX desktop, explicit plain FTP, selected source pane, native transfer button")
    return w, lambda: button.click_input()

def ffftp_prepare(proc, local, direction, log, actions):
    w = main_window(proc.pid, r"FFFTP", "win32")
    wait_for(lambda: logged_in(log), timeout=120)
    # Login precedes FEAT, path discovery and the initial directory listing.
    # Wait for the actual remote path control before touching either pane.
    def initial_listing_ready():
        combos=sorted([x for x in w.descendants() if x.class_name()=="ComboBox" and x.is_visible()],
                      key=lambda x:x.rectangle().left)
        if len(combos)!=2 or not all(x.is_enabled() for x in combos):
            return False
        edit=next(x for x in combos[1].children() if x.class_name()=="Edit")
        return edit.window_text().strip()=="/"
    wait_for(initial_listing_ready,timeout=120)
    w.set_focus()
    try: w.maximize()
    except Exception: pass
    combos = [x for x in w.descendants() if x.class_name()=="ComboBox" and x.control_id()==40007]
    if len(combos)!=1: raise RuntimeError("Expected local path combo")
    edit = next(x for x in combos[0].children() if x.class_name()=="Edit")
    edit.set_edit_text(str(local))
    edit.type_keys("{ENTER}",set_foreground=True)
    def source_pane_ready():
        panes=sorted([x for x in w.descendants() if x.class_name()=="SysListView32Ex" and x.is_visible()],
                     key=lambda x:x.rectangle().left)
        if len(panes)!=2 or not initial_listing_ready():
            return None
        if os.path.normcase(edit.window_text().rstrip("\\/"))!=os.path.normcase(str(local).rstrip("\\/")):
            return None
        return panes[0 if direction=="upload" else 1]
    pane=wait_for(source_pane_ready,timeout=120)
    # Select via the real GUI, not the transfer engine. Require the native
    # toolbar to enable the corresponding transfer action before starting.
    def selected():
        pane.set_focus()
        send_keys("^a")
        name="Upload" if direction=="upload" else "Download"
        ui=Desktop(backend="uia").window(handle=w.handle).wrapper_object()
        return any(x.element_info.name==name and x.is_enabled()
                   for x in ui.descendants(control_type="Button"))
    wait_for(selected,timeout=30)
    actions.append("Actual FFFTP desktop, binary mode; remote path ready and transfer action enabled before timing")
    return w, lambda: send_keys("^u" if direction=="upload" else "^d")

def terminal_marker(client,w,direction,expected_count):
    if client=="FTPDX":
        label="アップロード" if direction=="upload" else "ダウンロード"
        expected=f"{label}完了: 成功 {expected_count:,} / スキップ 0 / 失敗 0"
        try:
            if one(w,"■ 中断","Button").is_enabled(): return None
            for t in w.descendants(control_type="Text"):
                if expected in t.window_text():
                    return t.window_text()
        except Exception:
            return None
        return None
    try:
        bars=[x for x in w.descendants() if x.class_name()=="msctls_statusbar32"]
        if len(bars)!=1: return None
        msg=bars[0].get_part_text(4)
        if msg.strip() in ("Files in queue: 0","転送待ちファイル: 0個"):
            return msg
    except Exception:
        return None
    return None

def paths_and_sizes(root):
    try:
        return {p.relative_to(root).as_posix(): p.stat().st_size for p in root.rglob("*") if p.is_file()}
    except (FileNotFoundError, PermissionError):
        return None

def run_one(client, exe, direction, source, expected, n, scored):
    tag=f"{'score' if scored else 'preflight'}-{direction}-{n}-{client}"
    folder=WORK/tag
    folder.mkdir()
    ev=OUT/tag
    ev.mkdir()
    remote=folder/"remote"
    local=source if direction=="upload" else folder/"local"
    if direction=="upload": remote.mkdir()
    else: shutil.copytree(source,remote); local.mkdir()
    destination=remote if direction=="upload" else local
    password=secrets.token_hex(16)
    env=dict(os.environ,BENCHMARK_PASSWORD=password)
    # All state here belongs to the ephemeral hosted runner, never a user machine.
    if client=="FTPDX":
        appdata=Path(os.environ["APPDATA"])/"FTPDX"
        if appdata.exists():
            shutil.move(str(appdata),str(folder/"previous-ftpdx-profile"))
    if WAN:
        port=40121
    else:
        with socket.socket() as s:
            s.bind(("127.0.0.1",0))
            port=s.getsockname()[1]
    proc=server=None
    elapsed=None
    terminal_elapsed=None
    marker=None
    status="automation_error"
    actions=[]
    reason=""
    server_path=ev/"server.log"
    before_sizes={x["path"]:x["bytes"] for x in expected}
    with server_path.open("w",encoding="utf-8") as sl:
        try:
            server=subprocess.Popen([sys.executable,str(ROOT/("wan/server.py" if WAN else "pilot/server.py")),str(remote),str(port)],
                                    env=env,stdout=sl,stderr=subprocess.STDOUT)
            wait_for(lambda: fixture_ready(server,port))
            args=[str(exe)]
            if client=="FFFTP":
                # Connection launch only; transfer is triggered solely through visible GUI.
                args+=["-n",str(folder/"profile.ini"),"-b","--saveoff",f"ftp://bench:{password}@127.0.0.1:{port}/"]
            proc=subprocess.Popen(args,cwd=local,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            if client=="FTPDX":
                w,trigger=ftpdx_prepare(proc,local,direction,password,port,server_path,actions)
            else:
                w,trigger=ffftp_prepare(proc,local,direction,server_path,actions)
            screenshot(ev/"before.png")
            start=time.perf_counter()
            trigger()
            deadline=start+(1500 if WAN else 120)
            while time.perf_counter()<deadline:
                if proc.poll() is not None:
                    raise RuntimeError("Desktop process exited")
                if client=="FTPDX" and direction=="upload":
                    approve_upload(proc.pid,w.handle,actions)
                if paths_and_sizes(destination)==before_sizes:
                    if elapsed is None:
                        elapsed=time.perf_counter()-start
                    marker=terminal_marker(client,w,direction,len(expected))
                    if marker:
                        terminal_elapsed=time.perf_counter()-start
                        break
                time.sleep(POLL)
            if elapsed is None:
                raise RuntimeError("Expected destination layout not observed")
            time.sleep(1)
            actual=manifest(destination)
            (ev/"actual-manifest.json").write_text(json.dumps(actual,indent=2),encoding="utf-8")
            if actual!=expected:
                status="mismatch"
            else:
                status="verified_gui" if marker is not None else "verified_data_ready"
            screenshot(ev/"after.png")
            # Terminal GUI state is separately collected. It is NOT silently inferred from file sizes.
            try:
                controls=[{"name":x.window_text(),"enabled":x.is_enabled()}
                          for x in windows(proc.pid)[0].descendants(control_type="Button")]
                (ev/"terminal-controls.json").write_text(json.dumps(controls,ensure_ascii=False,indent=2),encoding="utf-8")
            except Exception: pass
        except Exception as e:
            reason=(type(e).__name__+": "+str(e)).replace(password,"[redacted]")
            screenshot(ev/"error.png")
            if proc is not None and proc.poll() is None:
                try:
                    evidence=[]
                    for win in windows(proc.pid):
                        for x in win.descendants():
                            rect=x.rectangle()
                            evidence.append({"name":str(x.element_info.name).replace(password,"[redacted]"),
                                "type":x.element_info.control_type,"class":x.element_info.class_name,
                                "visible":x.is_visible(),"enabled":x.is_enabled(),
                                "rect":[rect.left,rect.top,rect.right,rect.bottom]})
                    (ev/"gui-control-inventory.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding="utf-8")
                except Exception: pass
        finally:
            if proc and proc.poll() is None:
                proc.terminate()
                try: proc.wait(timeout=8)
                except subprocess.TimeoutExpired: proc.kill(); proc.wait()
            if server and server.poll() is None:
                server.terminate(); server.wait(timeout=8)
    # Do not publish credentials or previous profile directories.
    server_path.write_text(server_path.read_text(errors="replace").replace(password,"[redacted]"),encoding="utf-8")
    row={"run_id":tag,"client":client,"direction":direction,"phase":"scored" if scored else "preflight",
         "seconds_data_ready":elapsed,"seconds_gui_complete":terminal_elapsed,
         "status":status,"reason":reason,"actions":actions,
         "terminal_marker":marker,"terminal_state_validated":marker is not None,
         "ranking_eligible":scored and status=="verified_gui"}
    (ev/"result.json").write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(row,ensure_ascii=True),flush=True)
    return row

def main():
    if os.name!="nt" or os.environ.get("GITHUB_ACTIONS")!="true":
        raise SystemExit("Only run on the isolated Windows Actions fixture")
    WORK.mkdir(parents=True,exist_ok=False)
    OUT.mkdir(exist_ok=True)
    source=WORK/"source"
    generate("A",source)
    expected=manifest(source)
    (OUT/"manifest.json").write_text(json.dumps(expected,indent=2),encoding="utf-8")
    products={"FTPDX":Path(sys.argv[1]).resolve(strict=True),"FFFTP":Path(sys.argv[2]).resolve(strict=True)}
    (OUT/"environment.json").write_text(json.dumps({"os":platform.platform(),"cpu":platform.processor(),
        "logical_cpus":os.cpu_count(),"run":os.environ.get("GITHUB_RUN_ID"),"commit":os.environ.get("GITHUB_SHA"),
        "poll_seconds":POLL,"mode":"factory defaults except explicit isolated FTP and binary transfer",
        "scope":"real GUI transfer; external timer from native command to full layout and terminal UI marker",
        "network_profile":"TCP stream latency via Toxiproxy" if WAN else "direct loopback",
        "target_added_latency_ms":int(os.environ["BENCHMARK_LATENCY_MS"]) if WAN else 0},indent=2))
    results=[]
    for direction in ("upload","download"):
        for client,exe in products.items():
            results.append(run_one(client,exe,direction,source,expected,0,False))
            (OUT/"results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
    preflight_ok=all(r["status"]=="verified_gui" for r in results)
    if preflight_ok:
        for direction in ("upload","download"):
            for n in range(1,6):
                order=list(products)
                if n%2==0: order.reverse()
                for client in order:
                    results.append(run_one(client,products[client],direction,source,expected,n,True))
                    (OUT/"results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
    (OUT/"results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
    import statistics
    scores=[r for r in results if r["phase"]=="scored"]
    eligible=preflight_ok and len(scores)==20 and all(r["ranking_eligible"] for r in scores)
    report=["# Windows GUI comparison / Windows GUI比較", "",
        "Developer-commissioned, AI-authored automation executed on GitHub Actions. Not independent certification.",
        "Actual source-built desktop executables only; no Core API or CLI transfers. FTP loopback, dataset A, fresh profile and destination, default concurrency. External GUI-command-to-completion timing, with full SHA-256 verification after timing.",
        "TCP stream latency profile; final calibration and report validation required." if WAN else "Direct loopback.",
        "実際のGUI操作のみ。全件照合とGUI完了表示の両方を確認。", "",
        "Formal scored comparison eligible: "+("YES" if eligible else "NO"), "",
        "| Client | Direction | Verified / attempted scored | Median seconds |",
        "|---|---|---:|---:|"]
    for client in products:
        for direction in ("upload","download"):
            group=[r for r in scores if r["client"]==client and r["direction"]==direction]
            valid=[r["seconds_gui_complete"] for r in group if r["ranking_eligible"]]
            median=f"{statistics.median(valid):.3f}" if eligible else "N/A"
            report.append(f"| {client} | {direction} | {len(valid)}/{len(group)} | {median} |")
    report += ["", "Unsuccessful automation is not a product failure. All attempted results and screenshots are retained in the artifact.",
        "操作不成立は製品不具合・低性能とみなさない。条件不成立時は順位・比較速度を公表しない。"]
    (OUT/"REPORT.md").write_text("\n".join(report)+"\n",encoding="utf-8")
    (OUT/"eligibility.json").write_text(json.dumps({"eligible":eligible,"preflight_ok":preflight_ok,"scored_attempts":len(scores)},indent=2),encoding="utf-8")
    print("\n".join(report),flush=True)
    return 0 if eligible else 1

if __name__=="__main__":
    raise SystemExit(main())
