"""DUPLICATE_ID: the same ID defined twice (in the mod, or in the mod and vanilla)."""

from __future__ import annotations

from checks.common import location_list

KINDS = ("focus", "focus_tree", "event", "idea", "decision", "decision_category", "character",
         "idea_token", "ideology_group", "ideology_type", "scripted_effect", "scripted_trigger",
         "scripted_gui", "scripted_loc", "dynamic_modifier", "opinion_modifier", "gfx",
         "gui_window", "country_tag")
LABEL = {"focus_tree": "focus tree", "idea_token": "advisor idea_token",
         "ideology_group": "ideology", "ideology_type": "sub-ideology",
         "decision_category": "decision category", "scripted_effect": "scripted effect",
         "scripted_trigger": "scripted trigger", "scripted_gui": "scripted GUI",
         "scripted_loc": "scripted localisation", "dynamic_modifier": "dynamic modifier",
         "opinion_modifier": "opinion modifier", "gfx": "sprite", "gui_window": "GUI window",
         "country_tag": "country tag"}


def check(project, index, report) -> None:
    for kind in KINDS:
        label = LABEL.get(kind, kind)
        for name, defs in index.defs.get(kind, {}).items():
            mod = [d for d in defs if d.source == "mod"]
            if not mod:
                continue
            van = [d for d in defs if d.source == "vanilla"]
            if len(mod) > 1:
                first = mod[0]
                report.error("DUPLICATE_ID", first.path, first.line,
                             f"{label} '{name}' is defined {len(mod)} times: {location_list(mod)}")
            if van:
                # The same sprite name in mod and vanilla replaces the vanilla sprite; that can be
                # deliberate. Any other kind defined twice is a bug.
                sev = "warning" if kind == "gfx" else "error"
                report.add(sev, "DUPLICATE_ID", mod[0].path, mod[0].line,
                           f"{label} '{name}' is also defined in vanilla ({location_list(van)})")
