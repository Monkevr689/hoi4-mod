import hashlib
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

from tests.helpers import FIXTURES, write
import gen_placeholders
import map_backup
import package
import validate
from burlib import assets, images
from burlib.project import load_config

ASSETS_MD = """# Asset Register

## Standard sizes

| Kind | Size (px) | Format | Path pattern |
|---|---|---|---|
| Flag, large | 82 × 52 | TGA 32-bit | `gfx/flags/<TAG>_<ideology>.tga` |

## Register

| Asset | Kind | Size | Path | Status | Phase | Notes |
|---|---|---|---|---|---|---|
| BUL_royalist | Flag, large | 82 × 52 | `gfx/flags/BUL_BUR_royalist.tga` | needed | 1 | |
| BUL_royalist small | Flag, small | 10 × 7 | `gfx/flags/small/BUL_BUR_royalist.tga` | needed | 1 | |
| Boris III | Leader portrait | 156 × 210 | `gfx/leaders/BUL/BUR_boris_iii.dds` | placeholder | 1 | |
| Thumbnail | Mod thumbnail | 64 × 64 | `thumbnail.png` | needed | 1 | |
| Final art | Event picture | 210 × 176 | `gfx/event_pictures/BUR/BUR_final.dds` | final | 1 | |
"""


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


class ImageTests(unittest.TestCase):
    def test_writers_and_size_reader(self):
        with tempfile.TemporaryDirectory() as tmp:
            for ext in (".tga", ".dds", ".png"):
                p = Path(tmp) / f"x{ext}"
                images.WRITERS[ext](p, images.draw_placeholder(37, 21, "x"))
                self.assertEqual(images.image_size(p), (37, 21), ext)

    def test_placeholders_are_marked(self):
        big = images.draw_placeholder(156, 210, "BUR_boris_iii")
        self.assertEqual(big.px[0][0], images.MAGENTA)
        self.assertEqual(big.px[209][155], images.MAGENTA)
        inner = [px for row in big.px[3:-3] for px in row[3:-3]]
        self.assertIn(images.MAGENTA, inner, "PLACEHOLDER text missing")
        self.assertIn(images.WHITE, inner, "asset label missing")
        tiny = images.draw_placeholder(10, 7)
        self.assertEqual(tiny.px[2][2], images.MAGENTA, "small flags get a magenta corner block")


class PlaceholderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.mod = Path(self.tmp.name) / "mod"
        write(self.mod, "docs/ASSETS.md", ASSETS_MD)
        self.final = self.mod / "gfx/event_pictures/BUR/BUR_final.dds"
        self.final.parent.mkdir(parents=True)
        images.write_dds(self.final, images.Canvas(210, 176, fill=(200, 180, 120, 255)))  # "real" art
        self.log = []

    def tearDown(self):
        self.tmp.cleanup()

    def test_generate_marks_and_respects_final(self):
        final_hash = sha(self.final)
        n = gen_placeholders.generate(self.mod, out=self.log.append)
        self.assertEqual(n, 4)
        self.assertEqual(images.image_size(self.mod / "gfx/flags/BUL_BUR_royalist.tga"), (82, 52))
        self.assertEqual(images.image_size(self.mod / "gfx/flags/small/BUL_BUR_royalist.tga"), (10, 7))
        self.assertEqual(images.image_size(self.mod / "gfx/leaders/BUL/BUR_boris_iii.dds"), (156, 210))
        self.assertEqual(images.image_size(self.mod / "thumbnail.png"), (64, 64))
        self.assertEqual(sha(self.final), final_hash, "final art was touched")
        statuses = {r.name: r.status for r in assets.read_register(self.mod)}
        self.assertEqual(statuses["BUL_royalist"], "placeholder")
        self.assertEqual(statuses["Final art"], "final")
        # second run: nothing to do; --regenerate redraws placeholders only
        self.assertEqual(gen_placeholders.generate(self.mod, out=self.log.append), 0)
        self.assertEqual(gen_placeholders.generate(self.mod, regenerate=True, out=self.log.append), 4)
        self.assertEqual(sha(self.final), final_hash)

    def test_dry_run_writes_nothing(self):
        gen_placeholders.generate(self.mod, dry_run=True, out=self.log.append)
        self.assertFalse((self.mod / "gfx/flags").exists())
        self.assertIn("needed", (self.mod / "docs/ASSETS.md").read_text(encoding="utf-8"))

    def test_asset_check(self):
        gen_placeholders.generate(self.mod, out=self.log.append)
        cfg = load_config()
        report = validate.run(self.mod, None, cfg, only=["assets"])
        self.assertEqual(report.codes(), [])
        write(self.mod, "gfx/interface/stray.dds", raw=b"x")
        text = (self.mod / "docs/ASSETS.md").read_text(encoding="utf-8").replace("156 × 210", "150 × 200")
        (self.mod / "docs/ASSETS.md").write_text(text, encoding="utf-8")
        report = validate.run(self.mod, None, cfg, only=["assets"])
        self.assertIn("ASSET_SIZE", report.codes())
        self.assertIn("ASSET_UNREGISTERED", report.codes())


class PackageTests(unittest.TestCase):
    def test_build_contains_only_game_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            mod = Path(tmp) / "mod"
            shutil.copytree(FIXTURES / "clean", mod)
            write(mod, "README.md", "readme")
            write(mod, "CLAUDE.md", "rules")
            write(mod, "tools/validate.py", "print()")
            write(mod, "backups/map/x/MANIFEST.json", "{}")
            write(mod, "common/notes.md", "not for the game")
            dist = Path(tmp) / "dist"
            log = []
            self.assertEqual(package.build(mod, dist, out=log.append), 0, log)
            built = {p.relative_to(dist / "iron_rose").as_posix()
                     for p in (dist / "iron_rose").rglob("*") if p.is_file()}
            self.assertIn("descriptor.mod", built)
            self.assertIn("events/BUR_test.txt", built)
            self.assertIn("localisation/english/BUR_test_l_english.yml", built)
            for unwanted in ("README.md", "CLAUDE.md", "tools/validate.py", "common/notes.md",
                             "docs/FILE_STRUCTURE.md", "backups/map/x/MANIFEST.json"):
                self.assertNotIn(unwanted, built)
            launcher = (dist / "iron_rose.mod").read_text(encoding="utf-8")
            self.assertIn('path="mod/iron_rose"', launcher)
            with zipfile.ZipFile(dist / "iron_rose-0.0.1.zip") as z:
                self.assertIn("iron_rose/descriptor.mod", z.namelist())

    def test_refuses_on_validator_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = []
            self.assertEqual(package.build(FIXTURES / "broken", Path(tmp) / "dist", out=log.append), 1)
            self.assertFalse((Path(tmp) / "dist").exists())


class MapBackupTests(unittest.TestCase):
    def test_backup_verify_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            mod = Path(tmp) / "mod"
            write(mod, "descriptor.mod", 'name="x"\n')
            state = write(mod, "history/states/1-Test.txt", "state = { id = 1 }\n")
            write(mod, "map/definition.csv", "0;0;0;0;land;false;unknown;0\n")
            log = []
            dest = map_backup.backup(mod, "before test", out=log.append)
            self.assertTrue((dest / "MANIFEST.json").exists())
            self.assertIn(dest.name, map_backup.list_backups(mod, out=log.append))

            state.write_text("state = { id = 2 }\n", encoding="utf-8")
            write(mod, "map/extra.txt", "new")
            diff = map_backup.verify(mod, dest.name, out=log.append)
            self.assertEqual(diff["changed"], ["history/states/1-Test.txt"])
            self.assertEqual(diff["added"], ["map/extra.txt"])

            self.assertEqual(map_backup.restore(mod, dest.name, yes=False, out=log.append), 1)
            self.assertEqual(map_backup.restore(mod, dest.name, yes=True, out=log.append), 0)
            self.assertEqual(state.read_text(encoding="utf-8"), "state = { id = 1 }\n")
            self.assertFalse((mod / "map/extra.txt").exists())
            self.assertEqual(len(map_backup.list_backups(mod, out=log.append)), 2, "auto backup before restore")

    def test_refuses_foreign_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "map/definition.csv", "x")
            with self.assertRaises(SystemExit):
                map_backup.backup(tmp, out=lambda *_: None)


if __name__ == "__main__":
    unittest.main()
