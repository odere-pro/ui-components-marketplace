from __future__ import annotations

import gzip
import posixpath
import re
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote, urlsplit

from ui_astro.docs_site import Node, Page, Site
from ui_astro.rule import Finding

LIMIT = 30_000
ISLAND = ("component-url", "renderer-url", "before-hydration-url")
IMPORT = re.compile(r"\b(?:import|from)\s*[\"'](\.{0,2}/[^\"']+)[\"']")


def _path(site: Site, page: Page, path: str) -> str | None:
    if not path.startswith("/"):
        return posixpath.normpath(posixpath.join(posixpath.dirname(page.path), path))
    if not f"{path}/".startswith(site.base):
        return None
    return posixpath.normpath(path[len(site.base) :] or ".")


def _file(site: Site, path: str) -> str | None:
    choices = (path, posixpath.normpath(f"{path}/index.html"), f"{path}.html")
    return next((choice for choice in choices if choice in site.files), None)


def _lost(page: Page | None, fragment: str) -> bool:
    name = unquote(fragment).split(":~:")[0]
    if page is None or name in {"", "top"} or name in page.ids:
        return False
    return all(node.get("name") != name for node in page.tags("a"))


def _fault(site: Site, page: Page, href: str) -> str | None:
    try:
        parts = urlsplit(href)
    except ValueError:
        return f"the link {href} is not an address"
    if parts.scheme or parts.netloc:
        return None
    target: Page | None = page
    if parts.path:
        path = _path(site, page, unquote(parts.path))
        if path is None:
            return f"the link {href} is outside the sub-folder {site.base}"
        file = _file(site, path)
        if file is None:
            return f"the link {href} has no page or file in the site"
        target = site.named.get(file)
    return f"the link {href} has no target with that id" if _lost(target, parts.fragment) else None


def links(site: Site, page: Page) -> Iterator[Finding]:
    for node in page.tags("a", "area"):
        fault = _fault(site, page, node.get("href").strip())
        if fault:
            yield Finding("LD-29", page.place(node), fault)


def _imports(site: Site, file: Path, seen: dict[Path, int]) -> None:
    if file in seen or not file.is_file():
        return
    data = file.read_bytes()
    seen[file] = len(gzip.compress(data, mtime=0))
    for name in IMPORT.findall(data.decode("utf-8", errors="replace")):
        inside = name.removeprefix(site.base) if name.startswith("/") else None
        path = site.root / inside if inside is not None else file.parent / name
        _imports(site, path.resolve(), seen)


def _sources(page: Page) -> Iterator[tuple[Node, str]]:
    for node in page.tags("script", "link", "astro-island"):
        if node.tag == "script":
            yield node, node.get("src")
        elif node.tag == "astro-island":
            yield from ((node, node.get(name)) for name in ISLAND)
        elif node.get("rel") == "modulepreload":
            yield node, node.get("href")


def scripts(site: Site, page: Page) -> Iterator[Finding]:
    seen: dict[Path, int] = {}
    for node, source in _sources(page):
        parts = urlsplit(source)
        if not source or parts.scheme or parts.netloc:
            continue
        path = _path(site, page, unquote(parts.path))
        file = _file(site, path) if path else None
        if file is None:
            yield Finding("LD-29", page.place(node), f"the script {source} is not in the site")
        else:
            _imports(site, (site.root / file).resolve(), seen)
    total = sum(seen.values())
    if total > LIMIT:
        text = f"the scripts of the page have {total / 1000:.1f} KB compressed, and the limit is {LIMIT // 1000} KB"
        yield Finding("LD-34", page.place(), text)


RULES = (links, scripts)
