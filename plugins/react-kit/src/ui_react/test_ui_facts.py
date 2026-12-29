from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from ui_react import facts
from ui_react.conftest import Write, package
from ui_react.files import MAX_BYTES
from ui_react.served import served

pytestmark = pytest.mark.req("RS-01")

Capture = pytest.CaptureFixture[str]
PACKAGE = "node_modules/@odere-pro/ui-components-kit-"
INDEX = "These files hold the facts of version {}. Read this index.\n"
THEME = "import '@odere-pro/ui-components-kit-css/theme.css';\n"
CSS_THEME = '@import "@odere-pro/ui-components-kit-css/theme.css";'
BUTTON = "import Button from '@odere-pro/ui-components-kit-react/Button';\nexport default () => <Button label='x' />;\n"
SWITCH = (
    "import ModeSwitch from '@odere-pro/ui-components-kit-react/ModeSwitch';\nexport default () => <ModeSwitch />;\n"
)
SERVER = "import { renderToReadableStream } from 'react-dom/server';\n"
HTML = '<!doctype html>\n<html lang="en"><head></head><body><div id="root"></div></body></html>\n'
SCRIPT = "<script dangerouslySetInnerHTML={{ __html: mode.prePaint }} />"
SHELL = "export default () => <html lang='en' suppressHydrationWarning><head>%s</head></html>;\n"


def _run(root: Path, capsys: Capture) -> tuple[int, dict[str, str], list[str]]:
    code = facts.main(["--root", str(root)])
    lines = capsys.readouterr().out.splitlines()
    rows = dict(line.split(": ", 1) for line in lines[:-1] if not line.startswith("finding: "))
    return code, rows, [line.removeprefix("finding: ") for line in lines if line.startswith("finding: ")]


def test_a_clean_app_prints_its_facts_and_exits_zero(fixtures: Path, capsys: Capture) -> None:
    assert facts.main([str(fixtures / "shop-clean")]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "packages: core 1.0.0, css 1.0.0, icons 1.0.0, markdown 1.0.0, react 1.0.0, tokens 1.0.0",
        "framework: react 19.3.1, react-dom 19.3.1",
        "mismatch: none",
        "facts: ../node_modules/@odere-pro/ui-components-kit-react/dist/facts/index.md",
        "theme: 0 imports",
        "theme from a layout component: Frame in src/App.tsx:36",
        'page: index.html:2 lang "en", data-mode none, pre-paint script yes, server render no',
        "facts: 0 findings",
    ]


def test_an_app_with_faults_exits_one_and_names_each_place(fixtures: Path, capsys: Capture) -> None:
    code, rows, findings = _run(fixtures / "shop-faults", capsys)
    assert code == 1
    assert rows["theme"] == "2 imports (src/main.tsx:1, src/pages/Orders.tsx:1)"
    assert findings == [
        "the theme is imported 2 times: keep 1 import, in the file that starts the app",
        "index.html:2 has no lang on the html element",
        "index.html:2 has a fixed data-mode and the app has a ModeSwitch: remove the data-mode",
    ]


def test_an_app_with_no_package_says_so_and_does_not_guess(bare: Write, capsys: Capture) -> None:
    code, rows, findings = _run(bare({"package.json": "{}"}), capsys)
    assert (code, rows["packages"], rows["facts"]) == (1, "none installed", "none")
    assert rows["framework"] == "react is not installed"
    assert findings == ["@odere-pro/ui-components-kit-react is not installed: install it, and guess no prop"]


def test_a_package_with_no_facts_is_a_finding(bare: Write, capsys: Capture) -> None:
    code, rows, findings = _run(bare({f"{PACKAGE}react/package.json": package("1.2.0")}), capsys)
    assert (code, rows["facts"]) == (1, "none")
    assert findings == ["@odere-pro/ui-components-kit-react 1.2.0 has no facts: update it, and guess no prop"]


def test_facts_of_another_version_are_a_finding(bare: Write, capsys: Capture) -> None:
    index = {f"{PACKAGE}react/dist/facts/index.md": INDEX.format("1.1.0")}
    code, _, findings = _run(bare({f"{PACKAGE}react/package.json": package("1.2.0"), **index}), capsys)
    assert code == 1
    assert findings == ["the facts are of version 1.1.0, and 1.2.0 is installed"]


def _installed(needs: dict[str, str], css: str) -> dict[str, str]:
    return {
        f"{PACKAGE}react/package.json": package("1.2.0", needs),
        f"{PACKAGE}react/dist/facts/index.md": INDEX.format("1.2.0"),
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
        f"@odere-pro/ui-components-kit-react 1.2.0 needs @odere-pro/ui-components-kit-css {wanted}, and it gets {found}"
    )
    assert (code, rows["mismatch"], findings) == ((0, "none", []) if fits else (1, text, [text]))


def test_the_app_and_the_framework_can_be_the_mismatch(bare: Write, capsys: Capture) -> None:
    files = _installed({"react": "^19.0.0"}, "1.0.0")
    own = {
        "package.json": package("0.0.1", {"@odere-pro/ui-components-kit-css": "2.0.0"}),
        "node_modules/react/package.json": package("18.3.1"),
    }
    code, rows, _ = _run(bare({**files, **own}), capsys)
    assert code == 1
    assert rows["mismatch"] == (
        "the app needs @odere-pro/ui-components-kit-css 2.0.0, and it gets 1.0.0; "
        "@odere-pro/ui-components-kit-react 1.2.0 needs react ^19.0.0, and it gets 18.3.1"
    )


def test_react_and_react_dom_of_2_versions_are_a_mismatch(bare: Write, capsys: Capture) -> None:
    own = {
        "node_modules/react/package.json": package("19.3.1"),
        "node_modules/react-dom/package.json": package("19.3.0"),
    }
    code, rows, findings = _run(bare({**_installed({}, "1.0.0"), **own}), capsys)
    assert (code, rows["framework"]) == (1, "react 19.3.1, react-dom 19.3.0")
    assert findings == [rows["mismatch"]] == ["react 19.3.1 and react-dom 19.3.0 must be equal"]


def test_the_links_of_pnpm_and_the_parent_folders_are_followed(bare: Write, capsys: Capture) -> None:
    store = "node_modules/.pnpm/react@1.2.0/node_modules/@odere-pro/ui-components-kit-"
    root = bare(
        {
            f"{store}react/package.json": package("1.2.0", {"@odere-pro/ui-components-kit-css": "1.1.0"}),
            f"{store}react/dist/facts/index.md": INDEX.format("1.2.0"),
            f"{store}css/package.json": package("1.1.0"),
            "apps/shop/package.json": package("0.0.1", {"@odere-pro/ui-components-kit-css": "^1.0.0"}),
            "apps/shop/node_modules/@odere-pro/ui-components-kit-css/package.json": package("1.0.0"),
        }
    )
    link = root / "node_modules/@odere-pro/ui-components-kit-react"
    link.parent.mkdir(parents=True)
    link.symlink_to(root / f"{store}react", target_is_directory=True)
    code, rows, findings = _run(root / "apps/shop", capsys)
    assert rows["facts"] == "../../node_modules/@odere-pro/ui-components-kit-react/dist/facts/index.md"
    assert rows["packages"] == "css 1.0.0, 1.1.0, react 1.2.0"
    assert (code, findings) == (1, ["@odere-pro/ui-components-kit-css is installed 2 times: 1.0.0, 1.1.0"])


def _starts(source: str) -> str:
    return HTML.replace("</head>", f'<script type="module" src="{source}"></script></head>')


@pytest.mark.parametrize(
    ("files", "count", "findings"),
    [
        ({"src/a.tsx": BUTTON}, 0, 1),
        ({"src/a.tsx": f"// {THEME}{BUTTON}"}, 0, 1),
        ({"src/a.tsx": "export default () => <p>x</p>;"}, 0, 0),
        ({"src/a.tsx": THEME + BUTTON}, 1, 0),
        ({"src/a.tsx": BUTTON, "src/main.ts": THEME}, 1, 0),
        ({"src/a.tsx": THEME + THEME}, 2, 1),
        ({"src/a.css": CSS_THEME, "src/b.ts": THEME}, 2, 1),
        ({"index.html": _starts("/src/a.ts"), "src/a.ts": THEME, "src/b.ts": THEME}, 2, 1),
        (
            {
                "index.html": _starts("/src/a.ts"),
                "desk/index.html": _starts("b.ts"),
                "src/a.ts": THEME,
                "desk/b.ts": THEME,
            },
            2,
            0,
        ),
        ({"src/a.tsx": THEME, "dist/b.css": CSS_THEME}, 1, 0),
        ({"src/a.tsx": THEME, ".react-router/b.js": THEME}, 1, 0),
    ],
)
def test_the_theme_is_imported_once_for_each_file_that_starts_an_app(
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
    code, rows, _ = _run(app({"index.html": HTML.replace('<html lang="en">', html)}), capsys)
    assert shown in rows["page"]
    assert code == (0 if ok else 1)


@pytest.mark.parametrize(
    ("html", "shown", "ok"),
    [
        ("<html lang={lang}>", "lang {lang}", True),
        ("<html {...rest}>", "lang not readable", True),
        ("<html>", "lang none", False),
    ],
)
def test_the_language_of_a_page_that_react_draws(app: Write, capsys: Capture, html: str, shown: str, ok: bool) -> None:
    code, rows, _ = _run(app({"src/root.tsx": f"export default () => {html}x</html>;"}), capsys)
    assert (shown in rows["page"], "server render yes" in rows["page"]) == (True, True)
    assert code == (0 if ok else 1)


@pytest.mark.parametrize(
    ("files", "wanted"),
    [
        ({}, []),
        ({"server.ts": SERVER}, ["no pre-paint script"]),
        ({"client.tsx": "hydrateRoot(place, view);"}, ["no pre-paint script"]),
        ({"client.tsx": "// hydrateRoot(place, view);"}, []),
        ({"server.ts": SERVER + "page.replace('<!--head-->', `<script>${mode.prePaint}</script>`);"}, []),
        ({"server.ts": SERVER + "// `<script>${mode.prePaint}</script>`"}, ["no pre-paint script"]),
        ({"server.ts": SERVER, "head.tsx": f"export default () => {SCRIPT};"}, []),
        ({"server.ts": SERVER, "vite.config.ts": "({ transformIndexHtml: () => mode.prePaint });"}, []),
        ({"server.ts": SERVER, "other.ts": "const early = mode.prePaint;"}, ["no pre-paint script"]),
        ({"server.ts": SERVER, "index.html": HTML.replace("<head>", "<head><script>x.dataset.mode=m</script>")}, []),
        ({"server.ts": SERVER, "index.html": HTML.replace("<html", '<html data-mode="%mode%"')}, []),
        ({"index.html": HTML.replace("<html", '<html data-mode="dark"')}, ["fixed data-mode"]),
        ({"index.html": HTML.replace("<html", '<html data-mode="dark"'), "a.tsx": ""}, []),
        ({"public/index.html": "<html></html>"}, []),
        ({"docs/other.html": "<html></html>"}, []),
    ],
)
def test_the_mode_of_a_page_with_a_switch(
    app: Write, capsys: Capture, files: dict[str, str], wanted: list[str]
) -> None:
    _, _, findings = _run(app({"a.tsx": SWITCH, "index.html": HTML, "theme.ts": THEME, **files}), capsys)
    assert len(findings) == len(wanted)
    assert all(part in finding for part, finding in zip(wanted, findings, strict=True))


@pytest.mark.parametrize(
    ("shell", "wanted"),
    [
        (SHELL % SCRIPT, []),
        (SHELL % "", ["no pre-paint script"]),
        ((SHELL % SCRIPT).replace(" suppressHydrationWarning", ""), ["no suppressHydrationWarning"]),
        ((SHELL % "").replace("lang='en'", "lang='en' data-mode={mode}"), []),
        ((SHELL % "").replace("lang='en'", "lang='en' data-mode='dark'"), ["fixed data-mode"]),
    ],
)
def test_the_mode_of_a_page_that_react_draws(app: Write, capsys: Capture, shell: str, wanted: list[str]) -> None:
    _, _, findings = _run(app({"a.tsx": SWITCH, "root.tsx": THEME + shell}), capsys)
    assert len(findings) == len(wanted)
    assert all(part in finding for part, finding in zip(wanted, findings, strict=True))


FRAME = "import Frame from '@odere-pro/ui-components-kit-react/Frame';\n"
SIDES = FRAME + "export default () => <Frame leftLabel='a' sideControls>x</Frame>;\n"
SIDE_SCRIPT = SCRIPT.replace("mode.", "sideColumns.")
NO_SIDES = "no file has the script sideColumns.prePaint"


@pytest.mark.parametrize(
    ("files", "wanted"),
    [
        ({"root.tsx": SHELL % (SCRIPT + SIDE_SCRIPT)}, []),
        ({"root.tsx": SHELL % SIDE_SCRIPT}, ["no pre-paint script"]),
        ({"root.tsx": SHELL % SCRIPT}, [NO_SIDES]),
        ({"root.tsx": f"// sideColumns.prePaint\n{SHELL % SCRIPT}"}, [NO_SIDES]),
        ({"root.tsx": SHELL % SCRIPT, "head.mjs": "write(sideColumns.prePaint);"}, []),
        ({"root.tsx": SHELL % SCRIPT, "public/head.js": "r.style.setProperty('--ui-side-now-'+s,w)"}, []),
        ({"public/mode.js": "root.dataset.mode=m", "root.tsx": SHELL % SIDE_SCRIPT}, []),
        ({"index.html": HTML}, []),
        ({"root.tsx": SHELL % SCRIPT, "a.tsx": SIDES.replace("sideControls", "sideControls={false}")}, []),
        ({"root.tsx": SHELL % SCRIPT, "a.tsx": "export default () => <Own sideControls />;"}, []),
    ],
)
def test_the_mode_and_the_side_columns_each_need_their_script(
    app: Write, capsys: Capture, files: dict[str, str], wanted: list[str]
) -> None:
    _, _, findings = _run(app({"m.tsx": SWITCH, "a.tsx": SIDES, "t.ts": THEME, **files}), capsys)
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
        [sys.executable, "-S", "-m", f"ui_react.{module}", "--root", str(fixtures / "shop-clean"), *extra],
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
