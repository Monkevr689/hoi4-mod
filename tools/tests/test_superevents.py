"""Tests for tools/gen_superevents.py and tools/gen_sound.py: the superevent table and what it generates."""

import contextlib
import io
import re
import unittest
import wave

from tests.helpers import TOOLS

import gen_sound
import gen_superevents as g
from burlib import pdx

ROOT = TOOLS.parent
S = sorted(g.SUPEREVENTS, key=lambda s: s.sid)
IDEOLOGIES = ["royalist", "constitutionalist", "liberal", "socdem", "agrarian", "marxist", "natcom", "libsoc",
              "chrdem", "junta", "natcon", "fascist", "technocrat", "federalist"]
# Real people who may not be given invented words (CLAUDE.md §4). Boris III may (D-014).
REAL_PEOPLE = ["Simeon", "Kiril", "Giovanna", "Petkov", "Kostov", "Lulchev", "Gichev", "Tito", "Stalin",
               "Khrushchev", "Dimitrov", "Chervenkov", "Zhivkov", "Eisenhower", "Churchill", "Papagos",
               "Gheorghiu-Dej", "Menderes", "Karamanlis", "Kardelj", "Molotov"]


def parse(rel):
    res, _ = pdx.parse_file(ROOT / rel)
    return res.root


def loc(rel):
    text = (ROOT / rel).read_bytes().decode("utf-8")
    return text, dict(re.findall(r'^ ([\w.]+):\d* "(.*)"$', text, re.M))


class TableTests(unittest.TestCase):
    def test_ids_and_keys_are_unique(self):
        self.assertEqual(len({s.sid for s in S}), len(S))
        self.assertEqual(len({s.key for s in S}), len(S))
        self.assertGreaterEqual(len(S), 15)

    def test_the_first_five_keep_their_ids(self):
        # Saves made with 0.7 store global.BUR_superevent_id; these numbers must never move.
        self.assertEqual([(s.sid, s.key) for s in S[:5]], [(1, "iron_rose"), (2, "tsar_is_dead"), (3, "funeral"),
                                                            (4, "first_cache"), (5, "varna_ships")])

    def test_the_brief_is_covered(self):
        keys = {s.key for s in S}
        # Death of Boris III, civil war, coronation or abdication.
        self.assertTrue({"tsar_is_dead", "civil_war", "civil_war_end", "coming_of_age", "monarchy_ends"} <= keys)
        # Each regime taking power: one per ideology of common/ideologies.
        self.assertEqual({k[len("regime_"):] for k in keys if k.startswith("regime_")}, set(IDEOLOGIES))
        ideologies = (ROOT / "common/ideologies/00_ideologies.txt").read_text(encoding="utf-8")
        for name in IDEOLOGIES:
            self.assertIn(f"\tBUR_{name} = {{", ideologies)
        # Each war starting and ending.
        for war in ("macedonia", "thrace", "dobruja"):
            self.assertTrue({f"war_{war}", f"peace_{war}"} <= keys, war)
        self.assertTrue({"soviet_intervention", "soviet_withdrawal"} <= keys)
        # Every ending of docs/design/systems.md §8: three early endings and the sealing of the Archive.
        self.assertTrue({"varna_ships", "ending_civil_war", "ending_nuclear", "archive_sealed"} <= keys)

    def test_every_superevent_has_an_image_scene_and_prompt(self):
        import gen_art
        for s in S:
            self.assertTrue((ROOT / f"gfx/interface/superevents/BUR_super_{s.key}.dds").is_file(), s.key)
            self.assertIn(s.key, gen_art.SUPEREVENTS)
            self.assertIn(s.scene, set(gen_art.SCENES) | set(gen_art.SUPEREVENT_SCENES), s.key)
            self.assertIn(s.art[0], ("REAL PLACE", "FICTIONAL"), s.key)

    def test_no_real_person_but_boris_is_quoted(self):
        for s in S:
            for name in REAL_PEOPLE:
                self.assertNotIn(name, s.attribution, s.key)
            if "Boris III" in s.attribution:
                self.assertTrue(s.attribution.startswith("Tsar Boris III"), s.key)

    def test_simeon_leaves_with_dignity(self):
        # CLAUDE.md §4: never killed, never humiliated; if the monarchy falls he goes into exile in Spain.
        text = g.BY_KEY["monarchy_ends"].context
        self.assertIn("exile in Spain", text)
        for s in S:
            blob = " ".join((s.title, s.quote, s.context)).lower()
            if "simeon" in blob:
                for word in ("killed", "shot", "executed", "humiliat", "arrested", "flees", "fled"):
                    self.assertNotIn(word, blob, s.key)

    def test_texts_fit_the_window(self):
        # The window has room for 3 lines of quote and 5 of context (tools/preview_gui.py measures it);
        # these limits keep a new entry from needing the preview to notice.
        for s in S:
            self.assertLessEqual(len(s.title), 40, s.key)
            self.assertLessEqual(len(s.quote), 190, s.key)
            self.assertLessEqual(len(s.attribution), 100, s.key)
            self.assertLessEqual(len(s.context), 400, s.key)


class GeneratedTests(unittest.TestCase):
    def test_files_are_up_to_date(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            status = g.main(["--check"])
        self.assertEqual(status, 0, out.getvalue())

    def test_each_effect_sets_its_id_and_opens_the_window(self):
        root = parse(g.EFFECTS)
        show = root.block("BUR_superevent_show")
        every = show.block("every_country")
        self.assertEqual(every.block("limit").value("is_ai"), "no")
        self.assertEqual(every.value("set_country_flag"), "BUR_superevent_open")
        self.assertEqual(every.value("scoped_sound_effect") is not None, g.SOUND_VERIFIED)
        for s in S:
            b = root.block(f"BUR_superevent_{s.key}")
            self.assertIsNotNone(b, s.key)
            if s.once:
                b = b.block("if")
                self.assertEqual(b.block("limit").block("NOT").value("has_global_flag"), s.once)
                self.assertEqual(b.value("set_global_flag"), s.once)
            self.assertEqual(b.block("set_variable").value("global.BUR_superevent_id"), str(s.sid))
            self.assertEqual(b.value("BUR_superevent_show"), "yes")

    def test_debug_previews_only_with_debug(self):
        cat = parse(g.CATEGORIES).block(g.CATEGORY)
        self.assertEqual(cat.block("visible").value("is_debug"), "yes")
        decisions = parse(g.DECISIONS).block(g.CATEGORY)
        names = [p.key for p in decisions.pairs()]
        self.assertEqual(names, [f"BUR_dec_preview_super_{s.key}" for s in S])
        for s in S:
            d = decisions.block(f"BUR_dec_preview_super_{s.key}")
            self.assertEqual(d.block("visible").value("is_debug"), "yes")
            self.assertEqual(d.block("ai_will_do").value("factor"), "0")
            eff = d.block("complete_effect")
            self.assertEqual(eff.block("set_variable").value("global.BUR_superevent_id"), str(s.sid))
            # A preview opens the window for this player only, and changes nothing else.
            self.assertEqual([p.key for p in eff.pairs()], ["set_variable", "set_country_flag"])
            self.assertEqual(eff.value("set_country_flag"), "BUR_superevent_open")

    def test_localisation(self):
        text, keys = loc(g.LOC)
        self.assertTrue(text.startswith("﻿l_english:"))
        for s in S:
            for part in ("title", "date", "quote", "attribution", "context"):
                self.assertIn(f"BUR_super_{s.key}_{part}", keys, (s.key, part))
            self.assertTrue(keys[f"BUR_super_{s.key}_quote"].startswith('\\"'), s.key)
            self.assertIn(f"BUR_dec_preview_super_{s.key}", keys)
        # No other file defines these keys (they moved here from BUR_ui and BUR_crisis).
        for path in (ROOT / "localisation/english").glob("*.yml"):
            if path.name == "BUR_superevents_l_english.yml":
                continue
            self.assertNotRegex(path.read_text(encoding="utf-8-sig"),
                                r"(?m)^ BUR_super_(?!none:)\w+_(title|date|quote|attribution|context):", path.name)

    def test_the_window_shows_every_superevent(self):
        gui = (ROOT / "interface/BUR_ui.gui").read_text(encoding="utf-8")
        gfx = (ROOT / "interface/BUR_ui.gfx").read_text(encoding="utf-8")
        guis = (ROOT / "common/scripted_guis/BUR_ui.txt").read_text(encoding="utf-8")
        sloc = parse("common/scripted_localisation/BUR_scripted_loc.txt")
        self.assertIn('name = "BUR_superevent_context"', gui)
        for s in S:
            self.assertIn(f'name = "BUR_super_pic_{s.key}"', gui)
            self.assertIn(f'name = "GFX_BUR_super_{s.key}"', gfx)
            self.assertIn(f"BUR_super_pic_{s.key}_visible = {{ check_variable = {{ global.BUR_superevent_id = "
                          f"{s.sid} }} }}", re.sub(r"\s+", " ", guis))
        for part in ("title", "date", "quote", "attribution", "context"):
            block = next(p.value for p in sloc.pairs()
                         if p.key == "defined_text" and p.value.value("name") == f"BUR_GetSuperevent_{part}")
            keys = [t.value.value("localization_key") for t in block.get_all("text")]
            self.assertEqual(keys, [f"BUR_super_{s.key}_{part}" for s in S] + ["BUR_super_none"])

    def test_callers_use_the_generated_effects(self):
        # Nothing outside the generated file defines a superevent effect.
        for path in (ROOT / "common/scripted_effects").glob("*.txt"):
            if path.name == "BUR_superevent_effects.txt":
                continue
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?m)^BUR_superevent_\w+ = \{", path.name)
        called = {s.key for s in S if s.called_by}
        self.assertEqual(called, {"iron_rose", "tsar_is_dead", "funeral", "first_cache", "varna_ships"})


class SoundTests(unittest.TestCase):
    def test_the_sting_is_a_valid_wav_and_up_to_date(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(gen_sound.main(["--check"]), 0, out.getvalue())
        with wave.open(str(ROOT / gen_sound.OUT)) as w:
            self.assertEqual((w.getnchannels(), w.getsampwidth(), w.getframerate()), (1, 2, 44100))
            self.assertAlmostEqual(w.getnframes() / w.getframerate(), gen_sound.SECONDS, places=2)

    def test_the_sting_does_not_clip_and_ends_silent(self):
        import numpy as np
        a = gen_sound.synth()
        self.assertLessEqual(np.max(np.abs(a)), gen_sound.PEAK + 1e-9)
        self.assertLess(np.max(np.abs(a[-200:])), 0.01)

    def test_no_sound_definition_is_shipped_until_checked(self):
        # The definition file's format must be matched to a game file first (gen_sound docstring).
        self.assertFalse(g.SOUND_VERIFIED)
        self.assertEqual([p.name for p in (ROOT / "sound").iterdir() if p.suffix != ".wav"], [])


if __name__ == "__main__":
    unittest.main()
