from __future__ import annotations

import re
from typing import Any

BLOCK = re.compile(r"[|>][+-]?")
KEY = re.compile(r"""("[^"]*"|'[^']*'|[^:'"]+?)\s*:(?:\s+(.*))?""")
OPEN = {"[": "]", "{": "}"}


class NotRead(ValueError):
    pass


def _clean(text: str) -> str:
    quote = ""
    for at, char in enumerate(text):
        if quote:
            quote = "" if char == quote else quote
        elif char in "'\"":
            quote = char
        elif char == "#" and (at == 0 or text[at - 1].isspace()):
            return text[:at].rstrip()
    return text.rstrip()


def _plain(text: str) -> str:
    return text[1:-1] if len(text) > 1 and text[0] == text[-1] and text[0] in "'\"" else text


def _split(text: str, line: int) -> list[str]:
    parts, quote, start = [], "", 0
    for at, char in enumerate(text):
        if quote:
            quote = "" if char == quote else quote
        elif char in "'\"":
            quote = char
        elif char in "[]{}":
            raise NotRead(f"line {line} has a list in a list")
        elif char == ",":
            parts.append(text[start:at])
            start = at + 1
    return [part.strip() for part in [*parts, text[start:]] if part.strip()]


def _scalar(text: str, line: int) -> Any:
    if text[0] in "&*!":
        raise NotRead(f"line {line} has an anchor or a tag")
    if text[0] not in OPEN:
        return _plain(text)
    if text[-1] != OPEN[text[0]]:
        raise NotRead(f"line {line} has a list that does not end on its line")
    parts = _split(text[1:-1], line)
    if text[0] == "[":
        return [_plain(part) for part in parts]
    pairs = [KEY.fullmatch(part) for part in parts]
    if not all(pairs):
        raise NotRead(f"line {line} has a table that code cannot read")
    return {_plain(hit[1]): _plain(hit[2] or "") for hit in pairs if hit}


def _item(text: str) -> bool:
    return text == "-" or text.startswith("- ")


class _Reader:
    def __init__(self, text: str) -> None:
        self.rows = text.splitlines()
        self.at = 0

    def _peek(self) -> tuple[int, str] | None:
        while self.at < len(self.rows):
            row = self.rows[self.at]
            body = _clean(row.strip())
            if body:
                lead = row[: len(row) - len(row.lstrip())]
                if "\t" in lead:
                    raise NotRead(f"line {self.at + 1} starts with a tab")
                return len(lead), body
            self.at += 1
        return None

    def document(self) -> dict[str, Any]:
        first = self._peek()
        if first and first[1] == "---":
            self.at += 1
            first = self._peek()
        if first is None:
            return {}
        if first[0] or _item(first[1]):
            raise NotRead(f"line {self.at + 1} does not start a table")
        data = self._map(0)
        if self._peek() is not None:
            raise NotRead(f"line {self.at + 1} is not at the level of a key")
        return data

    def _map(self, indent: int) -> dict[str, Any]:
        out: dict[str, Any] = {}
        while (row := self._peek()) and row[0] == indent and not _item(row[1]):
            hit = KEY.fullmatch(row[1])
            if not hit:
                raise NotRead(f"line {self.at + 1} has no key")
            self.at += 1
            out[_plain(hit[1])] = self._value(hit[2] or "", indent)
        return out

    def _value(self, rest: str, indent: int) -> Any:
        if BLOCK.fullmatch(rest):
            return self._text(indent)
        if rest:
            return _scalar(rest, self.at)
        row = self._peek()
        if row and row[0] > indent:
            return self._list(row[0]) if _item(row[1]) else self._map(row[0])
        return self._list(indent) if row and row[0] == indent and _item(row[1]) else ""

    def _list(self, indent: int) -> list[Any]:
        out: list[Any] = []
        while (row := self._peek()) and row[0] == indent and _item(row[1]):
            rest = row[1][1:].lstrip()
            deeper = indent + len(row[1]) - len(rest)
            if not rest:
                self.at += 1
                out.append(self._value("", indent))
            elif KEY.fullmatch(rest) and rest[0] not in OPEN:
                self.rows[self.at] = " " * deeper + rest
                out.append(self._map(deeper))
            else:
                self.at += 1
                out.append(_scalar(rest, self.at))
        return out

    def _text(self, indent: int) -> str:
        rows = []
        while self.at < len(self.rows):
            row = self.rows[self.at]
            if row.strip() and len(row) - len(row.lstrip()) <= indent:
                break
            rows.append(row)
            self.at += 1
        cut = min((len(row) - len(row.lstrip()) for row in rows if row.strip()), default=0)
        return "\n".join(row[cut:] for row in rows).strip("\n")


def parse(text: str) -> dict[str, Any]:
    return _Reader(text).document()
