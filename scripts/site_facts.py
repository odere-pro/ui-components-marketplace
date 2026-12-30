from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path
from typing import Any

MARKETPLACE = ".claude-plugin/marketplace.json"
TARGET = re.compile(r"^([a-zA-Z_-]+):.*?## (.+)$", re.M)
CHECK = re.compile(r"^check:([^#\n]*)##", re.M)
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
TITLE = re.compile(r"^# (.+)$", re.M)
STATUS = re.compile(r"^\*\*Status:\*\* (.+)$", re.M)
MODEL_RUNS = frozenset({"evals", "picks"})
OWNER_ONLY = frozenset({"tag"})

Row = dict[str, Any]


class BadSource(ValueError):
    pass


def _json(path: Path) -> Any:
    if not path.is_file():
        raise BadSource(f"{path} is missing")
    return json.loads(path.read_text(encoding="utf-8"))


def _front(text: str) -> dict[str, str]:
    block = FRONT.match(text)
    fields: dict[str, str] = {}
    for line in block[1].splitlines() if block else []:
        key, _, value = line.partition(":")
        if value and not line.startswith(" "):
            fields[key.strip()] = value.strip().strip('"')
    return fields


def _body(text: str) -> str:
    return FRONT.sub("", text, count=1).lstrip()


def _skills(plugin: Path) -> list[Row]:
    rows = []
    for path in sorted(plugin.glob("skills/*/SKILL.md")):
        fields = _front(path.read_text(encoding="utf-8"))
        name = fields.get("name") or path.parent.name
        rows.append({"name": name, "description": fields.get("description", "")})
    return rows


def _cases(folder: Path) -> int:
    return sum(1 for path in folder.glob("*/") if path.is_dir()) if folder.is_dir() else 0


def plugins(root: Path) -> list[Row]:
    listed = _json(root / MARKETPLACE)["plugins"]
    rows = []
    for entry in sorted(listed, key=lambda one: one["name"]):
        folder = root / entry["source"]
        manifest = _json(folder / ".claude-plugin" / "plugin.json")
        if manifest["version"] != entry["version"]:
            raise BadSource(f"{entry['name']}: plugin.json and {MARKETPLACE} have other versions")
        rows.append(
            {
                "name": entry["name"],
                "version": entry["version"],
                "description": entry["description"],
                "dependencies": sorted(manifest.get("dependencies", [])),
                "skills": _skills(folder),
                "evals": _cases(folder / "evals"),
            }
        )
    return rows


def _constants(tree: ast.Module) -> dict[str, str]:
    found: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant | ast.JoinedStr):
            value = node.value.value if isinstance(node.value, ast.Constant) else None
            for name in node.targets:
                if isinstance(name, ast.Name) and isinstance(value, str):
                    found[name.id] = value
    return found


def _text(node: ast.expr | None, names: dict[str, str]) -> str:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        return names.get(node.id, "")
    if isinstance(node, ast.JoinedStr):
        return "".join(_text(part, names) for part in node.values if isinstance(part, ast.Constant))
    return ""


def _keyword(call: ast.Call, key: str, names: dict[str, str]) -> str:
    return next((_text(word.value, names) for word in call.keywords if word.arg == key), "")


def _required(call: ast.Call) -> bool:
    flag = _text(call.args[0], {}) if call.args else ""
    words = {word.arg: word.value for word in call.keywords}
    if not flag.startswith("-"):
        nargs = words.get("nargs")
        optional = isinstance(nargs, ast.Constant) and nargs.value in {"?", "*"}
        return not optional or "default" not in words
    needed = words.get("required")
    return isinstance(needed, ast.Constant) and needed.value is True


def _option(call: ast.Call, names: dict[str, str]) -> Row:
    flags = [_text(arg, names) for arg in call.args]
    return {"flag": ", ".join(flags), "help": _keyword(call, "help", names), "required": _required(call)}


def _calls(tree: ast.Module) -> list[ast.Call]:
    found = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)]
    return sorted(found, key=lambda call: (call.lineno, call.col_offset))


def _owner(call: ast.Call) -> str:
    target = call.func.value if isinstance(call.func, ast.Attribute) else None
    return target.id if isinstance(target, ast.Name) else ""


def _parsers(tree: ast.Module) -> list[tuple[str, str, list[Row]]]:
    names = _constants(tree)
    found: dict[str, tuple[str, str, list[Row]]] = {}
    for call in _calls(tree):
        method = call.func.attr if isinstance(call.func, ast.Attribute) else ""
        if method == "ArgumentParser":
            found["parser"] = ("", _keyword(call, "description", names), [])
        elif method == "add_parser":
            found[f"sub:{len(found)}"] = (_text(call.args[0], names), _keyword(call, "help", names), [])
        elif method == "add_argument" and found:
            owner = next((key for key in reversed(found) if key.startswith("sub:")), "parser")
            owner = owner if _owner(call) != "parser" else "parser"
            found[owner][2].append(_option(call, names))
    return [found[key] for key in found if key != "parser" or len(found) == 1]


def _module(path: Path) -> str:
    package = path.parent.name
    return package if path.name == "cli.py" else f"{package}.{path.stem}"


def _command(plugin: str, module: str, sub: str, options: list[Row]) -> str:
    words = [f"PYTHONPATH=plugins/{plugin}/src", "python3", "-m", module, sub]
    needs = any(option["required"] for option in options)
    return " ".join(word for word in [*words, "--help" if needs else ""] if word)


def plugin_commands(root: Path) -> list[Row]:
    rows = []
    for plugin in plugins(root):
        for path in sorted((root / "plugins" / plugin["name"] / "src").glob("*/*.py")):
            text = path.read_text(encoding="utf-8")
            if path.name.startswith(("test_", "__")) or "argparse.ArgumentParser(" not in text:
                continue
            module = _module(path)
            for sub, task, options in _parsers(ast.parse(text)):
                rows.append(
                    {
                        "command": _command(plugin["name"], module, sub, options),
                        "name": f"{module} {sub}".strip(),
                        "group": plugin["name"],
                        "task": task,
                        "options": options,
                    }
                )
    return rows


def _group(target: str, gate: set[str]) -> str:
    if target in MODEL_RUNS:
        return "Model runs"
    if target in OWNER_ONLY:
        return "Owner"
    if target in gate or target == "check":
        return "Gate"
    return "Facts" if target.startswith("facts") else "Tools"


def make_targets(root: Path) -> list[Row]:
    text = (root / "Makefile").read_text(encoding="utf-8")
    gate_line = CHECK.search(text)
    gate = set(gate_line[1].split()) if gate_line else set()
    rows = [
        {"command": f"make {name}", "name": name, "group": _group(name, gate), "task": task.strip()}
        for name, task in TARGET.findall(text)
    ]
    if not rows:
        raise BadSource("the Makefile has no target with a text after ##")
    return rows


def install_steps(root: Path) -> list[Row]:
    text = (root / "README.md").read_text(encoding="utf-8")
    part = text.partition("\n## Install\n")[2].partition("\n## ")[0]
    rows = []
    for lead, code in re.findall(r"(?:(?!```)([^\n]+)\n\n)?```bash\n(.*?)\n```", part, re.S):
        rows.append({"text": lead.strip(), "code": code.strip()})
    if not rows:
        raise BadSource("README.md has no code block under ## Install")
    return rows


def decisions(root: Path) -> list[Row]:
    rows = []
    for path in sorted((root / "docs" / "adr").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title, status = TITLE.search(text), STATUS.search(text)
        rows.append(
            {
                "slug": path.stem,
                "title": title[1] if title else path.stem,
                "description": _front(text).get("description", ""),
                "status": status[1].rstrip(".") if status else "",
                "text": _body(text),
            }
        )
    if not rows:
        raise BadSource("docs/adr has no decision record")
    return rows


def results(found: list[Row], commands: list[Row], records: list[Row], root: Path) -> list[Row]:
    joined = _cases(root / "tests" / "evals")
    return [
        {"name": "Plugins", "value": len(found), "source": MARKETPLACE},
        {"name": "Skills", "value": sum(len(one["skills"]) for one in found), "source": "plugins/*/skills"},
        {"name": "Eval cases", "value": sum(one["evals"] for one in found) + joined, "source": "plugins/*/evals"},
        {"name": "Plugin commands", "value": len(commands), "source": "plugins/*/src"},
        {"name": "Decisions", "value": len(records), "source": "docs/adr"},
    ]


def export(root: Path, out: Path) -> list[Path]:
    found = plugins(root)
    commands = plugin_commands(root)
    records = decisions(root)
    files = {
        "plugins.json": found,
        "commands.json": {"plugin": commands, "make": make_targets(root), "install": install_steps(root)},
        "documents.json": records,
        "results.json": {"results": results(found, commands, records, root)},
    }
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for name, data in files.items():
        path = out / name
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written.append(path)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the facts of the live docs site from the repository files.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="the folder of the repository")
    parser.add_argument("--out", type=Path, default=Path("site/src/data"), help="the folder of the data files")
    args = parser.parse_args(argv)
    try:
        written = export(args.root, args.root / args.out)
    except (BadSource, KeyError, json.JSONDecodeError) as exc:
        print(f"site-facts: {exc}", file=sys.stderr)
        return 2
    print("\n".join(f"wrote {path.name}" for path in written))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
