"""Tests for the generated UI (gen_gui.py) and the art register (gen_art.py).

They check the generated files against the repository, not a fixture: the point is that what the
generators produce and what the mod ships never drift apart."""

import contextlib
import io
import re
import tempfile
import unittest
from pathlib import Path

from tests.helpers import TOOLS

try:  # the art and GUI tools need Pillow and numpy; the rest of the tools do not
    import gen_art
    import gen_gui
    import import_art
    import preview_gui
except ImportError:  # pragma: no cover
    gen_art = gen_gui = import_art = preview_gui = None
import art_prompts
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

    def test_only_keeps_the_whole_register(self):
        before = read("docs/ASSETS.md")
        with contextlib.redirect_stdout(io.StringIO()):
            gen_art.main(["--only", "BUR_super_varna_ships"])
        self.assertEqual(read("docs/ASSETS.md"), before)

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


@NEEDS_PIL
class ArtPromptTests(unittest.TestCase):
    """Stage 4: every placeholder has a prompt, and a picture saved under its name replaces it."""

    REAL_PEOPLE = ("BUR_BUL_boris_iii", "BUR_BUL_prince_kiril", "BUR_BUL_kosta_lulchev", "BUR_BUL_nikola_petkov",
                   "BUR_BUL_traicho_kostov", "BUR_BUL_dimitar_gichev")

    def test_every_placeholder_has_a_prompt(self):
        self.assertEqual(art_prompts.missing(), [])
        self.assertGreaterEqual(len(art_prompts.placeholders()), 60)

    def test_the_prompt_file_is_up_to_date(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = art_prompts.main(["--check"])
        self.assertEqual(status, 0, out.getvalue())

    def test_each_prompt_says_hoi4_mod_label_file_and_size(self):
        text = read(art_prompts.OUT)
        for row in art_prompts.placeholders():
            sheet = import_art.sheet_of(row.name)
            if sheet:  # icons prompted nine at a time (Stage 5): the sheet's block names the icon
                block = text.split(f"### Sheet: {sheet[0]}\n", 1)[1].split("\n### ", 1)[0]
                self.assertIn(f"`art_raw/{sheet[0]}.png`", block, row.name)
                self.assertIn(f"**{row.name}**", block)
            else:
                block = text.split(f"### {row.name}\n", 1)[1].split("\n### ", 1)[0]
                self.assertIn(f"`art_raw/{art_prompts.file_name(row)}`", block, row.name)
            self.assertIn(f"in game {row.size}", block, row.name)
            self.assertRegex(block, r"\*\*(REAL PLACE|FICTIONAL|REAL PERSON)\*\*", row.name)
            if row.name not in self.REAL_PEOPLE:
                self.assertIn("Hearts of Iron IV mod", block, row.name)

    def test_real_people_are_never_generated(self):
        text = read(art_prompts.OUT)
        for name in self.REAL_PEOPLE:
            self.assertEqual(art_prompts.PROMPTS[name][0], "REAL PERSON")
            if f"### {name}\n" in text:
                block = text.split(f"### {name}\n", 1)[1].split("\n### ", 1)[0]
                self.assertIn("Do not generate", block)
                self.assertNotIn("```text", block)

    def test_file_names_match_the_importer(self):
        for row in art_prompts.placeholders():
            self.assertEqual(art_prompts.file_name(row), import_art.drop_stem(row.name) + ".png")

    def test_a_drop_in_replaces_its_placeholder(self):
        from PIL import Image
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp)
            Image.new("RGB", (1024, 1536), (120, 60, 40)).save(raw / "BUR_BUL_kalin_nedev.png")
            icon = Image.new("RGB", (1024, 1024), (0, 0, 0))
            icon.paste((200, 160, 40), (400, 400, 624, 624))
            icon.save(raw / "BUR_royalist_icon.png")
            self.assertEqual(import_art.drop_in("BUR_BUL_kalin_nedev", raw).name, "BUR_BUL_kalin_nedev.png")
            self.assertIsNone(import_art.drop_in("BUR_BUL_kosta_pandev", raw))
            portrait = import_art.from_drop(raw / "BUR_BUL_kalin_nedev.png", (156, 210), "Leader portrait")
            self.assertEqual(portrait.size, (156, 210))
            emblem = import_art.from_drop(raw / "BUR_royalist_icon.png", (32, 32), "Ideology icon")
            self.assertEqual(emblem.size, (32, 32))
            self.assertEqual(emblem.getpixel((0, 0))[3], 0, "the black background should be transparent")
            def fake_drop_in(name, folder=None):
                return raw / "BUR_BUL_kalin_nedev.png" if name == "BUR_BUL_kalin_nedev" else None
            with mock.patch.object(import_art, "drop_in", fake_drop_in):
                rows = {e[0]: e for e in gen_art.entries()}
                big, small = rows["BUR_BUL_kalin_nedev"], rows["BUR_BUL_kalin_nedev small"]
                self.assertEqual((big[4], small[4]), ("final", "final"))
                self.assertIn("Owner's art: art_raw/BUR_BUL_kalin_nedev.png", big[5])
                self.assertEqual(small[6]().size, gen_art.SMALL_PORTRAIT_SIZE)
                self.assertEqual(rows["BUR_BUL_kosta_pandev"][4], "placeholder")
