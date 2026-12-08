"""Stage 5 of "MAKE IT REAL": 3 × 3 icon sheets, the art_raw/ batch, the asset register and the credits."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.helpers import TOOLS, write

try:
    import numpy as np
    from PIL import Image, ImageDraw

    import art_prompts
    import asset_register
    import gen_art
    import import_art
except ImportError:  # pragma: no cover
    import_art = None
NEEDS_PIL = unittest.skipIf(import_art is None, "Pillow and numpy are not installed")

REPO = TOOLS.parent
COLOURS = [(200, 40, 40), (40, 200, 40), (40, 40, 200), (200, 200, 40), (200, 40, 200), (40, 200, 200),
           (230, 140, 40), (140, 230, 40), (140, 40, 230)]


def make_sheet(path: Path, cells: int = 9, ring: bool = True) -> None:
    """A 3 × 3 sheet like a generator makes: icons of different colours on black, uneven gaps; each icon
    is a disc with a black hole in the middle, as dark as the background (it must survive the cut)."""
    img = Image.new("RGB", (1024, 1024), (2, 2, 2))
    d = ImageDraw.Draw(img)
    for i in range(cells):
        cx, cy = 170 + (i % 3) * 340 + (i % 2) * 12, 170 + (i // 3) * 340 - (i % 3) * 9
        d.ellipse((cx - 110, cy - 110, cx + 110, cy + 110), fill=COLOURS[i])
        if ring:
            d.ellipse((cx - 40, cy - 40, cx + 40, cy + 40), fill=(3, 3, 3))
    img.save(path)


@NEEDS_PIL
class SheetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raw = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def raw_folder(self):
        """Every drop-in lookup reads the test's folder instead of art_raw/."""
        real = import_art.drop_in
        return mock.patch.object(import_art, "drop_in", lambda asset, raw=None: real(asset, self.raw))

    def test_every_ideology_icon_is_on_one_sheet(self):
        names = [n for stem in import_art.DROP_SHEETS for n in import_art.DROP_SHEETS[stem]]
        icons = [r.name for r in art_prompts.register_rows() if r.kind == "Ideology icon"]
        self.assertEqual(sorted(names), sorted(icons))
        self.assertTrue(all(len(v) <= 9 for v in import_art.DROP_SHEETS.values()))

    def test_cells_are_read_in_order_and_dark_detail_survives(self):
        make_sheet(self.raw / "sheet.png")
        for i in range(9):
            icon = np.asarray(import_art.from_sheet(self.raw / "sheet.png", i, (64, 64)))
            self.assertEqual(icon.shape, (64, 64, 4))
            self.assertEqual(icon[0, 0, 3], 0, "the black around the icon is transparent")
            self.assertEqual(icon[32, 32, 3], 255, f"cell {i + 1}: the black hole inside the disc is kept")
            opaque = icon[icon[..., 3] == 255][:, :3].astype(int)
            rim = opaque[opaque.sum(axis=1) > 150]
            self.assertLess(np.abs(rim.mean(axis=0) - COLOURS[i]).max(), 25, f"cell {i + 1} has the wrong icon")

    def test_a_half_empty_sheet_still_cuts_the_icons_it_has(self):
        make_sheet(self.raw / "sheet.png", cells=5)
        for i in range(5):
            icon = np.asarray(import_art.from_sheet(self.raw / "sheet.png", i, (32, 32)))
            self.assertEqual(icon[16, 16, 3], 255, i)

    def test_a_sheet_in_art_raw_makes_its_icons_final(self):
        make_sheet(self.raw / "BUR_sheet_ideology_icons_2.png", cells=5)
        with self.raw_folder():
            rows = {e[0]: e for e in gen_art.entries()}
        junta, royalist = rows["BUR_junta icon"], rows["BUR_royalist icon"]
        self.assertEqual(junta[4], "final")
        self.assertIn("BUR_sheet_ideology_icons_2.png, cell 1", junta[5])
        self.assertEqual(junta[6]().size, (32, 32))
        self.assertEqual(royalist[4], "placeholder", "sheet 1 was not uploaded")

    def test_a_single_picture_wins_over_its_sheet(self):
        make_sheet(self.raw / "BUR_sheet_ideology_icons_2.png", cells=5)
        icon = Image.new("RGB", (512, 512), (0, 0, 0))
        icon.paste((250, 250, 250), (100, 100, 400, 400))
        icon.save(self.raw / "BUR_junta_icon.png")
        with self.raw_folder():
            rows = {e[0]: e for e in gen_art.entries()}
        self.assertIn("art_raw/BUR_junta_icon.png", rows["BUR_junta icon"][5])
        self.assertIn("cell 2", rows["BUR_natcon icon"][5])

    def test_the_prompt_file_has_one_prompt_per_sheet(self):
        text = (REPO / art_prompts.OUT).read_text(encoding="utf-8")
        for stem, names in import_art.DROP_SHEETS.items():
            self.assertIn(f"### Sheet: {stem}\n", text)
            block = text.split(f"### Sheet: {stem}\n", 1)[1].split("\n### ", 1)[0]
            self.assertIn(f"`art_raw/{stem}.png`", block)
            self.assertIn("Hearts of Iron IV mod", block)
            self.assertIn("**FICTIONAL**", block)
            self.assertEqual(block.count("```text"), 1)
            for n in names:
                self.assertIn(f"**{n}**", block)
            self.assertNotIn(f"### {names[0]}\n", text, "a sheet icon has no single prompt of its own")


@NEEDS_PIL
class RawFolderTests(unittest.TestCase):
    def test_each_file_is_named_for_what_it_is(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp)
            for name in ("BUR_sheet_ideology_icons_1.png", "BUR_evt_press.jpg", "holiday.png", "notes.txt",
                         "README.md"):
                (raw / name).write_bytes(b"x")
            rows = [art_prompts.Row("BUR_evt_press", "Event picture", "210 × 176", "gfx/x.dds")]
            out = import_art.classify_raw(rows, raw)
        self.assertTrue(out["BUR_sheet_ideology_icons_1.png"].startswith("3 × 3 sheet: 9 icons"))
        self.assertTrue(out["BUR_evt_press.jpg"].startswith("drop-in for BUR_evt_press"))
        self.assertTrue(out["holiday.png"].startswith("MATCHES NOTHING"))
        self.assertIn("not an image", out["notes.txt"])
        self.assertNotIn("README.md", out)

    def test_the_repository_folder_has_no_stray_file(self):
        out = import_art.classify_raw(art_prompts.register_rows())
        self.assertEqual([f for f, what in out.items() if what.startswith("MATCHES NOTHING")], [])

    def test_photos_have_a_licence_in_the_readme(self):
        readme = (REPO / "art_raw/README.md").read_text(encoding="utf-8")
        for name, (f, _box) in import_art.PHOTOS.items():
            line = next((ln for ln in readme.splitlines() if f"`{f}`" in ln), "")
            self.assertIn("licence", line.lower(), f"{f}: no licence named in art_raw/README.md")


@NEEDS_PIL
class RegisterTests(unittest.TestCase):
    def test_the_register_and_credits_are_up_to_date_and_clean(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            status = asset_register.main(["--check"])
        self.assertEqual(status, 0, out.getvalue())

    def test_every_group_is_present(self):
        text = (REPO / asset_register.OUT).read_text(encoding="utf-8")
        for heading in ("## Temporary", "## Final: the owner's art", "## Final: original procedural art",
                        "## Vanilla", "## Missing"):
            self.assertIn(heading + "\n", text)
        self.assertIn("`GFX_select_date_1936`", text)
        self.assertIn("| `gfx/interface/superevents/BUR_super_civil_war.dds` | 900 × 420 | DDS 32-bit", text)

    def test_problems_are_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            mod = Path(tmp)
            write(mod, "descriptor.mod", 'name="t"\n')
            reg = ("# A\n\n## Register\n\n| Asset | Kind | Size | Path | Status | Phase | Notes |\n"
                   "|---|---|---|---|---|---|---|\n"
                   "| a | Event picture | 10 × 10 | `gfx/a.dds` | placeholder | 1 | Provisional (gen_art.py) |\n"
                   "| b | Event picture | 10 × 10 | `gfx/b.dds` | final | 1 | Owner's art: art_raw/b.png |\n"
                   "| c | Event picture | 10 × 10 | `gfx/c.dds` | final | 1 | found on the internet |\n")
            write(mod, "docs/ASSETS.md", reg)
            (mod / "gfx").mkdir()
            Image.new("RGBA", (12, 10)).save(mod / "gfx/a.png")
            Image.new("RGBA", (10, 10)).save(mod / "gfx/b.png")
            for name, size in (("a", (12, 10)), ("c", (10, 10)), ("stray", (4, 4))):
                Image.new("RGBA", size).save(mod / f"gfx/{name}.dds")
            _t, _f, _v, _n, _m, problems, _h = asset_register.collect(mod, None)
        codes = sorted(p.split()[0] + " " + p.split()[1] for p in problems)
        self.assertIn("SIZE gfx/a.dds:", codes)
        self.assertIn("LICENCE gfx/c.dds:", codes)
        self.assertIn("NO_FILE gfx/b.dds:", codes)
        self.assertIn("UNREGISTERED gfx/stray.dds:", codes)

    def test_credits_name_no_unlicensed_photo_and_no_private_detail(self):
        text = (REPO / asset_register.CREDITS).read_text(encoding="utf-8")
        self.assertIn("Paradox Interactive", text)
        for word in ("@", "Users\\", "Documents\\"):
            self.assertNotIn(word, text)
        for photo in ("MiG", "Shipka", "Nevsky"):
            self.assertNotIn(photo, text, "photos without a known licence are never credited as used")


if __name__ == "__main__":
    unittest.main()
