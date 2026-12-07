import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import FIXTURES, tree_hash, write
import validate
from burlib.project import load_config

# Every deliberate error in fixtures/broken, as (code, file). The test also fails if the validator
# reports a code that is not listed here, so false positives are caught as well as misses.
EXPECTED_BROKEN = {
    ("UNBALANCED_BRACE", "common/scripted_effects/BUR_unbalanced.txt"),
    ("ENCODING", "common/scripted_effects/BUR_bad_encoding.txt"),
    ("DUPLICATE_ID", "common/national_focus/BUR_tree_a.txt"),
    ("FOCUS_MISSING_REF", "common/national_focus/BUR_tree_a.txt"),
    ("FOCUS_OUT_OF_TREE", "common/national_focus/BUR_tree_a.txt"),
    ("FOCUS_CYCLE", "common/national_focus/BUR_tree_a.txt"),
    ("FOCUS_MUTEX_ASYMMETRIC", "common/national_focus/BUR_tree_a.txt"),
    ("FOCUS_EMPTY", "common/national_focus/BUR_tree_a.txt"),
    ("GFX_MISSING", "common/national_focus/BUR_tree_a.txt"),
    ("GFX_MISSING", "common/national_focus/BUR_tree_b.txt"),
    ("GFX_MISSING", "common/ideas/BUR_broken_ideas.txt"),
    ("GFX_TEXTURE_MISSING", "interface/BUR_broken.gfx"),
    ("GFX_TEXTURE_MISSING", "common/characters/BUR_BUL_characters.txt"),
    ("EVENT_NO_OPTION", "events/BUR_broken.txt"),
    ("EVENT_NAMESPACE", "events/BUR_broken.txt"),
    ("EVENT_MISSING", "events/BUR_broken.txt"),
    ("LOC_LITERAL", "events/BUR_broken.txt"),
    ("REF_UNDEFINED", "events/BUR_broken.txt"),
    ("REF_UNDEFINED", "common/characters/BUR_BUL_characters.txt"),
    ("PREFIX", "events/BUR_broken.txt"),
    ("PREFIX", "common/ideas/BUR_broken_ideas.txt"),
    ("LOC_NO_BOM", "localisation/english/BUR_broken_l_english.yml"),
    ("LOC_DUPLICATE", "localisation/english/BUR_broken_l_english.yml"),
    ("LOC_PLACEHOLDER", "localisation/english/BUR_broken_l_english.yml"),
    ("LOC_SCRIPTED_MISSING", "localisation/english/BUR_broken_l_english.yml"),
    ("LOC_MISSING", "localisation/english/BUR_broken_l_english.yml"),
    ("LOC_MISSING", "common/national_focus/BUR_tree_a.txt"),
    ("LOC_MISSING", "common/national_focus/BUR_tree_b.txt"),
    ("LOC_MISSING", "common/characters/BUR_BUL_characters.txt"),
    ("LOC_MISSING", "common/country_tags/BUR_country_tags.txt"),
    ("LOC_FILENAME", "localisation/english/BUR_wronglang_l_english.yml"),
    ("LOC_LANG_PARITY", ""),
    ("TAG_FILE_MISSING", "common/country_tags/BUR_country_tags.txt"),
    ("GUI_WINDOW_MISSING", "common/scripted_guis/BUR_broken_gui.txt"),
    ("REPLACE_PATH_UNREGISTERED", "descriptor.mod"),
    ("REPLACE_PATH_EMPTY", "descriptor.mod"),
    ("SPEC_TAG", "docs/design/world_1954.md"),
    ("SPEC_IDEOLOGY", "docs/design/world_1954.md"),
    ("SPEC_POPULARITY", "docs/design/world_1954.md"),
    ("SPEC_FIELD", "docs/design/world_1954.md"),
    ("SPEC_TABLE", "docs/design/world_1954.md"),
    # Engine rules (checks/engine.py), the six error classes of the owner's Stage 1 list.
    ("ON_STARTUP_SCOPE", "common/on_actions/BUR_on_actions.txt"),
    ("ON_ACTION_UNKNOWN", "common/on_actions/BUR_on_actions.txt"),
    ("RECRUIT_OUTSIDE_HISTORY", "common/scripted_effects/BUR_engine_rules.txt"),
    ("EQUIPMENT_TYPE", "common/scripted_effects/BUR_engine_rules.txt"),
    ("TAG_UNKNOWN", "common/scripted_effects/BUR_engine_rules.txt"),
    ("HISTORY_RECRUIT_LAST", "history/countries/BUL - Iron Rose.txt"),
    ("HISTORY_FILE_TAG", "history/countries/Iron Rose extra.txt"),
    ("GUI_ORIENTATION", "interface/BUR_engine_rules.gui"),
}


def found(report):
    return {(i.code, i.path) for i in report.issues if i.severity != "info"}


class FixtureTests(unittest.TestCase):
    def test_clean_fixture_is_clean(self):
        report = validate.run(FIXTURES / "clean", None, load_config())
        problems = [i.format() for i in report.issues if i.severity != "info"]
        self.assertEqual(problems, [])

    def test_broken_fixture_finds_every_planted_error(self):
        report = validate.run(FIXTURES / "broken", None, load_config())
        got = found(report)
        self.assertEqual(sorted(EXPECTED_BROKEN - got), [], "planted errors that were not found")
        self.assertEqual(sorted(got - EXPECTED_BROKEN), [], "issues reported that were not planted")

    def test_unbalanced_brace_points_near_the_problem(self):
        report = validate.run(FIXTURES / "broken", None, load_config(), only=["registers"])
        brace = [i for i in report.issues if i.code == "UNBALANCED_BRACE"]
        self.assertEqual(len(brace), 1)
        self.assertIn("before line 7", brace[0].message)

    def test_accepted_warnings_are_not_counted(self):
        cfg = load_config()
        cfg["accepted"] = [{"code": "LOC_PLACEHOLDER", "path": "localisation/*"}]
        report = validate.run(FIXTURES / "broken", None, cfg)
        self.assertNotIn("LOC_PLACEHOLDER", report.codes())
        self.assertTrue(any(i.accepted and i.code == "LOC_PLACEHOLDER" for i in report.issues))

    def test_cli_exit_codes(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(validate.main(["--mod", str(FIXTURES / "clean")]), 0)
            self.assertEqual(validate.main(["--mod", str(FIXTURES / "broken")]), 1)
            self.assertEqual(validate.main(["--mod", str(FIXTURES / "broken"), "--json"]), 1)
            self.assertEqual(validate.main(["--mod", str(FIXTURES / "clean"), "--vanilla", "/no/such/dir"]), 2)


class VanillaTests(unittest.TestCase):
    """A fake vanilla install: references resolve, replaced folders are ignored, overrides must be
    registered, and the vanilla files are never modified."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.vanilla = Path(self.tmp.name) / "vanilla_game"
        v = self.vanilla
        write(v, "common/country_tags/00_countries.txt", 'BUL = "countries/Bulgaria.txt"\n')
        write(v, "common/countries/Bulgaria.txt", "color = { 50 140 80 }\n")
        # The mod ships common/countries/Pirin.txt: pretend vanilla has one too (unregistered override)
        write(v, "common/countries/Pirin.txt", "color = { 1 2 3 }\n")
        # Replaced folder: a duplicate focus id here must be ignored
        write(v, "common/national_focus/generic.txt",
              "focus_tree = {\n\tid = generic_focus\n\tfocus = {\n\t\tid = BUR_test_first\n\t}\n}\n")
        # Not replaced: an idea with the same name as ours is a real duplicate
        write(v, "common/ideas/zz_vanilla.txt", "ideas = {\n\tcountry = {\n\t\tBUR_test_spirit = { }\n\t}\n}\n")
        write(v, "interface/goals.gfx", 'spriteTypes = {\n\tspriteType = {\n\t\tname = "GFX_goal_generic"\n'
                                       '\t\ttexturefile = "gfx/interface/goals/goal_generic.dds"\n\t}\n}\n')
        write(v, "localisation/english/countries_l_english.yml",
              'l_english:\n BUL:0 "Bulgaria"\n BUL_DEF:0 "Bulgaria"\n BUL_ADJ:0 "Bulgarian"\n', bom=True)
        self.mod = Path(self.tmp.name) / "mod"
        shutil.copytree(FIXTURES / "clean", self.mod)

    def tearDown(self):
        self.tmp.cleanup()

    def test_references_resolve_and_rules_apply(self):
        before = tree_hash(self.vanilla)
        report = validate.run(self.mod, self.vanilla, load_config())
        after = tree_hash(self.vanilla)
        self.assertEqual(before, after, "the validator modified the vanilla folder")

        got = found(report)
        self.assertIn(("OVERRIDE_UNREGISTERED", "common/countries/Pirin.txt"), got)
        self.assertIn(("DUPLICATE_ID", "common/ideas/BUR_test_ideas.txt"), got)
        # replaced folder: no duplicate for the vanilla focus
        self.assertNotIn(("DUPLICATE_ID", "common/national_focus/BUR_test_tree.txt"), got)
        # BUL resolves against vanilla, so nothing is left unresolved
        self.assertEqual(report.external, {})

    def test_vanilla_sprite_reference(self):
        write(self.mod, "interface/BUR_extra.gui",
              'guiTypes = {\n\tcontainerWindowType = {\n\t\tname = "BUR_extra"\n'
              '\t\ticonType = { name = "i" spriteType = "GFX_goal_generic" }\n'
              '\t\ticonType = { name = "j" spriteType = "GFX_goal_nonexistent" }\n\t}\n}\n')
        report = validate.run(self.mod, self.vanilla, load_config())
        missing = [i.message for i in report.issues if i.code == "GFX_MISSING"]
        self.assertEqual(len(missing), 1)
        self.assertIn("GFX_goal_nonexistent", missing[0])


if __name__ == "__main__":
    unittest.main()
