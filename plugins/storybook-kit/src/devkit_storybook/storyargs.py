from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from pathlib import Path

from devkit_storybook.csf import STORY_FILTER, meta_start
from devkit_storybook.jstext import FIELD, Source, Span, elements
from devkit_storybook.literals import after, literal
from devkit_storybook.typefiles import Scope, TypeFiles
from devkit_storybook.values import PATH, reference, resolve

STORY = re.compile(r"^export\s+const\s+(\w+)\s*(?::[^=\n]+)?=\s*", re.MULTILINE)
FORM = re.compile(r"(\{)|\w+\.story\(\s*(?:(\{)|\))|(\w+)\.extend\(\s*(\{)")
OTHER_FORM = re.compile(r"^export\s+(?:async\s+)?(?:function|let|var|class)\s+(\w+)", re.MULTILINE)
EXPORT_LIST = re.compile(r"\bexport\s*\{([^{}]*)\}(?!\s*from\b)")
LATER = re.compile(r"^\s*(\w+)\.(?:args|render|component|argTypes)\b[^=\n]*=(?!=)", re.MULTILINE)
SPREAD_ARGS = re.compile(r"\.\.\.\s*(\w+)\.args")
DEFINE_PREVIEW = re.compile(r"\bdefinePreview\(\s*\{")
MAPPING = re.compile(r"\bmapping\b")
NAME = re.compile(r"\w+")
CAST = re.compile(r"\s*(?:(?:as|satisfies)\b.*)?", re.DOTALL)
SPREAD = "..."


@dataclass(frozen=True)
class Args:
    values: dict[str, str | None] = field(default_factory=dict)
    open: bool = False

    def under(self, over: Args) -> Args:
        return Args({**({} if over.open else self.values), **over.values}, self.open or over.open)


@dataclass(frozen=True)
class Story:
    name: str
    args: Args = Args()
    skip: str = ""


@dataclass(frozen=True)
class Book:
    scope: Scope
    files: TypeFiles | None = None


@dataclass(frozen=True)
class StoryFile:
    component: str | None
    stories: tuple[Story, ...]


def _args(book: Book, span: Span | None, known: dict[str, Story]) -> Args:
    if span is None:
        return Args()
    src = book.scope.src
    start = span[1] - len(src.mask[span[0] : span[1]].lstrip())
    if src.mask[start : start + 1] != "{":
        found = resolve(book.files, book.scope, (start, span[1])) if book.files else None
        return _object(replace(book, scope=found[0]), found[1], {}) if found else Args(open=True)
    if not CAST.fullmatch(src.mask, after(src.mask, start), span[1]):
        return Args(open=True)
    return _object(book, start, known)


def _object(book: Book, start: int, known: dict[str, Story]) -> Args:
    out = Args()
    for span in elements(book.scope.src, start):
        out = out.under(_element(book, span, known))
    return out


def _spread(book: Book, text: str, known: dict[str, Story]) -> Args:
    found = SPREAD_ARGS.fullmatch(text)
    base = known.get(found.group(1)) if found else None
    if base:
        return Args(open=True) if base.skip else base.args
    name = text.removeprefix(SPREAD).strip()
    target = reference(book.files, book.scope, name) if book.files and PATH.fullmatch(name) else None
    return _object(replace(book, scope=target[0]), target[1], {}) if target else Args(open=True)


def _element(book: Book, span: Span, known: dict[str, Story]) -> Args:
    src = book.scope.src
    text = src.code[span[0] : span[1]].strip()
    if text.startswith(SPREAD):
        return _spread(book, text, known)
    key = FIELD.match(src.code, *span)
    if not key:
        return Args(open=True)
    return Args({key.group(2): literal(src.code[key.end() + 1 : span[1]])})


def _keys(src: Source, start: int) -> dict[str, Span]:
    out: dict[str, Span] = {}
    for begin, end in elements(src, start):
        text = src.code[begin:end].strip()
        found = FIELD.match(src.code, begin, end)
        out[SPREAD if text.startswith(SPREAD) or not found else found.group(2)] = (
            found.end() + 1 if found else begin,
            end,
        )
    return out


def _skip(src: Source, keys: dict[str, Span]) -> str:
    if SPREAD in keys:
        return "spread"
    if "render" in keys:
        return "render"
    return "mapping" if "argTypes" in keys and MAPPING.search(src.mask, *keys["argTypes"]) else ""


def _story(book: Book, found: re.Match[str], known: dict[str, Story]) -> Story:
    src, name = book.scope.src, found.group(1)
    form = FORM.match(src.mask, found.end())
    base = known.get(form.group(3)) if form and form.group(3) else Story("")
    if not form or base is None:
        return Story(name, skip="form")
    start = max(form.start(1), form.start(2), form.start(4))
    if start < 0:
        return Story(name)
    keys = _keys(src, start)
    skip = base.skip or _skip(src, keys) or ("component" if "component" in keys else "")
    return Story(name, base.args.under(_args(book, keys.get("args"), known)), skip)


def _exported(book: Book) -> list[Story]:
    src = book.scope.src
    known: dict[str, Story] = {}
    for found in STORY.finditer(src.mask):
        if not found.group(1).startswith("__"):
            known[found.group(1)] = _story(book, found, known)
    names = OTHER_FORM.findall(src.mask)
    for found in EXPORT_LIST.finditer(src.mask):
        names += [part.split()[-1] for part in found.group(1).split(",") if part.strip()]
    return [*known.values(), *(Story(name, skip="form") for name in names if name != "default")]


def _meta_skip(src: Source, keys: dict[str, Span], changed: bool) -> str:
    if STORY_FILTER.search(src.mask):
        return "filter"
    return "changed later" if changed else _skip(src, keys)


def can_set_args(preview: Source) -> bool:
    defined = DEFINE_PREVIEW.search(preview.mask)
    start = defined.end() - 1 if defined else meta_start(preview)
    return start is not None and bool({"args", SPREAD} & _keys(preview, start).keys())


def read(src: Source, path: Path | None = None, files: TypeFiles | None = None) -> StoryFile:
    book = Book(Scope(path or Path(src.rel), src, ""), files)
    start = None if src.rel.endswith((".svelte", ".vue")) else meta_start(src)
    if start is None:
        return StoryFile(None, ())
    keys = _keys(src, start)
    stories = _exported(book)
    changed = set(LATER.findall(src.mask))
    stop = _meta_skip(src, keys, bool(changed - {story.name for story in stories}))
    meta = _args(book, keys.get("args"), {})
    text = src.code[slice(*keys["component"])].strip() if "component" in keys else ""
    out = []
    for story in stories:
        skip = stop or ("changed later" if story.name in changed else story.skip)
        out.append(replace(story, args=meta.under(story.args), skip=skip))
    return StoryFile(text if NAME.fullmatch(text) else None, tuple(out))
