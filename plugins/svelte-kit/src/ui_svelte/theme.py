from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from ui_svelte.cascade import Cascade, Rule, Styles
from ui_svelte.colour import shown
from ui_svelte.files import BadInput, folder, plural, rel
from ui_svelte.packages import SVELTE, facts_folder, find
from ui_svelte.states import DARK, LIGHT, NAMES, STATES, State
from ui_svelte.theme_data import Pair, Theme, load, ratio

PREFIX = "--ui-"
DEFAULTS = "theme.json"
UNREAD = "?"


@dataclass(frozen=True)
class Cell:
    pair: str
    state: State
    where: str
    ratio: float | None
    need: float
    detail: str

    @property
    def order(self) -> float:
        return -1.0 if self.ratio is None else self.ratio

    @property
    def text(self) -> str:
        return UNREAD if self.ratio is None else shown(self.ratio)

    @property
    def passed(self) -> bool:
        return self.ratio is not None and self.ratio >= self.need


def _label(state: State) -> str:
    system = f" with the system in {state.system}" if state.mode and state.mode != state.system else ""
    return f"{state.name}{system}"


def _overrides(styles: Styles) -> list[Rule]:
    return [rule for rule in styles.rules if rule.place.path != DEFAULTS]


def _cell(pair: Pair, cascade: Cascade, state: State) -> Cell:
    values = {name: cascade.value(name, state) for name in pair.names}
    own = [place.text() for value in values.values() for place in value.places if place.path != DEFAULTS]
    where = ", ".join(dict.fromkeys(own)) or DEFAULTS
    problem = next((value.problem for value in values.values() if value.problem), "")
    number: float | None = None
    if not problem:
        number, problem = ratio(pair, {name: value.text for name, value in values.items()})
    colours = " and ".join(f"{name} {value.text}" for name, value in values.items())
    return Cell(pair.name, state, where, number, pair.need, problem or colours)


def _worst(pair: Pair, cascade: Cascade) -> list[Cell]:
    cells = [_cell(pair, cascade, state) for state in STATES]
    return [min((cell for cell in cells if cell.state.name == name), key=lambda cell: cell.order) for name in NAMES]


def _row(cells: list[Cell]) -> str:
    texts = " | ".join(f"{cell.text:>{len(cell.state.name)}}" for cell in cells)
    return f"{cells[0].need:>4g} | {texts} | {cells[0].pair}"


def _low(cells: list[Cell]) -> list[str]:
    groups: dict[tuple[str, str, str, str], list[Cell]] = {}
    for cell in cells:
        if cell.ratio is not None and not cell.passed:
            groups.setdefault((cell.where, cell.pair, cell.text, cell.detail), []).append(cell)
    return [
        f"TH-01 {where} {pair} is {text} and needs {found[0].need:g}, in {', '.join(_label(c.state) for c in found)}: "
        f"{detail}"
        for (where, pair, text, detail), found in groups.items()
    ]


def _unreadable(cells: list[Cell]) -> list[str]:
    groups: dict[tuple[str, str], set[str]] = {}
    for cell in cells:
        if cell.ratio is None:
            groups.setdefault((cell.where, cell.detail), set()).add(cell.pair)
    return [
        f"TH-02 {where} {detail}, so there is no ratio for {', '.join(sorted(pairs))}"
        for (where, detail), pairs in groups.items()
    ]


def _unknown(styles: Styles, theme: Theme) -> list[str]:
    return [
        f"TH-04 {rule.place.text()} {rule.name} is not a variable of the installed theme"
        for rule in _overrides(styles)
        if rule.name.startswith(PREFIX) and rule.name not in theme.names
    ]


def _changed_modes(styles: Styles, theme: Theme) -> set[str]:
    return {rule.name for rule in _overrides(styles)} & {*theme.dark, *theme.light}


def _split_modes(styles: Styles, cascade: Cascade, theme: Theme) -> list[str]:
    out = []
    for name in sorted(_changed_modes(styles, theme)):
        for scheme in (DARK, LIGHT):
            groups: dict[str, list[str]] = {}
            for state in STATES:
                if state.scheme == scheme:
                    groups.setdefault(cascade.value(name, state).text or "no value", []).append(_label(state))
            if len(groups) > 1:
                values = "; ".join(f"{text} in {', '.join(labels)}" for text, labels in groups.items())
                out.append(f"TH-05 {name} has {len(groups)} values for the {scheme} mode: {values}")
    return out


def _unread(cascade: Cascade) -> list[str]:
    out = []
    for rule in cascade.unread:
        conditions = [f"@{kind} {text}" for kind, text in rule.scope.conditions if text]
        scope = " ".join([*conditions, ", ".join(rule.scope.selectors)])
        out.append(f"TH-03 {rule.place.text()} {rule.name} is set in `{scope}`, and this command cannot judge it")
    return out


def report(styles: Styles, theme: Theme) -> tuple[list[str], list[str]]:
    wanted = {name for pair in theme.pairs for name in pair.names}
    cascade = Cascade(styles, wanted | _changed_modes(styles, theme))
    lists = [_worst(pair, cascade) for pair in theme.pairs]
    cells = [cell for found in lists for cell in found]
    rows = [_row(found) for found in lists]
    findings = _low(cells) + _unreadable(cells)
    findings += _unread(cascade) + _unknown(styles, theme) + _split_modes(styles, cascade, theme)
    findings += [f"TH-06 {place.text()} imports {path}, and the file is not there" for place, path in styles.lost]
    return [f"need | {' | '.join(NAMES)} | pair", *rows], sorted(dict.fromkeys(findings))


def _run(root: Path, files: list[Path]) -> int:
    facts, package = facts_folder(root), find(SVELTE, root)
    if facts is None or package is None or not (facts / DEFAULTS).is_file():
        print(f"theme: {SVELTE} has no {DEFAULTS} for this app, so no ratio is computed")
        return 1
    theme = load(facts / DEFAULTS)
    styles = Styles(root)
    styles.add(theme.css(), DEFAULTS)
    for path in files:
        styles.load(path)
    rows, findings = report(styles, theme)
    print(f"theme of {SVELTE} {package.version}, with {', '.join(rel(root, path) for path in files)}")
    changed = sorted({rule.name for rule in _overrides(styles) if rule.name in theme.names})
    print(f"changed: {', '.join(changed) or 'none'}")
    print("\n".join([*rows, *findings, *(f"note: {note}" for note in styles.notes)]))
    counts = (plural(len(theme.pairs), "pair"), plural(len(NAMES), "state"), plural(len(findings), "finding"))
    print("theme: {} in {}, {}".format(*counts))
    return 1 if findings else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compute the contrast of each pair of the theme with the overrides of an app. Reads files only."
    )
    parser.add_argument("--css", type=Path, nargs="+", action="extend", required=True, help="the CSS files, in order")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="the folder of the app")
    args = parser.parse_args(argv)
    try:
        root = folder(args.root)
        files = [path if path.is_absolute() or path.is_file() else root / path for path in args.css]
        return _run(root, [Path(path).absolute() for path in files])
    except BadInput as exc:
        print(f"theme: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
