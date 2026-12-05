"""Events: ID format, namespaces, titles, descriptions and options."""

from __future__ import annotations

import re

from burlib import pdx
from checks.common import check_loc_key

_EVENT_ID = re.compile(r"^([A-Za-z0-9_]+)\.(\d+)$")


def _text_keys(node: pdx.Block, key: str) -> list[tuple[str, int]]:
    """Loc keys of `title`/`desc`: `title = KEY` or `desc = { text = KEY trigger = { } }` (repeatable)."""
    out = []
    for p in node.get_all(key):
        if isinstance(p.value, pdx.Scalar):
            out.append((p.value.text, p.value.line))
        else:
            for t in p.value.get_all("text"):
                if isinstance(t.value, pdx.Scalar):
                    out.append((t.value.text, t.value.line))
    return out


def _foreign_key(project, index, report, key, rel, line, what) -> None:
    """Keys that are not ours: literal text is an error; anything else needs vanilla to check.
    Our own keys are checked by the localisation check."""
    if project.is_ours(key):
        return
    if " " in key:
        report.error("LOC_LITERAL", rel, line, f"{what} is literal text; use a localisation key")
    else:
        check_loc_key(project, index, report, key, rel, line, what)


def check(project, index, report) -> None:
    namespaces_by_file: dict[str, list] = {}
    for d in index.mod_defs("event_namespace"):
        namespaces_by_file.setdefault(d.path, []).append(d)
    for rel, nss in namespaces_by_file.items():
        names = sorted({d.name for d in nss})
        if len(names) > 1:
            report.warning("EVENT_MULTI_NAMESPACE", rel, nss[1].line,
                           f"file declares {len(names)} namespaces ({', '.join(names)}); convention is one per file")

    for d in index.mod_defs("event"):
        m = _EVENT_ID.match(d.name)
        if not m:
            report.error("EVENT_ID_FORMAT", d.path, d.line, f"event id '{d.name}' is not <namespace>.<number>")
            continue
        ns = m.group(1)
        in_file = {x.name for x in namespaces_by_file.get(d.path, [])}
        if ns not in in_file:
            if index.has("event_namespace", ns):
                report.warning("EVENT_NAMESPACE", d.path, d.line,
                               f"namespace '{ns}' of event '{d.name}' is declared in another file, not this one")
            else:
                report.error("EVENT_NAMESPACE", d.path, d.line,
                             f"namespace '{ns}' of event '{d.name}' is never declared (add_namespace)")

        node = d.node
        if node.value("hidden") == "yes":
            continue
        titles = _text_keys(node, "title")
        descs = _text_keys(node, "desc")
        options = [p for p in node.get_all("option") if isinstance(p.value, pdx.Block)]
        if not titles:
            report.error("EVENT_NO_TITLE", d.path, d.line, f"event '{d.name}' has no title")
        if not descs:
            report.error("EVENT_NO_DESC", d.path, d.line, f"event '{d.name}' has no description")
        if not options:
            report.error("EVENT_NO_OPTION", d.path, d.line, f"event '{d.name}' has no option")
        for key, line in titles:
            _foreign_key(project, index, report, key, d.path, line, f"title of '{d.name}'")
        for key, line in descs:
            _foreign_key(project, index, report, key, d.path, line, f"description of '{d.name}'")
        for opt in options:
            name = opt.value.get("name")
            if name is None or not isinstance(name.value, pdx.Scalar):
                report.error("EVENT_OPTION_NO_NAME", d.path, opt.line, f"an option of '{d.name}' has no name")
            else:
                _foreign_key(project, index, report, name.value.text, d.path, name.line,
                             f"option of '{d.name}'")
