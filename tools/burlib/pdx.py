"""Parser for Paradox (Clausewitz) script files: .txt, .gfx, .gui.

The parser is forgiving: it always returns a tree, and records problems (unbalanced braces, a key
with no value, an unterminated string) in `ParseResult.errors` with line numbers, so the validator
can report every problem in one run instead of stopping at the first.

Tree model
    Block   ordered list of entries; `line` is where "{" stands, `end_line` where "}" stands
    Pair    key, operator, value (Scalar or Block), line
    Scalar  a token or a quoted string, with its line

A block may mix pairs and bare scalars, e.g. `{ BUL YUG }` or `color = { 90 25 110 }`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterator, Optional, Union

OPERATORS = ("?=", "<=", ">=", "!=", "==", "=", "<", ">")
# Words that introduce a typed block: `color = rgb { 1 2 3 }`.
TYPED_BLOCK_WORDS = {"rgb", "RGB", "hsv", "HSV", "hsv360", "HSV360"}


@dataclass
class Scalar:
    text: str
    line: int
    quoted: bool = False

    def __str__(self) -> str:  # pragma: no cover - debugging aid
        return f'"{self.text}"' if self.quoted else self.text


@dataclass
class Block:
    line: int
    end_line: int = 0
    entries: list = field(default_factory=list)
    tag: Optional[str] = None  # "rgb" / "hsv" for typed blocks

    # -- access helpers -------------------------------------------------
    def pairs(self) -> Iterator["Pair"]:
        for e in self.entries:
            if isinstance(e, Pair):
                yield e

    def scalars(self) -> Iterator[Scalar]:
        for e in self.entries:
            if isinstance(e, Scalar):
                yield e

    def get_all(self, key: str) -> list["Pair"]:
        return [p for p in self.pairs() if p.key == key]

    def get(self, key: str) -> Optional["Pair"]:
        for p in self.pairs():
            if p.key == key:
                return p
        return None

    def value(self, key: str) -> Optional[str]:
        """Text of the first scalar value for `key`, or None."""
        p = self.get(key)
        if p is not None and isinstance(p.value, Scalar):
            return p.value.text
        return None

    def block(self, key: str) -> Optional["Block"]:
        p = self.get(key)
        if p is not None and isinstance(p.value, Block):
            return p.value
        return None

    def is_empty(self) -> bool:
        return not self.entries


@dataclass
class Pair:
    key: str
    op: str
    value: Union[Scalar, Block]
    line: int
    key_quoted: bool = False


@dataclass
class ParseError:
    line: int
    code: str
    message: str


@dataclass
class ParseResult:
    root: Block
    errors: list[ParseError]


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

@dataclass
class Token:
    kind: str  # "{", "}", "op", "atom", "str"
    text: str
    line: int
    indent: int  # leading whitespace width of the token's line (tabs count as 4)
    first_on_line: bool


def _line_indents(text: str) -> list[int]:
    out = []
    for raw in text.split("\n"):
        width = 0
        for ch in raw:
            if ch == "\t":
                width += 4
            elif ch == " ":
                width += 1
            else:
                break
        out.append(width)
    return out


_TOKEN = re.compile(r"""
     (?P<nl>\n)
    |(?P<ws>[ \t\r\ufeff]+)
    |(?P<comment>\#[^\n]*)
    |(?P<brace>[{}])
    |(?P<str>"(?:\\.|[^"\\])*")
    |(?P<ustr>"(?:\\.|[^"\\])*\Z)
    |(?P<op>\?=|<=|>=|!=|==|=|<|>)
    |(?P<math>@\[[^\]]*\])
    |(?P<atom>[^ \t\r\n{}=<>!?\#"]+)
    |(?P<bad>.)
""", re.X | re.S)
_ESCAPE = re.compile(r"\\(.)", re.S)


def tokenize(text: str, errors: list[ParseError]) -> list[Token]:
    """Split script text into tokens. Regex-driven so that vanilla-sized files stay fast."""
    tokens: list[Token] = []
    indents = _line_indents(text)
    line = 1
    last_line_with_token = 0
    for m in _TOKEN.finditer(text):
        kind = m.lastgroup
        if kind == "nl":
            line += 1
            continue
        if kind in ("ws", "comment"):
            continue
        tok = m.group()
        start_line = line
        if kind == "brace":
            kind = tok
        elif kind in ("str", "ustr"):
            if kind == "ustr":
                errors.append(ParseError(line, "UNTERMINATED_STRING", "string opened here is never closed"))
                body = tok[1:]
            else:
                body = tok[1:-1]
            line += tok.count("\n")
            tok = _ESCAPE.sub(r"\1", body) if "\\" in body else body
            kind = "str"
        elif kind == "math":
            line += tok.count("\n")
            kind = "atom"
        elif kind == "bad":
            errors.append(ParseError(line, "BAD_CHARACTER", f"unexpected character {tok!r}"))
            continue
        first = last_line_with_token != start_line
        last_line_with_token = start_line
        indent = indents[start_line - 1] if start_line - 1 < len(indents) else 0
        tokens.append(Token(kind, tok, start_line, indent, first))
    return tokens


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

class _Parser:
    def __init__(self, tokens: list[Token], errors: list[ParseError]):
        self.toks = tokens
        self.pos = 0
        self.errors = errors
        self.open_stack: list[Token] = []
        self.indent_hint: Optional[int] = None  # first line where a "}" is mis-indented

    def peek(self, k: int = 0) -> Optional[Token]:
        p = self.pos + k
        return self.toks[p] if p < len(self.toks) else None

    def take(self) -> Token:
        t = self.toks[self.pos]
        self.pos += 1
        return t

    def parse_root(self) -> Block:
        root = Block(line=1)
        while self.peek() is not None:
            t = self.peek()
            if t.kind == "}":
                self.take()
                self.errors.append(ParseError(t.line, "UNBALANCED_BRACE",
                                              "'}' with no matching '{' (one '}' too many)"))
                continue
            self.parse_entry(root)
        root.end_line = self.toks[-1].line if self.toks else 1
        return root

    def parse_block_body(self, opener: Token) -> Block:
        blk = Block(line=opener.line)
        self.open_stack.append(opener)
        while True:
            t = self.peek()
            if t is None:
                blk.end_line = self.toks[-1].line if self.toks else opener.line
                # Reported once per unclosed block by the caller (outermost first).
                return blk
            if t.kind == "}":
                self.take()
                if t.first_on_line and self.indent_hint is None and t.indent != opener.indent:
                    self.indent_hint = t.line
                blk.end_line = t.line
                self.open_stack.pop()
                return blk
            self.parse_entry(blk)

    def parse_value(self, after: Token) -> Union[Scalar, Block, None]:
        t = self.peek()
        if t is None:
            self.errors.append(ParseError(after.line, "MISSING_VALUE", "operator with no value after it"))
            return None
        if t.kind == "{":
            self.take()
            return self.parse_block_body(t)
        if t.kind in ("atom", "str"):
            self.take()
            nxt = self.peek()
            if t.kind == "atom" and t.text in TYPED_BLOCK_WORDS and nxt is not None and nxt.kind == "{":
                self.take()
                blk = self.parse_block_body(nxt)
                blk.tag = t.text.lower()
                return blk
            return Scalar(t.text, t.line, quoted=(t.kind == "str"))
        if t.kind == "}":
            self.errors.append(ParseError(t.line, "MISSING_VALUE", "operator followed by '}'"))
            return None
        # another operator
        self.take()
        self.errors.append(ParseError(t.line, "DOUBLE_OPERATOR", f"unexpected operator {t.text!r}"))
        return self.parse_value(t)

    def parse_entry(self, blk: Block) -> None:
        t = self.take()
        if t.kind == "{":
            # anonymous block (lists of blocks, e.g. inside `random_list` options or arrays)
            inner = self.parse_block_body(t)
            blk.entries.append(Pair("", "", inner, t.line))
            return
        if t.kind == "op":
            self.errors.append(ParseError(t.line, "MISSING_KEY", f"operator {t.text!r} with no key before it"))
            self.parse_value(t)
            return
        nxt = self.peek()
        if nxt is not None and nxt.kind == "op":
            op = self.take()
            val = self.parse_value(op)
            if val is not None:
                blk.entries.append(Pair(t.text, op.text, val, t.line, key_quoted=(t.kind == "str")))
            return
        if nxt is not None and nxt.kind == "{" and t.kind == "atom" and t.text in TYPED_BLOCK_WORDS:
            self.take()
            inner = self.parse_block_body(nxt)
            inner.tag = t.text.lower()
            blk.entries.append(Pair("", "", inner, t.line))
            return
        blk.entries.append(Scalar(t.text, t.line, quoted=(t.kind == "str")))


def parse_text(text: str) -> ParseResult:
    errors: list[ParseError] = []
    tokens = tokenize(text, errors)
    p = _Parser(tokens, errors)
    root = p.parse_root()
    if p.open_stack:
        hint = ""
        if p.indent_hint is not None:
            hint = f"; a '}}' is probably missing before line {p.indent_hint} (indentation stops matching there)"
        for opener in p.open_stack:
            errors.append(ParseError(opener.line, "UNBALANCED_BRACE",
                                     f"'{{' opened here is never closed{hint}"))
    errors.sort(key=lambda e: e.line)
    return ParseResult(root, errors)


def read_text(path) -> tuple[str, Optional[str]]:
    """Read a script file. Returns (text, encoding problem or None).

    Paradox script is UTF-8; a BOM is tolerated. Bytes that are not UTF-8 are decoded as cp1252 so
    the file can still be checked, and the problem is reported.
    """
    with open(path, "rb") as fh:
        data = fh.read()
    try:
        return data.decode("utf-8-sig"), None
    except UnicodeDecodeError as exc:
        line = data[: exc.start].count(b"\n") + 1
        return data.decode("cp1252", errors="replace"), f"not valid UTF-8 (first bad byte on line {line})"


def parse_file(path) -> tuple[ParseResult, Optional[str]]:
    text, enc_problem = read_text(path)
    return parse_text(text), enc_problem


# ---------------------------------------------------------------------------
# Walking
# ---------------------------------------------------------------------------

def walk(block: Block, parents: tuple = ()) -> Iterator[tuple[Pair, tuple]]:
    """Yield every Pair in the tree with the tuple of its ancestor pairs (outermost first)."""
    for e in block.entries:
        if isinstance(e, Pair):
            yield e, parents
            if isinstance(e.value, Block):
                yield from walk(e.value, parents + (e,))


def scalar_values(value) -> list[Scalar]:
    """The scalar(s) a pair's value holds: itself, or the bare scalars of a list block."""
    if isinstance(value, Scalar):
        return [value]
    if isinstance(value, Block):
        return list(value.scalars())
    return []
