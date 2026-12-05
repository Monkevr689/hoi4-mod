import tempfile
import unittest
from pathlib import Path

from tests.helpers import write
import validate
from burlib.project import load_config
from mapcheck import bmp

# A 12 x 8 test map: four land provinces in the west, sea and lake in the east.
COLOURS = {1: (10, 0, 0), 2: (20, 0, 0), 3: (30, 0, 0), 4: (40, 0, 0), 5: (0, 0, 50), 6: (0, 0, 60)}
DEFINITION = """0;0;0;0;land;false;unknown;0
1;10;0;0;land;false;plains;1
2;20;0;0;land;false;hills;1
3;30;0;0;land;true;mountain;1
4;40;0;0;land;true;forest;1
5;0;0;50;sea;true;ocean;0
6;0;0;60;lake;false;lakes;0
"""
STATE_1 = """state = {
	id = 1
	name = "STATE_1"
	manpower = 1000
	state_category = town
	history = {
		owner = BUL
		add_core_of = BUL
		victory_points = { 1 5 }
		buildings = {
			infrastructure = 3
			2 = { naval_base = 1 }
		}
	}
	provinces = { 1 2 }
}
"""
STATE_2 = """state = {
	id = 2
	name = "STATE_2"
	manpower = 1000
	state_category = town
	history = {
		owner = BUL
	}
	provinces = { 3 4 }
}
"""
REGION_LAND = 'strategic_region = {\n\tid = 1\n\tname = "STRATEGICREGION_1"\n\tprovinces = { 1 2 3 4 }\n}\n'
REGION_SEA = 'strategic_region = {\n\tid = 2\n\tname = "STRATEGICREGION_2"\n\tprovinces = { 5 6 }\n}\n'
ADJ = ("From;To;Type;Through;start_x;start_y;stop_x;stop_y;adjacency_rule_name;Comment\n"
       "3;4;sea;5;2;5;2;6;BUR_TEST_STRAIT;test strait\n"
       "-1;-1;;-1;-1;-1;-1;-1;-1\n")
RULES = 'adjacency_rule = {\n\tname = "BUR_TEST_STRAIT"\n\trequired_provinces = { 3 4 }\n}\n'


def pixels(overrides=None):
    """Province layout: 1 top-left, 2 top-right of land, 3 bottom-left, 4 bottom-right,
    5 sea in columns 6-9, 6 lake in columns 10-11."""
    grid = []
    for y in range(8):
        row = []
        for x in range(12):
            if x < 6:
                pid = (1 if x < 3 else 2) if y < 4 else (3 if x < 3 else 4)
            else:
                pid = 5 if x < 10 else 6
            row.append(COLOURS[pid])
        grid.append(row)
    for (x, y), rgb in (overrides or {}).items():
        grid[y][x] = rgb
    return grid


def build(base, definition=DEFINITION, states=(STATE_1, STATE_2), regions=(REGION_LAND, REGION_SEA),
          adj=ADJ, rail="1 3 1 2 3\n", supply="1 1\n", pixel_overrides=None):
    write(base, "descriptor.mod", 'name="map test"\nversion="0.0.1"\nsupported_version="1.20.*"\n')
    write(base, "map/definition.csv", definition)
    (Path(base) / "map").mkdir(parents=True, exist_ok=True)
    bmp.write_bmp24(Path(base) / "map/provinces.bmp", 12, 8, pixels(pixel_overrides))
    for n, text in enumerate(states, start=1):
        write(base, f"history/states/{n}-Test.txt", text)
    for n, text in enumerate(regions, start=1):
        write(base, f"map/strategicregions/{n}-Region.txt", text)
    write(base, "map/adjacencies.csv", adj)
    write(base, "map/adjacency_rules.txt", RULES)
    write(base, "map/railways.txt", rail)
    write(base, "map/supply_nodes.txt", supply)


def map_issues(base):
    report = validate.run(base, None, load_config())
    return [(i.code, i.message) for i in report.issues if i.severity != "info"]


class MapTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def assertProblem(self, issues, code, fragment):
        hits = [m for c, m in issues if c == code and fragment in m]
        self.assertTrue(hits, f"expected {code} containing {fragment!r}; got {issues}")

    def test_good_map_is_clean(self):
        build(self.base)
        self.assertEqual(map_issues(self.base), [])

    def test_bitmap_problems(self):
        overrides = {(0, 0): (99, 99, 99)}
        # shrink province 4 to 3 pixels by painting the rest of it as province 3
        for y in range(4, 8):
            for x in range(3, 6):
                if (x, y) not in ((3, 4), (4, 4), (5, 4)):
                    overrides[(x, y)] = COLOURS[3]
        build(self.base, pixel_overrides=overrides)
        issues = map_issues(self.base)
        self.assertProblem(issues, "MAP_BMP", "(99, 99, 99)")
        self.assertProblem(issues, "MAP_BMP", "province 4 has only 3 pixel(s)")

    def test_definition_problems(self):
        bad = DEFINITION.replace("2;20;0;0;", "2;10;0;0;").replace("6;0;0;60;lake", "7;0;0;60;lake")
        build(self.base, definition=bad)
        issues = map_issues(self.base)
        self.assertProblem(issues, "MAP_DEFINITION", "same colour")
        self.assertProblem(issues, "MAP_DEFINITION", "sequence breaks at 7")

    def test_state_problems(self):
        s1 = (STATE_1.replace("provinces = { 1 2 }", "provinces = { 1 2 5 99 }")
                     .replace("victory_points = { 1 5 }", "victory_points = { 3 5 }")
                     .replace("2 = { naval_base = 1 }", "4 = { naval_base = 1 }"))
        s2 = STATE_2.replace("provinces = { 3 4 }", "provinces = { 2 3 }").replace("\t\towner = BUL\n", "")
        build(self.base, states=(s1, s2))
        issues = map_issues(self.base)
        self.assertProblem(issues, "MAP_STATE", "province 5 is sea, not land")
        self.assertProblem(issues, "MAP_STATE", "province 99 does not exist")
        self.assertProblem(issues, "MAP_STATE", "victory point province 3 is not in state 1")
        self.assertProblem(issues, "MAP_STATE", "building province 4 is not in state 1")
        self.assertProblem(issues, "MAP_STATE", "province 2 is in 2 states")
        self.assertProblem(issues, "MAP_STATE", "state 2 has no owner")
        self.assertProblem(issues, "MAP_STATE", "belong to no state, e.g. [4]")

    def test_region_problems(self):
        build(self.base, regions=(REGION_LAND, REGION_SEA.replace("{ 5 6 }", "{ 1 6 }")))
        issues = map_issues(self.base)
        self.assertProblem(issues, "MAP_REGION", "province 1 is in 2 strategic regions")
        self.assertProblem(issues, "MAP_REGION", "belong to no strategic region, e.g. [5]")

    def test_adjacency_railway_supply_problems(self):
        adj = ADJ.replace("3;4;sea;5;2;5;2;6;BUR_TEST_STRAIT", "3;77;sea;2;2;5;2;60;BUR_NO_RULE")
        build(self.base, adj=adj, rail="1 3 1 5 2\n1 4 1 2\n", supply="1 5\n")
        issues = map_issues(self.base)
        self.assertProblem(issues, "MAP_ADJACENCY", "province 77 does not exist")
        self.assertProblem(issues, "MAP_ADJACENCY", "must go through a sea province")
        self.assertProblem(issues, "MAP_ADJACENCY", "BUR_NO_RULE")
        self.assertProblem(issues, "MAP_ADJACENCY", "outside the map")
        self.assertProblem(issues, "MAP_RAILWAY", "province 5 is not a land province")
        self.assertProblem(issues, "MAP_RAILWAY", "count does not match")
        self.assertProblem(issues, "MAP_SUPPLY", "province 5 is not a land province")

    def test_numpy_and_pure_python_agree(self):
        build(self.base)
        path = self.base / "map/provinces.bmp"
        fast = bmp.colour_stats(path)
        saved = bmp._np
        bmp._np = None
        try:
            slow = bmp.colour_stats(path)
        finally:
            bmp._np = saved
        self.assertEqual(fast, slow)
        width, height, stats = slow
        self.assertEqual((width, height), (12, 8))
        self.assertEqual(stats[COLOURS[1]].pixels, 12)
        self.assertEqual((stats[COLOURS[2]].min_x, stats[COLOURS[2]].min_y), (3, 0))


if __name__ == "__main__":
    unittest.main()
