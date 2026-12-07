"""Tests for tools/world_check.py on a small fake game folder and a small fake mod."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tests.helpers import tree_hash, write

import world_check
from burlib.project import Project
from mapcheck.bmp import write_bmp24

SPEC = """# World

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| BUL | vanilla | Bulgaria | X | royalist | tsarist_autocracy | royalist 100 | yes | none | |
| YUG | vanilla | Yugoslavia | X | royalist | tsarist_autocracy | royalist 100 | no | none | |
| USA | vanilla | United States | X | royalist | tsarist_autocracy | royalist 100 | yes | NATO leader | |
| ENG | vanilla | United Kingdom | X | royalist | tsarist_autocracy | royalist 100 | yes | NATO | |
"""
IDEOLOGIES = "ideologies = {\n\troyalist = { types = { tsarist_autocracy = {} } }\n\tfascism = { types = { nazism = {} } }\n}\n"
CHARACTERS = ("characters = {\n\tBUR_leader = { country_leader = { ideology = tsarist_autocracy } }\n"
              "\tBUR_general = { field_marshal = { skill = 3 } }\n}\n")


def state(sid, owner, provinces):
    hist = f"\t\towner = {owner}\n\t\tadd_core_of = {owner}\n" if owner else ""
    return (f"state = {{\n\tid = {sid}\n\tname = \"STATE_{sid}\"\n\thistory = {{\n{hist}\t}}\n"
            f"\tprovinces = {{ {' '.join(map(str, provinces))} }}\n}}\n")


def country(capital, extra=""):
    return (f"capital = {capital}\nset_politics = {{ ruling_party = royalist }}\n"
            f"recruit_character = BUR_leader\n{extra}")


class WorldCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.mod, self.game = base / "mod", base / "game"
        write(self.mod, "descriptor.mod", 'name="t"\n')
        write(self.mod, "docs/design/world_1954.md", SPEC)
        write(self.mod, "common/ideologies/00_ideologies.txt", IDEOLOGIES)
        write(self.mod, "common/characters/BUR_c.txt", CHARACTERS)

    def tearDown(self):
        self.tmp.cleanup()

    def codes(self, vanilla=True):
        project = Project(self.mod, self.game if vanilla else None)
        problems, rows, countries = world_check.check(project, (1954, 1, 1))
        return {(p.code, p.where) for p in problems}, rows, countries

    def test_a_1936_world_trips_every_check(self):
        # The game's 1936 history: Germany at war with an Axis, a focus completed, Sofia defined twice.
        write(self.game, "history/states/1-Sofia.txt", state(1, "BUL", [1]))
        write(self.game, "history/states/2-Berlin.txt", state(2, "GER", [2, 3]))
        write(self.game, "history/states/3-Nowhere.txt", state(3, None, [3]))
        write(self.game, "history/states/9-Sofia.txt", state(1, "YUG", [9]))
        write(self.game, "history/countries/BUL - Bulgaria.txt", country(1, "complete_national_focus = GER_rhineland\n"))
        write(self.game, "history/countries/GER - Germany.txt",
              "capital = 7\nset_politics = { ruling_party = fascism }\ncreate_faction = Axis\n"
              "1939.9.1 = { declare_war_on = { target = POL type = annex_everything } }\n")
        write(self.game, "history/units/GER_1936.txt", "")
        codes, _rows, _c = self.codes()
        expected = {
            ("VANILLA_HISTORY_LOADS", "history/countries"), ("VANILLA_HISTORY_LOADS", "history/states"),
            ("VANILLA_HISTORY_LOADS", "history/units"), ("TWO_DEFINITIONS", "state 1"),
            ("PROVINCE_TWO_STATES", "province 3"), ("NO_OWNER", "state 3"), ("COUNTRY_NOT_1954", "GER"),
            ("CAPITAL_NOT_OWNED", "GER"), ("NO_LEADER", "GER"), ("WAR_AT_START", "GER"), ("FACTION", "GER"),
            ("FACTION", "USA"), ("FOCUS_IN_HISTORY", "BUL"), ("NO_HISTORY", "YUG"),
        }
        self.assertEqual(codes - expected, set())
        self.assertEqual(expected - codes, set())

    def test_a_1954_world_passes(self):
        write(self.mod, "descriptor.mod", 'name="t"\nreplace_path="history/countries"\nreplace_path="history/states"\n')
        write(self.game, "history/countries/GER - Germany.txt", "capital = 2\n")   # replaced: must not count
        write(self.game, "history/states/2-Berlin.txt", state(2, "GER", [2]))
        write(self.mod, "history/states/1-Sofia.txt", state(1, "BUL", [1]))
        write(self.mod, "history/states/2-Belgrade.txt", state(2, "YUG", [2]))
        write(self.mod, "history/states/3-Washington.txt", state(3, "USA", [3]))
        write(self.mod, "history/states/4-London.txt", state(4, "ENG", [4]))
        write(self.mod, "history/countries/BUL - Bulgaria.txt", country(1))
        write(self.mod, "history/countries/YUG - Yugoslavia.txt", country(2))
        write(self.mod, "history/countries/USA - USA.txt", country(3, "create_faction = BUR_nato\n"))
        write(self.mod, "history/countries/ENG - England.txt", country(4, "add_to_faction = USA\n"))
        codes, rows, _c = self.codes()
        self.assertEqual(codes, set())
        self.assertEqual({r.id: r.owner for r in rows}, {1: "BUL", 2: "YUG", 3: "USA", 4: "ENG"})

    def test_nato_must_match_the_spec(self):
        write(self.mod, "history/countries/USA - USA.txt", country(3, "create_faction = BUR_nato\n"))
        write(self.mod, "history/countries/YUG - Yugoslavia.txt", country(2, "add_to_faction = USA\n"))
        problems = world_check.check_factions(world_check.read_countries(Project(self.mod, None), (1954, 1, 1)),
                                              {r.tag: r for r in __import__("burlib.worldspec", fromlist=["x"])
                                               .read_spec(self.mod).rows})
        self.assertEqual({(p.code, p.where) for p in problems}, {("FACTION", "ENG"), ("FACTION", "YUG")})

    def test_without_the_game_files_nothing_is_proven(self):
        codes, _rows, _c = self.codes(vanilla=False)
        self.assertIn(("NOT_PROVEN", "history/states"), codes)

    def test_previews_colour_states_by_owner(self):
        try:
            import numpy  # noqa: F401
            from PIL import Image
        except ImportError:
            self.skipTest("needs numpy and Pillow")
        # A 6x2 map: provinces 1-2 Bulgarian, 3 Yugoslav, 4 sea.
        cols = {1: (10, 0, 0), 2: (20, 0, 0), 3: (30, 0, 0), 4: (40, 0, 0)}
        layout = [[1, 1, 2, 3, 3, 4], [1, 2, 2, 3, 4, 4]]
        (self.game / "map").mkdir(parents=True)
        write_bmp24(self.game / "map/provinces.bmp", 6, 2, [[cols[p] for p in row] for row in layout])
        write(self.game, "map/definition.csv", "0;0;0;0;land;false;unknown;0\n" + "".join(
            f"{p};{r};{g};{b};{'sea' if p == 4 else 'land'};false;plains;1\n" for p, (r, g, b) in cols.items()))
        write(self.game, "history/states/1-Sofia.txt", state(1, "BUL", [1, 2]))
        write(self.game, "history/states/2-Belgrade.txt", state(2, "YUG", [3]))
        write(self.game, "history/countries/BUL - Bulgaria.txt", country(1))
        write(self.game, "history/countries/YUG - Yugoslavia.txt", country(2))
        write(self.game, "common/countries/colors.txt",
              "BUL = { color = rgb { 200 100 50 } }\nYUG = { color = hsv { 0 0 1 } }\n")
        before = tree_hash(self.game)
        out = Path(self.tmp.name) / "previews"
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            world_check.main(["--vanilla", str(self.game), "--mod", str(self.mod), "--previews", str(out)])
        self.assertEqual(tree_hash(self.game), before)
        self.assertTrue((out / "balkans.png").exists())
        img = Image.open(out / "world.png").convert("RGB")
        self.assertEqual(img.getpixel((0, 0)), (200, 100, 50))     # Bulgaria
        self.assertEqual(img.getpixel((4, 0)), (255, 255, 255))    # Yugoslavia (hsv 0 0 1 is white)
        self.assertEqual(img.getpixel((5, 1)), (22, 30, 38))       # sea
        self.assertEqual(img.getpixel((3, 0)), (12, 12, 12))       # the border between them


if __name__ == "__main__":
    unittest.main()
