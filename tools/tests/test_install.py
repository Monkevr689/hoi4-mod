"""Tests for tools/install.py and tools/errorlog.py (the Stage 1 tools for the owner's computer)."""

import tempfile
import unittest
from pathlib import Path

from tests.helpers import TOOLS, write  # noqa: F401  (puts tools/ on sys.path)
import errorlog
import install

DESCRIPTOR = 'version="0.2.1"\nname="Iron Rose"\nsupported_version="1.*"\n'


def make_build(base: Path) -> Path:
    build = base / "dist" / "iron_rose"
    write(build, "descriptor.mod", DESCRIPTOR)
    write(build, "events/BUR_prologue.txt", "add_namespace = BUR_prologue\n")
    return build


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.build = make_build(self.base)
        self.user = self.base / "Paradox Interactive" / "Hearts of Iron IV"
        self.user.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def run_install(self, **kw):
        lines = []
        rc = install.install(self.user, self.build, out=lines.append, **kw)
        return rc, "\n".join(lines)

    def test_installs_build_marker_and_launcher(self):
        rc, _ = self.run_install(commit="abc1234")
        self.assertEqual(rc, 0)
        target = self.user / "mod" / "iron_rose"
        self.assertTrue((target / "events/BUR_prologue.txt").is_file())
        self.assertIn("commit=abc1234", (target / install.MARKER).read_text())
        launcher = (self.user / "mod" / "iron_rose.mod").read_text()
        self.assertIn('name="Iron Rose"', launcher)
        self.assertIn(f'path="{target.resolve().as_posix()}"', launcher)
        self.assertEqual(launcher.count("path="), 1)

    def test_reinstall_replaces_own_install(self):
        self.assertEqual(self.run_install()[0], 0)
        stale = self.user / "mod" / "iron_rose" / "events" / "old.txt"
        stale.write_text("x")
        self.assertEqual(self.run_install()[0], 0)
        self.assertFalse(stale.exists())

    def test_dry_run_changes_nothing(self):
        rc, text = self.run_install(dry_run=True)
        self.assertEqual(rc, 0)
        self.assertIn("dry run", text)
        self.assertFalse((self.user / "mod").exists())

    def test_refuses_game_folder(self):
        game = self.base / "steamapps" / "common" / "Hearts of Iron IV"
        game.mkdir(parents=True)
        lines = []
        self.assertEqual(install.install(game, self.build, out=lines.append), 2)
        self.assertIn("game install", "\n".join(lines))
        self.assertFalse((game / "mod").exists())
        other = self.base / "elsewhere"
        write(other, "hoi4.exe", "")
        self.assertEqual(install.install(other, self.build, out=lines.append), 2)

    def test_refuses_folder_it_did_not_install(self):
        foreign = self.user / "mod" / "iron_rose"
        write(foreign, "descriptor.mod", 'name="Someone Else"\n')
        rc, text = self.run_install()
        self.assertEqual(rc, 2)
        self.assertIn("not installed by this tool", text)
        self.assertEqual((foreign / "descriptor.mod").read_text(), 'name="Someone Else"\n')

    def test_refuses_launcher_of_another_mod(self):
        write(self.user, "mod/iron_rose.mod", 'name="Another Mod"\npath="mod/x"\n')
        rc, text = self.run_install()
        self.assertEqual(rc, 2)
        self.assertIn("another mod", text)

    def test_refuses_build_that_is_not_ours(self):
        write(self.build, "descriptor.mod", 'name="Not Iron Rose"\n')
        self.assertEqual(self.run_install()[0], 2)


SAMPLE = """\
[19:03:38][no_game_date][persistent.cpp:48]: Error: "Unexpected token: foo, near line: 3" in file: "common/ideas/BUR_spirits.txt" near line: 3
[19:03:38][no_game_date][persistent.cpp:48]: Error: "Unexpected token: foo, near line: 3" in file: "common/ideas/BUR_spirits.txt" near line: 3
[19:03:40][no_game_date][localization.cpp:112]: Missing localization key BUR_regency.4.t
[19:03:41][no_game_date][triggerimplementation.cpp:200]: Invalid ideology fascism in file: history/countries/GER - Germany.txt line: 12
[19:03:41][no_game_date][triggerimplementation.cpp:200]: Invalid ideology fascism in file: history/countries/ITA - Italy.txt line: 15
[19:03:42][no_game_date][gfx.cpp:7]: Texture C:/Users/someone/Documents/Paradox Interactive/Hearts of Iron IV/mod/iron_rose/gfx/interface/BUR_topbar.dds not found
[19:03:43][1954.1.1.12][audio.cpp:50]: Failed to load sound bank
"""


class ErrorLogTests(unittest.TestCase):
    def setUp(self):
        ours = {"common/ideas/bur_spirits.txt", "gfx/interface/bur_topbar.dds"}
        self.groups = errorlog.classify(SAMPLE.splitlines(), ours)

    def test_our_files_grouped_and_counted(self):
        ours = self.groups["ours"]
        self.assertIn("common/ideas/BUR_spirits.txt", ours)
        self.assertEqual(sum(ours["common/ideas/BUR_spirits.txt"].values()), 2)
        self.assertEqual(len(ours["common/ideas/BUR_spirits.txt"]), 1, "repeats must collapse")
        self.assertIn("gfx/interface/BUR_topbar.dds", ours)

    def test_our_ids_without_a_file_are_ours(self):
        self.assertIn("(no file; names one of our IDs)", self.groups["ours"])

    def test_vanilla_lines_grouped_by_pattern(self):
        vanilla = self.groups["vanilla"]
        self.assertEqual(len(vanilla), 2, vanilla)
        self.assertEqual(sum(vanilla.values()), 2)

    def test_engine_lines_have_no_file(self):
        self.assertEqual(list(self.groups["other"]), ["[audio.cpp:50] Failed to load sound bank"])

    def test_report_lists_every_group(self):
        text = errorlog.report(self.groups, "error.log")
        self.assertIn("ours: 4 line(s) in 3 file(s)", text)
        self.assertIn("### common/ideas/BUR_spirits.txt", text)
        self.assertIn("(2×)", text)
        self.assertIn("## No file named", text)

    def test_paths_are_made_relative(self):
        self.assertEqual(errorlog.relative_game_path(
            "C:\\Program Files (x86)\\Steam\\steamapps\\common\\Hearts of Iron IV\\history\\states\\1-France.txt"),
            "history/states/1-France.txt")

    def test_main_keeps_copy_outside_git(self):
        with tempfile.TemporaryDirectory() as tmp:
            mod = Path(tmp) / "mod"
            write(mod, "common/ideas/BUR_spirits.txt", "x")
            log = write(Path(tmp), "logs/error.log", SAMPLE)
            self.assertEqual(errorlog.main(["--log", str(log), "--mod", str(mod)]), 0)
            kept = list((mod / "backups" / "logs").iterdir())
            self.assertEqual(len([k for k in kept if k.suffix == ".log"]), 1)
            self.assertEqual(len([k for k in kept if k.suffix == ".md"]), 1)


if __name__ == "__main__":
    unittest.main()
