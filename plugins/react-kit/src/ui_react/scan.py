from __future__ import annotations

import re

STRINGS = {
    '"': re.compile(r'"[^"\\\n]*+(?:\\.[^"\\\n]*+)*+"'),
    "'": re.compile(r"'[^'\\\n]*+(?:\\.[^'\\\n]*+)*+'"),
}
NOT_NEWLINE = re.compile(r"[^\n]")
REGEX_LITERAL = re.compile(r"/(?![/*])(?:[^/\\\n\[]|\\.|\[(?:[^\]\\\n]|\\.)*\])+/[a-z]*")
BEFORE_REGEX = frozenset("(,=:[!&|?{};>")
PAIRS = {"(": ")", "[": "]", "{": "}"}


def blank(text: str) -> str:
    return NOT_NEWLINE.sub(" ", text)


def _template(text: str, start: int) -> int:
    at = start + 1
    while at < len(text):
        if text[at] == "\\":
            at += 2
        elif text[at] == "`":
            return at + 1
        elif text.startswith("${", at):
            at = close(text, at + 1)
        else:
            at += 1
    return len(text)


def _slash(text: str, at: int) -> int:
    if text.startswith("//", at):
        end = text.find("\n", at)
        return len(text) if end < 0 else end
    if text.startswith("/*", at):
        end = text.find("*/", at + 2)
        return len(text) if end < 0 else end + 2
    before = text[:at].rstrip()[-1:] if at < 200 else text[at - 200 : at].rstrip()[-1:]
    found = REGEX_LITERAL.match(text, at) if not before or before in BEFORE_REGEX else None
    return found.end() if found else at


def token_end(text: str, at: int) -> int:
    char = text[at]
    if char in STRINGS:
        found = STRINGS[char].match(text, at)
        return found.end() if found else at
    if char == "`":
        return _template(text, at)
    return _slash(text, at) if char == "/" else at


def close(text: str, start: int) -> int:
    depth, at = 0, start
    while at < len(text):
        end = token_end(text, at)
        if end > at:
            at = end
            continue
        if text[at] in PAIRS:
            depth += 1
        elif text[at] in PAIRS.values():
            depth -= 1
            if depth == 0:
                return at + 1
        at += 1
    return len(text)


def without_comments(text: str) -> str:
    out, at = [], 0
    while at < len(text):
        end = token_end(text, at)
        if end == at:
            out.append(text[at])
            at += 1
            continue
        token = text[at:end]
        out.append(blank(token) if token.startswith(("//", "/*")) else token)
        at = end
    return "".join(out)
