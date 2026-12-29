from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from ui_svelte import theme
from ui_svelte.conftest import Run, Write
from ui_svelte.states import NAMES

pytestmark = pytest.mark.req("SS-03")

SEAL, ON = "--ui-color-seal", "--ui-color-on-seal"
PAIR = "on-seal on seal"
PACKAGE = "node_modules/@odere-pro/ui-components-kit-svelte"
TOKENS = "node_modules/@odere-pro/ui-components-kit-tokens/dist"
Capture = pytest.CaptureFixture[str]


@pytest.fixture
def run(app: Write, capsys: Capture) -> Run:
    def _run(css: str, extra: dict[str, str] | None = None, *files: str) -> tuple[int, list[str]]:
        root = app({"app.css": css, **(extra or {})})
        code = theme.main(["--root", str(root), "--css", *(files or ("app.css",))])
        return code, capsys.readouterr().out.splitlines()

    return _run


def _ratios(out: list[str], pair: str = PAIR) -> list[str]:
    row = next(line for line in out if line.endswith(f"| {pair}"))
    return [part.strip() for part in row.split("|")[1:5]]


def _rules(out: list[str]) -> list[str]:
    return [line.split()[0] for line in out if line.startswith("TH-")]


def test_the_theme_of_the_package_passes_in_each_state(run: Run) -> None:
    code, out = run("")
    assert code == 0
    assert out[1] == "changed: none"
    assert out[-1] == "theme: 43 pairs in 4 states, 0 findings"
    assert _ratios(out) == ["5.44", "4.97", "5.44", "4.97"]
    assert _ratios(out, "text on page") == ["16.44", "17.65", "16.44", "17.65"]
    assert _ratios(out, "text on the quiet fill on page") == ["13.78", "15.25", "13.78", "15.25"]
    assert _ratios(out, "chart context on side") == ["4.25", "3.00", "4.25", "3.00"]


def test_a_pair_below_its_need_is_a_finding_with_its_place(run: Run) -> None:
    code, out = run(f":root {{\n  {ON}: #ffffff;\n}}\n")
    assert code == 1
    assert _ratios(out) == ["3.56", "4.97", "3.56", "4.97"]
    assert out[-2] == (
        f"TH-01 app.css:2 {PAIR} is 3.56 and needs 4.5, in system dark, data-mode dark: {ON} #ffffff and {SEAL} #d96629"
    )
    assert out[-1] == "theme: 43 pairs in 4 states, 1 finding"


@pytest.mark.parametrize(("seal", "ratio", "code"), [("#767676", "4.54", 0), ("#777777", "4.47", 1)])
def test_the_least_ratio_is_the_border_of_a_pass(run: Run, seal: str, ratio: str, code: int) -> None:
    result, out = run(f":root {{ {ON}: #ffffff; {SEAL}: {seal} }}")
    assert (result, set(_ratios(out)), _rules(out)) == (code, {ratio}, ["TH-01"] * code)


def test_a_media_rule_with_no_mode_guard_is_a_finding(run: Run) -> None:
    code, out = run(f"@media (prefers-color-scheme: light) {{ :root {{ {SEAL}: #4b2bd6 }} }}")
    assert code == 1
    assert [line for line in out if line.startswith("TH-05")] == [
        f"TH-05 {SEAL} has 2 values for the dark mode: #d96629 in system dark, data-mode dark; "
        "#4b2bd6 in data-mode dark with the system in light",
        f"TH-05 {SEAL} has 2 values for the light mode: #4b2bd6 in system light, data-mode light; "
        "#bd4d00 in data-mode light with the system in dark",
    ]
    assert any(line.startswith("TH-01") and "with the system in light" in line for line in out)


@pytest.mark.parametrize(
    "value", ["lab(70% 0 0)", "oklch(0.7 0.4 150)", "currentColor", "var(--gone)", "color-mix(in srgb, red, #000)"]
)
def test_a_value_that_it_cannot_read_is_never_a_pass(run: Run, value: str) -> None:
    code, out = run(f":root {{ {ON}: {value} }}")
    assert code == 1
    assert _ratios(out) == ["?"] * len(NAMES)
    assert _rules(out) == ["TH-02"]
    assert out[-2].endswith(f"so there is no ratio for {PAIR}")


@pytest.mark.parametrize(
    "css",
    [
        f".dark {{ {ON}: #000 }}",
        f":root, .card {{ {ON}: #000 }}",
        f":root .card {{ {ON}: #000 }}",
        f"@supports (color: oklch(0 0 0)) {{ :root {{ {ON}: #000 }} }}",
        f"@media (prefers-contrast: more) {{ :root {{ {ON}: #000 }} }}",
        f"@media screen and (min-width: 40rem) {{ :root {{ {ON}: #000 }} }}",
        f"@container (min-width: 1px) {{ :root {{ {ON}: #000 }} }}",
    ],
)
def test_a_place_that_it_cannot_judge_is_a_finding(run: Run, css: str) -> None:
    code, out = run(css)
    assert code == 1
    assert "TH-03" in _rules(out)


def test_an_oklch_colour_has_a_ratio(run: Run) -> None:
    _, out = run(f":root {{ {ON}: oklch(100% 0 0); {SEAL}: oklch(51.975% 0.17686 142.495) }}")
    assert _ratios(out) == ["5.13"] * len(NAMES)
    assert "TH-02" not in _rules(out)


def test_a_colour_of_another_element_that_no_pair_reads_is_no_finding(run: Run) -> None:
    code, out = run(".card { --own: oklch(1 0 0); color: oklch(1 0 0) }")
    assert (code, _rules(out)) == (0, [])


@pytest.mark.parametrize("name", ["--ui-width-text", "--ui-space-4"])
def test_a_size_on_a_part_of_the_page_is_no_finding(run: Run, name: str) -> None:
    code, out = run(f".prose {{ {name}: var(--ui-width-measure) }}")
    assert (code, _rules(out), out[1]) == (0, [], f"changed: {name}")


def test_a_colour_of_a_mode_that_no_pair_reads_still_needs_a_judge(run: Run) -> None:
    code, out = run(".card { --ui-color-focus: #000 }")
    assert (code, _rules(out)) == (1, ["TH-03"])


def test_a_variable_of_the_app_is_followed_to_its_place(run: Run) -> None:
    code, out = run(f":root {{\n  {ON}: var(--brand);\n  --brand: #fff;\n  --other: oklch(1 0 0);\n}}")
    assert (code, _rules(out)) == (1, ["TH-01"])
    assert out[-2].startswith(f"TH-01 app.css:2, app.css:3 {PAIR} is 3.56")


def test_a_variable_that_refers_to_itself_is_not_a_pass(run: Run) -> None:
    code, out = run(f":root {{ --a: var(--b); --b: var(--a); {ON}: var(--a) }}")
    assert code == 1
    assert "refers to itself" in out[-2]


def test_a_ground_that_is_not_opaque_has_no_ratio(run: Run) -> None:
    code, out = run(":root { --ui-color-page: rgb(0 0 0 / 50%) }")
    assert code == 1
    assert _ratios(out, "text on page") == ["?"] * len(NAMES)
    assert _ratios(out, "text on the quiet fill on page") == ["?"] * len(NAMES)
    assert "the ground --ui-color-page is not opaque" in out[-2]


def test_a_wrong_name_is_a_finding(run: Run) -> None:
    code, out = run(":root { --ui-color-seel: #000; --own: 1px }")
    assert (code, out[-2]) == (1, "TH-04 app.css:1 --ui-color-seel is not a variable of the installed theme")


def test_an_import_is_followed_with_its_layer(run: Run) -> None:
    css = (
        "@import '@odere-pro/ui-components-kit-css/theme.css';\n@import url('data:text/css,a');\n"
        "@import './in.css' layer(tokens);"
    )
    code, out = run(css, {"in.css": f"@import './app.css';\n:root {{ {ON}: #fff }}"})
    assert _ratios(out) == ["5.44", "4.97", "3.56", "4.97"]
    assert code == 1
    assert "note: app.css:2 imports an address, and this command reads files only" in out


def test_an_import_with_a_media_rule_keeps_the_rule(run: Run) -> None:
    _, out = run("@import './in.css' (prefers-color-scheme: light);", {"in.css": f":root {{ {ON}: #000 }}"})
    assert _ratios(out)[:2] == ["5.44", "4.22"]


def test_an_import_that_is_gone_is_a_finding(run: Run) -> None:
    code, out = run("@import './gone.css';\n@import 'no-package/a.css';")
    assert (code, _rules(out)) == (1, ["TH-06", "TH-06"])


def test_the_second_theme_of_the_package_is_found_by_its_export(bare: Write, fixtures: Path, capsys: Capture) -> None:
    root = bare({"app.css": "@import '@odere-pro/ui-components-kit-tokens/classic.css' layer(tokens);"})
    shutil.copytree(fixtures / "node_modules", root / "node_modules")
    bare({f"{TOKENS}/classic.css": f":root:not([data-mode]) {{ {ON}: #fff }}"})
    assert theme.main(["--root", str(root), "--css", "app.css"]) == 1
    assert _ratios(capsys.readouterr().out.splitlines())[0] == "3.56"


def test_the_last_file_wins_and_a_page_gives_its_style(run: Run) -> None:
    page = f"<p>:root {{ {ON}: red }}</p>\n<style is:global>\n:root {{ {ON}: #fff }}\n</style>"
    _, out = run(f":root {{ {ON}: #000 }}", {"b.svelte": page}, "app.css", "b.svelte")
    assert _ratios(out)[0] == "3.56"
    assert out[-2].startswith("TH-01 b.svelte:3 ")


def test_a_missing_file_and_no_file_are_bad_input(app: Write, capsys: Capture) -> None:
    root = str(app({}))
    assert theme.main(["--root", root, "--css", "no.css"]) == 2
    assert theme.main(["--root", f"{root}/no", "--css", "no.css"]) == 2
    with pytest.raises(SystemExit) as stop:
        theme.main(["--root", root])
    assert stop.value.code == 2
    assert capsys.readouterr().out == ""


def test_no_facts_is_a_finding_and_no_ratio(bare: Write, capsys: Capture) -> None:
    assert theme.main(["--root", str(bare({"a.css": ""})), "--css", "a.css"]) == 1
    assert "no ratio is computed" in capsys.readouterr().out


@pytest.mark.parametrize("data", ["{", "[]", '{"shared": {}, "modes": {"dark": {}, "light": {}}, "pairs": []}'])
def test_a_theme_file_with_another_shape_is_bad_input(bare: Write, data: str, capsys: Capture) -> None:
    files = {f"{PACKAGE}/package.json": json.dumps({"version": "9.0.0"}), f"{PACKAGE}/dist/facts/index.md": "x"}
    root = bare({**files, f"{PACKAGE}/dist/facts/theme.json": data, "a.css": ""})
    assert theme.main(["--root", str(root), "--css", "a.css"]) == 2
    assert "theme.json" in capsys.readouterr().err
