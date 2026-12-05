"""Reader for Paradox localisation files (`*_l_<language>.yml`).

Format (one entry per line, one space of indentation by convention):

    l_english:
     BUR_key:0 "Text with [Scope.Function], $NESTED_KEY$ and §Ycolour§! codes"

The yml is not real YAML: the value runs from the first to the last double quote on the line and may
contain unescaped quotes. Lines may end with a `#` comment.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

BOM = b"\xef\xbb\xbf"
LANGUAGES = ("english", "french", "german", "polish", "russian", "spanish", "braz_por",
             "japanese", "simp_chinese", "korean")

_HEADER = re.compile(r"^\s*l_([a-z_]+)\s*:\s*(#.*)?$")
_ENTRY = re.compile(r'^(\s*)([^\s:#"]+):(\d*)\s*"(.*)"\s*(#.*)?$')
_FILENAME = re.compile(r"_l_([a-z_]+)\.yml$")

# Things inside a value that the validator follows up.
NESTED_KEY = re.compile(r"\$([A-Za-z0-9_.\-]+)(?:\|[^$]*)?\$")
BRACKET = re.compile(r"\[([^\[\]]+)\]")
PLACEHOLDER_WORDS = re.compile(r"\b(TODO|TBD|FIXME|XXX|PLACEHOLDER|lorem ipsum)\b", re.IGNORECASE)


@dataclass
class LocEntry:
    key: str
    value: str
    line: int
    file: str


@dataclass
class LocProblem:
    line: int
    code: str
    message: str
    severity: str = "error"


@dataclass
class LocFile:
    path: str  # project-relative path
    language: Optional[str]
    entries: list[LocEntry] = field(default_factory=list)
    problems: list[LocProblem] = field(default_factory=list)


def language_from_filename(name: str) -> Optional[str]:
    m = _FILENAME.search(name)
    return m.group(1) if m else None


def read_loc(abs_path: str, rel_path: str, strict: bool = True) -> LocFile:
    """Parse one localisation file. With strict=False (vanilla files) only keys are collected."""
    with open(abs_path, "rb") as fh:
        data = fh.read()
    lf = LocFile(rel_path, None)
    if strict and not data.startswith(BOM):
        lf.problems.append(LocProblem(1, "LOC_NO_BOM", "localisation file must be UTF-8 with BOM"))
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        line = data[: exc.start].count(b"\n") + 1
        lf.problems.append(LocProblem(line, "ENCODING", "not valid UTF-8"))
        text = data.decode("utf-8-sig", errors="replace")

    header_seen = False
    for no, raw in enumerate(text.split("\n"), start=1):
        line = raw.rstrip("\r")
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not header_seen:
            m = _HEADER.match(line)
            if m:
                header_seen = True
                lf.language = m.group(1)
                continue
            if strict:
                lf.problems.append(LocProblem(no, "LOC_BAD_HEADER",
                                              "first non-comment line must be the language header, e.g. 'l_english:'"))
            header_seen = True  # report once, keep reading entries
        m = _ENTRY.match(line)
        if not m:
            if strict:
                lf.problems.append(LocProblem(no, "LOC_BAD_LINE",
                                              "not a localisation entry (expected ' key:0 \"text\"')"))
            continue
        indent, key, _version, value, _comment = m.groups()
        if strict and "\t" in line:
            lf.problems.append(LocProblem(no, "LOC_TAB", "tab character in a localisation line; use spaces",
                                          "warning"))
        if strict and not indent:
            lf.problems.append(LocProblem(no, "LOC_INDENT", "entry is not indented (convention: one space)",
                                          "warning"))
        lf.entries.append(LocEntry(key, value, no, rel_path))
    if strict and not header_seen:
        lf.problems.append(LocProblem(1, "LOC_BAD_HEADER", "file has no language header"))
    return lf
