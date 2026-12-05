import tempfile
import unittest
from pathlib import Path

from tests.helpers import write  # noqa: F401  (sets sys.path)
from burlib import loc, pdx


class ParserTests(unittest.TestCase):
    def parse(self, text):
        return pdx.parse_text(text)

    def test_pairs_operators_and_lists(self):
        r = self.parse('a = 1\nb > 2\nc ?= x\nd != "q"\nlist = { BUL YUG "GRE" }\n')
        self.assertEqual(r.errors, [])
        ops = [(p.key, p.op) for p in r.root.pairs()]
        self.assertEqual(ops, [("a", "="), ("b", ">"), ("c", "?="), ("d", "!="), ("list", "=")])
        self.assertEqual([s.text for s in r.root.block("list").scalars()], ["BUL", "YUG", "GRE"])

    def test_comments_and_strings(self):
        r = self.parse('a = "text # not a comment" # a comment\nb = "say \\"hi\\""\nc = "two\nlines"\nd = 1\n')
        self.assertEqual(r.errors, [])
        self.assertEqual(r.root.value("a"), "text # not a comment")
        self.assertEqual(r.root.value("b"), 'say "hi"')
        self.assertEqual(r.root.value("c"), "two\nlines")
        self.assertEqual(r.root.get("d").line, 5)

    def test_typed_blocks_and_math(self):
        r = self.parse("color = rgb { 1 2 3 }\nv = @[ a + 1 ]\nhsv { 0.1 0.2 0.3 }\n")
        self.assertEqual(r.errors, [])
        self.assertEqual(r.root.block("color").tag, "rgb")
        self.assertEqual(r.root.value("v"), "@[ a + 1 ]")

    def test_missing_closing_brace(self):
        r = self.parse("a = {\n\tb = {\n\t\tc = 1\n\n\td = 2\n}\n")
        codes = [e.code for e in r.errors]
        self.assertEqual(codes, ["UNBALANCED_BRACE"])
        self.assertEqual(r.errors[0].line, 1)
        self.assertIn("before line 6", r.errors[0].message)

    def test_extra_closing_brace(self):
        r = self.parse("a = { b = 1 } }\n")
        self.assertEqual([(e.code, e.line) for e in r.errors], [("UNBALANCED_BRACE", 1)])

    def test_missing_value_and_unterminated_string(self):
        r = self.parse('a = \n}\nb = "open\n')
        codes = sorted(e.code for e in r.errors)
        self.assertIn("MISSING_VALUE", codes)
        self.assertIn("UNTERMINATED_STRING", codes)

    def test_walk_gives_parents(self):
        r = self.parse("x = { y = { z = 1 } }")
        found = [(p.key, tuple(a.key for a in parents)) for p, parents in pdx.walk(r.root)]
        self.assertIn(("z", ("x", "y")), found)

    def test_encoding_problem_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "f.txt"
            p.write_bytes("a = \"Caf\xe9\"\n".encode("cp1252"))
            text, problem = pdx.read_text(p)
            self.assertIn("not valid UTF-8", problem)
            self.assertIn("Caf", text)


class LocTests(unittest.TestCase):
    def read(self, text, bom=True):
        with tempfile.TemporaryDirectory() as tmp:
            p = write(tmp, "localisation/english/BUR_x_l_english.yml", text, bom=bom)
            return loc.read_loc(str(p), "localisation/english/BUR_x_l_english.yml")

    def test_entries(self):
        lf = self.read('l_english:\n # comment\n KEY_A:0 "Say "this" here" # trailing\n KEY_B: "no version"\n')
        self.assertEqual(lf.language, "english")
        self.assertEqual([(e.key, e.value) for e in lf.entries],
                         [("KEY_A", 'Say "this" here'), ("KEY_B", "no version")])
        self.assertEqual(lf.problems, [])

    def test_problems(self):
        lf = self.read('l_english:\n\tKEY_A:0 "tab"\nnot an entry\n', bom=False)
        codes = sorted(p.code for p in lf.problems)
        self.assertEqual(codes, ["LOC_BAD_LINE", "LOC_NO_BOM", "LOC_TAB"])

    def test_missing_header(self):
        lf = self.read(' KEY_A:0 "x"\n')
        self.assertIn("LOC_BAD_HEADER", [p.code for p in lf.problems])


if __name__ == "__main__":
    unittest.main()
