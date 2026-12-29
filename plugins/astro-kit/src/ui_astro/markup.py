from __future__ import annotations

import re
from dataclasses import dataclass, field

from ui_astro.scan import blank, close, token_end

FENCE = re.compile(r"\s*---[^\S\n]*\n")
FENCE_END = re.compile(r"^---[^\S\n]*$", re.M)
NAME = re.compile(r"[A-Za-z][\w.:-]*")
ATTRIBUTE = re.compile(r"[^\s=/>{}\"'`]+")
UNQUOTED = re.compile(r"[^\s>]+")
SPACE = re.compile(r"\s*")
RAW = frozenset({"script", "style"})
VOID = frozenset(
    ("area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr")
)
TEXT, CODE, SPREAD, FLAG = "text", "code", "spread", "flag"
EXPRESSION = "{"


@dataclass(frozen=True)
class Attribute:
    name: str
    value: str
    kind: str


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
        return self.name[0].isupper()


@dataclass
class Page:
    text: str
    front: tuple[int, int] = (0, 0)
    tags: list[Tag] = field(default_factory=list)

    def blocks(self, name: str) -> list[Tag]:
        return [tag for tag in self.tags if tag.name == name and tag.body != (0, 0)]


def _value(text: str, at: int) -> tuple[str, str, int]:
    char = text[at : at + 1]
    if char == "{":
        end = close(text, at)
        return text[at + 1 : end - 1].strip(), CODE, end
    if char in ('"', "'"):
        end = text.find(char, at + 1)
        end = len(text) if end < 0 else end
        return text[at + 1 : end], TEXT, end + 1
    if char == "`":
        end = token_end(text, at)
        return text[at:end], CODE, end
    found = UNQUOTED.match(text, at)
    return (found.group(), TEXT, found.end()) if found else ("", TEXT, at + 1)


def _braced(text: str, at: int) -> tuple[Attribute, int]:
    end = close(text, at)
    inner = text[at + 1 : end - 1].strip()
    kind = SPREAD if inner.startswith("...") else CODE
    return Attribute("" if kind == SPREAD else inner, inner, kind), end


def _named(text: str, name: re.Match[str]) -> tuple[Attribute, int]:
    equals = _skip(text, name.end())
    if text[equals : equals + 1] != "=":
        return Attribute(name.group(), "", FLAG), name.end()
    value, kind, end = _value(text, _skip(text, equals + 1))
    return Attribute(name.group(), value, kind), end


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
    def __init__(self, page: Page, at: int) -> None:
        self.page, self.text, self.at = page, page.text, at
        self.stack: list[str] = []
        self.opened: list[int] = []

    def read(self) -> None:
        while self.at < len(self.text):
            char = self.text[self.at]
            if self.text.startswith("<!--", self.at):
                end = self.text.find("-->", self.at)
                self.at = len(self.text) if end < 0 else end + 3
            elif char == "<" and self._markup():
                continue
            elif self.stack and self.stack[-1] == EXPRESSION:
                self._code(char)
            else:
                self._words(char)

    def _code(self, char: str) -> None:
        end = token_end(self.text, self.at)
        if end > self.at:
            self.at = end
        elif char == "{":
            self._open()
        elif char == "}":
            self._shut()
        else:
            self.at += 1

    def _words(self, char: str) -> None:
        if char == "{":
            self._open()
        elif char == "}" and EXPRESSION in self.stack:
            self._shut()
        else:
            self.at += 1

    def _open(self) -> None:
        self.stack.append(EXPRESSION)
        self.opened.append(self.at)
        self.at += 1

    def _shut(self) -> None:
        while self.stack and self.stack.pop() != EXPRESSION:
            pass
        self.opened.pop()
        self.at += 1

    def _markup(self) -> bool:
        text, at = self.text, self.at
        code = bool(self.stack) and self.stack[-1] == EXPRESSION
        if code and (text[at - 1].isalnum() or text[at - 1] in "_$"):
            return False
        if text.startswith("</", at):
            return self._end_tag()
        if text.startswith("<>", at):
            self.stack.append("")
            self.at += 2
            return True
        name = NAME.match(text, at + 1)
        if name:
            self._start_tag(name)
        return bool(name)

    def _end_tag(self) -> bool:
        end = self.text.find(">", self.at)
        name = self.text[self.at + 2 : end].strip()
        inner = self.stack[self._edge() :]
        if name in inner:
            while self.stack.pop() != name:
                pass
        self.at = len(self.text) if end < 0 else end + 1
        return True

    def _edge(self) -> int:
        places = [at for at, item in enumerate(self.stack) if item == EXPRESSION]
        return places[-1] + 1 if places else 0

    def _start_tag(self, found: re.Match[str]) -> None:
        name, offset = found.group(), self.at
        attributes, self.at, closed = _attributes(self.text, found.end())
        body = (0, 0)
        if name in RAW and not closed:
            end = self.text.find(f"</{name}", self.at)
            end = len(self.text) if end < 0 else end
            body, self.at = (self.at, end), end
        elif not closed and name not in VOID:
            self.stack.append(name)
        parents = tuple(item for item in self.stack if item and item != EXPRESSION)
        parents = parents[:-1] if not closed and name not in VOID | RAW else parents
        branch = self.opened[0] if self.opened else None
        self.page.tags.append(Tag(name, offset, attributes, parents, branch, body))


def page(text: str) -> Page:
    out = Page(text)
    start = FENCE.match(text)
    end = FENCE_END.search(text, start.end()) if start else None
    if start and end:
        out.front = (start.end(), end.start())
    _Reader(out, end.end() if start and end else 0).read()
    return out


def only(text: str, spans: list[tuple[int, int]]) -> str:
    out, at = [], 0
    for begin, end in sorted(spans):
        out += [blank(text[at:begin]), text[begin:end]]
        at = end
    return "".join([*out, blank(text[at:])])
