import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import FIXTURES, TOOLS, write
import validate
from burlib import worldspec
from burlib.project import load_config

REPO = TOOLS.parent

HEADER = ("| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |\n"
          "|---|---|---|---|---|---|---|---|---|---|\n")


def world_issues(root):
    report = validate.run(root, None, load_config(), only=["world"], map_mode="off")
    return [i for i in report.issues if i.path == worldspec.SPEC_PATH]


class PopularityTests(unittest.TestCase):
    def test_parses_entries(self):
        values, problems = worldspec.parse_popularity("agrarian 29, royalist 12, marxist 59")
        self.assertEqual(values, {"agrarian": 29, "royalist": 12, "marxist": 59})
        self.assertEqual(problems, [])

    def test_reports_malformed_and_repeated_entries(self):
        values, problems = worldspec.parse_popularity("liberal 50, liberal 10, socdem, , marxist 40")
        self.assertEqual(values, {"liberal": 50, "marxist": 40})
        self.assertEqual(len(problems), 3)


class ReaderTests(unittest.TestCase):
    def test_reads_ideologies_and_only_their_sub_ideologies(self):
        ids = worldspec.read_ideologies(FIXTURES / "clean")
        self.assertEqual(ids["royalist"], ["partyless_regime", "tsarist_autocracy"])
        self.assertEqual(ids["marxist"], ["stalinism"])
        self.assertNotIn("not_an_ideology", ids)

    def test_registered_tags_come_from_section_two_only(self):
        tags = worldspec.read_registered_tags(FIXTURES / "clean")
        self.assertEqual(tags, {"BUL", "SOV", "PIR"})


class WorldCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(FIXTURES / "clean" / "docs", self.tmp / "docs")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def spec(self, rows):
        write(self.tmp, worldspec.SPEC_PATH, "# World\n\n### Test\n\n" + HEADER + rows)

    def messages(self):
        return [(i.code, i.message) for i in world_issues(self.tmp)]

    def test_bulgarian_sub_ideology_on_a_foreign_tag(self):
        self.spec("| ALB | vanilla | Albania | Enver Hoxha | royalist | tsarist_autocracy | royalist 100 | no | none | |\n")
        self.assertEqual([c for c, _ in self.messages()], ["SPEC_IDEOLOGY"])
        self.assertIn("never given to a foreign leader", self.messages()[0][1])

    def test_ruling_ideology_needs_popularity(self):
        self.spec("| BUL | vanilla | Bulgaria | Boris III | royalist | partyless_regime | liberal 100 | yes | none | |\n")
        self.assertEqual(self.messages(),
                         [("SPEC_POPULARITY", "BUL: the ruling ideology 'royalist' has no popularity")])

    def test_unknown_keys(self):
        self.spec("| BUL | vanilla | Bulgaria | Boris III | monarchist | divine_right | monarchist 100 | yes | none | |\n")
        codes = [c for c, _ in self.messages()]
        self.assertEqual(codes.count("SPEC_IDEOLOGY"), 3)  # ruling, sub-ideology, popularity key

    def test_bloc_members_need_exactly_one_leader(self):
        self.spec("| ROM | vanilla | Romania | Gheorghiu-Dej | marxist | stalinism | marxist 100 | no | Soviet bloc | |\n"
                  "| USA | vanilla | United States | Eisenhower | liberal | classical_liberalism | liberal 100 | yes | NATO leader | |\n"
                  "| ENG | vanilla | United Kingdom | Churchill | liberal | classical_liberalism | liberal 100 | yes | NATO leader | |\n")
        messages = [m for c, m in self.messages() if c == "SPEC_FIELD"]
        self.assertEqual(len(messages), 2)
        self.assertTrue(any("Soviet bloc has members but no leader" in m for m in messages))
        self.assertTrue(any("NATO already has a leader (USA)" in m for m in messages))

    def test_missing_ideology_document(self):
        (self.tmp / worldspec.IDEOLOGY_PATH).unlink()
        self.spec("| BUL | vanilla | Bulgaria | Boris III | royalist | partyless_regime | royalist 100 | yes | none | |\n")
        self.assertEqual([c for c, _ in self.messages()], ["SPEC_SOURCE"])

    def test_no_spec_no_issues(self):
        self.assertEqual(self.messages(), [])

    def test_the_project_spec_is_valid(self):
        if not (REPO / worldspec.SPEC_PATH).is_file():
            self.skipTest("no world spec in this checkout")
        self.assertEqual([i.format() for i in world_issues(REPO)], [])
        self.assertGreater(len(worldspec.read_spec(REPO).rows), 50)


if __name__ == "__main__":
    unittest.main()


class GeneratorTests(unittest.TestCase):
    def test_repository_files_are_up_to_date(self):
        import gen_world
        stale = gen_world.out_of_date(REPO, gen_world.build(REPO))
        self.assertEqual(stale, [], "run python3 tools/gen_world.py")

    def test_every_country_block_is_guarded_and_bulgaria_is_skipped(self):
        import gen_world
        files = gen_world.build(REPO)
        effects = files[gen_world.EFFECTS]
        self.assertNotIn("\t\tBUL = {", effects)
        blocks = effects.count("set_country_flag = BUR_world_1954_set")
        guards = effects.count("limit = { country_exists = ")
        self.assertGreater(blocks, 0)
        self.assertGreaterEqual(guards, blocks)

    def test_names_outside_the_game_fonts_lose_their_diacritics(self):
        import gen_world
        self.assertEqual(gen_world.display("Hồ Chí Minh"), "Ho Chi Minh")
        self.assertEqual(gen_world.display("Józef Cyrankiewicz"), "Józef Cyrankiewicz")
