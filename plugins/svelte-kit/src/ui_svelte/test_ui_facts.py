from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from ui_svelte import facts
from ui_svelte.conftest import Write, package
from ui_svelte.files import MAX_BYTES
from ui_svelte.served import served

pytestmark = pytest.mark.req("SS-01")

Capture = pytest.CaptureFixture[str]
PACKAGE = "node_modules/@odere-pro/ui-components-kit-"
INDEX = "These files hold the facts of version {}. Read this index.\n"
THEME = "import '@odere-pro/ui-components-kit-css/theme.css';"
BUTTON = "import Button from '@odere-pro/ui-components-kit-svelte/Button.svelte';"
SWITCH = "import ModeSwitch from '@odere-pro/ui-components-kit-svelte/ModeSwitch.svelte';"
PRE_PAINT = "<svelte:head>{@html `<script>${mode.prePaint}</script>`}</svelte:head>"
HTML = '<!doctype html>\n<html lang="en"><head>%sveltekit.head%</head><body>%sveltekit.body%</body></html>\n'


def _run(root: Path, capsys: Capture) -> tuple[int, dict[str, str], list[str]]:
    code = facts.main(["--root", str(root)])
    lines = capsys.readouterr().out.splitlines()
    rows = dict(line.split(": ", 1) for line in lines[:-1] if not line.startswith("finding: "))
    return code, rows, [line.removeprefix("finding: ") for line in lines if line.startswith("finding: ")]


def _part(imports: str, body: str = "") -> str:
    return f"<script>\n{imports}\n</script>\n{body}\n"


def test_a_clean_app_prints_its_facts_and_exits_zero(fixtures: Path, capsys: Capture) -> None:
    assert facts.main([str(fixtures / "shop-clean")]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "packages: core 1.0.0, css 1.0.0, icons 1.0.0, markdown 1.0.0, svelte 1.0.0, tokens 1.0.0",
        "framework: svelte 5.63.0, kit 3.7.0",
        "mismatch: none",
        "facts: ../node_modules/@odere-pro/ui-components-kit-svelte/dist/facts/index.md",
        "theme: 0 imports",
        "theme from a layout component: Frame in src/routes/+layout.svelte:24",
        'page: src/app.html:2 lang "en", data-mode none, pre-paint script yes',
        "facts: 0 findings",
    ]


def test_an_app_with_faults_exits_one_and_names_each_place(fixtures: Path, capsys: Capture) -> None:
    code, rows, findings = _run(fixtures / "shop-faults", capsys)
    assert code == 1
    assert rows["theme"] == "2 imports (src/routes/+layout.svelte:2, src/routes/+page.svelte:2)"
    assert findings == [
        "the theme is imported 2 times: keep 1 import, in the root layout",
        "src/app.html:2 has no lang on the html element",
        "src/app.html:2 has a fixed data-mode and the app has a ModeSwitch: remove the data-mode",
    ]


def test_an_app_with_no_package_says_so_and_does_not_guess(bare: Write, capsys: Capture) -> None:
    code, rows, findings = _run(bare({"package.json": "{}"}), capsys)
    assert (code, rows["packages"], rows["facts"]) == (1, "none installed", "none")
    assert findings == ["@odere-pro/ui-components-kit-svelte is not installed: install it, and guess no prop"]


def test_a_package_with_no_facts_is_a_finding(bare: Write, capsys: Capture) -> None:
    code, rows, findings = _run(bare({f"{PACKAGE}svelte/package.json": package("1.2.0")}), capsys)
    assert (code, rows["facts"]) == (1, "none")
    assert findings == ["@odere-pro/ui-components-kit-svelte 1.2.0 has no facts: update it, and guess no prop"]


def test_facts_of_another_version_are_a_finding(bare: Write, capsys: Capture) -> None:
    index = {f"{PACKAGE}svelte/dist/facts/index.md": INDEX.format("1.1.0")}
    code, _, findings = _run(bare({f"{PACKAGE}svelte/package.json": package("1.2.0"), **index}), capsys)
    assert code == 1
    assert findings == ["the facts are of version 1.1.0, and 1.2.0 is installed"]


def _installed(svelte: dict[str, str], css: str) -> dict[str, str]:
    return {
        f"{PACKAGE}svelte/package.json": package("1.2.0", svelte),
        f"{PACKAGE}svelte/dist/facts/index.md": INDEX.format("1.2.0"),
        f"{PACKAGE}css/package.json": package(css),
    }


@pytest.mark.parametrize(
    ("wanted", "found", "fits"),
    [
        ("1.2.0", "1.2.0", True),
        ("1.2.0", "1.1.0", False),
        ("^1.2.0", "1.9.3", True),
        ("^1.2.0", "2.0.0", False),
        ("^1.2.0", "1.1.9", False),
        ("^0.2.0", "0.3.0", False),
        ("^0.2.0", "0.2.7", True),
        ("^0.0.3", "0.0.4", False),
        (">=1", "0.1.0", True),
    ],
)
def test_a_package_that_does_not_fit_is_a_mismatch(
    bare: Write, capsys: Capture, wanted: str, found: str, fits: bool
) -> None:
    code, rows, findings = _run(bare(_installed({"@odere-pro/ui-components-kit-css": wanted}, found)), capsys)
    text = (
        "@odere-pro/ui-components-kit-svelte 1.2.0 needs @odere-pro/ui-components-kit-css "
        f"{wanted}, and it gets {found}"
    )
    assert (code, rows["mismatch"], findings) == ((0, "none", []) if fits else (1, text, [text]))


def test_the_app_and_the_framework_can_be_the_mismatch(bare: Write, capsys: Capture) -> None:
    files = _installed({"svelte": "^5.57.0"}, "1.0.0")
    own = {
        "package.json": package("0.0.1", {"@odere-pro/ui-components-kit-css": "2.0.0"}),
        "node_modules/svelte/package.json": package("5.20.0"),
    }
    code, rows, _ = _run(bare({**files, **own}), capsys)
    assert code == 1
    assert rows["mismatch"] == (
        "the app needs @odere-pro/ui-components-kit-css 2.0.0, and it gets 1.0.0; "
        "@odere-pro/ui-components-kit-svelte 1.2.0 needs svelte ^5.57.0, and it gets 5.20.0"
    )


def test_the_links_of_pnpm_and_the_parent_folders_are_followed(bare: Write, capsys: Capture) -> None:
    store = "node_modules/.pnpm/svelte@1.2.0/node_modules/@odere-pro/ui-components-kit-"
    root = bare(
        {
            f"{store}svelte/package.json": package("1.2.0", {"@odere-pro/ui-components-kit-css": "1.1.0"}),
            f"{store}svelte/dist/facts/index.md": INDEX.format("1.2.0"),
            f"{store}css/package.json": package("1.1.0"),
            "apps/shop/package.json": package("0.0.1", {"@odere-pro/ui-components-kit-css": "^1.0.0"}),
            "apps/shop/node_modules/@odere-pro/ui-components-kit-css/package.json": package("1.0.0"),
        }
    )
    link = root / "node_modules/@odere-pro/ui-components-kit-svelte"
    link.parent.mkdir(parents=True)
    link.symlink_to(root / f"{store}svelte", target_is_directory=True)
    code, rows, findings = _run(root / "apps/shop", capsys)
    assert rows["facts"] == "../../node_modules/@odere-pro/ui-components-kit-svelte/dist/facts/index.md"
    assert rows["packages"] == "css 1.0.0, 1.1.0, svelte 1.2.0"
    assert (code, findings) == (1, ["@odere-pro/ui-components-kit-css is installed 2 times: 1.0.0, 1.1.0"])


@pytest.mark.parametrize(
    ("files", "count", "findings"),
    [
        ({"src/a.svelte": _part(BUTTON, "<Button label='x' />")}, 0, 1),
        ({"src/a.svelte": _part(f"{BUTTON}\n// {THEME}", "<Button label='x' />")}, 0, 1),
        ({"src/a.svelte": "<p>x</p>"}, 0, 0),
        ({"src/a.svelte": _part(f"{BUTTON}\n{THEME}", "<Button label='x' />")}, 1, 0),
        ({"src/a.svelte": _part(f"{THEME}\n{THEME}")}, 2, 1),
        ({"src/a.css": '@import "@odere-pro/ui-components-kit-css/theme.css";', "src/b.ts": THEME}, 2, 1),
        ({"r/(a)/+layout.svelte": _part(THEME), "r/(b)/+layout.svelte": _part(THEME)}, 2, 0),
        ({"r/+layout.svelte": _part(THEME), "r/(b)/+layout.svelte": _part(THEME)}, 2, 1),
        ({"r/(a)/+layout.svelte": _part(THEME), "r/+layout.ts": THEME}, 2, 1),
        ({"r/(a)/+layout.svelte": _part(THEME), "r/(b)/+page.svelte": _part(THEME)}, 2, 1),
        ({"src/a.svelte": _part(THEME), "dist/b.css": '@import "@odere-pro/ui-components-kit-css/theme.css";'}, 1, 0),
        ({"src/a.svelte": _part(THEME), ".svelte-kit/b.js": THEME}, 1, 0),
    ],
)
def test_the_theme_is_imported_once_for_each_root_layout(
    app: Write, capsys: Capture, files: dict[str, str], count: int, findings: int
) -> None:
    code, rows, found = _run(app(files), capsys)
    assert int(rows["theme"].split()[0]) == count
    assert (len(found), code) == (findings, 1 if findings else 0)


@pytest.mark.parametrize(
    ("html", "shown", "ok"),
    [
        ('<html lang="sv">', 'lang "sv"', True),
        ('<html lang="%lang%">', 'lang "%lang%"', True),
        ('<html lang="">', 'lang ""', False),
        ("<html>", "lang none", False),
    ],
)
def test_the_language_of_a_page(app: Write, capsys: Capture, html: str, shown: str, ok: bool) -> None:
    code, rows, _ = _run(app({"src/app.html": HTML.replace('<html lang="en">', html)}), capsys)
    assert shown in rows["page"]
    assert code == (0 if ok else 1)


@pytest.mark.parametrize(
    ("files", "wanted"),
    [
        ({}, ["no pre-paint script"]),
        ({"b.svelte": _part("import { mode } from '@odere-pro/ui-components-kit-core';", PRE_PAINT)}, []),
        ({"b.svelte": _part("const early = mode.prePaint;", "<svelte:head>{@html early}</svelte:head>")}, []),
        ({"b.svelte": _part("const early = mode.prePaint;", "<p>{@html early}</p>")}, ["no pre-paint script"]),
        ({"b.svelte": _part("// mode.prePaint", "<svelte:head>{@html x}</svelte:head>")}, ["no pre-paint script"]),
        ({"hooks.server.ts": "const go = { transformPageChunk: () => mode.prePaint };"}, []),
        ({"hooks.server.ts": "// transformPageChunk: mode.prePaint"}, ["no pre-paint script"]),
        ({"other.ts": "const early = mode.prePaint;"}, ["no pre-paint script"]),
        ({"app.html": HTML.replace("<head>", "<head><script>x.dataset.mode = m;</script>")}, []),
        ({"app.html": HTML.replace("<html", '<html data-mode="%mode%"')}, []),
        ({"app.html": HTML.replace("<html", '<html data-mode="dark"')}, ["fixed data-mode"]),
        ({"app.html": HTML.replace("<html", '<html data-mode="dark"'), "a.svelte": "<p>x</p>"}, []),
        ({"static/index.html": "<html></html>"}, ["no pre-paint script"]),
    ],
)
def test_the_mode_of_a_page_with_a_switch(
    app: Write, capsys: Capture, files: dict[str, str], wanted: list[str]
) -> None:
    _, _, findings = _run(
        app({"a.svelte": _part(SWITCH, "<ModeSwitch />"), "app.html": HTML, "theme.ts": THEME, **files}), capsys
    )
    assert len(findings) == len(wanted)
    assert all(part in finding for part, finding in zip(wanted, findings, strict=True))


FRAME = "import Frame from '@odere-pro/ui-components-kit-svelte/Frame.svelte';"
SIDES = _part(FRAME, "<Frame leftLabel='a' sideControls>x</Frame>")
SIDE_PAINT = PRE_PAINT.replace("mode.", "sideColumns.")
NO_SIDES = "no file has the script sideColumns.prePaint"


@pytest.mark.parametrize(
    ("files", "wanted"),
    [
        ({"b.svelte": _part("", PRE_PAINT + SIDE_PAINT)}, []),
        ({"b.svelte": _part("", SIDE_PAINT)}, ["no pre-paint script"]),
        ({"b.svelte": _part("", PRE_PAINT)}, [NO_SIDES]),
        ({"b.svelte": _part("// sideColumns.prePaint", PRE_PAINT)}, [NO_SIDES]),
        ({"b.svelte": _part("const early = sideColumns.prePaint;", PRE_PAINT)}, []),
        ({"b.svelte": _part("", PRE_PAINT), "head.mjs": "write(sideColumns.prePaint);"}, []),
        ({"b.svelte": _part("", PRE_PAINT), "static/head.js": "r.style.setProperty('--ui-side-now-'+s,w)"}, []),
        ({"static/mode.js": "root.dataset.mode=m", "b.svelte": _part("", SIDE_PAINT)}, []),
        ({"hooks.server.ts": "({ transformPageChunk: () => sideColumns.prePaint });"}, ["no pre-paint script"]),
        ({"b.svelte": _part("", PRE_PAINT), "a.svelte": SIDES.replace("sideControls", "sideControls={false}")}, []),
        ({"b.svelte": _part("", PRE_PAINT), "a.svelte": "<Own sideControls />"}, []),
    ],
)
def test_the_mode_and_the_side_columns_each_need_their_script(
    app: Write, capsys: Capture, files: dict[str, str], wanted: list[str]
) -> None:
    every = {"m.svelte": _part(SWITCH, "<ModeSwitch />"), "a.svelte": SIDES, "app.html": HTML, "t.ts": THEME, **files}
    _, _, findings = _run(app(every), capsys)
    assert len(findings) == len(wanted)
    assert all(part in finding for part, finding in zip(wanted, findings, strict=True))


def test_a_folder_that_is_not_there_is_bad_input(tmp_path: Path, capsys: Capture) -> None:
    assert facts.main(["--root", str(tmp_path / "no")]) == 2
    captured = capsys.readouterr()
    assert (captured.out, "is not a folder" in captured.err) == ("", True)


@pytest.mark.parametrize("module", ["facts", "audit", "theme"])
def test_each_command_runs_with_the_plugin_folder_only(module: str, fixtures: Path) -> None:
    plugin = fixtures.parents[1]
    extra = ("--css", "src/styles/theme.css") if module == "theme" else ()
    done = subprocess.run(
        [sys.executable, "-S", "-m", f"ui_svelte.{module}", "--root", str(fixtures / "shop-clean"), *extra],
        env={**os.environ, "PYTHONPATH": str(plugin / "src")},
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert (done.returncode, done.stderr) == (0, "")
    assert done.stdout.splitlines()[-1].startswith(f"{module}: ")


def test_a_large_file_that_the_app_serves_is_not_read(tmp_path: Path) -> None:
    (tmp_path / "public").mkdir()
    (tmp_path / "public/a.js").write_text("a", encoding="utf-8")
    (tmp_path / "public/b.js").write_text("b" * (MAX_BYTES + 1), encoding="utf-8")
    assert served(tmp_path) == "a"


def test_a_folder_and_a_lost_link_with_the_name_of_a_script_are_not_read(tmp_path: Path) -> None:
    (tmp_path / "public/chart.js").mkdir(parents=True)
    (tmp_path / "public/lost.js").symlink_to(tmp_path / "nothing.js")
    (tmp_path / "public/mode.js").write_text("a", encoding="utf-8")
    assert served(tmp_path) == "a"
