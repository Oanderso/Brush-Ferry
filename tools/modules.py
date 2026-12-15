#!/usr/bin/env python3
"""Inspect, extract or rebuild Brush Ferry's embedded source modules using Python 3."""
import argparse
import json
import re
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_HTML = ROOT / "BrushFerry.html"
MARKER = "modules="
END = "const urls={};"


def read_app(path):
    source = path.read_text(encoding="utf-8")
    start = source.index(MARKER, source.index("const binary=")) + len(MARKER)
    modules, consumed = json.JSONDecoder().raw_decode(source[start:])
    end = start + consumed
    if not isinstance(modules, dict) or not source[end:].lstrip().startswith(";"):
        raise ValueError("Unexpected embedded module layout")
    return source[:start], modules, source[end:]


def validate(modules):
    for name, code in modules.items():
        p = PurePosixPath(name)
        if p.is_absolute() or ".." in p.parts or not name.startswith("lib/") or not name.endswith(".js"):
            raise ValueError(f"Unexpected module path: {name}")
        if not isinstance(code, str):
            raise ValueError(f"Invalid module text: {name}")
        for dep in re.findall(r"""from\s+['"](\.[^'"]+\.js)['"]""", code):
            import posixpath
            resolved = posixpath.normpath(posixpath.join(str(p.parent), dep))
            if resolved not in modules:
                raise ValueError(f"{name}: missing relative dependency {resolved}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--html", type=Path, default=DEFAULT_HTML)
    sub = ap.add_subparsers(dest="action", required=True)
    sub.add_parser("check", help="Check embedded module paths and imports")
    sub.add_parser("list", help="List embedded module paths")
    extract = sub.add_parser("extract", help="Extract readable JavaScript into a new directory")
    extract.add_argument("directory", type=Path)
    rebuild = sub.add_parser("rebuild", help="Repack extracted modules into a new HTML file")
    rebuild.add_argument("directory", type=Path)
    rebuild.add_argument("output", type=Path)
    args = ap.parse_args()
    prefix, modules, suffix = read_app(args.html)
    validate(modules)
    if args.action == "list":
        print("\n".join(modules))
        return
    if args.action == "extract":
        args.directory.mkdir(parents=True, exist_ok=False)
        for name, code in modules.items():
            dest = args.directory / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(code, encoding="utf-8", newline="\n")
    elif args.action == "rebuild":
        modules = {p.relative_to(args.directory).as_posix(): p.read_text(encoding="utf-8")
                   for p in sorted((args.directory / "lib").rglob("*.js"))}
        validate(modules)
        if not modules:
            raise ValueError("No JavaScript modules in extracted lib directory")
        packed = json.dumps(modules, ensure_ascii=True).replace("<", r"\u003c")
        with args.output.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(prefix + packed + suffix)
    print(f"{args.action}: {len(modules)} embedded modules OK")


if __name__ == "__main__":
    main()
