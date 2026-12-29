from __future__ import annotations

import re
from dataclasses import dataclass, field, replace

from ui_react.scan import blank, token_end, without_comments

NAME = re.compile(r"[A-Za-z_$][\w$.:-]*")
OPENING = re.compile(r"<(?:>|[A-Za-z_$])")
GENERIC = re.compile(r"<[\w$]+\s*(?:,|\bextends\b|=)")
TYPE_ARGUMENTS = re.compile(r"\s*<[^<>]*>")
SPACE = re.compile(r"\s*")
LAST_WORD = re.compile(r"(?<![\w$.])[A-Za-z]+$")
LITERAL = re.compile(r"""(['"`])((?:(?!\1|\\|\$\{).)*)\1""", re.S)
WORD = re.compile(r"""['"`]([^'"`]*)['"`]|[{,]\s*([\w-]+)\s*(?=[:,}])|\b[\w$]+\.([A-Za-z_][\w$]*)""")
BEFORE_JSX = frozenset("(,=:[!&|?{>")
WORDS_BEFORE_JSX = frozenset({"return", "default", "yield"})
OPEN, SHUT = frozenset("([{"), frozenset(")]}")
TEXT, CODE, SPREAD, FLAG = "text", "code", "spread", "flag"
CHILDREN = "children"


@dataclass(frozen=True)
class Attribute:
    name: str
    value: str
    kind: str
    quoted: bool = False
    markup: bool = False


@dataclass(frozen=True)
class Tag:
    name: str
    offset: int
    attributes: tuple[Attribute, ...]
    parents: tuple[str, ...]
    path: tuple[int, ...]
    via: str = CHILDREN
    filled: bool = False
    body: tuple[int, int] = (0, 0)

    def get(self, name: str) -> Attribute | None:
        return next((item for item in self.attributes if item.name == name), None)

    def given(self, name: str) -> bool:
        item = self.get(name)
        return item is not None and not (item.kind == CODE and item.value == "false")

    @property
    def spread(self) -> bool:
        return any(item.kind == SPREAD for item in self.attributes)

    @property
    def component(self) -> bool:
        return self.name[0].isupper() or "." in self.name

    @property
    def root(self) -> int:
        return self.path[0]

    @property
    def conditional(self) -> bool:
        return len(self.path) > 1

    def follows(self, other: Tag) -> bool:
        return self.path[: len(other.path)] == other.path

    @property
    def classes(self) -> frozenset[str]:
        item = self.get("className") or self.get("class")
        if item is None:
            return frozenset()
        if item.kind == TEXT:
            return frozenset(item.value.split())
        return frozenset(name for found in WORD.findall(item.value) for part in found for name in part.split())


@dataclass
class Page:
    text: str
    tags: list[Tag] = field(default_factory=list)

    def blocks(self, name: str) -> list[Tag]:
        return [tag for tag in self.tags if tag.name == name and tag.body != (0, 0)]


@dataclass(frozen=True)
class Inside:
    parents: tuple[str, ...] = ()
    path: tuple[int, ...] = ()
    via: str = CHILDREN


def _skip(text: str, at: int) -> int:
    found = SPACE.match(text, at)
    return found.end() if found else at


def _literal(code: str) -> str | None:
    found = LITERAL.fullmatch(code)
    return found.group(2) if found else None


class _Reader:
    def __init__(self, page: Page) -> None:
        self.page, self.text = page, page.text

    def read(self) -> None:
        self._code(0, Inside(), closed=False)
        self.page.tags.sort(key=lambda tag: tag.offset)

    def _opens(self, at: int, last: int) -> bool:
        if not OPENING.match(self.text, at) or GENERIC.match(self.text, at):
            return False
        before = self.text[max(0, last - 20) : last]
        word = LAST_WORD.search(before)
        return not before or before[-1] in BEFORE_JSX or bool(word and word.group() in WORDS_BEFORE_JSX)

    def _code(self, start: int, inside: Inside, *, closed: bool) -> tuple[int, bool]:
        at, last, depth, plain, markup = start, start, 0, True, False
        while at < len(self.text):
            char, end = self.text[at], token_end(self.text, at)
            if end > at:
                comment = self.text.startswith(("//", "/*"), at)
                at, last, plain = end, last if comment else end, plain and comment
                continue
            if char == "<" and self._opens(at, last):
                own = inside if plain and inside.path else replace(inside, path=(*inside.path, at))
                found = self._element(at, own)
                if found:
                    at = last = found
                    markup = True
                    continue
            if char == "}" and depth == 0 and closed:
                return at + 1, markup
            depth += (char in OPEN) - (char in SHUT and depth > 0)
            at += 1
            if not char.isspace():
                last, plain = at, plain and char == "("
        return len(self.text), markup

    def _element(self, start: int, inside: Inside) -> int:
        if self.text.startswith("<>", start):
            return self._children(start + 2, inside)[0]
        name = NAME.match(self.text, start + 1)
        if name is None:
            return 0
        mark = len(self.page.tags)
        types = TYPE_ARGUMENTS.match(self.text, name.end())
        within = Inside((*inside.parents, name.group()), inside.path)
        attributes, at, closed = self._attributes(types.end() if types else name.end(), within)
        filled, end = False, at
        if not closed:
            if f"</{name.group()}" not in self.text[at:]:
                del self.page.tags[mark:]
                return 0
            end, filled = self._children(at, within)
        body = self._body(at, end) if name.group() in ("style", "script") and filled else (0, 0)
        tag = Tag(name.group(), start, attributes, inside.parents, inside.path, inside.via, filled, body)
        self.page.tags.append(tag)
        return end

    def _body(self, start: int, end: int) -> tuple[int, int]:
        stop = self.text.rfind("</", start, end)
        inner = self.text[start:stop]
        code = inner.strip()
        if code.startswith("{") and _literal(code[1:-1].strip()) is not None:
            quote = code[1:-1].strip()[0]
            return start + inner.index(quote) + 1, start + inner.rindex(quote)
        return start, stop

    def _children(self, at: int, inside: Inside) -> tuple[int, bool]:
        filled = False
        while at < len(self.text):
            char = self.text[at]
            if self.text.startswith("</", at):
                end = self.text.find(">", at)
                return (len(self.text) if end < 0 else end + 1), filled
            if char == "{":
                end, _ = self._code(at + 1, inside, closed=True)
                filled = filled or bool(without_comments(self.text[at + 1 : end - 1]).strip())
                at = end
            elif char == "<" and OPENING.match(self.text, at) and (end := self._element(at, inside)):
                filled, at = True, end
            else:
                filled = filled or not char.isspace()
                at += 1
        return at, filled

    def _attributes(self, at: int, inside: Inside) -> tuple[tuple[Attribute, ...], int, bool]:
        out: list[Attribute] = []
        while (at := _skip(self.text, at)) < len(self.text):
            if self.text[at] == ">":
                return tuple(out), at + 1, False
            if self.text.startswith("/>", at):
                return tuple(out), at + 2, True
            name = NAME.match(self.text, at)
            comment = token_end(self.text, at) if self.text[at] == "/" else at
            if self.text[at] == "{":
                end, _ = self._code(at + 1, inside, closed=True)
                out.append(Attribute("", self.text[at + 1 : end - 1].strip(), SPREAD))
                at = end
            elif name:
                item, at = self._named(name, inside)
                out.append(item)
            else:
                at = max(comment, at + 1)
        return tuple(out), at, True

    def _named(self, name: re.Match[str], inside: Inside) -> tuple[Attribute, int]:
        equals = _skip(self.text, name.end())
        if self.text[equals : equals + 1] != "=":
            return Attribute(name.group(), "", FLAG), name.end()
        start = _skip(self.text, equals + 1)
        char = self.text[start : start + 1]
        if char in ('"', "'"):
            end = self.text.find(char, start + 1)
            end = len(self.text) if end < 0 else end
            return Attribute(name.group(), self.text[start + 1 : end], TEXT, quoted=True), end + 1
        if char != "{":
            return Attribute(name.group(), "", FLAG), start
        end, markup = self._code(start + 1, replace(inside, via=name.group()), closed=True)
        code = self.text[start + 1 : end - 1].strip()
        literal = _literal(code)
        if literal is not None:
            return Attribute(name.group(), literal, TEXT), end
        return Attribute(name.group(), code, CODE, markup=markup), end


def page(text: str) -> Page:
    out = Page(text)
    _Reader(out).read()
    return out


def only(text: str, spans: list[tuple[int, int]]) -> str:
    out, at = [], 0
    for begin, end in sorted(spans):
        out += [blank(text[at:begin]), text[begin:end]]
        at = end
    return "".join([*out, blank(text[at:])])
