from __future__ import annotations

import json
import random
import shutil
from pathlib import Path

import pytest

from ui_docs import cli as docs
from ui_docs.conftest import Write

pytestmark = pytest.mark.req("DK-02")

Capture = pytest.CaptureFixture[str]
HEAD = "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"
BASE = ("--base", "/store-orders")
HOME = "web/dist/index.html"
FOOT = '<footer>Built from commit <a href="https://example.com/commit/a1b2c3d">a1b2c3d</a></footer>'


def _copy(fixtures: Path, name: str, to: Path) -> Path:
    shutil.copytree(fixtures / name, to / name)
    (to / name / ".git").mkdir()
    (to / name / ".git/HEAD").write_text(f"{HEAD}\n", encoding="utf-8")
    return to / name


def _check(root: Path, capsys: Capture, *more: str) -> tuple[int, list[str]]:
    code = docs.main(["check", "--site", str(root / "web/dist"), *more])
    return code, capsys.readouterr().out.splitlines()


def _all(root: Path, capsys: Capture) -> tuple[int, list[str]]:
    spec = ("--spec", str(root / "web/live-docs.toml"))
    return _check(root, capsys, *spec, "--data", str(root / "web/src/data"), "--root", str(root), *BASE)


def _page(body: str, head: str = "") -> str:
    meta = '<title>A</title><meta name="description" content="b" />'
    return f'<!doctype html><html lang="en"><head>{meta}{head}</head><body><main><h1>A</h1>{body}</main></body></html>'


def _found(root: Path, capsys: Capture, *more: str) -> list[str]:
    code, out = _check(root, capsys, *more)
    found = [line.split(" ", 1)[0] for line in out if line.startswith("LD-")]
    assert code == (1 if found else 0)
    return found


def test_a_right_site_passes_each_check(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    code, out = _all(_copy(fixtures, "docs-orders", tmp_path), capsys)
    assert out == ["docs check: 3 pages, 0 findings, 0 checks not run"]
    assert code == 0


def test_each_planted_fault_has_1_finding_with_its_page(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    code, out = _all(_copy(fixtures, "docs-faults", tmp_path), capsys)
    assert code == 1
    assert [tuple(line.split(":")[0].split(" ")) for line in out[:-1]] == [
        ("LD-33", "docs/architecture/index.html"),
        ("LD-30", "docs/returns/index.html"),
        ("LD-28", "index.html"),
        ("LD-1", "index.html"),
        ("LD-16", "index.html"),
        ("LD-18", "index.html"),
        ("LD-18", "index.html"),
        ("LD-29", "index.html"),
    ]
    assert out[-1] == "docs check: 3 pages, 8 findings, 0 checks not run"


def test_a_check_with_no_input_is_named_and_not_counted_as_a_pass(fixtures: Path, capsys: Capture) -> None:
    code, out = _check(fixtures / "docs-orders", capsys, *BASE)
    assert out == [
        "not checked: LD-28, because --data is not given",
        "not checked: LD-30, because --root is not given",
        "not checked: SH-01 to SH-14, because --spec is not given",
        "docs check: 3 pages, 0 findings, 3 checks not run",
    ]
    assert code == 0


@pytest.mark.parametrize(
    ("body", "wanted"),
    [
        ("<h1>B</h1>", "2 h1"),
        ("</main><main>", "2 main"),
        ('<p id="a">x</p><p id="a">y</p>', 'the id "a" 2 times'),
    ],
)
def test_a_page_has_1_title_1_main_and_no_equal_ids(body: str, wanted: str, bare: Write, capsys: Capture) -> None:
    code, out = _check(bare({HOME: _page(body)}), capsys)
    assert code == 1
    assert out[0].startswith("LD-1 index.html:1 ")
    assert wanted in out[0]


def test_a_page_with_no_title_and_no_description_has_2_findings(bare: Write, capsys: Capture) -> None:
    text = "<html><head></head><body><main><h1>A</h1><svg><title>B</title></svg></main></body></html>"
    assert _found(bare({HOME: text}), capsys) == ["LD-1", "LD-1"]


def test_a_redirect_page_needs_no_title_and_no_foot(bare: Write, capsys: Capture) -> None:
    text = '<!doctype html><title>Go</title><meta http-equiv="refresh" content="0;url=/a/">'
    root = bare({HOME: _page(FOOT), "web/dist/old/index.html": text, ".git/HEAD": HEAD})
    assert _found(root, capsys, "--root", str(root)) == []


def test_an_id_in_a_template_is_not_on_the_page(bare: Write, capsys: Capture) -> None:
    body = '<p id="a">x</p><template><p id="a">y</p><h1>B</h1></template>'
    assert _found(bare({HOME: _page(body)}), capsys) == []


@pytest.mark.parametrize(
    ("command", "hit"),
    [
        ("make orders STORE=&lt;store&gt;", True),
        ("cp &lt;the old file&gt; new.csv", True),
        ("make orders …", True),
        ("make orders ...", True),
        ("go test ./...", False),
        ("sort &lt;in.csv &gt;out.csv", False),
        ("cat &lt;&lt;EOF &gt;a.txt", False),
        ("git log a...b", False),
    ],
)
def test_a_command_to_copy_has_no_part_to_replace(command: str, hit: bool, bare: Write, capsys: Capture) -> None:
    block = f'<pre><code class="language-bash">{command}</code></pre>'
    inline = f'<code><code data-part="command">{command}</code></code>'
    shiki = f'<pre data-language="sh"><code>{command}</code></pre>'
    root = bare({HOME: _page("\n".join((block, inline, shiki)))})
    assert _found(root, capsys) == (["LD-16"] * 3 if hit else [])


@pytest.mark.parametrize(("language", "hits"), [("bash", 1), ("html", 0)])
def test_a_copy_button_names_the_language_of_its_block(language: str, hits: int, bare: Write, capsys: Capture) -> None:
    code = "<pre><code>make orders STORE=&lt;store&gt;</code></pre>"
    body = f'<div data-ui-copy=""><span data-part="language">{language}</span>{code}</div>'
    assert _found(bare({HOME: _page(body)}), capsys) == ["LD-16"] * hits


def test_a_code_block_of_another_language_can_hold_angle_brackets(bare: Write, capsys: Capture) -> None:
    body = '<pre><code class="language-html">&lt;main&gt; … &lt;/main&gt;</code></pre>'
    assert _found(bare({HOME: _page(body)}), capsys) == []


@pytest.mark.parametrize(
    ("body", "hits"),
    [
        ("<table><tr><td>x</td></tr></table>", 1),
        ('<table aria-label="A"></table><table><caption> A </caption></table>', 1),
        ('<table aria-label="A"></table><table><caption>B</caption></table>', 0),
        ('<p id="t">A</p><table aria-labelledby="t"></table>', 0),
        ('<table aria-labelledby="lost"></table>', 1),
        ('<table role="presentation"></table>', 0),
        ('<pre tabindex="0">x</pre>', 1),
        ('<div role="region" tabindex="0" aria-label="A"></div><pre tabindex="0" aria-label="A">x</pre>', 1),
        ('<div role="region" tabindex="0" aria-label="A"><table><caption>A</caption></table></div>', 0),
        ('<div role="slider" tabindex="0">x</div>', 0),
    ],
)
def test_each_table_and_each_scroll_box_has_its_own_name(body: str, hits: int, bare: Write, capsys: Capture) -> None:
    assert _found(bare({HOME: _page(body)}), capsys) == ["LD-18"] * hits


def _results(value: object, shown: str) -> dict[str, str]:
    tiles = f"<dl><dt>Totals</dt><dd>{shown}</dd><dt>Orders</dt><dd>7</dd></dl>"
    rows = [{"name": "Totals", "value": value}, {"name": "Orders", "value": 7}]
    return {HOME: _page(tiles), "web/src/data/results.json": json.dumps(rows)}


@pytest.mark.parametrize(
    ("value", "shown", "hit"),
    [
        (0.98, "98%", False),
        (0.98, "0.98", False),
        (0.98, "0.981", True),
        (0.985, "98.5 %", False),
        (1250, "1,250", False),
        (1250, "11,250", True),
        (12, "12.5", True),
        (98.0, "98%", False),
        (1250.0, "1,250", False),
        (1250, "1 250", False),
        (0.98333, "98.3%", False),
        (0.98333, "98%", False),
        (0.98333, "98.4%", True),
        (1.4, "1", True),
        (-3, "-3", False),
        (-3, "3", True),
        ("1.4 s", "1.4 s", False),
        ("1.4 s", "7", True),
        (True, "x", False),
    ],
)
def test_a_result_shows_the_value_of_its_data_file(
    value: object, shown: str, hit: bool, bare: Write, capsys: Capture
) -> None:
    root = bare(_results(value, shown))
    assert _found(root, capsys, "--data", str(root / "web/src/data")) == (["LD-28"] if hit else [])


def test_a_result_that_is_on_no_page_is_a_finding(bare: Write, capsys: Capture) -> None:
    root = bare({**_results(1, "1"), HOME: _page("<dl><dt>Orders</dt><dd>7</dd></dl>")})
    code, out = _check(root, capsys, "--data", str(root / "web/src/data"))
    assert code == 1
    assert out[0] == 'LD-28 index.html:1 no page shows the result "Totals" of results.json'


@pytest.mark.parametrize(
    ("body", "hits"),
    [
        ("<dl><dt>Totals</dt><dd>0.91</dd><dd>Goal: 0.98</dd></dl><h2>0.98 is the goal</h2>", 1),
        ("<dl><dt>Totals</dt><dd>0.98</dd></dl><dl><dt>Totals</dt><dd>0.6</dd></dl>", 1),
        ("<dl><div><dt>Totals</dt> <dd>0.98</dd></div></dl><h2>Totals</h2><p>See the table.</p>", 0),
        ("<table aria-label='a'><tr><th>Totals</th><td>0.95</td><td>0.98</td></tr></table>", 0),
        ("<table aria-label='a'><tr><th>Totals</th><td>0.9</td></tr><tr><td>0.98</td></tr></table>", 1),
        ("<div><h3>Totals</h3><p>0.98</p></div>", 0),
        ("<div><h3>Totals</h3><p>0.9</p></div>", 1),
    ],
)
def test_the_value_of_a_result_stands_next_to_its_name(body: str, hits: int, bare: Write, capsys: Capture) -> None:
    root = bare({HOME: _page(body), "web/src/data/results.json": '[{"name": "Totals", "value": 0.98}]'})
    assert _found(root, capsys, "--data", str(root / "web/src/data")) == ["LD-28"] * hits


@pytest.mark.parametrize("text", [None, "{", '{"a": 1}', "[]", '[{"name": "Totals", "value": NaN}]'])
def test_a_data_folder_with_no_readable_results_is_not_a_pass(text: str | None, bare: Write, capsys: Capture) -> None:
    files = {} if text is None else {"web/src/data/results.json": text}
    root = bare({HOME: _page(""), "web/src/data/other.json": "{}", **files})
    code, out = _check(root, capsys, "--data", str(root / "web/src/data"))
    assert code == 1
    assert out[0].startswith("not checked: LD-28, because results.json ")


@pytest.mark.parametrize(
    ("href", "hit"),
    [
        ("/docs/a/", False),
        ("/docs/a", False),
        ("docs/a/#x%20y", False),
        ("#top", False),
        ("#lost", True),
        ("docs/b/", True),
        ("../b/", True),
        ("docs/a/#lost", True),
        ("files/a.csv", False),
        ("?q=1", False),
        ("https://example.com/lost", False),
        ("mailto:a", False),
        ("#old", False),
        ("#:~:text=a", False),
        ("docs/A/", True),
        ("a" * 400, True),
        ("http://[host]/", True),
    ],
)
def test_each_link_of_the_site_has_a_target(href: str, hit: bool, bare: Write, capsys: Capture) -> None:
    files = {
        HOME: _page(f'<a name="old"></a><a href="{href}">a</a>'),
        "web/dist/docs/a/index.html": _page('<p id="x y">x</p>'),
        "web/dist/files/a.csv": "a",
    }
    assert _found(bare(files), capsys) == (["LD-29"] if hit else [])


def test_a_link_outside_the_sub_folder_of_the_host_is_a_finding(bare: Write, capsys: Capture) -> None:
    root = bare({HOME: _page('<a href="/orders/">a</a><a href="/orders">b</a><a href="/">c</a>')})
    code, out = _check(root, capsys, "--base", "orders/")
    assert code == 1
    assert out[0] == "LD-29 index.html:1 the link / is outside the sub-folder /orders/"
    assert out[-1].startswith("docs check: 1 page, 1 finding,")


GIT = {
    "detached": {".git/HEAD": HEAD},
    "branch": {".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": f"{HEAD}\n"},
    "packed": {".git/HEAD": "ref: refs/heads/main\n", ".git/packed-refs": f"# pack\n{HEAD} refs/heads/main\n"},
    "worktree": {
        ".git": "gitdir: main/.git/worktrees/a\n",
        "main/.git/worktrees/a/HEAD": "ref: refs/heads/a\n",
        "main/.git/worktrees/a/commondir": "../..\n",
        "main/.git/refs/heads/a": HEAD,
    },
}


@pytest.mark.parametrize("form", sorted(GIT))
@pytest.mark.parametrize(
    ("foot", "hit"), [(FOOT, False), (FOOT.replace("a1b2c3d", "9f8e7d6"), True), ("<footer>A</footer>", True)]
)
def test_the_foot_has_the_commit_of_the_project(form: str, foot: str, hit: bool, bare: Write, capsys: Capture) -> None:
    root = bare({**GIT[form], HOME: _page(foot)})
    assert _found(root, capsys, "--root", str(root)) == (["LD-30"] if hit else [])


def test_a_commit_of_letters_only_is_a_commit(bare: Write, capsys: Capture) -> None:
    head = "bfafecabcdefabcdefabcdefabcdefabcdefabcd"
    root = bare({".git/HEAD": f"{head}\n", HOME: _page(FOOT.replace("a1b2c3d", "bfafeca"))})
    assert _found(root, capsys, "--root", str(root)) == []


def test_a_project_with_no_commit_is_not_a_pass(bare: Write, capsys: Capture) -> None:
    root = bare({".git/HEAD": "ref: refs/heads/main\n", HOME: _page(FOOT)})
    code, out = _check(root, capsys, "--root", str(root))
    assert code == 1
    assert "not checked: LD-30, because the project has no commit" in out


@pytest.mark.parametrize(
    ("body", "head"),
    [
        ('<img src="https://a.example/x.png" alt="x" />', ""),
        ('<img src="/x.png" srcset="/x.png 1x, //a.example/y.png 2x" alt="x" />', ""),
        ("", '<link rel="preload" href="https://a.example/x.woff2" />'),
        ('<p style="color: red">x</p>', ""),
        ('<button onclick="go()">x</button>', ""),
        ("", "<style>p { margin: 0 }</style>"),
        ("", "<script>go()</script>"),
    ],
)
def test_a_page_loads_only_files_of_the_site(body: str, head: str, bare: Write, capsys: Capture) -> None:
    assert _found(bare({HOME: _page(body, head)}), capsys) == ["LD-33"]


GO = "sha256-5KYv+PUboo5h+0+YAtGRPbwv5d/QxzHslP4YGnUaxRw="
GO_384 = "sha384-2eR2ebRL3PTAzYG2tevlN+8WTrXsUaQaggr559th5ntotR7G/oN0/gI71qhJrQ5e"
STOP = "sha256-+cxkFLprM1p+UYdsltwfzLJhu4c0AWgWWM2wCE77y2Q="
SCRIPT = "<script>go()</script>"


def _policy(content: str, name: str = "content-security-policy") -> str:
    return f'<meta http-equiv="{name}" content="{content}" />'


@pytest.mark.parametrize(
    "head",
    [
        _policy(f"default-src 'self'; script-src 'self' '{GO}'") + SCRIPT,
        _policy(f"default-src 'self' '{GO}'", "Content-Security-Policy") + SCRIPT,
        _policy(f"script-src 'none'; script-src-elem '{GO_384}'") + SCRIPT,
        _policy(f"script-src '{GO.replace('+', '-').replace('/', '_')}'") + SCRIPT,
        _policy(f"script-src '{GO}'") + _policy("img-src 'self'") + SCRIPT,
        _policy(f"script-src '{GO}' '{STOP}'") + SCRIPT + '<script type="module">stop()</script>',
    ],
)
def test_a_script_in_the_page_with_its_hash_in_the_policy_of_the_page_is_no_finding(
    head: str, bare: Write, capsys: Capture
) -> None:
    assert _found(bare({HOME: _page("", head)}), capsys) == []


@pytest.mark.parametrize(
    "head",
    [
        _policy(f"script-src 'self' '{STOP}'") + SCRIPT,
        SCRIPT + _policy(f"script-src '{GO}'"),
        _policy(f"script-src '{GO}'") + _policy("script-src 'self'") + SCRIPT,
        _policy("script-src 'self' 'unsafe-inline'") + SCRIPT,
        _policy(f"style-src '{GO}'; img-src 'self'") + SCRIPT,
        _policy(f"script-src 'self'; default-src '{GO}'") + SCRIPT,
        _policy(f"script-src '{GO}'") + SCRIPT + "<script>stop()</script>",
    ],
)
def test_a_script_in_the_page_that_the_policy_of_the_page_does_not_permit_is_1_finding(
    head: str, bare: Write, capsys: Capture
) -> None:
    code, out = _check(bare({HOME: _page("", head)}), capsys)
    assert code == 1
    assert [line for line in out if line.startswith("LD-")] == [
        "LD-33 index.html:1 1 element has a script in the page, and a strict policy refuses it"
    ]


def test_a_link_to_another_site_and_data_in_a_script_load_nothing(bare: Write, capsys: Capture) -> None:
    head = '<link rel="canonical" href="https://a.example/" /><script type="application/ld+json">{}</script>'
    assert _found(bare({HOME: _page('<a href="https://a.example/">a</a>', head)}), capsys) == []


def test_many_style_attributes_are_1_finding_with_their_count(bare: Write, capsys: Capture) -> None:
    root = bare({HOME: _page('<p style="a: b">x</p>\n<p style="a: b">x</p>')})
    code, out = _check(root, capsys)
    assert code == 1
    assert [line for line in out if line.startswith("LD-")] == [
        "LD-33 index.html:1 2 elements have a style attribute, and a strict policy refuses it"
    ]


def test_a_style_file_that_loads_from_another_host_is_a_finding(bare: Write, capsys: Capture) -> None:
    css = "p { margin: 0 }\n@import 'https://a.example/a.css';\na { background: url(//a.example/b.png) }\n"
    root = bare({HOME: _page(""), "web/dist/_astro/a.css": css})
    code, out = _check(root, capsys)
    assert code == 1
    assert [line.split(" ")[:2] for line in out[:2]] == [["LD-33", "_astro/a.css:2"], ["LD-33", "_astro/a.css:3"]]


def _noise(size: int) -> str:
    letters = random.Random(7).choices("abcdefghijklmnopqrstuvwxyz", k=size)  # noqa: S311
    return f"export const a = '{''.join(letters)}';\n"


@pytest.mark.parametrize(("size", "hit"), [(20_000, False), (60_000, True)])
def test_the_scripts_of_a_page_have_a_size_limit(size: int, hit: bool, bare: Write, capsys: Capture) -> None:
    files = {
        HOME: _page("", '<script type="module" src="/_astro/a.js"></script>'),
        "web/dist/_astro/a.js": "import{a}from'./b.js';import('./lazy.js');console.log(a)",
        "web/dist/_astro/b.js": _noise(size),
        "web/dist/_astro/lazy.js": _noise(60_000),
    }
    assert _found(bare(files), capsys) == (["LD-34"] if hit else [])


def test_an_island_loads_its_component_and_its_renderer(bare: Write, capsys: Capture) -> None:
    island = '<astro-island component-url="/_astro/a.js" renderer-url="/_astro/b.js" client="load"></astro-island>'
    files = {HOME: _page(island), "web/dist/_astro/a.js": _noise(30_000), "web/dist/_astro/b.js": _noise(29_000)}
    assert _found(bare(files), capsys) == ["LD-34"]


def test_a_script_that_is_not_in_the_site_is_a_finding(bare: Write, capsys: Capture) -> None:
    root = bare({HOME: _page("", '<script src="/lost.js"></script>')})
    assert _found(root, capsys) == ["LD-29"]


def test_a_folder_with_no_page_is_bad_input(bare: Write, capsys: Capture) -> None:
    assert docs.main(["check", "--site", str(bare({"a.txt": "a"}))]) == 2
    assert "has no .html file" in capsys.readouterr().err


def test_a_lost_folder_is_bad_input(tmp_path: Path, capsys: Capture) -> None:
    assert docs.main(["check", "--site", str(tmp_path / "lost")]) == 2
    assert "is not a folder" in capsys.readouterr().err
