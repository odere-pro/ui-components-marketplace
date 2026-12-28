from __future__ import annotations

from html.parser import HTMLParser

from ui_react.markup import FLAG, TEXT, Attribute, Page, Tag

WANTED = frozenset({"html", "script"})


class _Document(HTMLParser):
    def __init__(self, page: Page) -> None:
        super().__init__(convert_charrefs=False)
        self.page = page
        self.starts = [0, *(at + 1 for at, char in enumerate(page.text) if char == "\n")]

    def _at(self) -> int:
        line, column = self.getpos()
        return self.starts[line - 1] + column

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in WANTED:
            items = tuple(Attribute(name, value or "", FLAG if value is None else TEXT) for name, value in attrs)
            offset = self._at()
            end = offset + len(self.get_starttag_text() or "")
            stop = self.page.text.find("</script", end) if tag == "script" else end
            body = (end, stop) if stop > end else (0, 0)
            self.page.tags.append(Tag(tag, offset, items, (), (offset,), body=body))


def document(text: str) -> Page:
    out = Page(text)
    reader = _Document(out)
    reader.feed(text)
    reader.close()
    return out
