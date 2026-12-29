from __future__ import annotations

from pathlib import Path

import pytest

from ui_astro.conftest import Write
from ui_astro.docs_facts import head, rows
from ui_astro.docs_links import links
from ui_astro.docs_rules import commands
from ui_astro.docs_site import Page, load
from ui_astro.docs_sources import KINDS, sources

pytestmark = pytest.mark.req("AS-11")


@pytest.mark.parametrize(("given", "base"), [("/", "/"), ("", "/"), ("orders", "/orders/"), ("/orders/", "/orders/")])
def test_each_form_of_the_sub_folder_is_the_same(given: str, base: str, bare: Write) -> None:
    assert load(bare({"index.html": ""}), given).base == base


def test_an_element_that_closes_itself_holds_no_text_in_a_drawing_only() -> None:
    page = Page("a.html", '<svg><path id="a"/><text>x</text></svg><div id="b"/>y<br/>z')
    assert page.ids["a"].children == []
    assert page.ids["b"].raw() == "yz"


def test_a_page_can_leave_out_the_end_of_a_paragraph_and_of_a_list_item() -> None:
    page = Page("a.html", "<ul>" + "<li><p>a" * 3000 + "</ul><dl><dt>b<dd>c<dt>d</dl><p>e<div>f</div>")
    assert {node.parent.tag for node in page.tags("li") if node.parent} == {"ul"}
    assert {node.parent.tag for node in page.tags("dt", "dd") if node.parent} == {"dl"}
    assert [node.raw() for node in page.tags("p")][-1] == "e"


def test_many_open_elements_stop_nothing() -> None:
    page = Page("a.html", "<div>" * 3000 + "a")
    assert page.words == ((1, "a"),)
    assert page.nodes[0].raw() == "a"


def test_a_lost_end_tag_changes_no_other_element() -> None:
    page = Page("a.html", "<main></p><p>a</main><footer>b</footer>")
    assert [node.raw() for node in page.tags("footer")] == ["b"]
    assert page.words == ((1, "a"), (1, "b"))


def test_a_finding_has_the_line_of_its_element() -> None:
    page = Page("a.html", '\n\n<code data-part="command">rm &lt;file&gt;</code>')
    assert [finding.text() for finding in commands(page)] == [
        'LD-16 a.html:3 a command to copy has the part "<file>" to replace'
    ]


def test_a_link_with_no_address_goes_nowhere(bare: Write) -> None:
    site = load(bare({"index.html": "<a>x</a>"}), "/")
    assert list(links(site, site.pages[0])) == []


def test_a_folder_with_a_broken_git_folder_has_no_commit(bare: Write) -> None:
    assert head(bare({".git/HEAD": "text"})) is None


def test_the_results_can_be_a_list_or_a_value_of_an_object() -> None:
    assert rows('[{"name": "a"}]') == rows('{"unit": "s", "all": [{"name": "a"}]}') == [{"name": "a"}]


def test_each_kind_of_source_has_a_line(tmp_path: Path) -> None:
    lines, right = sources(tmp_path)
    assert lines[:-1] == [f"{kind}: none found" for kind in KINDS]
    assert not right
