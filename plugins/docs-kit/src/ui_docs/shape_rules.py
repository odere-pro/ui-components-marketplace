from __future__ import annotations

from collections.abc import Callable, Iterator

from ui_docs.rule import Finding
from ui_docs.shape import HOME, Shell, entries, heading, kit, number, under
from ui_docs.shape_foot import left_foot
from ui_docs.site import Node, Site
from ui_docs.spec_file import Spec

Rule = Callable[[Shell, Spec], Iterator[Finding]]
ENDS = ("previous", "next")
RELS = {"prev": "previous", "next": "next"}


def columns(shell: Shell, spec: Spec) -> Iterator[Finding]:
    if shell.frame is None:
        yield shell.finding("SH-01", None, "the home page has no Frame of the kit")
        return
    for slot, node in (("left", shell.left), ("right", shell.right)):
        if node is None:
            yield shell.finding(
                "SH-01", shell.frame, f"the Frame has no {slot} column, and the page needs 2 side columns"
            )
    for name, prop in (("data-ui-side-controls", "sideControls"), ("data-ui-right-wide-only", "rightWideOnly")):
        if name not in shell.frame.attrs:
            yield shell.finding("SH-01", shell.frame, f"the Frame has no {prop}")


def _thread(spec: Spec) -> list[tuple[str, str, str]]:
    return [(str(count), f"#{part.kind}", part.title) for count, part in enumerate(spec.numbered, 1)]


def _names(rows: list[tuple[str, str, str]], pick: int) -> str:
    return ", ".join(f"{row[0]} {row[pick]}" for row in rows) or "no part"


def part_list(shell: Shell, spec: Spec) -> Iterator[Finding]:
    wanted = _thread(spec)
    if not shell.lists:
        yield shell.finding("SH-02", shell.left, "the page has no PartNav")
    for found in shell.lists:
        shown = [(entry.number, entry.href, entry.label) for entry in found]
        first = found[0].node if found else shell.left
        if [(row[0], row[2]) for row in shown] != [(row[0], row[2]) for row in wanted]:
            text = f"the PartNav has {_names(shown, 2)}, and the spec has {_names(wanted, 2)}"
            yield shell.finding("SH-02", first, text)
            continue
        for entry, (_, href, _) in zip(found, wanted, strict=True):
            if entry.href != href:
                text = f"the link {entry.number} of the PartNav goes to {entry.href}, and its part is {href}"
                yield shell.finding("SH-02", entry.node, text)


def parts(shell: Shell, spec: Spec) -> Iterator[Finding]:
    wanted = _thread(spec)
    have = [(part.get("data-part"), f"#{part.get('id')}", heading(part)) for part in shell.parts]
    if [row[:2] for row in have] != [row[:2] for row in wanted]:
        first = shell.parts[0] if shell.parts else shell.main
        yield shell.finding(
            "SH-02", first, f"the page has the parts {_names(have, 1)}, and the spec has {_names(wanted, 1)}"
        )
    for part in shell.parts:
        name = part.get("data-part")
        if number(part) != f"{name}.":
            head = next((node for node in part.walk() if node.get("data-part") == "number"), part)
            yield shell.finding("SH-02", head, f'the title of the part {name} shows the number "{number(part)}"')
        if not under(part, shell.main):
            yield shell.finding("SH-02", part, f"the part {name} is not in the main column")


def sections(shell: Shell, spec: Spec) -> Iterator[Finding]:
    for count, part in enumerate(spec.numbered, 1):
        box = shell.page.ids.get(part.kind)
        for section in part.sections:
            node = shell.page.ids.get(section.id)
            if box is not None and (node is None or not under(node, box)):
                where = node or box
                yield shell.finding(
                    "SH-02", where, f'the section "{section.id}" of the spec is not in the part {count}'
                )
    for toc in shell.tocs:
        name = toc.get("data-toc")
        for entry in entries(toc):
            node = shell.page.ids.get(entry.href.removeprefix("#"))
            if node is None:
                continue
            if not under(node, shell.part(name)):
                text = f"the Toc of the part {name} has the link {entry.href}, and that section is in another part"
                yield shell.finding("SH-02", entry.node, text)
            elif not entry.label.startswith(f"{number(node)} "):
                text = f'the Toc shows "{entry.label}", and its section has the number "{number(node)}"'
                yield shell.finding("SH-02", entry.node, text)


def progress(shell: Shell, spec: Spec) -> Iterator[Finding]:
    bars = [node for node in shell.all("div", "ui-progress-bar") if "data-ui-progress" in node.attrs]
    if not bars:
        yield shell.finding("SH-03", shell.left, "the page has no ProgressBar for the reading progress")
    for bar in bars:
        if bar.get("data-variant") != "dotted":
            yield shell.finding("SH-03", bar, "the ProgressBar is not the dotted variant")


def lists(shell: Shell, spec: Spec) -> Iterator[Finding]:
    for part in shell.parts:
        name = part.get("data-part")
        menus = [node for node in part.walk() if node.tag == "details" and kit(node, "ui-part-menu")]
        tocs = [node for node in shell.tocs if node.get("data-toc") == name]
        for what, found in (("PartMenu", menus), ("Toc", tocs)):
            if len(found) != 1:
                yield shell.finding("SH-04", part, f"the part {name} has {len(found)} {what} elements, and it needs 1")
        for toc in tocs:
            if shell.right is not None and not under(toc, shell.right):
                yield shell.finding("SH-04", toc, f"the Toc of the part {name} is not in the right column")
    known = {part.get("data-part") for part in shell.parts}
    for toc in shell.tocs:
        if toc.get("data-toc") not in known:
            text = f'a Toc has the part "{toc.get("data-toc")}", and the page has no such part'
            yield shell.finding("SH-04", toc, text)


def landing(shell: Shell, spec: Spec) -> Iterator[Finding]:
    if shell.title is None:
        yield shell.finding("SH-05", shell.main, "the page has no PageTitle before the first part")
    elif shell.parts and shell.order[id(shell.title)] > shell.order[id(shell.parts[0])]:
        yield shell.finding("SH-05", shell.title, "the PageTitle is after the first part")
    for head in shell.page.tags("h1"):
        if shell.title is None or not under(head, shell.title):
            yield shell.finding("SH-05", head, "an h1 is outside the PageTitle, and the landing has the only h1")


def commands(shell: Shell, spec: Spec) -> Iterator[Finding]:
    for section in spec.sections:
        box = shell.page.ids.get(section.id)
        if section.block != "command-reference" or box is None:
            continue
        rows = [node for node in box.walk() if node.tag == "tr" and node.get("data-part") != "detail-row"]
        rows = [row for row in rows if row.parent is not None and row.parent.tag == "tbody"]
        if not rows:
            yield shell.finding("SH-10", box, f'the section "{section.id}" of the commands has no table row')
        for row in rows:
            cells = [child for child in row.children if isinstance(child, Node) and child.tag in {"td", "th"}]
            first = cells[0] if cells else row
            if not any("data-ui-inline-command" in node.attrs for node in first.walk()):
                text = f'the command row "{first.text()[:40]}" has no InlineCommand in its first cell'
                yield shell.finding("SH-10", row, text)


def search(shell: Shell, spec: Spec) -> Iterator[Finding]:
    dialogs = [node for node in shell.page.nodes if "data-ui-search-dialog" in node.attrs]
    openers = [node for node in shell.page.nodes if "data-ui-search-open" in node.attrs]
    if not dialogs:
        yield shell.finding("SH-11", shell.main, "the page has no SearchDialog")
    for node in dialogs:
        if shell.left is not None and under(node, shell.left):
            yield shell.finding(
                "SH-11", node, "the SearchDialog is in the left column, and a closed column cannot open it"
            )
    if shell.left is None or not any(not under(node, shell.left) for node in openers):
        yield shell.finding("SH-11", shell.left, "no search opener is outside the left column")
    if shell.left is not None and not any(under(node, shell.left) for node in openers):
        yield shell.finding("SH-11", shell.left, "no search opener is in the left column")


def controls(shell: Shell, spec: Spec) -> Iterator[Finding]:
    sides = {node.get("id") for node in (shell.left, shell.right) if node is not None and node.get("id")}
    for node in shell.page.nodes:
        if node.get("aria-controls") not in sides or node.get("role") == "separator":
            continue
        box = node.parent
        if box is None or not box.get("data-part").endswith("-toggle"):
            yield shell.finding("SH-14", node, "a control of a side column is not the toggle that the Frame draws")


RULES: tuple[Rule, ...] = (
    columns,
    part_list,
    parts,
    sections,
    progress,
    lists,
    landing,
    left_foot,
    commands,
    search,
    controls,
)


def _ends(site: Site) -> Iterator[Finding]:
    for page in site.pages:
        for node in page.tags("a"):
            end = node.get("data-part") if node.get("data-part") in ENDS else ""
            end = end or next((RELS[name] for name in node.get("rel").lower().split() if name in RELS), "")
            if end:
                text = f"a link goes to the {end} part, and the thread has no previous and no next link"
                yield Finding("SH-07", page.place(node), text)


def _pages(site: Site) -> Iterator[Finding]:
    for page in site.pages:
        if page.redirect:
            continue
        if page.path != "404.html" and not any(kit(node, "ui-page-foot") for node in page.tags("footer")):
            yield Finding("SH-08", page.place(), "the page has no PageFoot")
        for node in page.tags("pre"):
            if not any("data-ui-copy" in box.attrs for box in _above(node)):
                yield Finding("SH-12", page.place(node), "a code block has no copy control: put it in a CopyButton")
        if page.path != HOME and any(
            kit(node, "ui-part") and "data-part" in node.attrs for node in page.tags("section")
        ):
            first = next(node for node in page.tags("section") if kit(node, "ui-part"))
            text = "a part is on a page of its own, and all parts are on the home page"
            yield Finding("SH-06", page.place(first), text)


def _above(node: Node) -> Iterator[Node]:
    here = node.parent
    while here is not None:
        yield here
        here = here.parent


def check(site: Site, spec: Spec) -> list[Finding]:
    found = [*_ends(site), *_pages(site)]
    home = site.named.get(HOME)
    if home is None:
        return [*found, Finding("SH-01", site.pages[0].place(), f"the site has no {HOME}")]
    shell = Shell(home)
    return [*found, *(finding for rule in RULES for finding in rule(shell, spec))]
