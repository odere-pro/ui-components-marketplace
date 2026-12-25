from __future__ import annotations

import re
from dataclasses import dataclass

from ui_astro.markup import Page, only
from ui_astro.scan import without_comments

STATEMENT = re.compile(r"""^[^\S\n]*import\s+(?:(?P<names>[^'";]+?)\s+from\s+)?(["'])(?P<path>[^"'\n]+)\2""", re.M)
DEFAULT = re.compile(r"(?!type\b)([A-Za-z_$][\w$]*)")
AT_IMPORT = re.compile(r"""@import\s+(?:url\(\s*)?["']?(?P<path>[^"')\s;]+)""")
COMPONENT = re.compile(r"@odere-pro/ui-components-kit-astro/(\w+)\.astro")
THEME = "@odere-pro/ui-components-kit-css/theme.css"


@dataclass(frozen=True)
class Import:
    path: str
    names: str
    offset: int

    @property
    def default(self) -> str:
        found = DEFAULT.match(self.names)
        return found.group(1) if found else ""


def of_script(text: str) -> list[Import]:
    code = without_comments(text)
    return [
        Import(found["path"], found["names"] or "", found.start() + len(found.group()) - len(found.group().lstrip()))
        for found in STATEMENT.finditer(code)
    ]


def of_style(text: str) -> list[Import]:
    code = re.sub(r"/\*.*?\*/", lambda found: re.sub(r"[^\n]", " ", found.group()), text, flags=re.S)
    return [Import(found["path"], "", found.start()) for found in AT_IMPORT.finditer(code)]


def of_page(page: Page) -> list[Import]:
    scripts = [page.front, *(tag.body for tag in page.blocks("script"))]
    styles = [tag.body for tag in page.blocks("style")]
    return [*of_script(only(page.text, scripts)), *of_style(only(page.text, styles))]


def components(found: list[Import]) -> dict[str, str]:
    out = {}
    for item in found:
        match = COMPONENT.fullmatch(item.path)
        if match and item.default:
            out[item.default] = match.group(1)
    return out
