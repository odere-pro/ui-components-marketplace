from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from ui_astro import facts
from ui_astro.conftest import Write, package
from ui_astro.files import MAX_BYTES
from ui_astro.served import served

pytestmark = pytest.mark.req("AS-01")

Capture = pytest.CaptureFixture[str]
PACKAGE = "node_modules/@odere-pro/ui-components-kit-"
INDEX = "These files hold the facts of version {}. Read this index.\n"
THEME = "import '@odere-pro/ui-components-kit-css/theme.css';"
BUTTON = "import Button from '@odere-pro/ui-components-kit-astro/Button.astro';"
SWITCH = "import ModeSwitch from '@odere-pro/ui-components-kit-astro/ModeSwitch.astro';"
PRE_PAINT = "<head><script is:inline set:html={mode.prePaint} /></head>"


def _run(root: Path, capsys: Capture) -> tuple[int, dict[str, str], list[str]]:
    code = facts.main(["--root", str(root)])
    lines = capsys.readouterr().out.splitlines()
    rows = dict(line.split(": ", 1) for line in lines[:-1] if not line.startswith("finding: "))
    return code, rows, [line.removeprefix("finding: ") for line in lines if line.startswith("finding: ")]


def _page(imports: str, html: str = '<html lang="en">', body: str = "", head: str = "") -> str:
    return f"---\n{imports}\n---\n{html}\n{head}<body>{body}</body></html>\n"


def test_a_clean_app_prints_its_facts_and_exits_zero(fixtures: Path, capsys: Capture) -> None:
    assert facts.main([str(fixtures / "shop-clean")]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "packages: astro 1.0.0, core 1.0.0, css 1.0.0, icons 1.0.0, markdown 1.0.0, tokens 1.0.0",
        "framework: astro 7.5.2",
        "mismatch: none",
        "facts: ../node_modules/@odere-pro/ui-components-kit-astro/dist/facts/index.md",
        "theme: 0 imports",
        "theme from a layout component: Frame in src/layouts/App.astro:25",
        'page: src/layouts/App.astro:17 lang "en", data-mode none, pre-paint script yes',
        "facts: 0 findings",
    ]


def test_an_app_with_faults_exits_one_and_names_each_place(fixtures: Path, capsys: Capture) -> None:
    code, rows, findings = _run(fixtures / "shop-faults", capsys)
    assert code == 1
    assert rows["theme"] == "2 imports (src/layouts/App.astro:2, src/pages/index.astro:2)"
    assert findings == [
        "the theme is imported 2 times: keep 1 import, in the layout",
        "src/layouts/App.astro:8 has no lang on the html element",
        "src/layouts/App.astro:8 has a fixed data-mode and the app has a ModeSwitch: remove the data-mode",
    ]


def test_an_app_with_no_package_says_so_and_does_not_guess(bare: Write, capsys: Capture) -> None:
    code, rows, findings = _run(bare({"package.json": "{}"}), capsys)
    assert (code, rows["packages"], rows["facts"]) == (1, "none installed", "none")
    assert findings == ["@odere-pro/ui-components-kit-astro is not installed: install it, and guess no prop"]


def test_a_package_with_no_facts_is_a_finding(bare: Write, capsys: Capture) -> None:
    code, rows, findings = _run(bare({f"{PACKAGE}astro/package.json": package("1.2.0")}), capsys)
    assert (code, rows["facts"]) == (1, "none")
    assert findings == ["@odere-pro/ui-components-kit-astro 1.2.0 has no facts: update it, and guess no prop"]


def test_facts_of_another_version_are_a_finding(bare: Write, capsys: Capture) -> None:
    index = {f"{PACKAGE}astro/dist/facts/index.md": INDEX.format("1.1.0")}
    code, _, findings = _run(bare({f"{PACKAGE}astro/package.json": package("1.2.0"), **index}), capsys)
    assert code == 1
    assert findings == ["the facts are of version 1.1.0, and 1.2.0 is installed"]


def _installed(astro: dict[str, str], css: str) -> dict[str, str]:
    return {
        f"{PACKAGE}astro/package.json": package("1.2.0", astro),
        f"{PACKAGE}astro/dist/facts/index.md": INDEX.format("1.2.0"),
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
        f"@odere-pro/ui-components-kit-astro 1.2.0 needs @odere-pro/ui-components-kit-css {wanted}, and it gets {found}"
    )
    assert (code, rows["mismatch"], findings) == ((0, "none", []) if fits else (1, text, [text]))


def test_the_app_and_the_framework_can_be_the_mismatch(bare: Write, capsys: Capture) -> None:
    files = _installed({"astro": "^7.0.0"}, "1.0.0")
    own = {
        "package.json": package("0.0.1", {"@odere-pro/ui-components-kit-css": "2.0.0"}),
        "node_modules/astro/package.json": package("6.4.0"),
    }
    code, rows, _ = _run(bare({**files, **own}), capsys)
    assert code == 1
    assert rows["mismatch"] == (
        "the app needs @odere-pro/ui-components-kit-css 2.0.0, and it gets 1.0.0; "
        "@odere-pro/ui-components-kit-astro 1.2.0 needs astro ^7.0.0, and it gets 6.4.0"
    )


def test_the_links_of_pnpm_and_the_parent_folders_are_followed(bare: Write, capsys: Capture) -> None:
    store = "node_modules/.pnpm/astro@1.2.0/node_modules/@odere-pro/ui-components-kit-"
    root = bare(
        {
            f"{store}astro/package.json": package("1.2.0", {"@odere-pro/ui-components-kit-css": "1.1.0"}),
            f"{store}astro/dist/facts/index.md": INDEX.format("1.2.0"),
            f"{store}css/package.json": package("1.1.0"),
            "apps/shop/package.json": package("0.0.1", {"@odere-pro/ui-components-kit-css": "^1.0.0"}),
            "apps/shop/node_modules/@odere-pro/ui-components-kit-css/package.json": package("1.0.0"),
        }
    )
    link = root / "node_modules/@odere-pro/ui-components-kit-astro"
    link.parent.mkdir(parents=True)
    link.symlink_to(root / f"{store}astro", target_is_directory=True)
    code, rows, findings = _run(root / "apps/shop", capsys)
    assert rows["facts"] == "../../node_modules/@odere-pro/ui-components-kit-astro/dist/facts/index.md"
    assert rows["packages"] == "astro 1.2.0, css 1.0.0, 1.1.0"
    assert (code, findings) == (1, ["@odere-pro/ui-components-kit-css is installed 2 times: 1.0.0, 1.1.0"])


@pytest.mark.parametrize(
    ("files", "count", "findings"),
    [
        ({"src/a.astro": f"---\n{BUTTON}\n---\n<Button label='x' />"}, 0, 1),
        ({"src/a.astro": f"---\n{BUTTON}\n// {THEME}\n---\n<Button label='x' />"}, 0, 1),
        ({"src/a.astro": "<p>x</p>"}, 0, 0),
        ({"src/a.astro": f"---\n{BUTTON}\n{THEME}\n---\n<Button label='x' />"}, 1, 0),
        ({"src/a.astro": f"---\n{THEME}\n{THEME}\n---\n"}, 2, 1),
        ({"src/a.css": '@import "@odere-pro/ui-components-kit-css/theme.css";', "src/b.ts": THEME}, 2, 1),
        ({"src/a.astro": _page(THEME), "src/b.astro": _page(THEME)}, 2, 0),
        ({"src/a.astro": _page(THEME), "dist/b.css": '@import "@odere-pro/ui-components-kit-css/theme.css";'}, 1, 0),
    ],
)
def test_the_theme_is_imported_once_for_each_document(
    app: Write, capsys: Capture, files: dict[str, str], count: int, findings: int
) -> None:
    code, rows, found = _run(app(files), capsys)
    assert int(rows["theme"].split()[0]) == count
    assert (len(found), code) == (findings, 1 if findings else 0)


@pytest.mark.parametrize(
    ("html", "shown", "ok"),
    [
        ('<html lang="sv">', 'lang "sv"', True),
        ("<html lang={lang}>", "lang {lang}", True),
        ("<html {...rest}>", "lang not readable", True),
        ('<html lang="">', 'lang ""', False),
        ("<html>", "lang none", False),
    ],
)
def test_the_language_of_a_page(app: Write, capsys: Capture, html: str, shown: str, ok: bool) -> None:
    code, rows, _ = _run(app({"src/a.astro": _page("", html)}), capsys)
    assert shown in rows["page"]
    assert code == (0 if ok else 1)


@pytest.mark.parametrize(
    ("files", "wanted"),
    [
        ({"a.astro": _page(SWITCH, body="<ModeSwitch />")}, ["no pre-paint script"]),
        ({"a.astro": _page(SWITCH, body="<ModeSwitch />", head=PRE_PAINT)}, []),
        ({"a.astro": _page(SWITCH, body="<ModeSwitch />"), "Head.astro": PRE_PAINT}, []),
        ({"a.astro": _page(SWITCH, '<html lang="en" data-mode={mode}>', "<ModeSwitch />")}, []),
        ({"a.astro": _page("", '<html lang="en" data-mode="dark">')}, []),
        ({"a.astro": _page(SWITCH, '<html lang="en" data-mode="dark">', "<ModeSwitch />")}, ["fixed data-mode"]),
    ],
)
def test_the_mode_of_a_page_with_a_switch(
    app: Write, capsys: Capture, files: dict[str, str], wanted: list[str]
) -> None:
    _, _, findings = _run(app({**files, "theme.ts": THEME}), capsys)
    assert len(findings) == len(wanted)
    assert all(part in finding for part, finding in zip(wanted, findings, strict=True))


@pytest.mark.parametrize(
    ("name", "text", "hits"),
    [
        ("public/mode.js", "document.documentElement.dataset.mode=m", 0),
        ("public/other.js", "go()", 1),
        ("public/chart.js", "if (root.dataset.mode === 'dark') go()", 1),
        ("public/set.js", "root.setAttribute('data-mode', m)", 0),
        ("src/pages/mode.js.ts", "export const GET = () => new Response(mode.prePaint);", 0),
        ("src/pages/mode.js.ts", "// mode.prePaint", 1),
        ("src/lib/a.ts", "export const early = mode.prePaint;", 1),
    ],
)
def test_the_script_of_the_mode_can_be_a_file_of_the_site(
    app: Write, capsys: Capture, name: str, text: str, hits: int
) -> None:
    page = _page(SWITCH, body="<ModeSwitch />", head='<script is:inline src="/mode.js"></script>')
    _, _, findings = _run(app({"a.astro": page, "theme.ts": THEME, name: text}), capsys)
    assert len(findings) == hits


SIDES = '<Frame leftLabel="a" sideControls>x</Frame>'
FRAME = "import Frame from '@odere-pro/ui-components-kit-astro/Frame.astro';"
SIDE_PAINT = PRE_PAINT.replace("mode.", "sideColumns.")
SIDE_TAG = "`<script>${sideColumns.prePaint}</script>`"
NO_SIDES = "no file has the script sideColumns.prePaint"


@pytest.mark.parametrize(
    ("head", "wanted"),
    [
        (PRE_PAINT + SIDE_PAINT, []),
        (SIDE_PAINT, ["no pre-paint script"]),
        (PRE_PAINT, [NO_SIDES]),
        (f"{PRE_PAINT}<!-- sideColumns.prePaint -->", [NO_SIDES]),
    ],
)
def test_the_mode_and_the_side_columns_each_need_their_script(
    app: Write, capsys: Capture, head: str, wanted: list[str]
) -> None:
    page = _page(f"{SWITCH}\n{FRAME}", body=f"<ModeSwitch />{SIDES}", head=head)
    code, _, findings = _run(app({"a.astro": page}), capsys)
    assert (code, len(findings)) == (len(wanted), len(wanted))
    assert all(part in finding for part, finding in zip(wanted, findings, strict=True))


@pytest.mark.parametrize(
    ("files", "wanted"),
    [
        ({"a.astro": _page(FRAME, body=SIDES)}, ["a.astro:5 has sideControls"]),
        ({"a.astro": _page(FRAME, body=SIDES), "head.mjs": "write(sideColumns.prePaint);"}, []),
        ({"a.astro": _page(FRAME, body=SIDES), "head.mjs": "// sideColumns.prePaint"}, [NO_SIDES]),
        ({"a.astro": _page(FRAME, body=SIDES), "public/head.js": "r.style.setProperty('--ui-side-now-'+s,w)"}, []),
        ({"a.astro": _page(FRAME, body=SIDES, head="<Fragment set:html={sideColumns.prePaint} />")}, [NO_SIDES]),
        ({"a.astro": _page(FRAME, body=SIDES, head=f"<Fragment set:html={{{SIDE_TAG}}} />")}, []),
        ({"a.astro": _page(f"{FRAME}\nconst early = sideColumns.prePaint;", body=SIDES)}, []),
        ({"a.astro": _page(FRAME, body=SIDES.replace("sideControls", "sideControls={false}"))}, []),
        ({"a.astro": _page(FRAME, body='<Frame leftLabel="a" /><Own sideControls />')}, []),
    ],
)
def test_the_side_columns_need_a_script_when_the_user_can_change_them(
    app: Write, capsys: Capture, files: dict[str, str], wanted: list[str]
) -> None:
    _, _, findings = _run(app(files), capsys)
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
        [sys.executable, "-S", "-m", f"ui_astro.{module}", "--root", str(fixtures / "shop-clean"), *extra],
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
