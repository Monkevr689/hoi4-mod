"""Localisation: file format, duplicates, placeholders, nested keys, and the keys every definition
needs (focus names and descriptions, ideas, decisions, ideologies, characters, country tags)."""

from __future__ import annotations

from burlib import loc as locmod
from burlib import pdx
from checks.common import check_loc_key, location_list, script_files

# Keys whose scalar value is a localisation key. Only our own (BUR_) values are checked here, so
# literal names such as division template names are never mistaken for keys.
LOC_REF_KEYS = {"title", "desc", "name", "text", "tooltip", "custom_effect_tooltip",
                "custom_cost_text", "localization_key", "history", "long_name", "fail_text",
                "pdx_tooltip", "pdx_tooltip_delayed"}
# Parent blocks where `name` is an identifier, not a localisation key.
NAME_IS_ID_PARENTS = {"defined_text"}


def _folder_language(rel: str):
    for part in rel.split("/")[1:-1]:
        if part in locmod.LANGUAGES:
            return part
    return None


def check(project, index, report) -> None:
    main = project.config.get("language", "english")
    _file_checks(project, index, report)
    _duplicates(index, report, main)
    _values(project, index, report)
    _parity(index, report, main)
    _definitions(project, index, report)
    _script_refs(project, index, report)


def _file_checks(project, index, report) -> None:
    for lf in index.loc_files:
        for p in lf.problems:
            report.add(p.severity, p.code, lf.path, p.line, p.message)
        name = lf.path.rsplit("/", 1)[-1]
        name_lang = locmod.language_from_filename(name)
        folder_lang = _folder_language(lf.path)
        if name_lang is None:
            report.error("LOC_FILENAME", lf.path, 1, "file name must end with _l_<language>.yml")
        elif lf.language and name_lang != lf.language:
            report.error("LOC_FILENAME", lf.path, 1,
                         f"file name says '{name_lang}' but the header says 'l_{lf.language}'")
        if folder_lang and lf.language and folder_lang != lf.language:
            report.error("LOC_FILENAME", lf.path, 1,
                         f"file is in the '{folder_lang}' folder but the header says 'l_{lf.language}'")
        if "/replace/" not in lf.path and not project.is_ours(name):
            report.warning("FILE_NAME_PREFIX", lf.path, 1,
                           "localisation files we add are named BUR_<topic>_l_<language>.yml")


def _duplicates(index, report, main) -> None:
    pools = [(main, index.loc)] + sorted(index.loc_other.items())
    for lang, pool in pools:
        for key, entries in pool.items():
            if len(entries) > 1:
                first = entries[0]
                where = ", ".join(f"{e.file}:{e.line}" for e in entries)
                report.error("LOC_DUPLICATE", first.file, first.line,
                             f"key '{key}' ({lang}) is defined {len(entries)} times: {where}")


def _values(project, index, report) -> None:
    for lf in index.loc_files:
        for e in lf.entries:
            m = locmod.PLACEHOLDER_WORDS.search(e.value)
            if m:
                report.warning("LOC_PLACEHOLDER", lf.path, e.line,
                               f"'{e.key}' contains placeholder text ('{m.group(0)}')")
            for ref in locmod.NESTED_KEY.findall(e.value):
                if project.is_ours(ref):
                    check_loc_key(project, index, report, ref, lf.path, e.line, "nested key")
            for content in locmod.BRACKET.findall(e.value):
                content = content.strip()
                if content.startswith("?") or content.startswith("!"):
                    continue  # variable value, e.g. [?BUR_meter_army|0]
                last = content.split("|", 1)[0].rsplit(".", 1)[-1]
                if project.is_ours(last) and not index.has("scripted_loc", last):
                    report.error("LOC_SCRIPTED_MISSING", lf.path, e.line,
                                 f"'[{content}]' calls scripted localisation '{last}', which is not defined")


def _parity(index, report, main) -> None:
    """Bulgarian-ready rule: every language we ship has exactly the keys of the main language."""
    for lang, pool in sorted(index.loc_other.items()):
        missing = sorted(k for k in index.loc if k not in pool)
        extra = sorted(k for k in pool if k not in index.loc)
        if missing:
            report.warning("LOC_LANG_PARITY", "", 0,
                           f"{len(missing)} {main} key(s) have no {lang} text, e.g. {', '.join(missing[:5])}")
        if extra:
            report.warning("LOC_LANG_PARITY", "", 0,
                           f"{len(extra)} {lang} key(s) do not exist in {main}, e.g. {', '.join(extra[:5])}")


def _definitions(project, index, report) -> None:
    def need(key, d, what, severity="error"):
        code = "LOC_MISSING" if severity == "error" else "LOC_MISSING_DESC"
        check_loc_key(project, index, report, key, d.path, d.line, what, severity, code)

    for d in index.mod_defs("focus"):
        key = d.node.value("text") or d.name
        need(key, d, "focus name")
        need(key + "_desc", d, "focus description")
    for d in index.mod_defs("idea"):
        key = d.node.value("name") or d.name
        need(key, d, "idea name")
        if d.extra.get("category") not in ("economy", "trade_laws", "mobilization_laws"):
            need(key + "_desc", d, "idea description", "warning")
    for d in index.mod_defs("decision"):
        need(d.name, d, "decision name")
        need(d.name + "_desc", d, "decision description", "warning")
    for d in index.mod_defs("decision_category"):
        need(d.name, d, "decision category name")
        need(d.name + "_desc", d, "decision category description", "warning")
    for d in index.mod_defs("ideology_group"):
        need(d.name, d, "ideology name")
        need(d.name + "_noun", d, "ideology noun")
        need(d.name + "_desc", d, "ideology description", "warning")
    for d in index.mod_defs("ideology_type"):
        need(d.name, d, "sub-ideology name")
        need(d.name + "_desc", d, "sub-ideology description", "warning")
    for d in index.mod_defs("character"):
        name = d.node.value("name") or d.name
        if " " in name:
            report.error("LOC_LITERAL", d.path, d.line,
                         f"character '{d.name}' has a literal name; use a localisation key")
        else:
            need(name, d, "character name")
    for d in index.mod_defs("dynamic_modifier"):
        need(d.name, d, "dynamic modifier name", "warning")
    for d in index.mod_defs("opinion_modifier"):
        need(d.name, d, "opinion modifier name", "warning")
    for d in index.mod_defs("country_tag"):
        for suffix in ("", "_DEF", "_ADJ"):
            key = d.name + suffix
            if not index.has_loc(key):
                report.error("LOC_MISSING", d.path, d.line, f"no localisation for country name '{key}'")


def _script_refs(project, index, report) -> None:
    for rel, root in script_files(project, index, include_gui=True):
        is_gui = rel.endswith(".gui")
        for pair, parents in pdx.walk(root):
            if pair.key not in LOC_REF_KEYS:
                continue
            if is_gui and pair.key not in ("text", "pdx_tooltip", "pdx_tooltip_delayed", "tooltip"):
                continue
            if pair.key == "name" and parents and parents[-1].key in NAME_IS_ID_PARENTS:
                continue
            for s in pdx.scalar_values(pair.value) if isinstance(pair.value, pdx.Scalar) else []:
                text = s.text
                if " " in text or not project.is_ours(text):
                    continue
                check_loc_key(project, index, report, text, rel, s.line, f"'{pair.key}'")
