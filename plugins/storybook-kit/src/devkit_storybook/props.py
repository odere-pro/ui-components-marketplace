from __future__ import annotations

import re
from dataclasses import dataclass, replace
from pathlib import Path

from devkit_storybook.bodies import Body, block, named
from devkit_storybook.components import MARKUP
from devkit_storybook.jstext import Source, Span, elements
from devkit_storybook.literals import BOOLEAN, UNSET, after, literal
from devkit_storybook.typefiles import Scope, TypeFiles

ONE_COMPONENT = frozenset({".astro", ".svelte"})
DECLARED = re.compile(
    r"^(?:export\s+(default\s+)?)?(?:async\s+)?(?:(?:abstract\s+)?(class)|function|const)\s+([A-Z]\w*)", re.MULTILINE
)
TOP = re.compile(r"^(?:export|import|function|const|let|class|type|interface|async|enum)\b", re.MULTILINE)
EXPORT_LIST = re.compile(r"\bexport\s*\{([^{}]*)\}(?!\s*from\b)")
WRAPPED = re.compile(r"\b(?:memo|forwardRef)\b")
PARAMS = re.compile(r"\(\s*(?:(\{)|(\w+)\s*(?=[:,)])|\))")
WRAPPER = re.compile(r"\b(?:FC|FunctionComponent)<\s*(\w+)\s*>|\bforwardRef<[^<>]*,\s*(\w+)\s*>")
TYPED = re.compile(r"\s*:\s*(?:(\{)|(?:(?:React\.)?(?:Readonly|PropsWithChildren)<\s*)?([A-Z]\w*)\s*>?\s*(?=[,)=]))")
PATTERN = re.compile(r"\b(?:const|let)\s*(\{)")
GIVEN = re.compile(r"\s*(?::[^=;]*)?=\s*(?:Astro\.props\b|\$props\b)")
DEFAULT = re.compile(r"""\s*(["']?)([\w$-]+)\1\s*(?::\s*\w+\s*)?=(.*)""", re.DOTALL)
ENDS = re.compile(r"\s*[,)=]")
FALSE_OR_UNSET = "false or unset"
UNKNOWN = "?"
PROPS = "Props"


@dataclass(frozen=True)
class Prop:
    name: str
    values: tuple[str, ...]
    absent: str | None


@dataclass(frozen=True)
class Unit:
    name: str
    default: bool = False
    read: bool = False
    props: tuple[Prop, ...] = ()
    open: tuple[str, ...] = ()
    unread: tuple[str, ...] = ()
    more: str = ""


def _typed(files: TypeFiles, scope: Scope, at: int) -> Body | None:
    mask = scope.src.mask
    found = TYPED.match(mask, at)
    if not found:
        return None
    if found.group(2):
        return named(files, replace(scope, name=found.group(2)))
    start = found.start(1)
    return block(files, scope, start) if ENDS.match(mask, after(mask, start)) else None


def _defaults(src: Source, start: int | None) -> dict[str, str]:
    if start is None:
        return {}
    found = [DEFAULT.fullmatch(src.code, *span) for span in elements(src, start)]
    return {item.group(2): literal(item.group(3)) or UNKNOWN for item in found if item}


def _prop(name: str, values: list[str], optional: bool, default: str | None) -> Prop:
    closed = [value for value in values if value != UNSET]
    if default is not None or not (optional or UNSET in values):
        return Prop(name, tuple(closed), default if default in closed else None)
    if set(closed) == set(BOOLEAN):
        return Prop(name, ("true", FALSE_OR_UNSET), FALSE_OR_UNSET)
    return Prop(name, (*closed, "unset"), "unset")


def _unit(src: Source, name: str, default: bool, body: Body | None, pattern: int | None) -> Unit:
    if body is None:
        return Unit(name, default)
    defaults = _defaults(src, pattern)
    props: list[Prop] = []
    opened: list[str] = []
    unread: list[str] = []
    for key, member in body.members.items():
        if member.values:
            props.append(_prop(key, list(member.values), member.optional, defaults.get(key)))
        else:
            (opened if member.open else unread).append(key)
    return Unit(name, default, True, tuple(props), tuple(opened), tuple(unread), ", ".join(body.more))


def _inner_pattern(src: Source, span: Span, name: str) -> int | None:
    found = re.compile(rf"\b(?:const|let)\s*\{{(?=[^{{}}]*\}}\s*=\s*{name}\b)").search(src.mask, *span)
    return found.end() - 1 if found else None


def _function(files: TypeFiles, scope: Scope, default: bool, span: Span) -> Unit:
    src, name = scope.src, scope.name
    params = PARAMS.search(src.mask, *span)
    if not params:
        return Unit(name, default)
    if params.group(1):
        pattern: int | None = params.start(1)
        at = after(src.mask, params.start(1))
    elif params.group(2):
        pattern, at = _inner_pattern(src, span, params.group(2)), params.end(2)
    else:
        return Unit(name, default, True)
    body = _typed(files, scope, at)
    wrapper = WRAPPER.search(src.mask, span[0], params.start())
    if body is None and wrapper:
        body = named(files, replace(scope, name=wrapper.group(1) or wrapper.group(2)))
    return _unit(src, name, default, body, pattern)


def _functions(files: TypeFiles, path: Path, src: Source) -> list[Unit]:
    listed = {
        part.split()[0]
        for found in EXPORT_LIST.finditer(src.mask)
        for part in found.group(1).split(",")
        if part.strip()
    }
    defaults = set(re.findall(r"\bexport\s+default\s+(\w+)", src.mask))
    out = []
    for found in DECLARED.finditer(src.mask):
        name = found.group(3)
        if not (found.group().startswith("export") or name in listed | defaults):
            continue
        follows = TOP.search(src.mask, found.end())
        span = (found.end(), follows.start() if follows else len(src.mask))
        default = bool(found.group(1)) or name in defaults
        if MARKUP.search(src.mask, *span) or WRAPPED.search(src.mask, *span):
            unit = Unit(name, default)
            out.append(unit if found.group(2) else _function(files, Scope(path, src, name), default, span))
    return out


def _whole_file(files: TypeFiles, path: Path, src: Source, name: str) -> Unit:
    scope = Scope(path, src, PROPS)
    patterns = [found.start(1) for found in PATTERN.finditer(src.mask)]
    given = [start for start in patterns if GIVEN.match(src.mask, after(src.mask, start))]
    body = named(files, scope)
    if body is None and given:
        body = _typed(files, scope, after(src.mask, given[0]))
    uses = re.search(r"\bAstro\.props\b|\$props\b|\bexport\s+let\b|\binterface\s+Props\b|\btype\s+Props\b", src.mask)
    return _unit(src, name, True, body, given[0] if given else None) if uses else Unit(name, True, True)


def units(path: Path, src: Source, files: TypeFiles | None = None) -> list[Unit]:
    files = files or TypeFiles({path: src}, lambda origin, spec: [])
    name = path.parent.name if path.stem == "index" else path.stem
    if path.suffix in ONE_COMPONENT:
        return [_whole_file(files, path, src, name)]
    return (_functions(files, path, src) if path.suffix == ".tsx" else []) or [Unit(name, True)]
