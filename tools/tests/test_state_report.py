"""Tests for tools/state_report.py on a small fake mod and a small fake game folder."""

import tempfile
import unittest
from pathlib import Path

import state_report

SPEC = """# World

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| BUL | vanilla | Bulgaria | X | royalist | partyless_regime | royalist 100 | yes | none | |
| ROM | vanilla | Romania | X | marxist | stalinism | marxist 100 | no | Soviet bloc | |
| ISR | verify | Israel | X | socdem | social_democracy | socdem 100 | yes | none | |
"""

EXPECTED = """# States

| State | Name | Owner 1954 |
|---|---|---|
| 3 | Dobruja | ROM |
"""


def write(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def state(sid, history):
    return f"state = {{\n\tid = {sid}\n\tname = \"STATE_{sid}\"\n\thistory = {{\n{history}\n\t}}\n\tprovinces = {{ {sid} }}\n}}\n"


class StateReportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.mod, self.game = base / "mod", base / "game"
        write(self.mod, "descriptor.mod", 'name="t"\nversion="1"\n')
        write(self.mod, "docs/design/world_1954.md", SPEC)
        write(self.mod, "docs/design/states_1954.md", EXPECTED)
        # 1: Bulgarian. 2: German in 1936, Romanian from 1940, Soviet only in 1960 (after our date).
        write(self.game, "history/states/1-Sofia.txt", state(1, "\t\towner = BUL\n\t\tadd_core_of = BUL"))
        write(self.game, "history/states/2-Banat.txt", state(2, (
            "\t\towner = GER\n\t\tadd_core_of = GER\n"
            "\t\t1940.1.1 = { owner = ROM add_core_of = ROM remove_core_of = GER }\n"
            "\t\t1960.1.1 = { owner = SOV }")))
        # 3: Dobruja; vanilla gives it to Bulgaria, the mod's own file overrides it below.
        write(self.game, "history/states/3-Dobruja.txt", state(3, "\t\towner = BUL"))
        # 4: Manchukuo, occupied by Japan.
        write(self.game, "history/states/4-Harbin.txt", state(4, "\t\towner = MAN\n\t\tcontroller = JAP\n\t\tadd_claim_by = MAN"))
        write(self.game, "history/countries/BUL - Bulgaria.txt", "capital = 1\n")
        write(self.game, "history/countries/ROM - Romania.txt", "capital = 3\n1950.1.1 = { capital = 2 }\n")

    def tearDown(self):
        self.tmp.cleanup()

    def run_report(self, **kw):
        project = state_report.Project(self.mod, self.game)
        date = state_report.parse_date(kw.get("date", "1954.1.1"))
        rows = state_report.read_states(project, date)
        spec = {r.tag for r in state_report.worldspec.read_spec(self.mod).rows}
        notes = state_report.flag(rows, spec, state_report.read_expected(self.mod),
                                  state_report.read_capitals(project, date))
        return {r.id: r for r in rows}, notes

    def test_dated_history_is_applied_up_to_the_date(self):
        rows, _ = self.run_report()
        self.assertEqual(rows[2].owner, "ROM")
        self.assertEqual(rows[2].cores, ["ROM"])
        rows, _ = self.run_report(date="1938.1.1")
        self.assertEqual(rows[2].owner, "GER")

    def test_the_mods_file_overrides_the_games(self):
        write(self.mod, "history/states/3-Dobruja.txt", state(3, "\t\towner = ROM\n\t\tadd_core_of = ROM"))
        rows, _ = self.run_report()
        self.assertEqual(rows[3].owner, "ROM")
        self.assertEqual(rows[3].source, "mod")
        self.assertEqual(rows[3].flags, [])

    def test_replace_path_hides_the_games_states(self):
        write(self.mod, "descriptor.mod", 'name="t"\nreplace_path="history/states"\n')
        write(self.mod, "history/states/1-Sofia.txt", state(1, "\t\towner = BUL"))
        rows, _ = self.run_report()
        self.assertEqual(sorted(rows), [1])

    def test_flags(self):
        rows, notes = self.run_report()
        self.assertIn("EXPECTED_OWNER ROM", rows[3].flags)
        self.assertIn("OWNER_NOT_IN_SPEC", rows[4].flags)
        self.assertIn("CONTROLLER_DIFFERS", rows[4].flags)
        self.assertIn("CLAIM_NOT_IN_SPEC MAN", rows[4].flags)
        self.assertEqual(rows[1].flags, [])
        # Romania's capital moved to state 2 in 1950, which it owns: no flag on state 3 for that.
        self.assertNotIn("CAPITAL_NOT_OWNED ROM", rows[3].flags)
        self.assertEqual(notes, ["SPEC_COUNTRY_LANDLESS ISR"])

    def test_capital_not_owned(self):
        write(self.game, "history/countries/BUL - Bulgaria.txt", "capital = 2\n")
        rows, _ = self.run_report()
        self.assertIn("CAPITAL_NOT_OWNED BUL", rows[2].flags)

    def test_main_writes_a_report_and_strict_fails(self):
        out = Path(self.tmp.name) / "report.md"
        args = ["--mod", str(self.mod), "--vanilla", str(self.game), "--out", str(out)]
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(state_report.main(args), 0)
            self.assertEqual(state_report.main(args + ["--strict"]), 1)
        text = out.read_text(encoding="utf-8")
        self.assertIn("| 4 | STATE_4 | MAN | JAP |", text)
        self.assertIn("! OWNER_NOT_IN_SPEC", text)


if __name__ == "__main__":
    unittest.main()
