from __future__ import annotations

from pathlib import Path

import pytest

from ui_docs.workflow import NotRead, parse

pytestmark = pytest.mark.req("DK-06")


def test_the_workflow_of_the_fixture_reads_as_tables_and_lists(fixtures: Path) -> None:
    data = parse((fixtures / "pages-ready/.github/workflows/pages.yml").read_text(encoding="utf-8"))
    assert list(data["on"]) == ["pull_request", "push", "workflow_dispatch"]
    assert data["on"]["push"] == {"branches": ["main"]}
    assert data["permissions"] == {"contents": "read"}
    assert data["jobs"]["deploy"]["permissions"] == {"pages": "write", "id-token": "write"}
    assert data["jobs"]["deploy"]["if"] == "github.ref == 'refs/heads/main'"
    steps = data["jobs"]["build"]["steps"]
    assert steps[0] == {"uses": "actions/checkout@a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"}
    assert steps[1]["with"] == {"node-version": "22"}
    assert steps[2]["run"] == "npm ci\nnpm run build"
    assert steps[3]["with"] == {"path": "web/dist"}


@pytest.mark.parametrize(
    ("text", "wanted"),
    [
        ("on: [push, pull_request]\n", {"on": ["push", "pull_request"]}),
        ("on: push\n", {"on": "push"}),
        ("a:\n- b\n- c\nd: e\n", {"a": ["b", "c"], "d": "e"}),
        ("a: \"b # c\"  # d\ne: 'f: g'\n", {"a": "b # c", "e": "f: g"}),
        ("a: {b: c, d: 'e'}\n", {"a": {"b": "c", "d": "e"}}),
        ("a:\n  - b: c\n    d:\n      - e\n  - f\n", {"a": [{"b": "c", "d": ["e"]}, "f"]}),
        ("a: >-\n  b\n  c\nd: e\n", {"a": "b\nc", "d": "e"}),
        ("a:\n\n  # note\n  b: c\n", {"a": {"b": "c"}}),
        ("a:\nb: c\n", {"a": "", "b": "c"}),
        ("---\na: b\n", {"a": "b"}),
        ("a: ${{ github.event_name == 'push' }}\n", {"a": "${{ github.event_name == 'push' }}"}),
    ],
)
def test_the_reader_knows_the_forms_that_a_workflow_uses(text: str, wanted: object) -> None:
    assert parse(text) == wanted


@pytest.mark.parametrize(
    "text",
    [
        "a: &b c\n",
        "a: *b\n",
        "a:\n\tb: c\n",
        "a: b\n---\nc: d\n",
        "- a\n",
        "a\n",
        "a:\n    b: c\n  d: e\n",
        "a: [b, [c]]\n",
    ],
)
def test_a_form_that_the_reader_does_not_know_is_not_read(text: str) -> None:
    with pytest.raises(NotRead):
        parse(text)
