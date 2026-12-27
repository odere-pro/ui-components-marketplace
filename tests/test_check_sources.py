from __future__ import annotations

import email.message
import socket
from collections.abc import Callable
from pathlib import Path
from urllib.error import HTTPError, URLError

import pytest

from check_sources import addresses, main

Answers = dict[str, int | Exception]
PAGE, BOOK = "https://example.com/page", "https://example.se/book"
REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def root(tmp_path: Path) -> Path:
    toml = tmp_path / "plugins" / "storybook-kit" / "references" / "sources.toml"
    page = tmp_path / "plugins" / "design-principles" / "references" / "colour.md"
    for path in (toml, page):
        path.parent.mkdir(parents=True)
    entries = [f'[[source]]\nid = "SB-{number}"\nurl = "{PAGE}#part-{number}"\n' for number in (1, 2)]
    toml.write_text("".join(entries), encoding="utf-8")
    page.write_text(f"| COL-01 | Text | [Book]({BOOK}) |\n", encoding="utf-8")
    return tmp_path


def opener(answers: Answers) -> Callable[[str], int]:
    def ask(url: str) -> int:
        answer = answers.get(url, 200)
        if isinstance(answer, Exception):
            raise answer
        if answer >= 400:
            raise HTTPError(url, answer, "no", email.message.Message(), None)
        return answer

    return ask


@pytest.mark.req("MP-02")
def test_each_page_is_asked_1_time_with_no_fragment(root: Path) -> None:
    assert addresses(root) == [PAGE, BOOK]


@pytest.mark.req("MP-02")
def test_a_run_passes_when_each_address_answers(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--root", str(root)], opener({})) == 0
    assert capsys.readouterr().out == "check-sources: 2 addresses, 0 gone, 0 not proven\n"


@pytest.mark.req("MP-02")
@pytest.mark.parametrize("answer", [404, 410, URLError(socket.gaierror(socket.EAI_NONAME, "no host"))])
def test_a_lost_page_or_host_fails_the_run(
    root: Path, answer: int | Exception, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--root", str(root)], opener({BOOK: answer})) == 1
    assert f"gone {BOOK}" in capsys.readouterr().out


@pytest.mark.req("MP-02")
@pytest.mark.parametrize(
    "answer",
    [403, 429, 500, TimeoutError("slow"), URLError(socket.gaierror(socket.EAI_AGAIN, "later")), ConnectionError("cut")],
)
def test_a_refused_request_is_not_proven_and_passes(
    root: Path, answer: int | Exception, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--root", str(root)], opener({BOOK: answer})) == 0
    assert f"not proven {BOOK}" in capsys.readouterr().out


@pytest.mark.req("MP-02")
def test_a_run_with_no_answer_at_all_fails(root: Path) -> None:
    assert main(["--root", str(root)], opener({PAGE: 403, BOOK: 403})) == 1


@pytest.mark.req("MP-02")
def test_a_folder_with_no_source_is_bad_input(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--root", str(tmp_path)], opener({})) == 2
    assert "no source address" in capsys.readouterr().err


@pytest.mark.req("MP-02")
@pytest.mark.parametrize("page", ["storybook-kit/references/sources.toml", "design-principles/references/usability.md"])
def test_the_sources_of_both_plugins_of_this_repo_are_found(page: str) -> None:
    text = (REPO / "plugins" / page).read_text(encoding="utf-8")
    assert any(url in text for url in addresses(REPO))
