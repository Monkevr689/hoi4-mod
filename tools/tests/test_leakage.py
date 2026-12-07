"""Tests for tools/leakage_report.py on a small fake game folder and a small fake mod."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tests.helpers import tree_hash, write

import leakage_report
from burlib.project import Project


class LeakageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.mod, self.game = base / "mod", base / "game"
        write(self.mod, "descriptor.mod", 'name="t"\nreplace_path="common/national_focus"\n'
                                          'replace_path="common/technologies"\nreplace_path="map"\n')
        # Replaced, with our own files: no game file loads.
        write(self.game, "common/national_focus/germany.txt", "")
        write(self.mod, "common/national_focus/BUR_regency_tree.txt", "")
        # Replaced but empty: the game would find no technology at all.
        write(self.game, "common/technologies/infantry.txt", "")
        # Overridden by name: one of two game files.
        write(self.game, "history/countries/BUL - Bulgaria.txt", "capital = 48\n")
        write(self.game, "history/countries/GER - Germany.txt", "capital = 64\n")
        write(self.mod, "history/countries/BUL - Bulgaria.txt", "capital = 48\n")
        # A different name for the same tag does not stop the game's file from loading.
        write(self.mod, "history/countries/ROM - Iron Rose.txt", "")
        write(self.game, "history/countries/ROM - Romania.txt", "capital = 46\n")
        # Untouched: wholly vanilla.
        write(self.game, "history/units/GER_1936.txt", "")
        # interface: only *.gui directly in the folder count.
        write(self.game, "interface/topbar.gui", "")
        write(self.game, "interface/topbar.gfx", "")
        write(self.mod, "interface/BUR_ui.gui", "")
        # map/ is replaced, but replace_path does not cover its subfolders.
        write(self.game, "map/definition.csv", "")
        write(self.game, "map/terrain/colormap_water_0.dds", "")
        write(self.mod, "map/definition.csv", "")

    def tearDown(self):
        self.tmp.cleanup()

    def areas(self, vanilla=True):
        project = Project(self.mod, self.game if vanilla else None)
        return {a.folder: a for a in leakage_report.measure(project)}, project

    def test_statuses_with_the_game_files(self):
        areas, _p = self.areas()
        self.assertEqual(areas["common/national_focus"].status, "ours")
        self.assertEqual(areas["common/technologies"].status, "EMPTY")
        self.assertEqual(areas["history/units"].status, "vanilla")
        self.assertEqual(areas["history/states"].status, "absent")
        self.assertEqual(areas["interface"].status, "mixed")
        self.assertEqual(areas["interface"].loading, ["interface/topbar.gui"])   # not the .gfx
        self.assertEqual(areas["map"].loading, ["map/terrain/colormap_water_0.dds"])
        self.assertEqual(areas["map"].status, "mixed")

    def test_overriding_by_name_and_by_tag(self):
        areas, _p = self.areas()
        hc = areas["history/countries"]
        self.assertEqual(hc.shadowed, ["history/countries/BUL - Bulgaria.txt"])
        self.assertEqual(hc.loading, ["history/countries/GER - Germany.txt", "history/countries/ROM - Romania.txt"])
        self.assertEqual(hc.status, "mixed")

    def test_without_the_game_files_only_proven_facts(self):
        areas, project = self.areas(vanilla=False)
        self.assertEqual(areas["common/national_focus"].status, "ours")
        self.assertEqual(areas["common/technologies"].status, "EMPTY")
        self.assertEqual(areas["history/units"].status, "vanilla?")
        self.assertEqual(areas["history/countries"].status, "mixed?")
        text = leakage_report.render(list(areas.values()), project, 25)
        self.assertIn("the game's files were not readable", text)
        self.assertIn("`history/units`: **every game file loads**", text)
        self.assertIn("`common/national_focus`: **no game file loads**", text)

    def test_the_report_lists_what_still_loads_and_never_writes_to_the_game(self):
        before = tree_hash(self.game)
        out = Path(self.tmp.name) / "LEAKAGE.md"
        with redirect_stdout(io.StringIO()) as buf:
            code = leakage_report.main(["--vanilla", str(self.game), "--mod", str(self.mod), "--out", str(out)])
        self.assertEqual(code, 0)
        self.assertEqual(tree_hash(self.game), before)
        text = out.read_text(encoding="utf-8")
        self.assertEqual(text, buf.getvalue())
        self.assertIn("| `history/units` | vanilla | 1 | 1 | 0 | 0 | no |", text)
        self.assertIn("- `history/countries/GER - Germany.txt`", text)

    def test_only_paths_in_use_are_registered(self):
        write(self.mod, "docs/REPLACED_PATHS.md", "# Replaced paths\n\n## In use\n\n| Path | Why |\n|---|---|\n"
                                                  "| `common/national_focus` | ours |\n\n## Planned\n\n"
                                                  "| Path | Why |\n|---|---|\n| `history/states` | later |\n")
        registers = Project(self.mod, None).doc_registers()
        self.assertIn("common/national_focus", registers["replace_path"])
        self.assertNotIn("history/states", registers["replace_path"])

    def test_an_unreadable_game_folder_is_an_error(self):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            code = leakage_report.main(["--vanilla", str(Path(self.tmp.name) / "nowhere"), "--mod", str(self.mod)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
