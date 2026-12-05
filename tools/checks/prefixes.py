"""PREFIX: every ID we create carries the BUR_ prefix (CLAUDE.md hard rule 4).

Definitions in files listed in the vanilla override register (docs/FILE_STRUCTURE.md §5) are
exempt: an override keeps vanilla names on purpose.
"""

from __future__ import annotations

from burlib import pdx
from checks.common import is_symbolic, script_files

DEF_KINDS = {"focus": "focus", "focus_tree": "focus tree", "event_namespace": "event namespace",
             "idea": "idea", "decision": "decision", "decision_category": "decision category",
             "character": "character", "idea_token": "advisor idea_token",
             "ideology_group": "ideology", "ideology_type": "sub-ideology",
             "scripted_effect": "scripted effect", "scripted_trigger": "scripted trigger",
             "scripted_gui": "scripted GUI", "scripted_loc": "scripted localisation",
             "dynamic_modifier": "dynamic modifier", "opinion_modifier": "opinion modifier",
             "gui_window": "GUI window"}

FLAG_KEYS = ("set_country_flag", "set_global_flag", "set_state_flag", "set_character_flag",
             "set_unit_leader_flag")
VAR_KEYS = ("set_variable", "add_to_variable", "subtract_from_variable", "multiply_variable",
            "divide_variable", "modulo_variable", "clamp_variable", "round_variable",
            "set_variable_to_random", "add_to_array", "remove_from_array", "clear_array",
            "resize_array")
TEMP_KEYS = ("set_temp_variable", "add_to_temp_variable", "subtract_from_temp_variable",
             "multiply_temp_variable", "divide_temp_variable", "modulo_temp_variable",
             "clamp_temp_variable", "round_temp_variable", "set_temp_variable_to_random",
             "add_to_temp_array", "remove_from_temp_array", "clear_temp_array", "resize_temp_array")
LOOP_KEYS = ("for_each_loop", "for_loop_effect", "for_each_scope_loop", "while_loop_effect",
             "random_scope_in_array", "any_of", "all_of", "any_of_scopes", "all_of_scopes")
LOOP_TEMP_FIELDS = ("value", "index", "break")
VAR_BLOCK_FIELDS = {"var", "array", "value", "tooltip", "min", "max", "index", "size",
                    "integer", "compare"}
TARGET_KEYS = ("save_event_target_as", "save_global_event_target_as")


def _bare(name: str) -> str:
    """Strip scope chains, array indices and @-suffixes: 'global.BUR_x^0' -> 'BUR_x'."""
    name = name.split("@", 1)[0].split("^", 1)[0]
    if name.startswith("var:"):
        name = name[4:]
    return name.rsplit(".", 1)[-1]


def _var_name(value) -> tuple:
    if isinstance(value, pdx.Scalar):
        return value.text, value.line
    for key in ("var", "array"):
        p = value.get(key)
        if p is not None and isinstance(p.value, pdx.Scalar):
            return p.value.text, p.line
    for p in value.pairs():
        if p.key not in VAR_BLOCK_FIELDS:
            return p.key, p.line
    return None, 0


def check(project, index, report) -> None:
    registers = project.doc_registers() or {"override": set()}
    exempt = registers["override"]

    for kind, label in DEF_KINDS.items():
        for d in index.mod_defs(kind):
            if d.path in exempt or project.is_ours(d.name):
                continue
            report.error("PREFIX", d.path, d.line, f"{label} '{d.name}' has no BUR_ prefix")

    for d in index.mod_defs("gfx"):
        if d.path in exempt:
            continue
        # GFX_BUR_x, or engine-derived names such as GFX_idea_BUR_x / GFX_decision_BUR_x
        if "BUR_" not in d.name:
            report.error("PREFIX", d.path, d.line, f"sprite '{d.name}' has no BUR_ in its name "
                         "(use GFX_BUR_<kind>_<name>, or GFX_idea_BUR_<name> where the engine derives it)")

    # Temporary variables and loop variables are local; they do not need the prefix.
    temps: set[str] = set()
    for rel, root in script_files(project, index):
        for pair, _parents in pdx.walk(root):
            if pair.key in TEMP_KEYS:
                name, _ = _var_name(pair.value)
                if name:
                    temps.add(_bare(name))
            elif pair.key in LOOP_KEYS and isinstance(pair.value, pdx.Block):
                for f in LOOP_TEMP_FIELDS:
                    v = pair.value.value(f)
                    if v:
                        temps.add(_bare(v))

    for rel, root in script_files(project, index):
        if rel in exempt:
            continue
        for pair, _parents in pdx.walk(root):
            names = []
            if pair.key in FLAG_KEYS:
                if isinstance(pair.value, pdx.Scalar):
                    names.append(("flag", pair.value.text, pair.line))
                else:
                    v = pair.value.value("flag")
                    if v:
                        names.append(("flag", v, pair.line))
            elif pair.key in VAR_KEYS:
                name, line = _var_name(pair.value)
                if name:
                    names.append(("variable", name, line))
            elif pair.key in TARGET_KEYS and isinstance(pair.value, pdx.Scalar):
                names.append(("event target", pair.value.text, pair.line))
            for label, raw, line in names:
                bare = _bare(raw)
                if not bare or bare in temps or is_symbolic(bare) or project.is_ours(bare):
                    continue
                report.error("PREFIX", rel, line, f"{label} '{bare}' has no BUR_ prefix")
