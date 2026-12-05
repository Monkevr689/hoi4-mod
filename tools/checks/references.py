"""References from script to definitions: events, focuses, trees, ideas, characters, ideologies,
decisions, scripted effects and triggers, modifiers, GUI windows, country tags and OOB files.

The tables below are deliberately explicit. Phase 1.1 checks every trigger and effect name against
the installed game's documentation files (`documentation/*.md` / script docs) and extends them.
"""

from __future__ import annotations

import re

from burlib import pdx
from burlib.index import EVENT_TYPES
from checks.common import SCOPE_WORDS, is_symbolic, resolve, script_files

FOCUS_KEYS = ("has_completed_focus", "complete_national_focus", "unlock_national_focus",
              "uncomplete_national_focus")
TREE_KEYS = ("load_focus_tree", "has_focus_tree")
IDEA_KEYS = ("add_ideas", "remove_ideas", "has_idea")
IDEA_BLOCK_FIELDS = {"add_timed_idea": ("idea",), "modify_timed_idea": ("idea",),
                     "swap_ideas": ("add_idea", "remove_idea")}
CHARACTER_KEYS = ("recruit_character", "retire_character", "has_character", "promote_character",
                  "character")
GROUP_KEYS = ("has_government", "ruling_party")
DECISION_KEYS = ("activate_mission", "has_active_mission", "activate_decision",
                 "unlock_decision_tooltip")
CATEGORY_KEYS = ("unlock_decision_category_tooltip",)
DYN_MOD_PARENTS = ("add_dynamic_modifier", "remove_dynamic_modifier", "has_dynamic_modifier",
                   "force_update_dynamic_modifier")
OPINION_PARENTS = ("add_opinion_modifier", "remove_opinion_modifier", "has_opinion_modifier",
                   "reverse_add_opinion_modifier")
TAG_KEYS = ("tag", "original_tag")
OOB_KEYS = ("oob", "set_oob", "load_oob")
_NUMERIC = re.compile(r"^\d+$")


def check(project, index, report) -> None:
    for rel, root in script_files(project, index):
        in_events = rel.startswith("events/")
        in_ideologies = rel.startswith("common/ideologies/")
        in_effect_defs = rel.startswith(("common/scripted_effects/", "common/scripted_triggers/"))
        for pair, parents in pdx.walk(root):
            key = pair.key
            parent = parents[-1].key if parents else None
            val = pair.value
            scalars = pdx.scalar_values(val)

            def ref(kinds, name, line, code, label):
                # Event ids contain a dot, so only real scope/variable syntax is skipped for them.
                skip = (name in SCOPE_WORDS or any(c in name for c in ":@[$")) if kinds == ("event",) \
                    else is_symbolic(name)
                if not skip:
                    resolve(project, index, report, kinds, name, rel, line, code, label)

            # Events fired from effects and on_actions. Top-level blocks in events/ are definitions.
            if key in EVENT_TYPES and not (in_events and not parents):
                if isinstance(val, pdx.Scalar):
                    ref(("event",), val.text, val.line, "EVENT_MISSING", "event")
                else:
                    eid = val.get("id")
                    if eid is not None and isinstance(eid.value, pdx.Scalar):
                        ref(("event",), eid.value.text, eid.line, "EVENT_MISSING", "event")
            elif parent == "random_events" and _NUMERIC.match(key) and isinstance(val, pdx.Scalar):
                if val.text != "0":
                    ref(("event",), val.text, val.line, "EVENT_MISSING", "event")

            elif key in FOCUS_KEYS:
                for s in scalars:
                    ref(("focus",), s.text, s.line, "FOCUS_MISSING_REF", "focus")
            elif key in TREE_KEYS:
                if isinstance(val, pdx.Scalar):
                    ref(("focus_tree",), val.text, val.line, "TREE_MISSING", "focus tree")
                else:
                    t = val.get("tree")
                    if t is not None and isinstance(t.value, pdx.Scalar):
                        ref(("focus_tree",), t.value.text, t.line, "TREE_MISSING", "focus tree")

            elif key in IDEA_KEYS:
                for s in scalars:
                    ref(("idea",), s.text, s.line, "REF_UNDEFINED", "idea")
            elif parent in IDEA_BLOCK_FIELDS and key in IDEA_BLOCK_FIELDS[parent]:
                for s in scalars:
                    ref(("idea",), s.text, s.line, "REF_UNDEFINED", "idea")

            elif key in CHARACTER_KEYS and isinstance(val, pdx.Scalar):
                ref(("character",), val.text, val.line, "REF_UNDEFINED", "character")

            elif key in GROUP_KEYS and isinstance(val, pdx.Scalar) and not in_ideologies:
                ref(("ideology_group",), val.text, val.line, "REF_UNDEFINED", "ideology")
            elif key == "ideology" and isinstance(val, pdx.Scalar) and not in_ideologies:
                if parent == "country_leader":
                    ref(("ideology_type",), val.text, val.line, "REF_UNDEFINED", "sub-ideology")
                else:
                    ref(("ideology_group", "ideology_type"), val.text, val.line, "REF_UNDEFINED", "ideology")
            elif parent == "set_popularities" and isinstance(val, pdx.Scalar):
                ref(("ideology_group",), key, pair.line, "REF_UNDEFINED", "ideology")

            elif key in DECISION_KEYS:
                for s in scalars:
                    ref(("decision",), s.text, s.line, "REF_UNDEFINED", "decision")
            elif key in CATEGORY_KEYS:
                for s in scalars:
                    ref(("decision_category",), s.text, s.line, "REF_UNDEFINED", "decision category")

            elif key == "modifier" and parent in DYN_MOD_PARENTS and isinstance(val, pdx.Scalar):
                ref(("dynamic_modifier",), val.text, val.line, "REF_UNDEFINED", "dynamic modifier")
            elif key == "modifier" and parent in OPINION_PARENTS and isinstance(val, pdx.Scalar):
                ref(("opinion_modifier",), val.text, val.line, "REF_UNDEFINED", "opinion modifier")

            elif key in TAG_KEYS and isinstance(val, pdx.Scalar):
                ref(("country_tag",), val.text, val.line, "REF_UNDEFINED", "country tag")

            elif key in OOB_KEYS and isinstance(val, pdx.Scalar):
                name = val.text
                where, _ = project.find_file(f"history/units/{name}.txt")
                if where is None:
                    if project.has_vanilla or project.is_ours(name) or (rel.startswith("history/")):
                        report.error("OOB_MISSING", rel, val.line,
                                     f"order of battle 'history/units/{name}.txt' does not exist")
                    else:
                        report.unresolved("order of battle", name)

            elif (project.is_ours(key) and isinstance(val, pdx.Scalar) and val.text in ("yes", "no")
                  and not (in_effect_defs and not parents)):
                # `BUR_something = yes` calls a scripted effect or trigger
                if not (index.has("scripted_effect", key) or index.has("scripted_trigger", key)):
                    report.error("REF_UNDEFINED", rel, pair.line,
                                 f"'{key} = {val.text}' calls a scripted effect or trigger that is not defined")

            if key == "window_name" and rel.startswith("common/scripted_guis/") and isinstance(val, pdx.Scalar):
                resolve(project, index, report, ("gui_window",), val.text, rel, val.line,
                        "GUI_WINDOW_MISSING", "GUI window")

    # Country tags we add: their country file must exist.
    for d in index.mod_defs("country_tag"):
        target = "common/" + d.extra["country_file"].lstrip("/")
        if project.find_file(target)[0] is None:
            report.error("TAG_FILE_MISSING", d.path, d.line,
                         f"country tag '{d.name}' points to '{target}', which does not exist")
