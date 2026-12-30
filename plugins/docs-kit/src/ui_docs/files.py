from __future__ import annotations

import os
from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path

MAX_BYTES = 1_000_000


class BadInput(ValueError):
    pass


@dataclass(frozen=True)
class Place:
    path: str
    line: int

    def text(self) -> str:
        return f"{self.path}:{self.line}"


def folder(value: Path) -> Path:
    if not value.is_dir():
        raise BadInput(f"{value} is not a folder")
    return Path(os.path.abspath(value))


def rel(root: Path, path: Path) -> str:
    return Path(os.path.relpath(path, root)).as_posix()


def read(path: Path) -> str:
    try:
        if path.stat().st_size > MAX_BYTES:
            raise BadInput(f"{path} is larger than {MAX_BYTES} bytes")
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise BadInput(f"cannot read {path}: {exc.strerror}") from None


class Lines:
    def __init__(self, text: str) -> None:
        self._starts = [0, *(at + 1 for at, char in enumerate(text) if char == "\n")]

    def line(self, offset: int) -> int:
        return bisect_right(self._starts, offset)


def plural(count: int, noun: str) -> str:
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"
