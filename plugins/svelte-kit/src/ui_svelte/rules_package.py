from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ui_svelte.app import File
from ui_svelte.packages import SCOPE, declared
from ui_svelte.rule import Finding, at


def _owner(root: Path, file: File) -> Path | None:
    folder = (root / file.path).parent
    places = (folder, *folder.parents)
    return next((place for place in places if (place / "package.json").is_file()), None)


def undeclared(root: Path, file: File) -> Iterator[Finding]:
    owner = _owner(root, file)
    if owner is None:
        return
    known = declared(owner)
    for item in file.imports:
        if not item.path.startswith(SCOPE):
            continue
        name = "/".join(item.path.split("/")[:2])
        if name not in known:
            yield at("SV-09", file, item.offset, f"{name} is not in package.json: add it as a dependency of the app")
