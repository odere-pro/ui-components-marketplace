from __future__ import annotations

import gzip
import posixpath
import re
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote, urlsplit

from ui_astro.docs_site import Page, Site
from ui_astro.rule import Finding

LIMIT = 30_000
IMPORT = re.compile(r"\b(?:import|from)\s*[\"'](\.{0,2}/[^\"']+)[\"']")


def _path(site: Site, page: Page, path: str) -> str | None:
    if not path.startswith("/"):
        return posixpath.normpath(posixpath.join(posixpath.dirname(page.path), path))
    if not f"{path}/".startswith(site.base):
        return None
    return posixpath.normpath(path[len(site.base) :] or ".")


def _file(site: Site, path: str) -> Path | None:
    if path.startswith(".."):
        return None
    choices = (site.root / path, site.root / path / "index.html", site.root / f"{path}.html")
    return next((choice for choice in choices if choice.is_file()), None)


def _fault(site: Site, page: Page, href: str) -> str | None:
    parts = urlsplit(href)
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
        target = site.page(file.relative_to(site.root).as_posix())
    name = unquote(parts.fragment)
    if target and name not in {"", "top"} and name not in target.ids:
        return f"the link {href} has no target with that id"
    return None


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


def scripts(site: Site, page: Page) -> Iterator[Finding]:
    seen: dict[Path, int] = {}
    preloads = [node for node in page.tags("link") if node.get("rel") == "modulepreload"]
    for node in [*page.tags("script"), *preloads]:
        source = node.get("src") or node.get("href")
        parts = urlsplit(source)
        if not source or parts.scheme or parts.netloc:
            continue
        path = _path(site, page, unquote(parts.path))
        file = _file(site, path) if path else None
        if file is None:
            yield Finding("LD-29", page.place(node), f"the script {source} is not in the site")
        else:
            _imports(site, file.resolve(), seen)
    total = sum(seen.values())
    if total > LIMIT:
        text = f"the scripts of the page have {total / 1000:.1f} KB compressed, and the limit is {LIMIT // 1000} KB"
        yield Finding("LD-34", page.place(), text)


RULES = (links, scripts)
