from __future__ import annotations

from dataclasses import dataclass

from ui_docs.files import Place


@dataclass(frozen=True)
class Finding:
    rule: str
    place: Place
    message: str

    @property
    def order(self) -> tuple[str, int, str, str]:
        return self.place.path, self.place.line, self.rule, self.message

    def text(self) -> str:
        return f"{self.rule} {self.place.text()} {self.message}"
