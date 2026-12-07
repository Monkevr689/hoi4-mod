"""Tests for the leaders of 1954-1976 (docs/LEADERS_1954_1976.md and tools/gen_leaders.py).

Most tests read the repository itself: every country has a valid leader, every succession has a valid
character and event, the chain of successions is unbroken, and what the generators write matches the
documents. The planted-error tests at the end use small documents in a temporary folder."""

import datetime as dt
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import TOOLS, write
import gen_history
import gen_leaders
import gen_world
from burlib import leaders, pdx, tags, worldspec

REPO = TOOLS.parent
CHARACTER_FILES = ("common/characters/BUR_world_leaders.txt", "common/characters/BUR_world_cabinets.txt",
                   "common/characters/BUR_BUL_characters.txt")


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8-sig")


def characters():
    """Character id -> its block, from every character file we ship."""
    out = {}
    for rel in CHARACTER_FILES:
        result, _ = pdx.parse_file(REPO / rel)
        root = result.root.block("characters")
        for pair in root.pairs():
            out[pair.key] = pair.value
    return out


def localisation():
    keys = {}
    for f in (REPO / "localisation/english").glob("*.yml"):
        keys.update(re.findall(r'^ ([\w.]+):0 "(.*)"$', f.read_text(encoding="utf-8-sig"), re.M))
    return keys


def leader_ideologies(block):
    return [p.value.value("ideology") for p in block.get_all("country_leader")]


class DocumentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.countries = leaders.read_leaders(REPO)
        cls.plan = gen_leaders.plan(REPO)

    def test_the_document_has_no_problems(self):
        self.assertEqual(self.plan.problems, [])

    def test_scope(self):
        self.assertEqual(sorted(self.countries),
                         sorted("USA SOV ENG FRA GER ITA PRC JAP BUL YUG GRE TUR ROM ALB".split()))

    def test_every_trait_has_a_name(self):
        self.assertEqual(sorted(leaders.read_trait_names(REPO)), sorted(leaders.TRAITS))

    def test_fictional_people_are_fictional_in_the_lore(self):
        lore = read("docs/lore/characters.md").splitlines()
        fictional = {p.name for c in self.countries.values() for p in c.cabinet + c.commanders if p.fictional}
        self.assertTrue(fictional)
        for name in fictional:
            marked = [ln for ln in lore if name.split()[-1] in ln and "fictional" in ln]
            self.assertTrue(marked, f"{name} is fictional in the leaders document but not in docs/lore")

    def test_fictional_people_only_in_bulgaria(self):
        for c in self.countries.values():
            for p in c.cabinet + c.commanders:
                if p.fictional:
                    self.assertEqual(c.tag, "BUL", f"{p.name}: fictional people abroad need a design decision")


class GeneratedFilesTests(unittest.TestCase):
    def test_generated_files_are_up_to_date(self):
        self.assertEqual(gen_leaders.main(["--check"]), 0, "run tools/gen_leaders.py")
        self.assertEqual(gen_world.main(["--check"]), 0, "run tools/gen_world.py")

    def test_the_setup_runs_at_startup_after_the_1954_leaders(self):
        startup = read("common/scripted_effects/BUR_world_effects.txt")
        self.assertLess(startup.index("BUR_setup_world_1954 = yes"), startup.index("BUR_setup_world_cabinets = yes"))


class EveryCountryHasAValidLeaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = worldspec.read_spec(REPO)
        cls.ideologies = worldspec.read_ideologies(REPO)
        cls.chars = characters()
        cls.loc = localisation()

    def test_every_1954_leader_is_defined_with_the_spec_ideology(self):
        self.assertTrue(self.spec.rows)
        for row in self.spec.rows:
            cid = gen_world.character_id(row.tag, row.leader)
            if row.tag == "BUL":
                continue                     # Boris III and the Regency: tested below
            self.assertIn(cid, self.chars, f"{row.tag}: {cid} is not defined")
            self.assertIn(row.sub_ideology, self.ideologies[row.ruling], row.tag)
            self.assertEqual(leader_ideologies(self.chars[cid]), [f"BUR_{row.sub_ideology}"], cid)
            self.assertIn(cid, self.loc, f"{cid} has no name")

    def test_every_1954_leader_is_installed(self):
        setup = read("common/scripted_effects/BUR_world_generated_effects.txt")
        known = tags.known_tags(REPO)
        for row in self.spec.rows:
            if row.tag == "BUL" or row.tag not in known:
                continue
            cid = gen_world.character_id(row.tag, row.leader)
            self.assertIn(f"promote_character = {cid}", setup, row.tag)
            self.assertIn(f"ruling_party = BUR_{row.ruling} ", setup, row.tag)
            # Recruited first in the country's history file: recruit_character is valid only there.
            history = read(gen_history.history_path(row.tag)).splitlines()
            first = next(ln for ln in history if ln.startswith("recruit_character"))
            self.assertEqual(first, f"recruit_character = {cid}", row.tag)
            self.assertEqual(history[-1], f"set_country_flag = {gen_history.FLAG}", row.tag)

    def test_tags_the_game_does_not_define_are_not_used(self):
        setup = read("common/scripted_effects/BUR_world_generated_effects.txt")
        for row in self.spec.rows:
            if row.tag not in tags.known_tags(REPO):
                self.assertNotIn(f"country_exists = {row.tag} ", setup, row.tag)
                self.assertFalse((REPO / gen_history.history_path(row.tag)).exists(), row.tag)

    def test_bulgaria_starts_with_boris_iii(self):
        boris = self.chars.get("BUR_BUL_boris_iii")
        self.assertIsNotNone(boris)
        row = next(r for r in self.spec.rows if r.tag == "BUL")
        self.assertIn(f"BUR_{row.sub_ideology}", leader_ideologies(boris))

    def test_every_character_has_a_name_and_every_leader_a_description(self):
        for cid, block in self.chars.items():
            self.assertIn(cid, self.loc, f"{cid} has no name")
            for role in block.get_all("country_leader"):
                desc = role.value.value("desc")
                if desc:
                    self.assertIn(desc, self.loc, f"{cid}: {desc} has no text")

    def test_every_sub_ideology_belongs_to_a_known_ideology(self):
        subs = {s for v in self.ideologies.values() for s in v}
        for cid, block in self.chars.items():
            for ideology in leader_ideologies(block):
                self.assertIn(ideology[len("BUR_"):], subs, cid)


class SuccessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.countries = leaders.read_leaders(REPO)
        cls.spec = {r.tag: r for r in worldspec.read_spec(REPO).rows}
        cls.chars = characters()
        cls.loc = localisation()
        result, _ = pdx.parse_file(REPO / gen_leaders.EVENTS)
        cls.events = {p.value.value("id"): p.value for p in result.root.get_all("country_event")}
        cls.setup = read(gen_leaders.EFFECTS)
        cls.registry = gen_leaders.read_registry(REPO)

    def chain(self, tag):
        """[(event id, succession, predecessor id, predecessor ruling)] in order."""
        row = self.spec[tag]
        prev, ruling, out = gen_world.character_id(tag, row.leader), row.ruling, []
        for s in self.countries[tag].successions:
            n = self.registry["successions"][gen_leaders.succession_key(tag, s)]
            out.append((f"{gen_leaders.NAMESPACE}.{n}", s, prev, ruling))
            prev, ruling = gen_world.character_id(tag, s.name), s.ruling
        return out

    def test_event_numbers_are_never_shared(self):
        for table, counter in (("successions", "next_succession"), ("commanders", "next_commander")):
            numbers = list(self.registry[table].values())
            self.assertEqual(len(numbers), len(set(numbers)), f"{table}: a number is given twice")
            self.assertTrue(all(n < self.registry[counter] for n in numbers), table)
        self.assertTrue(all(n < gen_leaders.COMMANDER_EVENT_BASE for n in self.registry["successions"].values()))

    def test_there_are_successions(self):
        self.assertEqual(sum(len(c.successions) for c in self.countries.values()), 72)

    def test_every_successor_is_defined_with_his_ideology(self):
        for c in self.countries.values():
            for s in c.successions:
                cid = gen_world.character_id(c.tag, s.name)
                self.assertIn(cid, self.chars, f"{s.name} is not defined")
                self.assertEqual(leader_ideologies(self.chars[cid]), [f"BUR_{s.sub_ideology}"], cid)

    def test_the_chain_is_unbroken(self):
        for tag, c in self.countries.items():
            if tag in gen_leaders.HAND_WRITTEN:
                self.assertEqual(c.successions, [], f"{tag}'s successions are game content, not this table")
                continue
            last = leaders.START
            for eid, s, prev, ruling in self.chain(tag):
                self.assertGreater(s.date, last, f"{eid}: successions of {tag} are out of order")
                last = s.date
                event = self.events.get(eid)
                self.assertIsNotNone(event, eid)
                trigger = event.block("trigger")
                self.assertEqual(trigger.value("has_country_flag"), gen_leaders.leader_flag(prev), eid)
                self.assertEqual(trigger.value("has_government"), f"BUR_{ruling}", eid)
                accept = event.get_all("option")[0].value
                cid = gen_world.character_id(tag, s.name)
                self.assertEqual(accept.value("promote_character"), cid, eid)
                self.assertEqual(accept.value("set_country_flag"), gen_leaders.leader_flag(cid), eid)
                self.assertEqual(accept.value("clr_country_flag"), gen_leaders.leader_flag(prev), eid)
                politics = accept.block("set_politics")
                if s.ruling != ruling:
                    self.assertEqual(politics.value("ruling_party"), f"BUR_{s.ruling}", eid)
                else:
                    self.assertIsNone(politics, f"{eid}: the ruling ideology does not change")
                days = (s.date - leaders.START).days
                self.assertIn(f"country_event = {{ id = {eid} days = {days} }}", self.setup, eid)
                for suffix in (".t", ".d", ".a", ".b"):
                    self.assertIn(eid + suffix, self.loc)

    def test_the_first_flag_is_set_at_start(self):
        for tag, c in self.countries.items():
            if c.successions and tag not in gen_leaders.HAND_WRITTEN:
                cid = gen_world.character_id(tag, self.spec[tag].leader)
                self.assertIn(f"set_country_flag = {gen_leaders.leader_flag(cid)}", self.setup, tag)

    def test_a_player_can_leave_the_track_and_the_ai_cannot(self):
        for eid, event in self.events.items():
            if event.value("hidden") == "yes":
                continue
            refuse = event.get_all("option")[1].value
            self.assertEqual(refuse.block("trigger").value("is_ai"), "no", eid)
            self.assertEqual(refuse.block("ai_chance").value("factor"), "0", eid)
            self.assertEqual(refuse.value("set_country_flag"), gen_leaders.DIVERGED, eid)
            self.assertIn(f"NOT = {{ has_country_flag = {gen_leaders.DIVERGED} }}",
                          read(gen_leaders.EVENTS), eid)

    def test_event_texts_name_the_successor_and_the_date(self):
        for tag in self.countries:
            if tag in gen_leaders.HAND_WRITTEN:
                continue
            for eid, s, _, _ in self.chain(tag):
                self.assertIn(gen_world.display(s.name), self.loc[eid + ".t"], eid)
                self.assertIn("Date: " + gen_leaders.long_date(s.date) + "\\n", self.loc[eid + ".d"], eid)


class CabinetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.countries = leaders.read_leaders(REPO)
        cls.chars = characters()
        cls.loc = localisation()
        traits = read("common/country_leader/BUR_advisor_traits.txt")
        cls.traits = set(re.findall(r"^\t(BUR_adv_\w+) = \{", traits, re.M))

    def test_every_advisor_and_commander_is_defined_with_the_documented_role(self):
        for c in self.countries.values():
            for a in c.cabinet:
                cid = gen_world.character_id(c.tag, a.name)
                block = self.chars.get(cid)
                self.assertIsNotNone(block, f"{cid} is not defined")
                adv = block.block("advisor")
                self.assertIsNotNone(adv, f"{cid} has no advisor role")
                self.assertEqual(adv.value("slot"), a.role, cid)
                self.assertEqual([s.text for s in adv.block("traits").scalars()], [f"BUR_adv_{a.trait}"], cid)
                self.assertEqual(adv.block("allowed").value("original_tag"), c.tag, cid)
            for k in c.commanders:
                cid = gen_world.character_id(c.tag, k.name)
                block = self.chars.get(cid)
                self.assertIsNotNone(block, f"{cid} is not defined")
                role = block.block(k.role)
                self.assertIsNotNone(role, f"{cid} has no {k.role} role")
                self.assertEqual(role.value("skill"), str(k.skill), cid)

    def test_every_advisor_trait_is_defined_and_named(self):
        for cid, block in self.chars.items():
            adv = block.block("advisor")
            if adv is None:
                continue
            for t in adv.block("traits").scalars():
                self.assertIn(t.text, self.traits, f"{cid}: trait {t.text} is not defined")
                self.assertIn(t.text, self.loc, f"trait {t.text} has no name")

    def test_the_start_cabinets_and_commanders_are_recruited(self):
        for c in self.countries.values():
            history = read(gen_history.history_path(c.tag))
            for p in c.cabinet + c.commanders + c.successions:
                cid = gen_world.character_id(c.tag, p.name)
                self.assertIn(f"recruit_character = {cid}\n", history, cid)

    def test_no_recruitment_outside_history(self):
        # recruit_character is valid only in history files; successions promote instead.
        for rel in (gen_leaders.EVENTS, gen_leaders.EFFECTS, "common/scripted_effects/BUR_bulgaria_effects.txt"):
            self.assertNotIn("recruit_character", read(rel), rel)
        self.assertIn("promote_character", read(gen_leaders.EVENTS))

    def test_one_role_per_person_outside_bulgaria(self):
        for c in self.countries.values():
            if c.tag == "BUL":
                continue
            successors = {s.name for s in c.successions}
            for a in c.cabinet:
                self.assertNotIn(a.name, successors, f"{a.name} is in the {c.tag} cabinet and leads it later")

    def test_every_portrait_exists_and_is_a_registered_placeholder(self):
        assets = read("docs/ASSETS.md")
        for cid, block in self.chars.items():
            portraits = block.block("portraits")
            self.assertIsNotNone(portraits, f"{cid} has no portrait")
            for kind in portraits.pairs():
                for size in kind.value.pairs():
                    path = size.value.text
                    self.assertTrue((REPO / path).is_file(), f"{cid}: {path} is missing")
                    self.assertIn(f"`{path}`", assets, f"{cid}: {path} is not in docs/ASSETS.md")


class DisplayTests(unittest.TestCase):
    def test_latin_letters_and_windows_punctuation_are_kept(self):
        self.assertEqual(gen_world.display("Theodor Körner (1951–1957)"), "Theodor Körner (1951–1957)")
        self.assertEqual(gen_world.display("Süleyman Demirel"), "Süleyman Demirel")

    def test_a_text_with_other_letters_is_folded_whole_and_keeps_its_dashes(self):
        self.assertEqual(gen_world.display("Hồ Chí Minh (1945–1969)"), "Ho Chi Minh (1945–1969)")
        self.assertEqual(gen_world.display("Nicolae Ceaușescu"), "Nicolae Ceausescu")

    def test_merge_keeps_the_first_mention_of_each_party(self):
        self.assertEqual(gen_leaders.merge(["Greek Rally; National Radical Union from 1956",
                                            "National Radical Union; New Democracy from October 1974"]),
                         "Greek Rally; National Radical Union from 1956; New Democracy from October 1974")


SPEC = ("# World\n\n### Test\n\n"
        "| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |\n"
        "|---|---|---|---|---|---|---|---|---|---|\n"
        "| ENG | vanilla | United Kingdom | Winston Churchill (Prime Minister) | liberal | conservative_liberalism "
        "| liberal 60, socdem 40 | no | none | |\n")
IDEOLOGIES = ("## 1. Liberalism — `BUR_liberal`\n\n**Sub-ideologies:** `BUR_conservative_liberalism`, "
              "`BUR_social_liberalism`\n\n## 2. Social democracy — `BUR_socdem`\n\n"
              "**Sub-ideologies:** `BUR_reformist_socdem`\n")
TRAIT_TABLE = "".join(f"| `{t}` | Name {t} | effect | who |\n" for t in leaders.TRAITS)
TRAITS_FILE = "leader_traits = {\n" + "".join(f"\tBUR_adv_{t} = {{\n\t}}\n" for t in leaders.TRAITS) + "}\n"
SUCC_HEAD = ("#### Successions\n\n| Date | Leader | Born | Office | Party | Ideology | Shift | Cause |\n"
             "|---|---|---|---|---|---|---|---|\n")
CAB_HEAD = ("#### Start cabinet\n\n| Person | Post on 1 January 1954 | Role | Trait |\n|---|---|---|---|\n")


class PlantedErrorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        write(self.tmp, worldspec.SPEC_PATH, SPEC)
        write(self.tmp, worldspec.IDEOLOGY_PATH, IDEOLOGIES)
        write(self.tmp, gen_leaders.TRAIT_FILE, TRAITS_FILE)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def problems(self, body):
        write(self.tmp, leaders.LEADERS_PATH, "# Leaders\n\n## 3. Traits\n\n" + TRAIT_TABLE
              + "\n## 4. Countries\n\n### ENG · United Kingdom\n\n" + body)
        return gen_leaders.plan(self.tmp).problems

    def row(self, date, name, ideology, shift, born=1900):
        return f"| {date} | {name} | {born} | Prime Minister | Party | {ideology} | {shift} | Cause. |\n"

    def test_numbers_survive_an_inserted_row_and_are_never_reused(self):
        eden = self.row("1955-04-06", "Anthony Eden", "`liberal` / `conservative_liberalism`", 0)
        macmillan = self.row("1957-01-10", "Harold Macmillan", "`liberal` / `conservative_liberalism`", 0)
        home = self.row("1963-10-19", "Alec Douglas-Home", "`liberal` / `conservative_liberalism`", 0)
        self.problems(SUCC_HEAD + eden + home)
        files = gen_leaders.build(self.tmp)
        write(self.tmp, gen_leaders.REGISTRY, files[gen_leaders.REGISTRY])
        self.assertIn("has_country_flag = BUR_ldr_ENG_anthony_eden", files[gen_leaders.EVENTS].split("id = BUR_wsuc.2")[1])
        self.problems(SUCC_HEAD + eden + macmillan)          # Douglas-Home removed, Macmillan added
        reg = gen_leaders.plan(self.tmp).registry["successions"]
        self.assertEqual(reg["ENG 1955-04-06 Anthony Eden"], 1)
        self.assertEqual(reg["ENG 1963-10-19 Alec Douglas-Home"], 2)   # kept, so never given out again
        self.assertEqual(reg["ENG 1957-01-10 Harold Macmillan"], 3)

    def test_a_clean_document_passes(self):
        body = (SUCC_HEAD + self.row("1955-04-06", "Anthony Eden", "`liberal` / `conservative_liberalism`", 0)
                + self.row("1964-10-16", "Harold Wilson", "`socdem` / `reformist_socdem`", 6)
                + "\n" + CAB_HEAD + "| R. A. Butler | Chancellor | political_advisor | treasury |\n")
        self.assertEqual(self.problems(body), [])
        files = gen_leaders.build(self.tmp)
        self.assertIn("set_country_flag = BUR_ldr_ENG_winston_churchill", files[gen_leaders.EFFECTS])
        self.assertIn("has_country_flag = BUR_ldr_ENG_anthony_eden", files[gen_leaders.EVENTS])

    def test_dates_out_of_order(self):
        body = SUCC_HEAD + self.row("1964-10-16", "Harold Wilson", "`socdem` / `reformist_socdem`", 6) \
            + self.row("1955-04-06", "Anthony Eden", "`liberal` / `conservative_liberalism`", 6)
        self.assertTrue(any("not in date order" in p for p in self.problems(body)))

    def test_unknown_sub_ideology(self):
        body = SUCC_HEAD + self.row("1955-04-06", "Anthony Eden", "`liberal` / `reformist_socdem`", 0)
        self.assertTrue(any("is not an ideology and one of its sub-ideologies" in p for p in self.problems(body)))

    def test_shift_without_a_change_of_ideology(self):
        body = SUCC_HEAD + self.row("1955-04-06", "Anthony Eden", "`liberal` / `conservative_liberalism`", 5)
        self.assertTrue(any("although the ruling ideology stays" in p for p in self.problems(body)))

    def test_a_minister_who_later_leads(self):
        body = (SUCC_HEAD + self.row("1955-04-06", "Anthony Eden", "`liberal` / `conservative_liberalism`", 0)
                + "\n" + CAB_HEAD + "| Anthony Eden | Foreign Secretary | political_advisor | statesman |\n")
        self.assertTrue(any("one role per person" in p for p in self.problems(body)))

    def test_one_person_two_ideologies(self):
        body = (SUCC_HEAD + self.row("1964-10-16", "Harold Wilson", "`socdem` / `reformist_socdem`", 6)
                + self.row("1970-06-19", "Edward Heath", "`liberal` / `conservative_liberalism`", 8)
                + self.row("1974-03-04", "Harold Wilson", "`liberal` / `social_liberalism`", 0))
        self.assertTrue(any("one ideology per person" in p for p in self.problems(body)))

    def test_the_1954_leader_cannot_return_through_the_table(self):
        body = SUCC_HEAD + self.row("1955-04-06", "Winston Churchill", "`liberal` / `conservative_liberalism`", 0)
        self.assertTrue(any("is the 1954 leader" in p for p in self.problems(body)))

    def test_unknown_trait_and_missing_trait_definition(self):
        write(self.tmp, gen_leaders.TRAIT_FILE, TRAITS_FILE.replace("BUR_adv_designer", "BUR_adv_other"))
        body = CAB_HEAD + "| R. A. Butler | Chancellor | political_advisor | banker |\n"
        found = self.problems(body)
        self.assertTrue(any("unknown trait banker" in p for p in found))
        self.assertTrue(any("BUR_adv_designer is not defined" in p for p in found))


if __name__ == "__main__":
    unittest.main()
