"""Tests for docs/WORLD_1954.md (the world bible) and for the lore's agreement with it.

The bible is the factual source for 1 January 1954. These tests check that:
- every entry is well formed (label, fields in order, a cause for every divergence, sources);
- the game-facing spec (docs/design/world_1954.md) agrees with it on tags, leaders and ideology keys;
- every fictional person the bible names is also marked fictional in the lore;
- dates and spellings in the docs and the English localisation match the canon tables (bible §9).

A failure in the last group means a document contradicts the bible: fix the document, or, if the
bible is wrong, fix the bible and its sources first.
"""

import re
import unicodedata
import unittest
from pathlib import Path

from tests.helpers import TOOLS
from burlib import worldspec

REPO = TOOLS.parent
BIBLE = REPO / "docs/WORLD_1954.md"

LABELS = ("REAL", "DIVERGED")
ENTRY = re.compile(r"^### ([A-Z][A-Z0-9]{2}) · (.+?) · (\w+)\s*$")
FIELD = re.compile(r"^- \*\*([^*]+?):\*\*\s*(.*)$")
REQUIRED = ("Borders", "Head of state", "Head of government", "Ruling party", "Ideology", "Alliances",
            "Conflicts")
OPTIONAL = ("Later in 1954", "On Bulgaria", "Real people whose lives differ", "Cause")
DIVERGENCE_ROW = re.compile(r"^\| (D-\d\d) \|")
DIVERGENCE_REF = re.compile(r"\bD-\d\d\b")

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December")
DATE = re.compile(r"(?<!\d)(\d{1,2})(?:\s*[–-]\s*(\d{1,2}))?\s+(" + "|".join(MONTHS) + r")(?:,?\s+(\d{4}))?\b")

# The start date is the frame of reference for many sentences ("on 1 January 1954 the Cold War is
# eight months past Stalin's death"), never an event's date, so it is not compared.
FRAME = {("1", "", "January", "1954")}

# Text that may legitimately quote a wrong date or spelling: the bible's own corrections and canon
# tables (§8 and §9), which list the wrong forms on purpose.
EXEMPT_SECTIONS = {BIBLE: re.compile(r"^## [89]\. ")}


# --- reading the bible -----------------------------------------------------------------------------

class Entry:
    def __init__(self, tag, country, label, line):
        self.tag, self.country, self.label, self.line = tag, country, label, line
        self.fields: list[list[str]] = []   # [name, text], continuation lines joined
        self.stray: list[int] = []          # lines that are neither a field nor a continuation

    def field(self, name):
        for key, text in self.fields:
            if base_field(key) == name:
                return text
        return None


def base_field(name: str) -> str:
    """'Sources (our history, for comparison)' -> 'Sources'."""
    return re.sub(r"\s*\(.*\)$", "", name).strip()


def plain(text: str) -> str:
    """Markdown emphasis removed and whitespace collapsed."""
    return re.sub(r"\s+", " ", text.replace("*", "")).strip()


def read_bible():
    entries: dict[str, Entry] = {}
    duplicates: list[str] = []
    divergences: set[str] = set()
    current = None
    in_divergence_table = False
    for n, line in enumerate(BIBLE.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("#"):
            current = None
            in_divergence_table = line.startswith("## 1. ")
            m = ENTRY.match(line)
            if m:
                tag, country, label = m.groups()
                if tag in entries:
                    duplicates.append(tag)
                current = entries[tag] = Entry(tag, country, label, n)
            continue
        if in_divergence_table:
            m = DIVERGENCE_ROW.match(line)
            if m:
                divergences.add(m.group(1))
        if current is None:
            continue
        m = FIELD.match(line)
        if m:
            current.fields.append([m.group(1), m.group(2)])
        elif line.startswith("  ") and current.fields:
            current.fields[-1][1] += " " + line.strip()
        elif line.strip() and not line.startswith("---"):
            current.stray.append(n)
    return entries, duplicates, divergences


# --- reading the lore ------------------------------------------------------------------------------

def lore_files():
    files = sorted((REPO / "docs").rglob("*.md"))
    files += sorted((REPO / "localisation/english").glob("*.yml"))
    return [f for f in files if "release" not in f.relative_to(REPO).parts]


YML_LINE = re.compile(r'^\s*[\w.\-]+:\d*\s*"(.*)"\s*(?:#.*)?$')
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+\.)\s")


def blocks(path: Path):
    """(line, text, year) for each paragraph, list item, table row or localisation value. Code in
    backticks is removed (IDs and regular expressions are not prose). `year` is the most recent
    `## YYYY` heading above the block, or None."""
    text = path.read_text(encoding="utf-8-sig")
    exempt = EXEMPT_SECTIONS.get(path)
    out = []
    year = None
    skipping = False
    para: list[str] = []
    start = 0

    def flush():
        if para:
            out.append((start, " ".join(para), year))
            para.clear()

    for n, raw in enumerate(text.splitlines(), 1):
        if path.suffix == ".yml":
            m = YML_LINE.match(raw)
            if m:
                out.append((n, m.group(1).replace("\\n", " ¶ "), None))
            continue
        line = re.sub(r"`[^`]*`", "", raw)
        if raw.startswith("#"):
            flush()
            if raw.startswith("## "):
                skipping = bool(exempt and exempt.match(raw))
                m = re.match(r"^##\s+(\d{4})\b", raw)
                year = int(m.group(1)) if m else None
            if not skipping:
                out.append((n, line.lstrip("#").strip(), year))
            continue
        if skipping:
            continue
        if not line.strip() or line.strip().startswith("|"):
            flush()
            if line.strip():
                out.append((n, line, year))     # a table row is one clause
            continue
        if LIST_ITEM.match(line):
            flush()
        if not para:
            start = n
        para.append(line.strip())
    flush()
    return out


def _sentences(text: str):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z*\"“(\[])|;|¶", text)
    return [p for p in parts if p.strip()]


DATE_CELL = re.compile(r"^\s*(?:\d{1,2}(?:\s*[–-]\s*\d{1,2})?\s+(?:" + "|".join(MONTHS) + r")|\d{4}\b)")


def clauses(block: str):
    """Sentences and semicolon-separated parts of a block. In a table row each cell is split the
    same way, and a cell that starts with a date (a timeline's date column) is read as part of every
    sentence in the row's other cells."""
    if not block.lstrip().startswith("|"):
        return _sentences(block)
    cells = [c for c in re.split(r"(?<!\\)\|", block.strip().strip("|")) if c.strip()]
    dated = [c.strip() for c in cells if DATE_CELL.match(c)]
    prefix = " ".join(dated)
    out = []
    for cell in cells:
        if cell.strip() in dated:
            continue
        out += [f"{prefix} {s.strip()}".strip() for s in _sentences(cell)]
    return out or [prefix]


def read_canon():
    """The two tables of bible §9: [(event, regex, [(day, month, year)])], [(canonical, [wrong])]."""
    dates, spellings = [], []
    table = None
    for raw in BIBLE.read_text(encoding="utf-8").splitlines():
        if raw.startswith("### 9.1"):
            table = "dates"
            continue
        if raw.startswith("### 9.2"):
            table = "spellings"
            continue
        if raw.startswith("#"):
            table = None
            continue
        if table is None or not raw.startswith("|") or raw.startswith("|---"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", raw.strip().strip("|"))]
        cells = [c.replace("\\|", "|") for c in cells]
        if table == "dates" and cells[0] != "Event":
            phrase = cells[1].strip("`")
            alternatives = []
            for alt in cells[2].split("|"):
                m = DATE.fullmatch(alt.strip())
                assert m, f"bad canon date '{alt}'"
                alternatives.append((int(m.group(1)), m.group(3), int(m.group(4))))
            dates.append((cells[0], re.compile(phrase), alternatives))
        elif table == "spellings" and cells[0] != "Canonical":
            spellings.append((cells[0], [w.strip() for w in cells[1].split(",")]))
    return dates, spellings


def fold(text: str) -> str:
    text = text.replace("đ", "d").replace("Đ", "D").replace("ß", "ss")
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")


def date_matches(found, canon) -> bool:
    first, last, month, year = found
    days = {int(first)} | ({int(last)} if last else set())
    for day, cmonth, cyear in canon:
        if month == cmonth and day in days and (not year or int(year) == cyear):
            return True
    return False


def date_errors(all_blocks, dates):
    errors = []
    for path, line, block, _year in all_blocks:
        for clause in clauses(block):
            for event, phrase, canon in dates:
                if not phrase.search(clause):
                    continue
                found = [d for d in DATE.findall(clause) if d not in FRAME]
                if found and not any(date_matches(d, canon) for d in found):
                    shown = ", ".join(" ".join(x for x in d if x) for d in found)
                    errors.append(f"{_rel(path)}:{line}: {event} is {canon[0][0]} {canon[0][1]} "
                                  f"{canon[0][2]}, not {shown}: {plain(clause)[:140]}")
    return errors


def spelling_errors(all_blocks, spellings):
    errors = []
    for path, line, block, _year in all_blocks:
        for canonical, wrongs in spellings:
            for wrong in wrongs:
                if re.search(rf"(?<!\w){re.escape(wrong)}(?!\w)", block):
                    errors.append(f"{_rel(path)}:{line}: '{wrong}' should be '{canonical}'")
    return errors


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(REPO))
    except ValueError:
        return str(path)


# --- tests -----------------------------------------------------------------------------------------

class BibleStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries, cls.duplicates, cls.divergences = read_bible()

    def test_no_duplicate_entries(self):
        self.assertEqual(self.duplicates, [])

    def test_every_entry_has_a_label(self):
        for e in self.entries.values():
            self.assertIn(e.label, LABELS, f"{e.tag} (line {e.line})")

    def test_fields_are_complete_and_in_order(self):
        for e in self.entries.values():
            names = [base_field(k) for k, _ in e.fields]
            expanded = []
            for name in names:
                if name == "Head of state and government":
                    expanded += ["Head of state", "Head of government"]
                else:
                    expanded.append(name)
            where = f"{e.tag} (line {e.line})"
            self.assertEqual(expanded[:len(REQUIRED)], list(REQUIRED), where)
            self.assertEqual(expanded[-1], "Sources", where + ": Sources must be the last field")
            for name in expanded[len(REQUIRED):-1]:
                self.assertIn(name, OPTIONAL, where)
            self.assertEqual(len(expanded), len(set(expanded)), where + ": a field is repeated")
            self.assertEqual(e.stray, [], where + ": text outside a field")
            for name, text in e.fields:
                self.assertTrue(text.strip(), f"{where}: {name} is empty")

    def test_divergences_have_causes_and_real_entries_do_not(self):
        self.assertGreaterEqual(len(self.divergences), 18, "the §1 divergence table is missing")
        for e in self.entries.values():
            cause = e.field("Cause")
            if e.label == "DIVERGED":
                self.assertIsNotNone(cause, f"{e.tag}: a DIVERGED entry needs a Cause")
                refs = DIVERGENCE_REF.findall(cause)
                self.assertTrue(refs, f"{e.tag}: the Cause names no D-xx")
                for ref in refs:
                    self.assertIn(ref, self.divergences, f"{e.tag}: {ref} is not in §1")
            else:
                self.assertIsNone(cause, f"{e.tag}: a REAL entry has a Cause; label it DIVERGED")

    def test_every_divergence_is_rooted_in_the_point_of_divergence(self):
        rows = {}
        for line in BIBLE.read_text(encoding="utf-8").splitlines():
            m = DIVERGENCE_ROW.match(line)
            if m:
                rows[m.group(1)] = line.rsplit("|", 2)[1]
        for d, caused_by in rows.items():
            if d == "D-00":
                continue
            seen, todo = set(), [d]
            while todo:
                cur = todo.pop()
                if cur in seen:
                    continue
                seen.add(cur)
                todo += [r for r in DIVERGENCE_REF.findall(rows.get(cur, "")) if r != cur]
            self.assertIn("D-00", seen, f"{d} does not lead back to D-00")

    def test_sources_are_links_or_existing_files(self):
        for e in self.entries.values():
            sources = e.field("Sources")
            links = re.findall(r"\]\((https?://[^)\s]+)\)", sources)
            paths = re.findall(r"`([\w./-]+\.md)`", sources)
            self.assertTrue(links or paths, f"{e.tag}: no source")
            for p in paths:
                self.assertTrue((REPO / p).is_file(), f"{e.tag}: source {p} does not exist")

    def test_fictional_people_are_fictional_in_the_lore(self):
        text = plain(BIBLE.read_text(encoding="utf-8").replace("*", "\x00"))
        names = set(re.findall(r"\x00([^\x00]+?) \(fictional\)\x00", text))
        self.assertTrue(names)
        lore = "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "docs/lore").glob("*.md"))
        for name in names:
            surname = name.split()[-1]
            marked = [ln for ln in lore.splitlines() if surname in ln and "fictional" in ln]
            mentioned = [ln for ln in lore.splitlines() if surname in ln]
            if name.startswith("Bank "):            # an institution; the lore must at least know it
                self.assertTrue(mentioned, f"{name} is not in docs/lore")
                continue
            self.assertTrue(marked, f"{name} is fictional in the bible but not marked so in docs/lore")


class SpecAgreesWithBibleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries, _, _ = read_bible()
        cls.spec = worldspec.read_spec(REPO)

    def test_the_same_countries(self):
        spec_tags = [r.tag for r in self.spec.rows]
        self.assertEqual(sorted(spec_tags), sorted(self.entries), "spec and bible list different tags")

    def test_the_same_ideology_keys(self):
        for row in self.spec.rows:
            e = self.entries[row.tag]
            keys = re.findall(r"`([a-z_]+)`", e.field("Ideology"))
            self.assertEqual(keys[:2], [row.ruling, row.sub_ideology], row.tag)

    def test_the_spec_leader_holds_office_in_the_bible(self):
        for row in self.spec.rows:
            e = self.entries[row.tag]
            name = row.leader.split("(", 1)[0].strip()
            # The head of state or government, or (in a one-party state) the party's leader.
            offices = " ".join(t for k, t in e.fields
                               if base_field(k).startswith("Head of") or base_field(k) == "Ruling party")
            # "Manuel Odría" matches "Manuel A. Odría": a middle initial may stand between the names.
            pattern = r"\s+(?:[A-Z]\.\s+)*".join(re.escape(w) for w in name.split())
            self.assertRegex(plain(offices), pattern, f"{row.tag}: the spec's leader is not in the bible")

    def test_the_generated_leader_names_match_the_spec(self):
        shown = {}
        for f in (REPO / "localisation/english").glob("*.yml"):
            loc = f.read_text(encoding="utf-8-sig")
            shown.update(re.findall(r'^ (BUR_[A-Z]{3}_\w+):0 "(.*)"$', loc, re.M))
        for row in self.spec.rows:
            name = row.leader.split("(", 1)[0].strip()
            if any(ord(c) > 0x17F for c in name):  # shown without diacritics (gen_world.display)
                name = fold(name)
            self.assertIn(name, shown.values(), f"{row.tag}: run tools/gen_world.py")


class LoreAgreesWithBibleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dates, cls.spellings = read_canon()
        cls.blocks = [(f, *b) for f in lore_files() for b in blocks(f)]

    def test_the_canon_tables_are_read(self):
        self.assertGreaterEqual(len(self.dates), 30)
        self.assertGreaterEqual(len(self.spellings), 15)

    def test_dates_match_the_canon(self):
        errors = date_errors(self.blocks, self.dates)
        self.assertEqual(errors, [], "\n" + "\n".join(errors))

    _matches = staticmethod(lambda found, canon: date_matches(found, canon))

    def test_spellings_match_the_canon(self):
        errors = spelling_errors(self.blocks, self.spellings)
        self.assertEqual(errors, [], "\n" + "\n".join(errors))

    def test_leaders_keep_their_diacritics(self):
        """A leader whose name the game can show with its accents is never written without them."""
        spec = worldspec.read_spec(REPO)
        names = {r.leader.split("(", 1)[0].strip() for r in spec.rows}
        folded = {fold(n): n for n in names if fold(n) != n and all(ord(c) <= 0x17F for c in n)}
        errors = []
        for path, line, block, _year in self.blocks:
            for ascii_form, proper in folded.items():
                if re.search(rf"(?<!\w){re.escape(ascii_form)}(?!\w)", block):
                    errors.append(f"{path.relative_to(REPO)}:{line}: '{ascii_form}' should be '{proper}'")
        self.assertEqual(errors, [], "\n" + "\n".join(errors))


class CanonReaderTests(unittest.TestCase):
    """The clause splitter and date matcher themselves."""

    def test_a_wrong_date_is_caught_and_a_right_one_passes(self):
        canon = [(14, "March", 1947)]
        self.assertTrue(LoreAgreesWithBibleTests._matches(DATE.findall("on 14 March 1947")[0], canon))
        self.assertFalse(LoreAgreesWithBibleTests._matches(DATE.findall("on 12 March 1947")[0], canon))
        self.assertFalse(LoreAgreesWithBibleTests._matches(DATE.findall("on 14 March 1948")[0], canon))
        self.assertTrue(LoreAgreesWithBibleTests._matches(DATE.findall("12–14 March")[0], canon))

    def test_planted_errors_in_a_document_are_found(self):
        import tempfile
        dates, spellings = read_canon()
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "planted.md"
            doc.write_text("## 1947\n\nThe Rila Armistice was signed on 12 March 1947. Gorna Djumaya waits.\n\n"
                           "| 14 March 1947 | The Rila Armistice is signed. |\n\n"
                           "Ekström arrives; `Ekstrom` is an ID.\n", encoding="utf-8")
            found = [(f, *b) for f in [doc] for b in blocks(doc)]
            errors = date_errors(found, dates)
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("12 March 1947", errors[0])
            errors = spelling_errors(found, spellings)
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("Gorna Djumaya", errors[0])

    def test_clauses_split_on_sentences_and_semicolons(self):
        self.assertEqual(len(clauses("The Armistice is signed. Dr Tsonchev waits; the Tsar sleeps.")), 3)
        self.assertEqual(clauses("| 14 March 1947 | The Armistice is signed. The war ends |"),
                         ["14 March 1947 The Armistice is signed.", "14 March 1947 The war ends"])


if __name__ == "__main__":
    unittest.main()
