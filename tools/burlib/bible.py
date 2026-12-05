"""Read the head-of-state lines of docs/WORLD_1954.md for leader descriptions.

Only what the generators need: for each `### TAG · Country · LABEL` entry, the text of its
`Head of state`, `Head of government`, `Head of state and government` and `Ruling party` fields,
cleaned of Markdown, source links and divergence references so it reads as in-game text.
"""

from __future__ import annotations

import re
from pathlib import Path

BIBLE_PATH = "docs/WORLD_1954.md"
DESC_FIELDS = ("Head of state and government", "Head of state", "Head of government", "Ruling party")

_ENTRY = re.compile(r"^### ([A-Z][A-Z0-9]{2}) · .+ · \w+\s*$")
_FIELD = re.compile(r"^- \*\*([^*]+?):\*\*\s*(.*)$")
_LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_NOTE = re.compile(r"\s*\*\((?:[^()]|\([^()]*\))*\)\*")          # *(unverified)*, *(composition unverified)*
_DREF = re.compile(r"\s*\((?:[^()]*?\bD-\d\d\b[^()]*?)\)")        # (D-05, D-08), (Supplement ..., D-10)
_FICTIONAL = re.compile(r"\s*\(fictional\)")


def clean(text: str) -> str:
    text = _LINK.sub(r"\1", text)
    text = _NOTE.sub("", text)
    text = _DREF.sub("", text)
    text = _FICTIONAL.sub("", text)
    text = text.replace("`", "").replace("*", "")
    text = re.sub(r"\s+", " ", text).strip()
    return re.sub(r"\s+([.,;:])", r"\1", text)


def read_heads(mod_root) -> dict[str, dict[str, str]]:
    path = Path(mod_root) / BIBLE_PATH
    if not path.is_file():
        return {}
    out: dict[str, dict[str, str]] = {}
    tag, last = None, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            m = _ENTRY.match(line)
            tag = m.group(1) if m else None
            if tag:
                out[tag] = {}
            last = None
            continue
        if tag is None:
            continue
        m = _FIELD.match(line)
        if m:
            last = m.group(1) if m.group(1) in DESC_FIELDS else None
            if last:
                out[tag][last] = m.group(2)
        elif line.startswith("  ") and last:
            out[tag][last] += " " + line.strip()
        else:
            last = None if not line.startswith("  ") else last
    return {t: {k: clean(v) for k, v in f.items()} for t, f in out.items()}


def description(fields: dict[str, str]) -> str:
    """'Head of state: …\\nHead of government: …\\nRuling party: …' in the bible's field order."""
    return "\n".join(f"{k}: {fields[k]}" for k in DESC_FIELDS if fields.get(k))
