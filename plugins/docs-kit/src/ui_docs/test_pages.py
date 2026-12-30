from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from ui_docs import cli as docs
from ui_docs import pages_flow
from ui_docs.conftest import FIXTURES

pytestmark = pytest.mark.req("DK-06")

Capture = pytest.CaptureFixture[str]
FLOW = ".github/workflows/pages.yml"
REMOTE = '[core]\n\tbare = false\n[remote "origin"]\n\turl = {}\n\tfetch = +refs/heads/*:refs/remotes/origin/*\n'
REMOTES = (FIXTURES / "git-remotes.txt").read_text(encoding="utf-8").split()
IF = "    if: github.ref == 'refs/heads/main'\n    needs: build\n"
DEPLOY = "    permissions:\n      pages: write\n      id-token: write\n"
NODE = "actions/setup-node@b2c3d4e5f60718293a4b5c6d7e8f9012345678a1"
READY = [
    "workflow: .github/workflows/pages.yml",
    "repository: store-orders, from .git/config",
    "site: web, base /store-orders in web/astro.config.mjs",
    "pages: 1 workflow, 0 findings, 0 checks not run",
]


def _project(
    fixtures: Path, to: Path, name: str, *edits: tuple[str, str], url: str = REMOTES[0], page: str = FLOW
) -> Path:
    root = to / "project"
    shutil.copytree(fixtures / "docs-orders", root)
    shutil.copytree(fixtures / name, root, dirs_exist_ok=True)
    (root / ".git").mkdir()
    (root / ".git/config").write_text(REMOTE.format(url), encoding="utf-8")
    text = (root / page).read_text(encoding="utf-8")
    for old, new in edits:
        assert old in text, old
        text = text.replace(old, new, 1)
    (root / page).write_text(text, encoding="utf-8")
    return root


def _pages(root: Path, capsys: Capture, *more: str) -> tuple[int, list[str]]:
    code = docs.main(["pages", "--root", str(root), *more])
    return code, capsys.readouterr().out.splitlines()


def test_a_project_that_is_ready_for_github_pages_passes(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    code, out = _pages(_project(fixtures, tmp_path, "pages-ready"), capsys)
    assert out == READY
    assert code == 0


def test_each_fault_of_the_fixture_has_a_finding(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    code, out = _pages(_project(fixtures, tmp_path, "pages-faults"), capsys)
    flow = f"{FLOW}:"
    assert out == [
        "workflow: .github/workflows/pages.yml",
        "repository: store-orders, from .git/config",
        "site: web, base /orders in web/astro.config.mjs",
        f"PG-02 {flow}3 the workflow does not run on a pull request, so a change has no check before the merge",
        f"PG-04 {flow}6 the whole workflow has pages: write and id-token: write: give them to the deploy job only",
        f"PG-03 {flow}12 the job deploy can deploy from a branch that is not main",
        f"PG-04 {flow}12 the job deploy has no pages: write and no id-token: write of its own",
        f"PG-05 {flow}15 the action actions/checkout@v4 has no pin on a full commit",
        f"PG-05 {flow}21 the action actions/deploy-pages@v4 has no pin on a full commit",
        "PG-07 web:1 the site has no 404 page",
        "PG-06 web/astro.config.mjs:4 the base is /orders, and the repository is store-orders:"
        " the sub-folder is /store-orders",
        "pages: 1 workflow, 8 findings, 0 checks not run",
    ]
    assert code == 1


def test_a_pages_workflow_of_another_site_stops_the_work(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    code, out = _pages(_project(fixtures, tmp_path, "pages-other-use", page=".github/workflows/app.yml"), capsys)
    text = "the workflow deploys to GitHub Pages and does not name the folder web: stop and ask the owner"
    assert out == [
        "workflow: none found for the folder web",
        "repository: store-orders, from .git/config",
        "site: web, base /store-orders in web/astro.config.mjs",
        f"PG-08 .github/workflows/app.yml:1 {text}",
        "PG-07 web:1 the site has no 404 page",
        "pages: 0 workflows, 2 findings, 0 checks not run",
    ]
    assert code == 1


def test_a_project_with_no_workflow_gets_the_finding_to_write_one(
    fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    root = _project(fixtures, tmp_path, "pages-ready")
    (root / FLOW).unlink()
    code, out = _pages(root, capsys)
    assert out[0] == "workflow: none found for the folder web"
    assert "PG-01 .github/workflows:1 no workflow deploys the folder web to GitHub Pages" in out
    assert out[-1] == "pages: 0 workflows, 1 finding, 0 checks not run"
    assert code == 1


@pytest.mark.parametrize(
    ("old", "new", "wanted"),
    [
        ("  pull_request:\n", "", f"PG-02 {FLOW}:3 the workflow does not run on a pull request"),
        (IF, "    needs: build\n", f"PG-03 {FLOW}:37 the job deploy can deploy from a branch that is not main"),
        (
            "permissions:\n  contents: read\n",
            "permissions:\n  contents: read\n  pages: write\n",
            f"PG-04 {FLOW}:9 the whole workflow has pages: write: give it to the deploy job only",
        ),
        (
            "permissions:\n  contents: read\n",
            "permissions: write-all\n",
            f"PG-04 {FLOW}:9 the whole workflow has pages: write and id-token: write",
        ),
        (
            "    runs-on: ubuntu-latest\n    timeout-minutes: 10\n",
            "    runs-on: ubuntu-latest\n    permissions:\n      id-token: write\n",
            f"PG-04 {FLOW}:17 the job build has id-token: write, and only the deploy job needs it",
        ),
        (
            DEPLOY,
            "    permissions:\n      pages: write\n",
            f"PG-04 {FLOW}:37 the job deploy has no id-token: write of its own",
        ),
        (
            NODE,
            "actions/setup-node@v4.1.0",
            f"PG-05 {FLOW}:23 the action actions/setup-node@v4.1.0 has no pin on a full commit",
        ),
        (
            NODE,
            "actions/setup-node@b2c3d4e",
            f"PG-05 {FLOW}:23 the action actions/setup-node@b2c3d4e has no pin on a full commit",
        ),
        (
            "jobs:\n  build:",
            "jobs:\n  build: &build",
            f"PG-09 {FLOW}:1 code cannot read the workflow: line 17 has an anchor or a tag",
        ),
        (
            "      - id: deployment\n        uses: actions/deploy-pages@d4e5f60718293a4b5c6d7e8f9012345678a1b2c3\n",
            "      - uses: ./.github/actions/deploy\n",
            f"PG-03 {FLOW}:1 the workflow has no job that uses actions/deploy-pages",
        ),
    ],
)
def test_each_fault_of_a_workflow_has_a_finding_with_its_line(
    old: str, new: str, wanted: str, fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    code, out = _pages(_project(fixtures, tmp_path, "pages-ready", (old, new)), capsys)
    assert code == 1
    assert [line for line in out if line.startswith(wanted)], out


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("  pull_request:\n", "  workflow_run:\n    workflows: [ci]\n    types: [completed]\n    branches: [main]\n"),
        (
            "      - uses: actions/checkout@",
            "      - uses: ./.github/actions/setup\n      - uses: docker://alpine:3.20\n"
            "      - uses: actions/checkout@",
        ),
        (
            "    if: github.ref == 'refs/heads/main'\n    needs",
            "    if: github.event_name == 'push' && github.ref_name == 'main'\n    needs",
        ),
    ],
)
def test_a_form_that_is_right_has_no_finding(
    old: str, new: str, fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    code, out = _pages(_project(fixtures, tmp_path, "pages-ready", (old, new)), capsys)
    assert out == READY
    assert code == 0


def test_a_workflow_that_runs_only_on_main_needs_no_condition_on_the_deploy(
    fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    edits = (("  pull_request:\n", ""), (IF, "    needs: build\n"), ("  workflow_dispatch:\n", ""))
    code, out = _pages(_project(fixtures, tmp_path, "pages-ready", *edits), capsys)
    assert [line.split(" ")[0] for line in out if line.startswith("PG-")] == ["PG-02"]
    assert code == 1


@pytest.mark.parametrize("url", REMOTES)
def test_the_repository_name_comes_from_each_form_of_the_remote(
    url: str, fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    code, out = _pages(_project(fixtures, tmp_path, "pages-ready", url=url), capsys)
    assert out == READY
    assert code == 0


def test_a_project_with_no_remote_on_github_is_not_checked_and_not_a_pass(
    fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    code, out = _pages(_project(fixtures, tmp_path, "pages-ready", url="/srv/git/store-orders.git"), capsys)
    assert "repository: none found" in out
    assert "not checked: PG-06, because .git/config names no repository on GitHub" in out
    assert out[-1] == "pages: 1 workflow, 0 findings, 1 check not run"
    assert code == 1


@pytest.mark.parametrize(
    ("name", "text", "shown"),
    [
        ("svelte.config.js", "export default { kit: { paths: { base: '/store-orders' } } };\n", "/store-orders"),
        ("vite.config.ts", 'export default defineConfig({ base: "/store-orders/" });\n', "/store-orders/"),
    ],
)
def test_the_base_of_a_svelte_and_a_react_site_is_read(
    name: str, text: str, shown: str, fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    root = _project(fixtures, tmp_path, "pages-ready")
    (root / "web/astro.config.mjs").unlink()
    (root / "web" / name).write_text(text, encoding="utf-8")
    code, out = _pages(root, capsys)
    assert out[2] == f"site: web, base {shown} in web/{name}"
    assert code == 0


def test_a_config_with_no_base_as_text_is_a_finding(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    edit = ("  base: '/store-orders',\n", "  base: process.env.BASE,\n")
    code, out = _pages(_project(fixtures, tmp_path, "pages-ready", edit, page="web/astro.config.mjs"), capsys)
    assert out[2] == "site: web, base not found"
    assert "PG-06 web:1 no config of the site has the base as text: the sub-folder is /store-orders" in out
    assert code == 1


def test_a_site_of_a_user_page_has_no_sub_folder(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    url = REMOTES[0].replace("store-orders", "example.github.io")
    edit = ("  base: '/store-orders',\n", "  base: '/',\n")
    code, out = _pages(_project(fixtures, tmp_path, "pages-ready", edit, url=url, page="web/astro.config.mjs"), capsys)
    assert out[1:3] == ["repository: example.github.io, from .git/config", "site: web, base / in web/astro.config.mjs"]
    assert code == 0


@pytest.mark.parametrize("name", ["public/404.html", "src/pages/404.md", "static/404.html"])
def test_a_404_page_can_be_a_file_of_the_site(name: str, fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    root = _project(fixtures, tmp_path, "pages-ready")
    (root / "web/src/pages/404.astro").unlink()
    code, out = _pages(root, capsys)
    assert "PG-07 web:1 the site has no 404 page" in out
    (root / "web" / name).parent.mkdir(parents=True, exist_ok=True)
    (root / "web" / name).write_text("Not found\n", encoding="utf-8")
    code, out = _pages(root, capsys)
    assert out == READY
    assert code == 0


def test_the_site_folder_can_be_given_and_a_project_with_no_spec_says_so(
    fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    root = _project(fixtures, tmp_path, "pages-ready")
    (root / "web/live-docs.toml").unlink()
    code, out = _pages(root, capsys)
    assert "not checked: PG-01 to PG-08, because the project has no live-docs.toml: give --site" in out
    assert code == 1
    code, out = _pages(root, capsys, "--site", str(root / "web"))
    assert out == READY
    assert code == 0


def test_a_lost_project_is_bad_input(tmp_path: Path, capsys: Capture) -> None:
    assert docs.main(["pages", "--root", str(tmp_path / "lost")]) == 2
    assert "is not a folder" in capsys.readouterr().err


@pytest.mark.req("DK-06")
@pytest.mark.parametrize(
    ("name", "codes"),
    [("pages-ready/.github/workflows/pages.yml", []), ("pages-other-use/.github/workflows/app.yml", None)],
)
def test_a_workflow_has_its_faults_only_when_it_deploys_to_pages(
    name: str, codes: list[str] | None, fixtures: Path
) -> None:
    text = (fixtures / name).read_text(encoding="utf-8")
    assert pages_flow.deploys(text)
    if codes is not None:
        assert [code for code, _, _ in pages_flow.faults(text)] == codes
    assert not pages_flow.deploys("on: push\njobs:\n  test:\n    steps:\n      - run: make check\n")
    assert [code for code, _, _ in pages_flow.faults("on:\n\tpush\n")] == ["PG-09"]
