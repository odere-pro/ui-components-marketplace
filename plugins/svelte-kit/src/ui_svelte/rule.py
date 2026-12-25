from __future__ import annotations

from dataclasses import dataclass

from ui_svelte.app import File
from ui_svelte.files import Place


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


def at(rule: str, file: File, offset: int, message: str) -> Finding:
    return Finding(rule, file.place(offset), message)
