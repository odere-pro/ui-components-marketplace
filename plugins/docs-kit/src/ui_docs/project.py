from __future__ import annotations

import json
import re
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path

from ui_docs.rule import Finding
from ui_docs.site import Node, Page, Site

RESULTS = "results.json"
COMMIT = re.compile(r"\b[0-9a-f]{7,40}\b")
FULL = re.compile(r"[0-9a-f]{40,64}")
REMOTE = re.compile(r"^\s*url\s*=.*github\.com[:/]+[^/\s]+/([^/\s]+?)(?:\.git)?/?\s*$", re.M)
CELLS = frozenset({"td", "th"})
NUMBER = re.compile(r"(?<![\w.,])([-\u2212]?(?:\d{1,3}(?:[,\s]\d{3})+|\d+)(?:\.\d+)?)(?![\d]|[.,]\d)(\s?%)?")


class NotChecked(ValueError):
    pass


def _refuse(name: str) -> None:
    raise ValueError(name)


def rows(text: str) -> list[dict[str, object]]:
    data = json.loads(text, parse_constant=_refuse)
    lists = [data] if isinstance(data, list) else list(data.values()) if isinstance(data, dict) else []
    for found in lists:
        if isinstance(found, list) and found and all(isinstance(row, dict) and "name" in row for row in found):
            return found
    return []


def _read(folder: Path) -> list[dict[str, object]]:
    path = folder / RESULTS
    if not path.is_file():
        raise NotChecked(f"{RESULTS} is not in the data folder")
    try:
        found = rows(path.read_text(encoding="utf-8"))
    except ValueError:
        raise NotChecked(f"{RESULTS} is not JSON") from None
    if not found:
        raise NotChecked(f"{RESULTS} has no list of results with a name")
    return found


def _equal(shown: str, value: Decimal) -> bool:
    number = Decimal(re.sub(r"[,\s\u2212]", lambda hit: "-" if hit[0] == "\u2212" else "", shown))
    size = abs(int(number.as_tuple().exponent))
    exact = number == value
    return exact or (len(number.as_tuple().digits) > 1 and abs(number - value) * 2 <= Decimal(1).scaleb(-size))


def _shows(text: str, value: object) -> bool:
    if isinstance(value, str):
        return re.search(rf"(?<![\d.,]){re.escape(value)}(?!\d|[.,]\d)", text) is not None
    real = Decimal(str(value))
    share = real * 100 if 0 <= real <= 1 else real
    return any(_equal(hit[1], share if hit[2] else real) for hit in NUMBER.finditer(text))


def _beside(node: Node) -> str:
    after = node.parent.children if node.parent else []
    parts = [part for part in after[after.index(node) + 1 :] if isinstance(part, Node) and part.text()]
    if node.tag == "dt":
        return parts[0].text() if parts else ""
    if node.tag in CELLS:
        return " | ".join(part.text() for part in parts)
    return parts[0].text() if parts else ""


def _tiles(site: Site, name: str) -> list[tuple[Page, Node]]:
    found = [
        (page, node)
        for page in site.pages
        for node in page.nodes
        if node.tag and not any(isinstance(part, Node) and part.text() == name for part in node.children)
        if node.text() == name
    ]
    return [(page, node) for page, node in found if node.tag in {"dt", *CELLS}] or found


def _result(site: Site, name: str, value: object) -> Iterator[Finding]:
    tiles = _tiles(site, name)
    if not tiles:
        first = site.named.get("index.html") or site.pages[0]
        yield Finding("LD-28", first.place(), f'no page shows the result "{name}" of {RESULTS}')
    wrong = [(page, node) for page, node in tiles if not _shows(_beside(node), value)]
    if tiles and tiles[0][1].tag not in {"dt", *CELLS} and len(wrong) < len(tiles):
        return
    for page, node in wrong:
        text = f'the result "{name}" does not show its value {value} of {RESULTS}'
        yield Finding("LD-28", page.place(node), text)


def results(site: Site, folder: Path) -> Iterator[Finding]:
    for row in _read(folder):
        value = row.get("value")
        if isinstance(value, str | int | float) and not isinstance(value, bool):
            yield from _result(site, str(row["name"]), value)


def _git(root: Path, above: bool = True) -> Path | None:
    folders = (root, *root.parents) if above else (root,)
    git = next((folder / ".git" for folder in folders if (folder / ".git").exists()), None)
    if git and git.is_file():
        return (git.parent / git.read_text(encoding="utf-8").removeprefix("gitdir:").strip()).resolve()
    return git


def _common(git: Path) -> Path:
    if (git / "commondir").is_file():
        return (git / (git / "commondir").read_text(encoding="utf-8").strip()).resolve()
    return git


def repository(root: Path) -> str:
    git = _git(root, above=False)
    config = _common(git) / "config" if git else None
    if config is None or not config.is_file():
        return ""
    text = config.read_text(encoding="utf-8", errors="replace")
    origin = text.partition('[remote "origin"]')[2].partition("\n[")[0]
    hit = REMOTE.search(origin) or REMOTE.search(text)
    return hit[1] if hit else ""


def head(root: Path) -> str | None:
    git = _git(root)
    if git is None or not (git / "HEAD").is_file():
        return None
    text = (git / "HEAD").read_text(encoding="utf-8").strip()
    if not text.startswith("ref:"):
        return text if FULL.fullmatch(text) else None
    name, common = text.removeprefix("ref:").strip(), _common(git)
    if (common / name).is_file():
        return (common / name).read_text(encoding="utf-8").strip()
    packed = common / "packed-refs"
    lines = packed.read_text(encoding="utf-8").splitlines() if packed.is_file() else []
    return next((line.split(" ")[0] for line in lines if line.endswith(f" {name}")), None)


def commit(site: Site, root: Path) -> Iterator[Finding]:
    now = head(root)
    if now is None:
        raise NotChecked("the project has no commit")
    for page in site.pages:
        if page.redirect or page.path == "404.html":
            continue
        feet = page.tags("footer")
        shown = [hit for foot in feet for _, text in foot.chunks() for hit in COMMIT.findall(text)]
        place = page.place(feet[-1] if feet else None)
        if not shown:
            yield Finding("LD-30", place, "the page foot names no commit")
        elif not any(now.startswith(name) for name in shown):
            yield Finding("LD-30", place, f"the page foot has the commit {shown[0]}, and the project is at {now[:7]}")
