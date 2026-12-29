from __future__ import annotations

import re
from dataclasses import dataclass, field

from ui_svelte.scan import blank, close, token_end

NAME = re.compile(r"[A-Za-z][\w.:-]*")
ATTRIBUTE = re.compile(r"[^\s=/>{}\"'`]+")
UNQUOTED = re.compile(r"[^\s>]+")
SPACE = re.compile(r"\s*")
BLOCK_END = re.compile(r"\{/\s*\w+\s*\}")
SNIPPET = re.compile(r"\{#snippet\s+([A-Za-z_$][\w$]*)")
WORD = re.compile(r"""['"`]([^'"`]*)['"`]|[{,]\s*([\w-]+)\s*(?=[:,}])""")
RAW = frozenset({"script", "style"})
VOID = frozenset(
    ("area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr")
)
TEXT, CODE, SPREAD, FLAG = "text", "code", "spread", "flag"
BLOCK = "{"


@dataclass(frozen=True)
class Attribute:
    name: str
    value: str
    kind: str
    quoted: bool = False


@dataclass(frozen=True)
class Tag:
    name: str
    offset: int
    attributes: tuple[Attribute, ...]
    parents: tuple[str, ...]
    branch: int | None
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
    def classes(self) -> frozenset[str]:
        item = self.get("class")
        if item is None:
            return frozenset()
        if item.kind == TEXT:
            return frozenset(item.value.split())
        return frozenset(name for found in WORD.findall(item.value) for part in found for name in part.split())


@dataclass(frozen=True)
class Snippet:
    name: str
    offset: int
    parent: str


@dataclass(frozen=True)
class Code:
    text: str
    offset: int
    parents: tuple[str, ...]


@dataclass
class Page:
    text: str
    tags: list[Tag] = field(default_factory=list)
    snippets: list[Snippet] = field(default_factory=list)
    code: list[Code] = field(default_factory=list)

    def blocks(self, name: str) -> list[Tag]:
        return [tag for tag in self.tags if tag.name == name and tag.body != (0, 0)]


def _quoted(text: str, start: int) -> tuple[str, str, int]:
    at, kind = start + 1, TEXT
    while at < len(text) and text[at] != text[start]:
        if text[at] == "{":
            at, kind = close(text, at), CODE
        else:
            at += 1
    return text[start + 1 : at], kind, at + 1


def _value(text: str, at: int) -> tuple[str, str, int]:
    char = text[at : at + 1]
    if char == "{":
        end = close(text, at)
        return text[at + 1 : end - 1].strip(), CODE, end
    if char in ('"', "'"):
        return _quoted(text, at)
    found = UNQUOTED.match(text, at)
    return (found.group(), TEXT, found.end()) if found else ("", TEXT, at + 1)


def _braced(text: str, at: int) -> tuple[Attribute, int]:
    end = close(text, at)
    inner = text[at + 1 : end - 1].strip()
    if inner.startswith("..."):
        return Attribute("", inner, SPREAD), end
    return Attribute("@attach" if inner.startswith("@") else inner, inner, CODE), end


def _named(text: str, name: re.Match[str]) -> tuple[Attribute, int]:
    equals = _skip(text, name.end())
    if text[equals : equals + 1] != "=":
        return Attribute(name.group(), "", FLAG), name.end()
    start = _skip(text, equals + 1)
    value, kind, end = _value(text, start)
    return Attribute(name.group(), value, kind, text[start : start + 1] in ('"', "'")), end


def _skip(text: str, at: int) -> int:
    found = SPACE.match(text, at)
    return found.end() if found else at


def _attributes(text: str, at: int) -> tuple[tuple[Attribute, ...], int, bool]:
    out: list[Attribute] = []
    while (at := _skip(text, at)) < len(text):
        if text[at] == ">":
            return tuple(out), at + 1, False
        if text.startswith("/>", at):
            return tuple(out), at + 2, True
        comment = token_end(text, at) if text[at] == "/" else at
        if comment > at:
            at = comment
        elif text[at] == "{":
            item, at = _braced(text, at)
            out.append(item)
        elif name := ATTRIBUTE.match(text, at):
            item, at = _named(text, name)
            out.append(item)
        else:
            at += 1
    return tuple(out), at, True


class _Reader:
    def __init__(self, page: Page) -> None:
        self.page, self.text, self.at = page, page.text, 0
        self.stack: list[str] = []
        self.opened: list[int | None] = []

    def read(self) -> None:
        while self.at < len(self.text):
            char = self.text[self.at]
            if self.text.startswith("<!--", self.at):
                end = self.text.find("-->", self.at)
                self.at = len(self.text) if end < 0 else end + 3
            elif char == "{":
                self._braces()
            elif char != "<" or not self._markup():
                self.at += 1

    def _braces(self) -> None:
        shut = BLOCK_END.match(self.text, self.at)
        if shut:
            self._shut()
            self.at = shut.end()
            return
        start, self.at = self.at, close(self.text, self.at)
        self.page.code.append(Code(self.text[start + 1 : self.at - 1].strip(), start, self._parents()))
        if self.text.startswith("{#", start):
            self._open(start)

    def _open(self, start: int) -> None:
        snippet = SNIPPET.match(self.text, start)
        if snippet:
            parent = self.stack[-1] if self.stack and self.stack[-1] != BLOCK else ""
            self.page.snippets.append(Snippet(snippet.group(1), start, parent))
        self.stack.append(BLOCK)
        self.opened.append(None if snippet else start)

    def _shut(self) -> None:
        if self.opened:
            self.opened.pop()
            while self.stack.pop() != BLOCK:
                pass

    def _parents(self) -> tuple[str, ...]:
        return tuple(item for item in self.stack if item != BLOCK)

    def _markup(self) -> bool:
        if self.text.startswith("</", self.at):
            return self._end_tag()
        name = NAME.match(self.text, self.at + 1)
        if name:
            self._start_tag(name)
        return bool(name)

    def _end_tag(self) -> bool:
        end = self.text.find(">", self.at)
        name = self.text[self.at + 2 : end].strip()
        if name in self.stack[self._edge() :]:
            while self.stack.pop() != name:
                pass
        self.at = len(self.text) if end < 0 else end + 1
        return True

    def _edge(self) -> int:
        places = [at for at, item in enumerate(self.stack) if item == BLOCK]
        return places[-1] + 1 if places else 0

    def _start_tag(self, found: re.Match[str]) -> None:
        name, offset, parents = found.group(), self.at, self._parents()
        attributes, self.at, closed = _attributes(self.text, found.end())
        body = (0, 0)
        if name in RAW and not closed:
            end = self.text.find(f"</{name}", self.at)
            end = len(self.text) if end < 0 else end
            body, self.at = (self.at, end), end
        elif not closed and name not in VOID:
            self.stack.append(name)
        branch = next((at for at in self.opened if at is not None), None)
        self.page.tags.append(Tag(name, offset, attributes, parents, branch, body))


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
