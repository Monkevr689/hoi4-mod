"""Tests for docs/STYLE_GUIDE.md: the texts already rewritten to the guide stay within its rules.

The guide's §10 lists the texts written to it. The first ones (the timeline, five characters, five
events) are checked one by one; since the full rewrite of release 0.5 every other text is checked too:
every localisation file, every lore file and the player documents LORE.md and README.md. The checks:
- no phrase from the banned table in §6 (the table is read from the guide, so a phrase added there
  is checked at once);
- no event-description paragraph that is a single sentence of fewer than eight words (§6, the
  dramatic one-liner);
- no rhetorical question and no exclamation mark in event narration (§6, §7);
- no intensifier, no American -ize spelling, and no sentence over 40 words (§7);
- numbers of 10 and above in figures outside speech and clock times (§3);
- the Assembly holds sittings, never a "joint session", and its chairman is not a "Speaker" (§8).

Patterns a search cannot catch (three adjectives in a row, mood-explaining endings, explaining the
subtext) are left to the reviewer, as §6 says.
"""

import re
import unittest
from pathlib import Path

from tests.helpers import TOOLS

REPO = TOOLS.parent
GUIDE = REPO / "docs/STYLE_GUIDE.md"
TIMELINE = REPO / "docs/lore/timeline.md"
CHARACTERS = REPO / "docs/lore/characters.md"
PROLOGUE = REPO / "localisation/english/BUR_prologue_l_english.yml"

# The five main characters of §10, by the start of their heading in characters.md.
MAIN_CHARACTERS = ("Boris III", "Stoyan Kantardzhiev", "General Boyan Danailov",
                   'Nadezhda "Nadya" Rusinova', "Prof. Kalin Nedev")
# The first five events of §10.
EVENTS = ("BUR_prologue.1", "BUR_prologue.2", "BUR_prologue.3", "BUR_prologue.4", "BUR_prologue.5")

ONE_LINER_WORDS = 8
MAX_SENTENCE_WORDS = 40
INTENSIFIERS = re.compile(r"\b(very|deeply|utterly|truly|incredibly|extremely|terribly)\b", re.I)
# American -ize spellings; words that are spelt with z in British English too are allowed.
IZE = re.compile(r"\b(\w+)iz(?:e|es|ed|ing|ation|ations)\b", re.I)
IZE_ALLOWED = {"s", "se", "pr", "caps", "ba", "ma"}
# Numbers of 10 and above written as words (§3). Speech, quoted titles and clock times are exempt.
NUMBER_WORDS = re.compile(r"\b(ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|"
                          r"nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred)\b"
                          r"(?!\s+(?:o'clock|past|to\b))", re.I)
FORBIDDEN_TERMS = {
    r"\bjoint session\b": "the Assembly has one chamber: write \"sitting\" or \"special sitting\"",
    r"\bSpeaker\b": "write \"Chairman of the National Assembly\"",
}
# Abbreviations that end in a full stop without ending a sentence.
# A paragraph that is only a scripted-localisation call ("[BUR_GetBureauReport]") is filled by the
# game with a whole paragraph, so it is not a one-liner.
SCRIPTED_LOC = re.compile(r"^\s*\[[^\]]+\]\s*$")
ABBREVIATIONS = re.compile(r"\b(Prof|Col|Gen|Maj|Lt|Capt|St|No|Mt|c|cf|e\.g|i\.e|vs)\.", re.I)
LOC_LINE = re.compile(r'^ ([\w.]+):\d* "(.*)"\s*$')


def section(text, number):
    """The body of the guide's section '## <number>. ...', up to the next '## '."""
    m = re.search(rf"^## {number}\. .*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        raise AssertionError(f"STYLE_GUIDE.md has no section {number}")
    return m.group(1)


def banned_phrases(guide_text):
    """The regular expressions of §6's table, as (pattern, advice) pairs."""
    rows = []
    for line in section(guide_text, 6).splitlines():
        m = re.match(r"^\| `(.+?)` \| (.+?) \|\s*$", line)
        if m:
            rows.append((m.group(1).replace(r"\|", "|"), m.group(2)))
    return rows


def character_sections(text, names):
    """The text of each named '### ' entry, up to the next heading."""
    found = {}
    for name in names:
        m = re.search(rf"^### {re.escape(name)}\b.*?(?=^##|\Z)", text, re.M | re.S)
        if m:
            found[name] = m.group(0)
    return found


def read_loc(path):
    """Key -> text of a localisation file, with the escaped newlines turned back into newlines."""
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    entries = {}
    for line in raw.decode("utf-8").splitlines():
        m = LOC_LINE.match(line)
        if m:
            entries[m.group(1)] = m.group(2).replace("\\n", "\n")
    return entries


def event_texts(entries, events):
    """Every key of the given events (title, description, options, tooltips)."""
    return {k: v for k, v in entries.items() if any(k.startswith(e + ".") for e in events)}


def strip_markup(text):
    """Remove colour codes, markdown emphasis, code spans and links before counting words. A variable shown
    in a text ([?BUR_vote_yes|0]) counts as a number."""
    text = re.sub(r"§[A-Z!]", "", text)
    text = re.sub(r"\[\?[^\]]*\]", "100", text)
    text = re.sub(r"`[^`]*`", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return text.replace("*", "")


def sentences(text):
    """Split prose into sentences. Good enough for counting words, not for parsing."""
    text = ABBREVIATIONS.sub(lambda m: m.group(0)[:-1], strip_markup(text))
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[.?!:;])[”’\"]?\s+(?=[“\"(\[A-Z0-9])", text)
    return [p.strip() for p in parts if p.strip()]


def words(sentence):
    return re.findall(r"[\w’'–-]+", sentence)


def narration(text):
    """Event narration with the quoted speech and letters removed."""
    return re.sub(r"“[^”]*(”|$)", "", text, flags=re.M)


def prose_lines(markdown):
    """Markdown with tables and headings removed, bullets joined into paragraphs."""
    keep = []
    for line in markdown.splitlines():
        if line.startswith("|") or line.startswith("#"):
            keep.append("")
            continue
        if line.lstrip().startswith(">"):
            line = line.lstrip()[1:]
        keep.append(line)
    paragraphs, current = [], []
    for line in keep:
        if not line.strip() or line.lstrip().startswith("- "):
            if current:
                paragraphs.append(" ".join(current))
            current = [line.lstrip()[2:]] if line.lstrip().startswith("- ") else []
        else:
            current.append(line.strip())
    if current:
        paragraphs.append(" ".join(current))
    return [p for p in paragraphs if p.strip()]


def check_banned(texts, phrases):
    """Problems: (where, phrase, advice) for every banned phrase found."""
    problems = []
    for where, text in texts.items():
        for pattern, advice in phrases:
            for m in re.finditer(pattern, text, re.I):
                problems.append(f"{where}: '{m.group(0)}' ({advice})")
    return problems


def check_one_liners(descriptions):
    problems = []
    for key, text in descriptions.items():
        for paragraph in text.split("\n\n"):
            if SCRIPTED_LOC.match(paragraph):
                continue
            parts = sentences(paragraph)
            if len(parts) == 1 and len(words(parts[0])) < ONE_LINER_WORDS:
                problems.append(f"{key}: one-line paragraph '{paragraph.strip()}'")
    return problems


def check_narration(descriptions):
    problems = []
    for key, text in descriptions.items():
        told = narration(strip_markup(text))
        for mark, rule in (("?", "a rhetorical question"), ("!", "an exclamation mark")):
            if mark in told:
                problems.append(f"{key}: {rule} in narration")
    return problems


def check_plain_english(texts):
    problems = []
    for where, paragraphs in texts.items():
        for paragraph in paragraphs:
            for m in INTENSIFIERS.finditer(paragraph):
                problems.append(f"{where}: intensifier '{m.group(0)}'")
            for m in IZE.finditer(paragraph):
                if m.group(1).lower() not in IZE_ALLOWED:
                    problems.append(f"{where}: American spelling '{m.group(0)}' (use -ise)")
            for sentence in sentences(paragraph):
                n = len(words(sentence))
                if n > MAX_SENTENCE_WORDS:
                    problems.append(f"{where}: sentence of {n} words: '{sentence[:70]}...'")
    return problems


def check_number_words(texts):
    problems = []
    for where, paragraphs in texts.items():
        for paragraph in paragraphs:
            told = re.sub(r'"[^"]*"', "", narration(paragraph))
            told = re.sub(r"\b(twenty|thirty|forty|fifty)-(one|two|three|four|five|six|seven|eight|nine)"
                          r"\s+(?:past|to)\b", "", told, flags=re.I)
            for m in NUMBER_WORDS.finditer(told):
                problems.append(f"{where}: '{m.group(0)}' (figures for 10 and above)")
    return problems


def check_terms(texts):
    problems = []
    for where, text in texts.items():
        for pattern, advice in FORBIDDEN_TERMS.items():
            for m in re.finditer(pattern, text):
                problems.append(f"{where}: '{m.group(0)}' ({advice})")
    return problems


class GuideTests(unittest.TestCase):
    def setUp(self):
        self.guide = GUIDE.read_text(encoding="utf-8")

    def test_banned_table_is_read(self):
        phrases = banned_phrases(self.guide)
        self.assertGreaterEqual(len(phrases), 15, "the §6 table was not found or has lost rows")
        for pattern, _ in phrases:
            re.compile(pattern)

    def test_texts_listed_in_section_10_are_the_ones_checked(self):
        listed = section(self.guide, 10)
        for path in (TIMELINE, CHARACTERS, PROLOGUE):
            self.assertIn(str(path.relative_to(REPO)), listed)
        for name in ("Boris III", "Stoyan Kantardzhiev", "Boyan Danailov", "Nadezhda Rusinova",
                     "Kalin Nedev", "BUR_prologue.1", "BUR_prologue.5"):
            self.assertIn(name, listed)


class RewrittenTextsTests(unittest.TestCase):
    """The texts of §10 follow the guide."""

    @classmethod
    def setUpClass(cls):
        cls.phrases = banned_phrases(GUIDE.read_text(encoding="utf-8"))
        cls.timeline = TIMELINE.read_text(encoding="utf-8")
        cls.characters = character_sections(CHARACTERS.read_text(encoding="utf-8"), MAIN_CHARACTERS)
        cls.events = event_texts(read_loc(PROLOGUE), EVENTS)
        cls.descriptions = {k: v for k, v in cls.events.items() if k.endswith(".d")}

    def all_texts(self):
        texts = {"timeline.md": self.timeline}
        texts.update({f"characters.md ({n})": t for n, t in self.characters.items()})
        texts.update(self.events)
        return texts

    def test_every_listed_text_is_present(self):
        self.assertEqual(set(self.characters), set(MAIN_CHARACTERS))
        for event in EVENTS:
            self.assertIn(event + ".d", self.descriptions)

    def test_no_banned_phrase(self):
        problems = check_banned(self.all_texts(), self.phrases)
        self.assertEqual(problems, [], "\n".join(problems))

    def test_no_one_line_paragraph_in_event_descriptions(self):
        problems = check_one_liners(self.descriptions)
        self.assertEqual(problems, [], "\n".join(problems))

    def test_no_question_or_exclamation_in_narration(self):
        problems = check_narration(self.descriptions)
        self.assertEqual(problems, [], "\n".join(problems))

    def test_plain_english(self):
        texts = {"timeline.md": prose_lines(self.timeline)}
        texts.update({f"characters.md ({n})": prose_lines(t) for n, t in self.characters.items()})
        texts.update({k: v.split("\n\n") for k, v in self.events.items()})
        problems = check_plain_english(texts)
        self.assertEqual(problems, [], "\n".join(problems))

    def test_numbers_in_figures(self):
        texts = {"timeline.md": prose_lines(self.timeline)}
        texts.update({f"characters.md ({n})": prose_lines(t) for n, t in self.characters.items()})
        texts.update({k: v.split("\n\n") for k, v in self.events.items()})
        problems = check_number_words(texts)
        self.assertEqual(problems, [], "\n".join(problems))

    def test_assembly_terms(self):
        problems = check_terms(self.all_texts())
        self.assertEqual(problems, [], "\n".join(problems))


# Every text in the mod (§10, since release 0.5).
LOC_DIR = REPO / "localisation/english"
LORE_FILES = sorted((REPO / "docs/lore").glob("*.md")) + [REPO / "docs/release/LORE.md",
                                                           REPO / "docs/release/README.md"]


class WholeCorpusTests(unittest.TestCase):
    """Every localisation entry and every lore file follows the guide (§10)."""

    @classmethod
    def setUpClass(cls):
        cls.phrases = banned_phrases(GUIDE.read_text(encoding="utf-8"))
        cls.loc = {}
        for path in sorted(LOC_DIR.glob("*.yml")):
            for key, text in read_loc(path).items():
                cls.loc[f"{path.name} {key}"] = text
        cls.lore = {str(p.relative_to(REPO)): p.read_text(encoding="utf-8") for p in LORE_FILES}
        cls.descriptions = {k: v for k, v in cls.loc.items() if k.endswith(".d")}

    def full_texts(self):
        return {**self.loc, **self.lore}

    def paragraphs(self):
        texts = {k: v.split("\n\n") for k, v in self.loc.items()}
        texts.update({k: prose_lines(v) for k, v in self.lore.items()})
        return texts

    def test_the_corpus_is_read(self):
        self.assertGreater(len(self.loc), 1000, "the localisation files were not read")
        self.assertGreaterEqual(len(self.lore), 9)
        self.assertGreater(len(self.descriptions), 100)

    def test_no_banned_phrase(self):
        problems = check_banned(self.full_texts(), self.phrases)
        self.assertEqual(problems, [], "\n".join(problems))

    def test_no_one_line_paragraph_in_event_descriptions(self):
        problems = check_one_liners(self.descriptions)
        self.assertEqual(problems, [], "\n".join(problems))

    def test_no_question_or_exclamation_in_narration(self):
        problems = check_narration(self.descriptions)
        self.assertEqual(problems, [], "\n".join(problems))

    def test_plain_english(self):
        problems = check_plain_english(self.paragraphs())
        self.assertEqual(problems, [], "\n".join(problems))

    def test_numbers_in_figures(self):
        problems = check_number_words(self.paragraphs())
        self.assertEqual(problems, [], "\n".join(problems))

    def test_assembly_terms(self):
        problems = check_terms(self.full_texts())
        self.assertEqual(problems, [], "\n".join(problems))


class PlantedErrorTests(unittest.TestCase):
    """Each check finds an error planted in otherwise clean text."""

    @classmethod
    def setUpClass(cls):
        cls.phrases = banned_phrases(GUIDE.read_text(encoding="utf-8"))

    def test_banned_phrase(self):
        for planted in ("Dark forces gathered in Sofia.", "Little did they know what was coming.",
                        "The country stood at a crossroads.", "Everything changed that night.",
                        "It was an ominous silence."):
            with self.subTest(planted=planted):
                self.assertTrue(check_banned({"planted": planted}, self.phrases))
        self.assertFalse(check_banned({"clean": "Lomov came to Vrana on 5 January."}, self.phrases))

    def test_one_liner(self):
        text = "Lomov came to Vrana on 5 January and stayed fifty minutes.\n\nThe Tsar had not slept."
        self.assertTrue(check_one_liners({"planted.d": text}))
        clean = "Lomov came to Vrana on 5 January and stayed fifty minutes. He left at four."
        self.assertFalse(check_one_liners({"clean.d": clean}))

    def test_question_and_exclamation(self):
        self.assertTrue(check_narration({"planted.d": "Who could have known what he meant?"}))
        self.assertTrue(check_narration({"planted.d": "The Tsar was dead!"}))
        self.assertFalse(check_narration({"clean.d": "“Who took it out?” she asked. §YTooltip.§!"}))

    def test_plain_english(self):
        self.assertTrue(check_plain_english({"planted": ["He was very tired."]}))
        self.assertTrue(check_plain_english({"planted": ["They organized the vote."]}))
        long_sentence = " ".join(["word"] * (MAX_SENTENCE_WORDS + 1)) + "."
        self.assertTrue(check_plain_english({"planted": [long_sentence]}))
        self.assertFalse(check_plain_english({"clean": ["They organised the vote. The size was 41."]}))

    def test_number_words(self):
        self.assertTrue(check_number_words({"planted": ["About forty villagers were shot."]}))
        self.assertTrue(check_number_words({"planted": ["He served twelve years in Sliven."]}))
        clean = ["At twenty past six he left. “Ten days,” he said. The paper called it \"Nineteen Hours\"."]
        self.assertFalse(check_number_words({"clean": clean}))
        self.assertFalse(check_number_words({"clean": ["The meeting began at ten o'clock."]}))

    def test_assembly_terms(self):
        self.assertTrue(check_terms({"planted": "a joint session of the Assembly"}))
        self.assertTrue(check_terms({"planted": "the Speaker of the Assembly"}))
        self.assertFalse(check_terms({"clean": "a special sitting of the Assembly"}))

    def test_one_liner_ignores_scripted_localisation(self):
        text = "[BUR_GetBureauReport]\n\nThe report arrives in two copies, as everything from Kazanlak does."
        self.assertFalse(check_one_liners({"clean.d": text}))

    def test_block_quotes_are_split_into_sentences(self):
        quoted = "> He breaks with the Axis in 1944.\n> The army " + " ".join(["holds"] * 35) + "."
        self.assertEqual(check_plain_english({"clean": prose_lines(quoted)}), [])

    def test_variables_are_not_questions(self):
        text = "The count was [?BUR_vote_yes|0] for and [?BUR_vote_no|0] against. The Chairman read it twice."
        self.assertFalse(check_narration({"clean.d": text}))
        self.assertTrue(check_narration({"bad.d": "Who counted the votes? The Chairman did."}))

    def test_one_liner_ignores_abbreviations(self):
        text = "Prof. Nedev sent the figures to Vrana by courier on 1 January."
        self.assertFalse(check_one_liners({"clean.d": text}))


if __name__ == "__main__":
    unittest.main()
