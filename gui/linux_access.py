"""Read visible GUI accessibility information (no transfer API)."""
import sys
import pyatspi
def walk(obj,depth=0):
    if depth>20:return
    try:
        yield obj
        for i in range(min(obj.childCount,300)):
            yield from walk(obj.getChildAtIndex(i),depth+1)
    except Exception:return
app=[a for a in pyatspi.Registry.getDesktop(0) if "filezilla" in (a.name or "").lower()]
nodes=[n for a in app for n in walk(a)]
if sys.argv[1]=="folder":
    # The directory tree and list may both expose a matching node; only a
    # table/list descendant with a visible screen extent qualifies.
    points=[]
    for n in nodes:
        try:
            if n.name!="dir-0000" or not n.getState().contains(pyatspi.STATE_SHOWING):continue
            ancestor=n.parent
            roles=[]
            for _ in range(5):
                roles.append(ancestor.getRoleName())
                ancestor=ancestor.parent
            if "tree" in roles or not any(r in ("table","list","list box","tree table") for r in roles):continue
            r=n.queryComponent().getExtents(pyatspi.DESKTOP_COORDS)
            if r.width>0 and r.height>0:points.append((r.x+r.width//2,r.y+r.height//2))
        except Exception:pass
    points=list(set(points))
    if len(points)!=1:raise SystemExit("Visible source folder control ambiguous or unavailable")
    print(f"{points[0][0]},{points[0][1]}")
else:
    for n in nodes:
        try:
            if n.getState().contains(pyatspi.STATE_SHOWING) and n.name:print(n.name)
        except Exception:pass
