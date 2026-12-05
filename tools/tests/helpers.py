"""Shared test helpers. Tests run with:  python3 -m unittest discover -s tools/tests -t tools"""

import hashlib
import os
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

BOM = "﻿"


def write(base, rel, text=None, raw=None, bom=False):
    p = Path(base) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if raw is not None:
        p.write_bytes(raw)
    else:
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write((BOM if bom else "") + text)
    return p


def tree_hash(root) -> str:
    """Hash of every file's path, size, mtime and content under root."""
    h = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            p = Path(dirpath) / name
            st = p.stat()
            h.update(str(p.relative_to(root)).encode())
            h.update(str(st.st_size).encode())
            h.update(str(st.st_mtime_ns).encode())
            h.update(p.read_bytes())
    return h.hexdigest()
