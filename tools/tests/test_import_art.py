"""Tests for tools/import_art.py (cutting the owner's icon sheets) and the sprites made from them."""

import re
import unittest

import numpy as np

from tests.helpers import TOOLS

try:
    import gen_gui
    import import_art
except ImportError:  # pragma: no cover
    import_art = gen_gui = None
NEEDS_PIL = unittest.skipIf(import_art is None, "Pillow and numpy are not installed")

REPO = TOOLS.parent


@NEEDS_PIL
class CutOutTests(unittest.TestCase):
    def test_dark_parts_inside_an_icon_are_kept(self):
        rgb = np.zeros((60, 60, 3), np.uint8)
        rgb[10:50, 10:50] = 200          # a bright ring...
        rgb[18:42, 18:42] = 8            # ...around a dark centre as dark as the background
        img = import_art.cut_out(rgb)
        a = np.asarray(img)[..., 3]
        self.assertEqual(img.size, (40, 40), "the background around the ring is trimmed")
        self.assertEqual(a[20, 20], 255, "the dark centre is enclosed, so it stays opaque")
        self.assertEqual(a[2, 20], 255, "the ring itself stays opaque")

    def test_background_connected_to_the_edge_is_removed(self):
        rgb = np.zeros((60, 60, 3), np.uint8)
        rgb[20:40, 20:40] = 180
        rgb[20:40, 3:20] = 3             # the sheet's black, touching the edge of the cell
        img = import_art.cut_out(rgb)
        self.assertEqual(img.size, (20, 20))

    def test_dim_smoke_stays_as_haze(self):
        rgb = np.zeros((60, 60, 3), np.uint8)
        rgb[20:40, 20:40] = 180
        rgb[20:40, 12:20] = 12           # dim smoke beside the icon, connected to the background
        a = np.asarray(import_art.cut_out(rgb))[..., 3]
        self.assertEqual(a.shape, (20, 28))
        self.assertTrue(0 < a[10, 2] < 255, "smoke is semi-transparent, neither cut nor solid")

    def test_over_black_the_cut_out_looks_like_the_sheet(self):
        rgb = np.zeros((40, 40, 3), np.uint8)
        rgb[10:30, 10:30] = (120, 60, 30)
        rgb[9, 10:30] = (14, 7, 3)       # a soft edge
        rgb[30, 10:30] = (9, 9, 9)
        a = np.asarray(import_art.cut_out(rgb)).astype(np.float32)
        over_black = a[..., :3] * a[..., 3:] / 255
        self.assertEqual(a.shape[:2], (22, 20))
        diff = np.abs(over_black - rgb[9:31, 10:30])
        self.assertLessEqual(diff.max(), 1.5, "no halo and no darkening against the original")

    def test_fit_gives_the_exact_size(self):
        from PIL import Image
        out = import_art.fit(Image.new("RGBA", (300, 120), (200, 0, 0, 255)), (95, 85))
        self.assertEqual(out.size, (95, 85))
        self.assertEqual(out.mode, "RGBA")
        self.assertEqual(out.getpixel((0, 0))[3], 0)


@NEEDS_PIL
class SheetTests(unittest.TestCase):
    def test_every_sheet_cuts_into_the_listed_icons(self):
        for kind, sheet in import_art.SHEETS.items():
            boxes = import_art.cells(kind)
            self.assertEqual(len(boxes), len(sheet.names), kind)
            for name, (x0, y0, x1, y1) in boxes.items():
                self.assertGreater(x1 - x0, 100, f"{kind}:{name} is too narrow")
                self.assertGreater(y1 - y0, 100, f"{kind}:{name} is too short")
        self.assertEqual(len(import_art.banner_boxes()), len(import_art.BANNERS))

    def test_names_are_unique(self):
        for kind, sheet in import_art.SHEETS.items():
            self.assertEqual(len(set(sheet.names)), len(sheet.names), kind)

    def test_every_assignment_names_a_real_icon(self):
        tables = (import_art.FOCUSES, import_art.SPIRITS, import_art.TECHNOLOGIES)
        for table in tables:
            for target, key in table.items():
                import_art._parse_key(key)      # raises on a bad key
        for key, collage in import_art.SUPEREVENT_ART.items():
            self.assertIn(collage, import_art.BANNERS)

    def test_nothing_in_the_mod_is_without_an_icon(self):
        self.assertEqual(import_art.missing(), {"focus": [], "spirit": [], "technology": []})


@NEEDS_PIL
class SpriteTests(unittest.TestCase):
    def read(self, rel):
        return (REPO / rel).read_text(encoding="utf-8")

    def test_every_focus_uses_a_defined_sprite_with_a_shine(self):
        goals = set(re.findall(r'name\s*=\s*"([^"]+)"', self.read("interface/BUR_goals.gfx")))
        shine = set(re.findall(r'name\s*=\s*"([^"]+)"', self.read("interface/BUR_goals_shine.gfx")))
        icons = []
        for f in (REPO / "common/national_focus").glob("*.txt"):
            icons += re.findall(r"\bicon\s*=\s*(GFX_\w+)", f.read_text(encoding="utf-8-sig"))
        self.assertEqual(len(icons), len(import_art.FOCUSES))
        for icon in icons:
            self.assertIn(icon, goals)
            self.assertIn(icon + "_shine", shine)

    def test_every_sprite_texture_exists(self):
        for rel in ("interface/BUR_ideas.gfx", "interface/BUR_goals.gfx", "interface/BUR_goals_shine.gfx",
                    "interface/BUR_tech_icons.gfx"):
            for tex in re.findall(r'(?:texturefile|animationmaskfile)\s*=\s*"([^"]+)"', self.read(rel)):
                if tex == "gfx/interface/goals/shine_overlay.dds":   # the game's own sweep texture
                    continue
                self.assertTrue((REPO / tex).is_file(), f"{rel}: {tex} is missing")

    def test_every_idea_picture_has_a_sprite(self):
        ideas = set(re.findall(r'name\s*=\s*"GFX_idea_(BUR_\w+)"', self.read("interface/BUR_ideas.gfx")))
        for f in (REPO / "common/ideas").glob("*.txt"):
            for pic in re.findall(r"\bpicture\s*=\s*(BUR_\w+)", f.read_text(encoding="utf-8-sig")):
                self.assertIn(pic, ideas)

    def test_focus_sprite_name(self):
        self.assertEqual(gen_gui.focus_sprite("BUR_reg_the_gate_log"), "GFX_BUR_focus_reg_the_gate_log")


if __name__ == "__main__":
    unittest.main()
