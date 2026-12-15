"""Deterministic synthetic fixtures and exact tree verification."""
import argparse
import hashlib
import json
from pathlib import Path

CASES = json.loads((Path(__file__).resolve().parents[1] / "datasets/cases.json").read_text())["cases"]

def manifest(root):
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("Expected real directory")
    result = []
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError("Symlinks are not permitted")
        if p.is_dir():
            continue
        if not p.is_file():
            raise ValueError("Non-regular file")
        h = hashlib.sha256()
        size = 0
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
                size += len(chunk)
        result.append({"path": p.relative_to(root).as_posix(), "bytes": size, "sha256": h.hexdigest()})
    return result

def generate(case, root):
    c = CASES[case]
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    q, r = divmod(c["bytes"], c["files"])
    for i in range(c["files"]):
        folder = root / f"dir-{i % c['folders']:04d}"
        folder.mkdir(exist_ok=True)
        size = q + (i < r)
        text = c["kind"] == "text" or (c["kind"] == "mixed" and i % 2 == 0)
        p = folder / f"file-{i:06d}.{'txt' if text else 'bin'}"
        with p.open("xb") as f:
            offset = 0
            while offset < size:
                n = min(1024 * 1024, size - offset)
                if text:
                    line = f"synthetic benchmark record {i:06d}\n".encode()
                    data = (line * ((n + len(line) - 1) // len(line)))[:n]
                else:
                    data = hashlib.shake_256(f"ftpdx-benchmark-v1:{case}:{i}:{offset}".encode()).digest(n)
                f.write(data)
                offset += n
    print(f"Generated {c['files']} files / {c['bytes']} bytes")

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="action", required=True)
    g = sub.add_parser("generate")
    g.add_argument("case", choices=CASES)
    g.add_argument("root", type=Path)
    for name in ("manifest", "verify"):
        a = sub.add_parser(name)
        a.add_argument("root", type=Path)
        a.add_argument("output", type=Path)
    a = p.parse_args()
    if a.action == "generate":
        generate(a.case, a.root)
        return 0
    if a.output.resolve().is_relative_to(a.root.resolve()):
        p.error("Manifest must be outside the verified tree")
    records = manifest(a.root)
    if a.action == "manifest":
        with a.output.open("x", encoding="utf-8") as f:
            json.dump(records, f, indent=2)
        print(f"Manifest: {len(records)} files")
        return 0
    expected = json.loads(a.output.read_text(encoding="utf-8"))
    ok = records == expected
    print(json.dumps({"verified": ok, "actual_files": len(records), "expected_files": len(expected)}))
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
