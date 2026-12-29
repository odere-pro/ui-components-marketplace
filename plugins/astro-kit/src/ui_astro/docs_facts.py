from __future__ import annotations

import json
import re
from collections.abc import Iterator
from pathlib import Path

from ui_astro.docs_site import Page, Site
from ui_astro.rule import Finding

RESULTS = "results.json"
COMMIT = re.compile(r"\b(?=[a-f]*\d)[0-9a-f]{7,64}\b")
FULL = re.compile(r"[0-9a-f]{40,64}")


class NotChecked(ValueError):
    pass


def rows(text: str) -> list[dict[str, object]]:
    data = json.loads(text)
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


def _forms(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, bool) or not isinstance(value, int | float):
        return []
    share = [f"{value * 100:.6g}%", f"{value * 100:.6g} %"] if 0 <= value <= 1 else []
    return [str(value), f"{value:,}", *share]


def _shows(text: str, forms: list[str]) -> bool:
    return any(re.search(rf"(?<![\d.,]){re.escape(form)}(?!\d|[.,]\d)", text) for form in forms)


def _tiles(page: Page, name: str, names: set[str]) -> Iterator[tuple[int, str]]:
    for at, (line, text) in enumerate(page.words):
        if text == name:
            after = [chunk for _, chunk in page.words[at + 1 :]]
            end = next((i for i, chunk in enumerate(after) if chunk in names), len(after))
            yield line, " ".join(after[:end])


def results(site: Site, folder: Path) -> Iterator[Finding]:
    found = _read(folder)
    names = {str(row["name"]) for row in found}
    first = site.page("index.html") or site.pages[0]
    for row in found:
        name, forms = str(row["name"]), _forms(row.get("value"))
        if not forms:
            continue
        shown = [(page, *tile) for page in site.pages for tile in _tiles(page, name, names)]
        if not shown:
            yield Finding("LD-28", first.place(), f'no page shows the result "{name}" of {RESULTS}')
        elif not any(_shows(text, forms) for _, _, text in shown):
            place = type(first.place())(shown[0][0].path, shown[0][1])
            yield Finding("LD-28", place, f'the result "{name}" does not show its value {forms[0]} of {RESULTS}')


def _git(root: Path) -> Path | None:
    git = next((folder / ".git" for folder in (root, *root.parents) if (folder / ".git").exists()), None)
    if git and git.is_file():
        return (git.parent / git.read_text(encoding="utf-8").removeprefix("gitdir:").strip()).resolve()
    return git


def head(root: Path) -> str | None:
    git = _git(root)
    if git is None or not (git / "HEAD").is_file():
        return None
    text = (git / "HEAD").read_text(encoding="utf-8").strip()
    if not text.startswith("ref:"):
        return text if FULL.fullmatch(text) else None
    name, common = text.removeprefix("ref:").strip(), git
    if (git / "commondir").is_file():
        common = (git / (git / "commondir").read_text(encoding="utf-8").strip()).resolve()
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
