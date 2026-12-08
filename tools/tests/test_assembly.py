"""Tests for the Assembly Vote (tools/gen_assembly.py).

The generated script is run by a small interpreter of the effects and triggers it uses (variables, flags,
if/else, scripted effects and triggers), and its count is compared with the Python model in
gen_assembly.count. The interpreter follows the wiki's description of those commands; the game itself
has not run the script."""

import random
import re
import unittest

from burlib import pdx
from tests.helpers import TOOLS

import gen_assembly as ga

REPO = TOOLS.parent
EFFECTS = "common/scripted_effects/BUR_assembly_effects.txt"
UI_EFFECTS = "common/scripted_effects/BUR_generated_effects.txt"
TRIGGERS = "common/scripted_triggers/BUR_assembly_triggers.txt"
SETUP = "common/scripted_effects/BUR_bulgaria_effects.txt"
NUMBER = re.compile(r"^-?\d+(\.\d+)?$")


def parse(rel):
    res, _ = pdx.parse_file(REPO / rel)
    return {p.key: p.value for p in res.root.pairs() if isinstance(p.value, pdx.Block)}


class Country:
    """BUL as the interpreter sees it: variables, flags, political power and what else happened."""

    def __init__(self, effects, triggers, rng=None, is_ai=False, date="1954.6.1"):
        self.vars, self.flags, self.pp = {}, set(), 500.0
        self.global_flags, self.ideas, self.date = set(), set(), tuple(int(x) for x in date.split("."))
        self.effects, self.triggers = effects, triggers
        self.calls, self.events, self.unknown = [], [], []
        self.rng = rng or random.Random(1)
        self.is_ai = is_ai

    # --- values and triggers --------------------------------------------------------------------------
    def val(self, text):
        return float(text) if NUMBER.match(text) else self.vars.get(text, 0.0)

    def check(self, block: pdx.Block) -> bool:
        return all(self.trigger(p) for p in block.pairs())

    def trigger(self, p) -> bool:
        k, v = p.key, p.value
        if k in ("limit", "AND"):
            return self.check(v)
        if k == "OR":
            return any(self.trigger(x) for x in v.pairs())
        if k == "NOT":
            return not any(self.trigger(x) for x in v.pairs())
        if k == "check_variable":
            (inner,) = list(v.pairs())
            a, b = self.vars.get(inner.key, 0.0), self.val(inner.value.text)
            return {"<": a < b, ">": a > b, "=": a == b, "<=": a <= b, ">=": a >= b}[inner.op]
        if k == "has_country_flag":
            return v.text in self.flags
        if k == "has_global_flag":
            return v.text in self.global_flags
        if k == "has_idea":
            return v.text in self.ideas
        if k == "country_exists":
            return True
        if k == "date":
            other = tuple(int(x) for x in v.text.split("."))
            return {"<": self.date < other, ">": self.date > other}[p.op]
        if k == "has_political_power":
            return {"<": self.pp < float(v.text), ">": self.pp > float(v.text)}[p.op]
        if k == "is_ai":
            return self.is_ai == (v.text == "yes")
        if k in self.triggers:
            return self.check(self.triggers[k]) == (v.text == "yes")
        self.unknown.append(f"trigger {k}")
        return False

    # --- effects ----------------------------------------------------------------------------------------
    def run(self, block: pdx.Block) -> None:
        chain_done = False
        for p in block.pairs():
            k, v = p.key, p.value
            if k == "if":
                chain_done = self.check(v.block("limit"))
                if chain_done:
                    self.run_body(v)
            elif k == "else_if":
                if not chain_done and self.check(v.block("limit")):
                    chain_done = True
                    self.run_body(v)
            elif k == "else":
                if not chain_done:
                    self.run(v)
            else:
                self.effect(p)

    def run_body(self, v: pdx.Block) -> None:
        body = pdx.Block(v.line, entries=[e for e in v.entries if not (isinstance(e, pdx.Pair) and e.key == "limit")])
        self.run(body)

    def effect(self, p) -> None:
        k, v = p.key, p.value
        if k == "hidden_effect":
            self.run(v)
        elif k in ("set_variable", "add_to_variable", "subtract_from_variable", "multiply_variable",
                   "divide_variable"):
            (inner,) = list(v.pairs())
            name, x = inner.key, self.val(inner.value.text)
            cur = self.vars.get(name, 0.0)
            ops = {"set_variable": lambda: x, "add_to_variable": lambda: cur + x,
                   "subtract_from_variable": lambda: cur - x, "multiply_variable": lambda: cur * x,
                   "divide_variable": lambda: cur / x}
            self.vars[name] = ops[k]()
        elif k == "clamp_variable":
            name = v.value("var")
            self.vars[name] = max(float(v.value("min")), min(float(v.value("max")), self.vars.get(name, 0.0)))
        elif k == "round_variable":
            x = self.vars.get(v.text, 0.0)
            self.vars[v.text] = float(int(x + 0.5) if x >= 0 else -int(-x + 0.5))
        elif k == "set_temp_variable_to_random":
            self.vars[v.value("var")] = float(self.rng.randint(int(v.value("min")), int(v.value("max"))))
        elif k == "random_list":
            options = [(float(o.key), o.value) for o in v.pairs()]
            r = self.rng.uniform(0, sum(w for w, _b in options))
            for w, b in options:
                r -= w
                if r <= 0:
                    self.run(b)
                    break
        elif k == "set_country_flag":
            self.flags.add(v.text if isinstance(v, pdx.Scalar) else v.value("flag"))
        elif k == "set_global_flag":
            self.global_flags.add(v.text)
        elif k == "add_ideas":
            self.ideas.add(v.text)
        elif k == "remove_ideas":
            self.ideas.discard(v.text)
        elif k in ("add_stability", "add_popularity", "every_country") or re.match(r"^[A-Z]{3}$", k):
            self.calls.append(k if not isinstance(v, pdx.Block) or not re.match(r"^[A-Z]{3}$", k)
                              else f"{k}: " + " ".join(f"{x.key} = {getattr(x.value, 'text', '{...}')}"
                                                       for x in v.pairs()))
        elif k == "clr_country_flag":
            self.flags.discard(v.text)
        elif k == "add_political_power":
            self.pp += float(v.text)
        elif k == "country_event":
            self.events.append(v.value("id"))
        elif k == "custom_effect_tooltip":
            pass
        elif k in self.effects and v.text == "yes":
            self.calls.append(k)
            self.run(self.effects[k])
        elif re.match(r"BUR_(coalition|army|prestige|east|west|unrest|exposure)_(up|down)_\d+$", k):
            self.calls.append(k)
        else:
            self.unknown.append(f"effect {k}")


def bulgaria(effects=(), triggers=(), **kw) -> Country:
    """BUL at the start: the setup's seats and government, the meters, then BUR_assembly_setup. More
    effect and trigger files can be loaded beside the Assembly's."""
    all_effects, all_triggers = parse(EFFECTS), parse(TRIGGERS)
    for rel in effects:
        all_effects.update(parse(rel))
    for rel in triggers:
        all_triggers.update(parse(rel))
    bul = Country(all_effects, all_triggers, **kw)
    setup = (REPO / SETUP).read_text(encoding="utf-8")
    for name, value in re.findall(r"set_variable = \{ (BUR_(?:seats|meter)_\w+) = (\d+) \}", setup):
        bul.vars[name] = float(value)
    for p in ga.PARTIES:
        bul.vars[f"BUR_in_government_{p}"] = 1.0 if p in ga.GOVERNMENT else 0.0
    bul.flags.add("BUR_boris_dead")
    bul.run(pdx.Block(0, entries=[pdx.Pair("BUR_assembly_setup", "=", pdx.Scalar("yes", 0), 0)]))
    return bul


def call(bul: Country, name: str) -> None:
    bul.run(pdx.Block(0, entries=[pdx.Pair(name, "=", pdx.Scalar("yes", 0), 0)]))


def event(rel: str, eid: str) -> pdx.Block:
    """The block of one event in an events file."""
    res, _ = pdx.parse_file(REPO / rel)
    for p in res.root.get_all("country_event"):
        if p.value.value("id") == eid:
            return p.value
    raise KeyError(eid)


def option(rel: str, eid: str, index: int = 0) -> pdx.Block:
    """The effects of one option of an event, without its name, trigger and AI weight."""
    block = [p.value for p in event(rel, eid).pairs() if p.key == "option"][index]
    return pdx.Block(0, entries=[p for p in block.pairs() if p.key not in ("name", "trigger", "ai_chance")])


class GeneratedTests(unittest.TestCase):
    def test_generated_files_are_up_to_date(self):
        self.assertEqual(ga.main(["--check"]), 0)

    def test_parties_seats_and_discipline_match_the_design_and_the_setup(self):
        setup = (REPO / SETUP).read_text(encoding="utf-8")
        seats = {p: int(n) for p, n in re.findall(r"set_variable = \{ BUR_seats_(\w+) = (\d+) \}", setup)
                 if p != "government"}
        self.assertEqual(seats, ga.SEATS)
        self.assertEqual(sum(ga.SEATS.values()), 240)
        self.assertEqual(sum(ga.SEATS[p] for p in ga.GOVERNMENT), 122)
        table = (REPO / "docs/design/parliament.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| [^|]+ \| (\d+) \| (\d+) \|", table, re.M)
        self.assertEqual([(ga.SEATS[p], ga.DISCIPLINE[p]) for p in ga.PARTIES], [(int(s), int(d)) for s, d in rows])

    def test_every_bill_has_texts_effects_and_a_full_stance(self):
        loc = (REPO / "localisation/english/BUR_assembly_l_english.yml").read_text(encoding="utf-8")
        self.assertTrue(loc.startswith("﻿"))
        for _bid, key, _abs, _when, stances, _ai in ga.BILLS:
            self.assertEqual(set(stances), set(ga.PARTIES), key)
            self.assertTrue(all(-2 <= s <= 2 for s in stances.values()), key)
            self.assertIn(key, ga.PASSED)
            self.assertIn(key, ga.FAILED)
            for suffix in ("", "_desc", "_passed", "_failed"):
                self.assertIn(f" BUR_bill_{key}{suffix}:0 ", loc)
            self.assertIn(f" BUR_dec_table_{key}:0 ", loc)

    def test_the_spirits_bills_add_have_icons(self):
        import import_art
        for key, _mods in ga.IDEAS:
            self.assertIn(key, import_art.SPIRITS)


class CountTests(unittest.TestCase):
    """The generated script counts the same votes as the Python model."""

    def table(self, key, **kw):
        bul = bulgaria()
        call(bul, f"BUR_bill_table_{key}")
        for tool in kw.get("tools", ()):
            call(bul, tool)
        self.assertEqual(bul.unknown, [])
        return bul

    def assert_same(self, bul, key, **model):
        yes, no, abstain, parties = ga.count(key, **model)
        got = (bul.vars["BUR_vote_yes"], bul.vars["BUR_vote_no"], bul.vars["BUR_vote_abstain"])
        self.assertEqual(got, (yes, no, abstain), key)
        self.assertEqual(bul.vars["BUR_vote_margin"], ga.margin(key, yes, no), key)
        for p, (s, rebels) in parties.items():
            self.assertEqual((bul.vars[f"BUR_vote_stance_{p}"], bul.vars[f"BUR_vote_rebels_{p}"]), (s, rebels),
                             f"{key} {p}")

    def test_every_bill_without_tools(self):
        for _bid, key, *_r in ga.BILLS:
            bul = self.table(key)
            self.assert_same(bul, key)
            self.assertIn("BUR_ui_assembly_open", bul.flags)
            self.assertEqual(bul.pp, 500.0)   # the decision's own cost is paid by the game

    def test_the_tools(self):
        cases = [("budget_1954", ["BUR_vote_whip"], dict(whip=True)),
                 ("budget_1954", ["BUR_vote_whip", "BUR_vote_bargain_natunion"], dict(whip=True, bargained=("natunion",))),
                 ("amnesty", ["BUR_vote_bargain_pladne", "BUR_vote_bargain_cdu"], dict(bargained=("pladne", "cdu"))),
                 ("arsenal_export", ["BUR_vote_crown"], dict(crown=True)),
                 ("arsenal_export", ["BUR_vote_bribe", "BUR_vote_bribe"], dict(bribes=2))]
        for key, tools, model in cases:
            self.assert_same(self.table(key, tools=tools), key, **model)

    def test_tools_cost_and_conditions(self):
        bul = self.table("budget_1954", tools=["BUR_vote_whip", "BUR_vote_bargain_natunion"])
        self.assertEqual(bul.pp, 500 - ga.WHIP_COST - ga.BARGAIN_COST)
        self.assertIn("BUR_coalition_down_3", bul.calls)        # a concession to the opposition
        self.assertFalse(bul.check(parse(TRIGGERS)["BUR_vote_can_whip"]))      # once a bill
        self.assertFalse(bul.check(parse(TRIGGERS)["BUR_vote_can_bargain_pladne"]))  # firmly against (-2)
        self.assertFalse(bul.check(parse(TRIGGERS)["BUR_vote_can_bargain_crown"]))   # already for (2)
        self.assertTrue(bul.check(parse(TRIGGERS)["BUR_vote_can_bargain_zveno"]))

    def test_trust_moves_the_stance(self):
        bul = bulgaria()
        bul.vars["BUR_trust_pladne"] = 0.0
        call(bul, "BUR_bill_table_amnesty")
        trust = dict(ga.TRUST, pladne=0)
        self.assert_same(bul, "amnesty", trust=trust)
        self.assertEqual(bul.vars["BUR_vote_stance_pladne"], 1)


class VoteTests(unittest.TestCase):
    def hold(self, key, tools=(), seed=1):
        bul = bulgaria(rng=random.Random(seed))
        call(bul, f"BUR_bill_table_{key}")
        for tool in tools:
            call(bul, tool)
        call(bul, "BUR_vote_hold")
        self.assertEqual(bul.unknown, [])
        return bul

    def test_a_safe_bill_passes_and_becomes_law(self):
        bul = self.hold("press_act")
        self.assertIn("BUR_assembly.1", bul.events)
        self.assertIn("BUR_law_press_act", bul.flags)
        self.assertEqual(bul.vars["BUR_bill_active"], 0)
        self.assertEqual(bul.vars["BUR_bill_last"], 4)
        self.assertNotIn("BUR_ui_assembly_open", bul.flags)

    def test_the_budget_fails_without_help_and_passes_with_whip_and_bargain(self):
        self.assertIn("BUR_assembly.2", self.hold("budget_1954").events)
        for seed in range(20):
            bul = self.hold("budget_1954", ["BUR_vote_whip", "BUR_vote_bargain_natunion"], seed)
            self.assertIn("BUR_assembly.1", bul.events, seed)

    def test_absences_are_between_0_and_4_and_come_from_the_votes_for(self):
        seen = set()
        for seed in range(40):
            bul = self.hold("cooperative_act", seed=seed)
            absent = bul.vars["BUR_vote_absent"]
            yes, _no, _a, _pp = ga.count("cooperative_act")
            self.assertEqual(bul.vars["BUR_vote_yes"], yes - absent)
            seen.add(absent)
        self.assertEqual(seen, {0, 1, 2, 3, 4})

    def test_trust_after_the_vote(self):
        bul = self.hold("budget_1954", ["BUR_vote_whip", "BUR_vote_bargain_natunion"])
        self.assertEqual(bul.vars["BUR_trust_crown"], ga.TRUST["crown"] - 5)
        self.assertEqual(bul.vars["BUR_trust_natunion"], ga.TRUST["natunion"] + 5)
        self.assertEqual(bul.vars["BUR_trust_pladne"], ga.TRUST["pladne"])
        self.assertEqual(bul.vars["BUR_bargain_natunion"], 0)
        self.assertNotIn("BUR_bill_whip", bul.flags)

    def test_bribes_raise_the_scandal_risk(self):
        risks = []
        for seed in range(30):
            bul = self.hold("arsenal_export", ["BUR_vote_bribe"] * 3, seed)
            risks.append("BUR_assembly.3" in bul.events)
            self.assertEqual(bul.vars["BUR_scandal_risk"], 0 if risks[-1] else 3 * ga.SCANDAL_PER_BRIBE)
        self.assertTrue(any(risks) and not all(risks))

    def test_the_ai_lobbies_and_votes_at_once(self):
        bul = bulgaria(is_ai=True)
        call(bul, "BUR_bill_table_budget_1954")
        self.assertEqual(bul.unknown, [])
        self.assertTrue(set(bul.events) & {"BUR_assembly.1", "BUR_assembly.2"})
        self.assertIn("BUR_vote_whip", bul.calls)
        self.assertNotIn("BUR_ui_assembly_open", bul.flags)


class MotionTests(unittest.TestCase):
    """The motion of no confidence and the cabinets that follow a lost one."""

    def fragile(self, **kw):
        bul = bulgaria(**kw)
        bul.vars["BUR_meter_coalition"] = 29.0
        return bul

    def test_the_motion_is_counted_like_the_model(self):
        bul = self.fragile()
        call(bul, "BUR_motion_table")
        self.assertEqual(bul.unknown, [])
        yes, no, abstain, _pp = ga.count(ga.MOTION_KEY, coalition=29)
        self.assertEqual((bul.vars["BUR_vote_yes"], bul.vars["BUR_vote_no"], bul.vars["BUR_vote_abstain"]),
                         (yes, no, abstain))
        self.assertIn("BUR_bill_motion", bul.flags)
        self.assertEqual(sorted(bul.events), ["BUR_assembly.4", "BUR_assembly.5"])   # .5 holds it after 14 days
        self.assertFalse(bul.check(parse(TRIGGERS)["BUR_vote_can_withdraw"]))
        self.assertFalse(bul.check(parse(TRIGGERS)["BUR_bill_can_table_press_act"]))

    def test_the_motion_comes_only_when_the_coalition_is_fragile(self):
        tabled = 0
        for seed in range(30):
            bul = self.fragile(rng=random.Random(seed))
            bul.flags.add("BUR_boris_dead")
            call(bul, "BUR_assembly_monthly")
            tabled += "BUR_bill_motion" in bul.flags
        self.assertTrue(5 < tabled < 25, tabled)
        bul = bulgaria()
        for _ in range(12):
            call(bul, "BUR_assembly_monthly")
        self.assertNotIn("BUR_bill_motion", bul.flags)

    def test_the_vote_is_held_on_the_day_and_sets_a_cooldown(self):
        bul = self.fragile()
        call(bul, "BUR_motion_table")
        bul.run(event("events/BUR_assembly.txt", "BUR_assembly.5").block("immediate"))
        self.assertTrue({"BUR_assembly.6", "BUR_assembly.7"} & set(bul.events))
        self.assertNotIn("BUR_bill_motion", bul.flags)
        self.assertIn("BUR_motion_cooldown", bul.flags)
        self.assertEqual(bul.vars["BUR_bill_active"], 0)
        self.assertFalse(any(f.startswith("BUR_law_") for f in bul.flags))
        events_before = list(bul.events)
        bul.run(event("events/BUR_assembly.txt", "BUR_assembly.5").block("immediate"))
        self.assertEqual(bul.events, events_before)   # nothing left to hold

    def test_a_distrusted_government_falls(self):
        bul = self.fragile()
        for p in ("vrabcha", "democrats"):
            bul.vars[f"BUR_trust_{p}"] = -30.0
        call(bul, "BUR_motion_table")
        call(bul, "BUR_vote_whip")                      # parliament.md §6.2: even with the whip
        self.assertIn("BUR_bill_whip", bul.flags)
        call(bul, "BUR_vote_hold")
        self.assertIn("BUR_assembly.7", bul.events)

    def test_the_window_counts_a_motion_as_votes_for_the_government(self):
        """In a motion "for" means for the government, never for the motion: every text that shows the count
        says so, and the motion's branch comes before the bill's."""
        sloc = (REPO / "common/scripted_localisation/BUR_assembly_scripted_loc.txt").read_text(encoding="utf-8")
        motion = f"check_variable = {{ BUR_bill_active = {ga.MOTION_ID} }}"
        for name in ["BUR_GetBillMajority", "BUR_GetVoteCount", "BUR_GetVoteVerdict"] + [
                f"BUR_GetVoteLine_{p}" for p in ga.PARTIES]:
            block = sloc.split(f"name = {name}\n", 1)[1].split("defined_text", 1)[0]
            self.assertIn(motion, block.split("text = {")[1], name)
        loc = (REPO / "localisation/english/BUR_assembly_l_english.yml").read_text(encoding="utf-8-sig")
        for key in ("BUR_assembly.6.d", "BUR_assembly.7.d", "BUR_vote_count_motion"):
            line = next(x for x in loc.splitlines() if x.strip().startswith(key + ":"))
            self.assertIn("for the government", line.lower(), key)

    def test_each_cabinet_sets_the_government_and_its_seats(self):
        for cid, key, members in ga.CABINETS:
            bul = bulgaria(effects=(UI_EFFECTS,))
            bul.run(option("events/BUR_assembly.txt", "BUR_assembly.7", cid - 2) if cid > 1
                    else pdx.Block(0, entries=[pdx.Pair("BUR_cabinet_form_concord", "=", pdx.Scalar("yes", 0), 0)]))
            self.assertEqual(bul.unknown, [], key)
            self.assertEqual(bul.vars["BUR_cabinet"], cid)
            self.assertEqual({p for p in ga.PARTIES if bul.vars[f"BUR_in_government_{p}"] == 1}, members, key)
            self.assertEqual(bul.vars["BUR_seats_government"], sum(ga.SEATS[p] for p in members), key)
            for p in ga.PARTIES:
                if p in members and p not in ga.GOVERNMENT:
                    self.assertEqual(bul.vars[f"BUR_trust_{p}"], max(ga.TRUST[p], ga.CABINET_JOIN_TRUST), key)
                if p in ga.GOVERNMENT and p not in members:
                    self.assertEqual(bul.vars[f"BUR_trust_{p}"], ga.TRUST[p] - ga.CABINET_LEAVE_TRUST, key)

    def test_a_new_cabinet_changes_how_bills_are_counted(self):
        bul = bulgaria(effects=(UI_EFFECTS,))
        bul.run(option("events/BUR_assembly.txt", "BUR_assembly.7", 2))     # the Agrarian Concord
        members = ga.CABINETS[3][2]
        trust = {p: bul.vars[f"BUR_trust_{p}"] for p in ga.PARTIES}
        call(bul, "BUR_bill_table_budget_1954")
        call(bul, "BUR_vote_whip")
        yes, no, _a, _pp = ga.count("budget_1954", whip=True, trust=trust, government=members,
                                    coalition=bul.vars["BUR_meter_coalition"])
        self.assertEqual((bul.vars["BUR_vote_yes"], bul.vars["BUR_vote_no"]), (yes, no))


CRISIS = "events/BUR_crisis.txt"


class CrisisTests(unittest.TestCase):
    """The Soviet crisis: the note, the final note, the security mission and the early ending (D-016)."""

    def land(self, east=80.0, unrest=75.0, army=50.0, **kw):
        bul = bulgaria(effects=(UI_EFFECTS, "common/scripted_effects/BUR_crisis_effects.txt",
                                "common/scripted_effects/BUR_meter_effects.txt",
                                "common/scripted_effects/BUR_minigame_effects.txt",
                                "common/scripted_effects/BUR_superevent_effects.txt"),
                       triggers=("common/scripted_triggers/BUR_crisis_triggers.txt",), **kw)
        bul.vars.update(BUR_meter_east=east, BUR_meter_unrest=unrest, BUR_meter_army=army)
        return bul

    def test_the_note_comes_once_and_only_on_a_pretext(self):
        bul = self.land()
        call(bul, "BUR_crisis_monthly")
        call(bul, "BUR_crisis_monthly")
        self.assertEqual(bul.events, ["BUR_crisis.1"])
        self.assertIn("BUR_soviet_crisis_active", bul.flags)
        for kw in ({"east": 74.0}, {"unrest": 60.0}, {"date": "1954.2.1"}):
            quiet = self.land(**kw)
            call(quiet, "BUR_crisis_monthly")
            self.assertEqual(quiet.events, [], kw)
        weak_army = self.land(unrest=10.0, army=25.0)
        call(weak_army, "BUR_crisis_monthly")
        self.assertEqual(weak_army.events, ["BUR_crisis.1"])

    def test_the_final_note_or_the_note_lapses(self):
        bul = self.land()
        call(bul, "BUR_crisis_monthly")
        bul.run(option(CRISIS, "BUR_crisis.1", 2))                  # refuse: Moscow looks again in 30 days
        self.assertEqual(bul.events[-1], "BUR_crisis.9")
        bul.run(event(CRISIS, "BUR_crisis.9").block("immediate"))
        self.assertEqual(bul.events[-1], "BUR_crisis.2")
        calm = self.land()
        call(calm, "BUR_crisis_monthly")
        calm.vars["BUR_meter_unrest"] = 40.0
        calm.run(event(CRISIS, "BUR_crisis.9").block("immediate"))
        self.assertEqual(calm.events[-1], "BUR_crisis.5")
        self.assertNotIn("BUR_soviet_crisis_active", calm.flags)
        self.assertIn("BUR_soviet_crisis_cooldown", calm.flags)
        call(calm, "BUR_crisis_monthly")
        self.assertEqual(calm.events[-1], "BUR_crisis.5")             # no new note during the cooldown

    def test_the_mission_ends_the_crisis_at_a_price(self):
        bul = self.land()
        call(bul, "BUR_crisis_monthly")
        bul.run(option(CRISIS, "BUR_crisis.1", 0))
        self.assertEqual(bul.unknown, [])
        self.assertIn("BUR_soviet_security_mission", bul.ideas)
        self.assertNotIn("BUR_soviet_crisis_active", bul.flags)
        self.assertEqual(bul.vars["BUR_meter_east"], 95.0)
        self.assertEqual(bul.vars["BUR_meter_unrest"], 65.0)
        call(bul, "BUR_crisis_monthly")
        self.assertEqual(bul.events, ["BUR_crisis.1"])               # a mission in place: no new note

    def test_a_second_refusal_ends_the_campaign(self):
        bul = self.land()
        call(bul, "BUR_crisis_monthly")
        bul.run(option(CRISIS, "BUR_crisis.2", 1))
        self.assertEqual(bul.events[-1], "BUR_crisis.3")
        bul.run(event(CRISIS, "BUR_crisis.3").block("immediate"))
        bul.run(option(CRISIS, "BUR_crisis.3", 0))
        self.assertEqual(bul.unknown, [])
        self.assertEqual(bul.events[-1], "BUR_crisis.4")
        self.assertIn("BUR_ending_soviet_occupation", bul.global_flags)
        self.assertIn("BUR_game_over", bul.flags)
        self.assertIn("BUR_soviet_occupation", bul.ideas)
        self.assertIn("SOV: puppet = BUL", bul.calls)
        self.assertEqual(bul.vars["global.BUR_superevent_id"], 5)
        call(bul, "BUR_crisis_monthly")
        self.assertEqual(bul.events[-1], "BUR_crisis.4")             # nothing after the ending


class BalanceTests(unittest.TestCase):
    """The balance on paper (docs/design/parliament.md §6.1)."""

    def test_no_rebel_count_lands_on_a_half(self):
        # round_variable's handling of exactly .5 is not documented; keep every start case clear of it
        for _bid, key, *_r in ga.BILLS:
            for whip in (False, True):
                for p in ga.PARTIES:
                    s = ga.stance(key, p)
                    d = ga.DISCIPLINE[p] + (ga.WHIP_DISCIPLINE if whip and p in ga.GOVERNMENT else 0)
                    share = ga.REBEL_WEAK if abs(s) == 1 else ga.REBEL_FIRM if abs(s) == 2 else 0
                    x = (100 - min(d, 100)) * ga.SEATS[p] / 100 * share
                    self.assertNotAlmostEqual(x - int(x), 0.5, places=6, msg=f"{key} {p} whip={whip}")

    def test_the_balance_table_in_the_design_is_current(self):
        design = (REPO / "docs/design/parliament.md").read_text(encoding="utf-8")
        for row in ga.balance()[2:]:
            self.assertIn(row, design)


if __name__ == "__main__":
    unittest.main()
