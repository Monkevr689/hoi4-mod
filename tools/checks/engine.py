"""Engine rules that the game enforces at load time, each one the cause of a known error.log line
(Stage 1 of the owner's brief of 2026-12-07):

- TAG_UNKNOWN: a country tag that the game does not define. The game reports a tag it does not know
  even inside `if = { limit = { country_exists = X } }`, so a guard does not help. Known tags are
  those of `common/country_tags` (the mod's, and the game's when --vanilla is given), else the
  public list in `tools/data/vanilla_tags.txt`.
- RECRUIT_OUTSIDE_HISTORY: `recruit_character` is "only usable in history files" (the modding wiki,
  Effect page). Characters are recruited in `history/countries/` and promoted later by effect.
- HISTORY_RECRUIT_LAST: a recruitment that is the last line of its block fails (the same wiki, Character
  modding page): at least one statement must follow it.
- HISTORY_FILE_TAG: a country history file whose name does not start with a known tag.
- GUI_ORIENTATION: an `orientation` or `origo` value outside the values the mod uses and trusts.
- ON_ACTION_UNKNOWN / ON_STARTUP_SCOPE: an on-action the documentation does not list, or a country
  effect reached from `on_startup`, which "has a default scope of 'none'".
- EQUIPMENT_TYPE: `add_equipment_to_stockpile` with a type that is not an equipment archetype. The
  archetype is resolved by the engine to the best unlocked model, so it survives renamed tiers.
"""

from __future__ import annotations

import re
from pathlib import Path

from burlib import pdx
from burlib import tags as burtags
from checks.common import script_files

TAG_RE = re.compile(r"^[A-Z][A-Z0-9]{2}$")
NOT_TAGS = {"AND", "NOT", "NOR", "ALL", "ANY", "BUR", "DLC", "GFX", "TAG", "NAV"}
# Keys whose value is a country tag.
TAG_VALUE_KEYS = {"tag", "original_tag", "country_exists", "release", "release_puppet", "target",
                  "add_to_faction", "give_guarantee", "has_war_with", "is_in_faction_with",
                  "annex_country", "transfer_state", "white_peace", "declare_war_on", "puppet",
                  "end_puppet", "give_military_access", "is_subject_of", "has_guaranteed",
                  "is_puppet_of", "controller", "owner", "add_core_of", "is_owned_by",
                  "is_controlled_by", "country", "producer", "change_tag_from", "inherit_technology"}
ORIENTATIONS = {"UPPER_LEFT", "UPPER_RIGHT", "LOWER_LEFT", "LOWER_RIGHT", "CENTER"}
# On-actions named on the modding wiki's On actions page that the mod may use.
ON_ACTIONS = {"on_startup", "on_daily", "on_weekly", "on_monthly", "on_war", "on_peace",
              "on_annex", "on_puppet", "on_release_as_puppet", "on_declare_war", "on_capitulation",
              "on_government_change", "on_ruling_party_change", "on_new_term_election",
              "on_coup_succeeded", "on_civil_war_end", "on_state_control_changed"}
ON_ACTION_PER_TAG = re.compile(r"^on_(daily|weekly|monthly)_[A-Z][A-Z0-9]{2}$")
ARCHETYPES = {"infantry_equipment", "support_equipment", "artillery_equipment", "anti_tank_equipment",
              "anti_air_equipment", "motorized_equipment", "rocket_artillery_equipment",
              "train_equipment", "convoy"}
# Statements that are valid with no scope: control flow, scope changes, global state, logging.
SCOPE_FREE = {"if", "else_if", "else", "limit", "every_country", "random_country", "every_state",
              "random_state", "set_global_flag", "clr_global_flag", "set_global_variable",
              "add_to_global_variable", "hidden_effect", "log", "random_list", "custom_effect_tooltip",
              "every_possible_country", "for_each_scope_loop", "for_each_loop", "while_loop_effect"}
SCOPE_FREE_TRIGGERS = {"NOT", "OR", "AND", "country_exists", "has_global_flag", "date", "always",
                       "has_dlc", "check_variable", "is_debug", "difficulty"}

def known_tags(project, index) -> set[str]:
    tags = {d.name for d in index.all_defs("country_tag")}
    if not (project.has_vanilla and any(d.source == "vanilla" for d in index.all_defs("country_tag"))):
        tags |= burtags.vanilla_tags()
    return tags


def _walk_pairs(block: pdx.Block):
    for p in block.pairs():
        yield p
        if isinstance(p.value, pdx.Block):
            yield from _walk_pairs(p.value)


def check(project, index, report) -> None:
    tags = known_tags(project, index)
    effects = {d.name: d for d in index.mod_defs("scripted_effect")}
    for rel, root in script_files(project, index, include_gui=True):
        in_history = rel.startswith("history/countries/")
        if rel.endswith(".gui"):
            for p in _walk_pairs(root):
                if p.key.lower() in ("orientation", "origo") and isinstance(p.value, pdx.Scalar):
                    if p.value.text.upper() not in ORIENTATIONS:
                        report.error("GUI_ORIENTATION", rel, p.line,
                                     f"{p.key} = {p.value.text}: use one of " + ", ".join(sorted(ORIENTATIONS)))
            continue
        if in_history:
            name = Path(rel).name
            if not (len(name) > 3 and name[:3] in tags and name[3:6] == " - "):
                report.error("HISTORY_FILE_TAG", rel, 1, f"'{name}' must start with a known tag and ' - '")
            _recruit_order(rel, root, report)
        for p in _walk_pairs(root):
            key = p.key
            if key == "recruit_character" and not in_history:
                report.error("RECRUIT_OUTSIDE_HISTORY", rel, p.line,
                             f"recruit_character = {getattr(p.value, 'text', '...')}: only history files may "
                             "recruit; recruit in history/countries and promote by effect")
            if TAG_RE.match(key) and isinstance(p.value, pdx.Block) and key not in NOT_TAGS \
                    and not rel.startswith("common/country_tags/") and key not in tags:
                report.error("TAG_UNKNOWN", rel, p.line, f"{key} is not a country tag of the game or the mod")
            if key in TAG_VALUE_KEYS and isinstance(p.value, pdx.Scalar) and TAG_RE.match(p.value.text) \
                    and p.value.text not in NOT_TAGS and p.value.text not in tags:
                report.error("TAG_UNKNOWN", rel, p.line, f"{key} = {p.value.text}: not a country tag of "
                             "the game or the mod")
            if key == "add_equipment_to_stockpile" and isinstance(p.value, pdx.Block):
                kind = p.value.value("type")
                if kind and kind not in ARCHETYPES:
                    report.error("EQUIPMENT_TYPE", rel, p.line,
                                 f"type = {kind}: use an equipment archetype ({', '.join(sorted(ARCHETYPES))})")
        if rel.startswith("common/on_actions/"):
            _on_actions(rel, root, effects, report)


def _recruit_order(rel, block: pdx.Block, report) -> None:
    entries = [e for e in block.entries if isinstance(e, pdx.Pair)]
    if entries and entries[-1].key == "recruit_character":
        report.error("HISTORY_RECRUIT_LAST", rel, entries[-1].line,
                     "recruit_character is the last statement of its block; the game skips it. "
                     "Add a statement after it")
    for e in entries:
        if isinstance(e.value, pdx.Block):
            _recruit_order(rel, e.value, report)


def _on_actions(rel, root: pdx.Block, effects, report) -> None:
    for wrapper in root.pairs():
        if wrapper.key != "on_actions" or not isinstance(wrapper.value, pdx.Block):
            continue
        for action in wrapper.value.pairs():
            if action.key not in ON_ACTIONS and not ON_ACTION_PER_TAG.match(action.key):
                report.error("ON_ACTION_UNKNOWN", rel, action.line, f"{action.key} is not a documented on-action")
            if action.key == "on_startup" and isinstance(action.value, pdx.Block):
                for eff in action.value.get_all("effect"):
                    if isinstance(eff.value, pdx.Block):
                        _unscoped(rel, eff.value, effects, report, set(), "on_startup")


def _unscoped(rel, block: pdx.Block, effects, report, seen: set, via: str) -> None:
    """Report statements that need a country scope, reached from a scope of 'none'."""
    for p in block.pairs():
        if p.key in effects:
            if p.key not in seen:
                seen.add(p.key)
                d = effects[p.key]
                if isinstance(d.node, pdx.Block):
                    _unscoped(d.path, d.node, effects, report, seen, p.key)
        elif p.key in ("if", "else_if", "else") and isinstance(p.value, pdx.Block):
            limit = p.value.block("limit")
            if limit is not None:
                _unscoped_triggers(rel, limit, report, via)
            _unscoped(rel, p.value, effects, report, seen, via)
        elif TAG_RE.match(p.key) or p.key in SCOPE_FREE or p.key.isdigit():
            continue
        else:
            report.error("ON_STARTUP_SCOPE", rel, p.line, f"{p.key} (in {via}) needs a country scope; "
                         "on_startup has none. Wrap it in a tag or every_country")


def _unscoped_triggers(rel, block: pdx.Block, report, via: str) -> None:
    for p in block.pairs():
        if p.key in ("NOT", "OR", "AND") and isinstance(p.value, pdx.Block):
            _unscoped_triggers(rel, p.value, report, via)
        elif not (TAG_RE.match(p.key) or p.key.startswith("any_") or p.key in SCOPE_FREE_TRIGGERS):
            report.error("ON_STARTUP_SCOPE", rel, p.line, f"trigger {p.key} (in {via}) needs a country "
                         "scope; on_startup has none")
