from __future__ import annotations

from pathlib import Path

import pytest

from ui_docs.conftest import Write
from ui_docs.files import MAX_BYTES, BadInput, Lines, Place, folder, plural, read, rel
from ui_docs.rule import Finding

pytestmark = pytest.mark.req("DK-00")


def test_a_path_that_is_no_folder_is_bad_input(bare: Write) -> None:
    root = bare({"a.txt": "a"})
    assert folder(root) == root.resolve() or folder(root) == root
    with pytest.raises(BadInput, match="is not a folder"):
        folder(root / "a.txt")


def test_a_file_that_is_too_large_or_not_there_is_bad_input(bare: Write) -> None:
    root = bare({"large.txt": "a" * (MAX_BYTES + 1), "small.txt": "b"})
    assert read(root / "small.txt") == "b"
    with pytest.raises(BadInput, match="is larger than"):
        read(root / "large.txt")
    with pytest.raises(BadInput, match="cannot read"):
        read(root / "none.txt")


def test_a_path_is_shown_from_the_root_with_forward_slashes(tmp_path: Path) -> None:
    assert rel(tmp_path, tmp_path / "a" / "b.md") == "a/b.md"


def test_a_line_starts_after_its_newline() -> None:
    lines = Lines("a\nbc\n")
    assert [lines.line(offset) for offset in (0, 1, 2, 4, 5)] == [1, 1, 2, 2, 3]


def test_a_count_of_1_has_no_s() -> None:
    assert [plural(count, "file") for count in (0, 1, 2)] == ["0 files", "1 file", "2 files"]


def test_a_finding_shows_its_code_its_place_and_its_text() -> None:
    first, second = Finding("LD-1", Place("b.html", 2), "x"), Finding("LD-1", Place("a.html", 9), "y")
    assert first.text() == "LD-1 b.html:2 x"
    assert sorted([first, second], key=lambda finding: finding.order) == [second, first]
