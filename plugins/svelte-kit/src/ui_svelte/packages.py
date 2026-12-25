from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SCOPE = "@odere-pro/ui-components-kit-"
SVELTE = f"{SCOPE}svelte"
FRAMEWORK = "svelte"
CORE_NAMES = ("svelte", "core", "css", "icons", "markdown", "tokens")
FACTS = Path("dist") / "facts"
TABLES = ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")
NEEDS = ("peerDependencies", "dependencies")
EXACT = re.compile(r"\d+\.\d+\.\d+(?:[-+][\w.+-]+)?")
CARET = re.compile(r"\^(\d+)\.(\d+)\.(\d+)")
PLAIN = re.compile(r"(\d+)\.(\d+)\.(\d+)")


@dataclass(frozen=True)
class Package:
    name: str
    version: str
    link: Path
    folder: Path
    needs: dict[str, str]
    exports: dict[str, Any]


def manifest(folder: Path) -> dict[str, Any]:
    try:
        data = json.loads((folder / "package.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _table(data: dict[str, Any], key: str) -> dict[str, Any]:
    table = data.get(key)
    return table if isinstance(table, dict) else {}


def declared(folder: Path) -> dict[str, str]:
    data = manifest(folder)
    return {str(k): str(v) for key in TABLES for k, v in _table(data, key).items()}


def find(name: str, start: Path) -> Package | None:
    for folder in (start, *start.parents):
        place = folder / "node_modules" / name
        data = manifest(place)
        if data.get("version"):
            needs = {str(k): str(v) for key in NEEDS for k, v in _table(data, key).items()}
            return Package(name, str(data["version"]), place, place.resolve(), needs, _table(data, "exports"))
    return None


def copies(root: Path) -> dict[str, list[Package]]:
    names = {f"{SCOPE}{name}" for name in CORE_NAMES} | {n for n in declared(root) if n.startswith(SCOPE)}
    waiting = [found for name in sorted(names) if (found := find(name, root))]
    seen: dict[Path, Package] = {}
    while waiting:
        package = waiting.pop(0)
        if package.folder in seen:
            continue
        seen[package.folder] = package
        inner = (find(name, package.folder) for name in package.needs if name.startswith(SCOPE))
        waiting += [found for found in inner if found]
    out: dict[str, list[Package]] = {}
    for package in seen.values():
        out.setdefault(package.name, []).append(package)
    return dict(sorted(out.items()))


def fits(version: str, wanted: str) -> bool | None:
    if EXACT.fullmatch(wanted):
        return version == wanted
    caret, plain = CARET.fullmatch(wanted), PLAIN.fullmatch(version)
    if not caret or not plain:
        return None
    low = tuple(int(part) for part in caret.groups())
    have = tuple(int(part) for part in plain.groups())
    fixed = next((at for at, part in enumerate(low) if part), 2) + 1
    return have >= low and have[:fixed] == low[:fixed]


def _misfits(owner: str, folder: Path, needs: dict[str, str]) -> list[str]:
    out = []
    for name, wanted in sorted(needs.items()):
        found = find(name, folder) if name.startswith(SCOPE) or name == FRAMEWORK else None
        if found and fits(found.version, wanted) is False:
            out.append(f"{owner} needs {name} {wanted}, and it gets {found.version}")
    return out


def mismatches(root: Path, found: dict[str, list[Package]]) -> list[str]:
    out = _misfits("the app", root, declared(root))
    for name, packages in found.items():
        versions = sorted({package.version for package in packages})
        if len(versions) > 1:
            out.append(f"{name} is installed {len(versions)} times: {', '.join(versions)}")
        for package in packages:
            out += _misfits(f"{name} {package.version}", package.folder, package.needs)
    return list(dict.fromkeys(out))


def facts_folder(root: Path) -> Path | None:
    package = find(SVELTE, root)
    if package is None or not (package.folder / FACTS / "index.md").is_file():
        return None
    return package.link / FACTS
