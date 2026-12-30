"""Render only validated same-runner GUI measurements; otherwise show status."""
import argparse
import html
import json
import math
import statistics
import sys
from pathlib import Path

def read_json(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def report(root, clients):
    rows = read_json(root / "results.json") if (root / "results.json").exists() else []
    expected = read_json(root / "manifest.json") if (root / "manifest.json").exists() else None
    env = read_json(root / "environment.json") if (root / "environment.json").exists() else {}
    scores = [r for r in rows if r.get("phase") == "scored"]
    pre = [r for r in rows if r.get("phase") == "preflight"]
    groups = {(c,d): [] for c in clients for d in ("upload","download")}
    def valid(r):
        try:
            t = float(r["seconds_gui_complete"])
            name = r["run_id"]
            if Path(name).name != name or name in (".",".."): return False
            observed = read_json(root / name / "actual-manifest.json")
            return (r.get("status") == "verified_gui" and r.get("terminal_state_validated") is True
                    and bool(r.get("terminal_marker")) and math.isfinite(t) and t > 0
                    and expected is not None and len(expected) == 525
                    and sum(x["bytes"] for x in expected) == 18000000 and observed == expected)
        except (KeyError, ValueError, TypeError, OSError): return False
    for r in scores:
        k = (r.get("client"),r.get("direction"))
        if k in groups: groups[k].append(r)
    prekeys = {(r.get("client"),r.get("direction")) for r in pre}
    ids = [r.get("run_id") for r in rows]
    eligible = (len(pre)==len(groups) and prekeys==set(groups) and all(valid(r) for r in pre)
        and len(scores)==5*len(groups) and len(set(ids))==len(ids)
        and all(len(g)==5 and all(valid(r) and r.get("ranking_eligible") is True for r in g) for g in groups.values()))
    # Source provenance must be present in the same evidence directory.
    provenance = {}
    for p in root.glob("*"):
        if p.is_file() and p.suffix == ".txt" and ("source" in p.name or "commit" in p.name or "sha256" in p.name or "compiler" in p.name):
            provenance[p.name] = p.read_text(encoding="utf-8-sig",errors="replace").strip()
    eligible = eligible and bool(provenance) and bool(env.get("run")) and bool(env.get("commit"))
    summary=[]
    for (client,direction),g in groups.items():
        values=[float(r["seconds_gui_complete"]) for r in g if valid(r)]
        summary.append({"client":client,"direction":direction,"attempts":len(g),"verified":len(values),
                        "median_seconds":statistics.median(values) if eligible else None,
                        "min_seconds":min(values) if eligible else None,"max_seconds":max(values) if eligible else None})
    doc={"eligible":eligible,"environment":env,"source_evidence":provenance,"summary":summary}
    (root/"eligibility.json").write_text(json.dumps({"eligible":eligible,"preflight_attempts":len(pre),"scored_attempts":len(scores)},indent=2),encoding="utf-8")
    (root/"summary.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding="utf-8")
    run = str(env.get("run",""))
    run_url = "https://github.com/salessystem-inc/ftpdx-benchmark/actions/runs/" + run if run.isdigit() else ""
    status = "Validated / 検証成立" if eligible else "Not qualified / 正式比較不成立"
    note = "Actual GUI-to-GUI, same runner, fresh destination, loopback FTP, 525 files / 18,000,000 bytes. Five verified scored trials per product/direction. AI-authored, developer-commissioned test, not independent certification."
    lines=["# GUI benchmark / GUI性能比較","",status,"",note,"",
           "同一runnerの完成品GUI同士。全件SHA-256照合とGUI完了表示を必須とする。CLI/Core測定を混在させない。","",
           f"Actions: {run_url}","",
           "| Client | Direction | Verified/attempted | Median s | Min s | Max s |","|---|---|---:|---:|---:|---:|"]
    def fmt(x): return "N/A" if x is None else f"{x:.3f}"
    for s in summary:
        lines.append(f"| {s['client']} | {s['direction']} | {s['verified']}/{s['attempts']} | {fmt(s['median_seconds'])} | {fmt(s['min_seconds'])} | {fmt(s['max_seconds'])} |")
    lines += ["","## Preflight / 事前検証",""]
    for r in pre:
        lines.append(f"- {r.get('client')} {r.get('direction')}: {r.get('status')}; {r.get('reason','')}")
    lines += ["","## Environment and source provenance / 測定環境・ソース証跡","",
              "OS: "+str(env.get("os","unrecorded")),
              "","Run: "+str(env.get("run","unrecorded")),
              "","Harness commit: "+str(env.get("commit","unrecorded")),
              "","Mode: "+str(env.get("mode","unrecorded")),"",
              "The measured interval includes native GUI initiation and confirmation, when present, through observed completion. Connection and initial selection are outside timing. No Internet-speed or universal ranking claim.",""]
    for name,value in sorted(provenance.items()):
        # Source hashes and compiler evidence only; no profile or credential data.
        lines += ["**"+name+"**","", "    "+value.replace("\n","\n    "),""]
    lines += ["","Setup or automation failures are not product performance failures. All attempts are retained. See summary.json, results.json, source/build evidence and per-run manifests."]
    (root/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    esc=lambda x: html.escape(str(x))
    table="".join("<tr>"+ "".join("<td>"+esc(x)+"</td>" for x in [s["client"],s["direction"],f"{s['verified']}/{s['attempts']}",fmt(s["median_seconds"]),fmt(s["min_seconds"]),fmt(s["max_seconds"])])+"</tr>" for s in summary)
    # Same scale within each direction, zero baseline, identical bar styling.
    # No bars or numeric placeholders for an unqualified comparison.
    charts=[]
    if eligible:
        for direction,caption in (("upload","アップロード / Upload"),("download","ダウンロード / Download")):
            g=[x for x in summary if x["direction"]==direction]
            scale=max(x["max_seconds"] for x in g)
            parts=[f'<section class="chart"><h2>{esc(caption)}</h2><p>中央値（秒） / Median seconds — shorter is better</p><div class="axis"><span>0</span><span>{scale:.3f} s</span></div>']
            for x in g:
                width=100*x["median_seconds"]/scale
                lo=100*x["min_seconds"]/scale
                hi=100*x["max_seconds"]/scale
                parts.append(f'<div class="barrow"><strong>{esc(x["client"])}</strong><div class="track"><div class="bar" style="width:{width:.8f}%"></div><div class="range" style="left:{lo:.8f}%;width:{hi-lo:.8f}%"></div></div><span>{x["median_seconds"]:.3f} s</span></div>')
            parts.append('<p class="small">細線：最小〜最大 / thin line: observed min–max</p></section>')
            charts.append("".join(parts))
    else:
        charts.append('<section class="chart"><h2>比較グラフ / Comparison charts</h2><p>正式測定の条件未成立。速度グラフは表示しません。 / No qualified measurements; no speed bars are displayed.</p></section>')
    chart_html="".join(charts)
    # Standalone SVGs render directly inside the GitHub README. Remove any old
    # graph if an evidence set fails validation, rather than showing stale bars.
    for direction,caption in (("upload","Upload / アップロード"),("download","Download / ダウンロード")):
        svg_path=root/(direction+".svg")
        if not eligible:
            svg_path.unlink(missing_ok=True)
            continue
        group=[x for x in summary if x["direction"]==direction]
        scale=max(x["max_seconds"] for x in group)
        height=112+len(group)*64
        elements=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {height}" role="img" aria-label="{esc(caption)}: median seconds, lower is better">',
            f'<rect width="840" height="{height}" rx="8" fill="white"/>',
            f'<text x="20" y="28" font-family="sans-serif" font-size="19" font-weight="bold" fill="#17243a">{esc(caption)}</text>',
            '<text x="20" y="48" font-family="sans-serif" font-size="13" fill="#526175">Median seconds · thin line: min–max · shorter is better</text>',
            '<text x="160" y="70" font-family="sans-serif" font-size="12" fill="#526175">0</text>',
            f'<text x="700" y="70" text-anchor="end" font-family="sans-serif" font-size="12" fill="#526175">{scale:.3f} s</text>']
        for i,row in enumerate(group):
            y=82+i*64
            w=540*row["median_seconds"]/scale
            lo=160+540*row["min_seconds"]/scale
            hi=160+540*row["max_seconds"]/scale
            elements += [
                f'<text x="20" y="{y+19}" font-family="sans-serif" font-size="14" fill="#17243a">{esc(row["client"])}</text>',
                f'<rect x="160" y="{y}" width="540" height="28" rx="3" fill="#edf1f6"/>',
                f'<rect x="160" y="{y}" width="{w:.5f}" height="28" rx="3" fill="#376ba6"/>',
                f'<path d="M {lo:.5f} {y+14} H {hi:.5f} M {lo:.5f} {y+7} v 14 M {hi:.5f} {y+7} v 14" stroke="#17243a" stroke-width="2" fill="none"/>',
                f'<text x="715" y="{y+19}" font-family="sans-serif" font-size="14" fill="#17243a">{row["median_seconds"]:.3f} s</text>']
        elements.append("</svg>")
        svg_path.write_text("".join(elements),encoding="utf-8")
    if eligible:
        md=(root/"REPORT.md").read_text(encoding="utf-8")
        (root/"REPORT.md").write_text(md+"\n## Comparison charts / 比較グラフ\n\n![Upload median and range](upload.svg)\n\n![Download median and range](download.svg)\n",encoding="utf-8")
    detail=html.escape(json.dumps(doc,ensure_ascii=False,indent=2))
    page=f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FTPDX GUI Benchmark</title><style>body{{font:16px/1.65 system-ui,sans-serif;max-width:1080px;margin:40px auto;padding:0 20px;color:#17243a}}h1{{font-size:32px}}table{{border-collapse:collapse;width:100%}}td,th{{padding:12px;border-bottom:1px solid #dbe3ed;text-align:left}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f6fa;padding:18px}}a{{color:#174fa2}}.status{{font-weight:700}}.chart{{margin:24px 0;padding:16px 0;border-top:1px solid #dbe3ed}}.barrow{{display:grid;grid-template-columns:minmax(84px,140px) 1fr 85px;gap:12px;align-items:center;margin:14px 0}}.track{{position:relative;height:26px;background:#edf1f6}}.bar{{height:100%;background:#376ba6}}.range{{position:absolute;top:12px;border-top:2px solid #17243a}}.axis{{display:flex;justify-content:space-between;margin-left:152px;margin-right:97px;font-size:12px}}.small{{font-size:13px;color:#526175}}@media(max-width:560px){{.barrow{{grid-template-columns:80px 1fr 75px;gap:6px}}.axis{{margin-left:86px;margin-right:81px}}}}</style><h1>FTPDX GUI Benchmark</h1><p class="status">{esc(status)}</p><p>{esc(note)}</p><p>正式比較不成立時には速度数値・順位を表示しません。</p><p><a href="{esc(run_url)}">GitHub Actions evidence</a></p>{chart_html}<table><thead><tr><th>Client</th><th>Direction</th><th>Verified</th><th>Median (s)</th><th>Min</th><th>Max</th></tr></thead><tbody>{table}</tbody></table><h2>Verification / 証跡</h2><pre>{detail}</pre></html>"""
    (root/"index.html").write_text(page,encoding="utf-8")
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8",errors="backslashreplace")
    print("\n".join(lines))
    return eligible

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root",type=Path);p.add_argument("clients",nargs="+")
    a=p.parse_args()
    raise SystemExit(0 if report(a.root,a.clients) else 1)

