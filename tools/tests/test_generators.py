"""Tests for the generated UI (gen_gui.py) and the art register (gen_art.py).

They check the generated files against the repository, not a fixture: the point is that what the
generators produce and what the mod ships never drift apart."""

import contextlib
import io
import re
import tempfile
import unittest

from tests.helpers import TOOLS

try:  # the art and GUI tools need Pillow and numpy; the rest of the tools do not
    import gen_art
    import gen_gui
    import preview_gui
except ImportError:  # pragma: no cover
    gen_art = gen_gui = preview_gui = None
NEEDS_PIL = unittest.skipIf(gen_art is None, "Pillow and numpy are not installed")

REPO = TOOLS.parent
SUFFIXES = ("_click_enabled", "_click", "_visible")


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


@NEEDS_PIL
class GenGuiTests(unittest.TestCase):
    def test_generated_files_are_up_to_date(self):
        self.assertEqual(gen_gui.main(["--check"]), 0)

    def test_scripted_gui_elements_exist_in_the_gui_file(self):
        gui = read("interface/BUR_ui.gui")
        names = set(re.findall(r'name\s*=\s*"([^"]+)"', gui))
        scripted = read("common/scripted_guis/BUR_ui.txt")
        windows = re.findall(r'window_name\s*=\s*"([^"]+)"', scripted)
        self.assertTrue(windows)
        for w in windows:
            self.assertIn(w, names, f"window {w} is not in BUR_ui.gui")
        # element names inside properties/effects/triggers blocks: BUR_... = {
        for el in re.findall(r'^\t\t\t(BUR_\w+)\s*=\s*\{', scripted, re.M):
            base = el
            for suf in SUFFIXES:
                if base.endswith(suf):
                    base = base[: -len(suf)]
                    break
            self.assertIn(base, names, f"scripted GUI element {el} has no element {base} in BUR_ui.gui")

    def test_every_sprite_used_by_the_gui_is_defined(self):
        gui = read("interface/BUR_ui.gui")
        gfx = read("interface/BUR_ui.gfx") + read("interface/BUR_ideas.gfx")
        defined = set(re.findall(r'name\s*=\s*"(GFX_[^"]+)"', gfx))
        for sprite in set(re.findall(r'(?:spriteType|quadTextureSprite)\s*=\s*"?(GFX_BUR_\w+)"?', gui)):
            self.assertIn(sprite, defined, f"{sprite} is used in BUR_ui.gui but not defined")
        for tex in re.findall(r'texturefile\s*=\s*"([^"]+)"', read("interface/BUR_ui.gfx")):
            self.assertTrue((REPO / tex).is_file(), f"texture {tex} is missing")

    def test_every_project_has_a_button_and_a_completion(self):
        gui = read("interface/BUR_ui.gui")
        effects = read("common/scripted_effects/BUR_generated_effects.txt")
        for pid, key, *_rest in gen_gui.PROJECTS:
            self.assertIn(f'"BUR_proj_{key}_start_button"', gui)
            self.assertIn(f"BUR_bureau_start_{key} = {{", effects)
            self.assertIn(f"set_country_flag = BUR_bureau_done_{key}", effects)


@NEEDS_PIL
class PreviewTests(unittest.TestCase):
    def test_windows_have_no_overflow_or_overlap(self):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(out):
            status = preview_gui.main([tmp])
        self.assertEqual(status, 0, out.getvalue())

    def test_windows_fit_both_screens_below_the_top_bars(self):
        for screen in preview_gui.SCREENS:
            w, h = (int(v) for v in screen.split("x"))
            placed = preview_gui.placements(w, h)
            self.assertGreaterEqual(len(placed), 5, screen)
            for top, block, rect in placed:
                problems = preview_gui.screen_problems(block.value("name"), rect, w, h, top.startswith("BUR_topbar"))
                self.assertEqual(problems, [], screen)

    def test_screen_checks_find_planted_errors(self):
        self.assertTrue(preview_gui.screen_problems("planted", (1500, 300, 2100, 700), 1920, 1080, False))
        self.assertTrue(preview_gui.screen_problems("planted", (500, 40, 1100, 600), 1920, 1080, False))
        self.assertFalse(preview_gui.screen_problems("clean", (500, 200, 1100, 800), 1920, 1080, False))

    def test_centred_and_nested_windows_are_placed_from_their_anchor(self):
        placed = {b.value("name"): r for _t, b, r in preview_gui.placements(1920, 1080)}
        self.assertEqual(placed["BUR_assembly_window"][:2], (960 - 390, 540 - 310))
        self.assertEqual(placed["BUR_topbar_strip"][:2], (960 - 510, 64))


@NEEDS_PIL
class GenArtTests(unittest.TestCase):
    def test_every_entry_is_on_disk_and_registered(self):
        register = read("docs/ASSETS.md")
        rows = gen_art.entries()
        self.assertTrue(rows)
        for name, kind, size, rel, status, notes, build in rows:
            self.assertTrue((REPO / rel).is_file(), f"{rel} has not been generated")
            self.assertIn(f"`{rel}`", register, f"{rel} is not in docs/ASSETS.md")

    def test_every_event_picture_used_has_art(self):
        gfx = "".join(read(p.relative_to(REPO).as_posix()) for p in (REPO / "interface").glob("*.gfx"))
        defined = set(re.findall(r'name\s*=\s*"(GFX_BUR_[^"]+)"', gfx))
        for ev in (REPO / "events").glob("BUR_*.txt"):
            for pic in re.findall(r'picture\s*=\s*(GFX_BUR_\w+)', ev.read_text(encoding="utf-8")):
                self.assertIn(pic, defined, f"{ev.name} uses {pic}, which no .gfx file defines")


if __name__ == "__main__":
    unittest.main()


class GenHistoryTests(unittest.TestCase):
    def test_history_files_are_up_to_date(self):
        import gen_history
        self.assertEqual(gen_history.main(["--check"]), 0)

    def test_every_history_file_names_a_known_tag_and_ends_with_its_flag(self):
        import gen_history
        from burlib import tags
        known = tags.known_tags(REPO)
        files = sorted((REPO / "history" / "countries").glob("* - Iron Rose.txt"))
        self.assertGreater(len(files), 50)
        for f in files:
            self.assertIn(f.name[:3], known, f.name)
            lines = f.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines[-1], f"set_country_flag = {gen_history.FLAG}", f.name)
            self.assertTrue(any(ln.startswith("recruit_character") for ln in lines), f.name)
