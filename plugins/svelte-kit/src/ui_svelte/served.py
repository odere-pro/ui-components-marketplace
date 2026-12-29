from __future__ import annotations

import re
from pathlib import Path

from ui_svelte.files import MAX_BYTES, read

FOLDERS = ("public", "static")
SETS_SIDES = re.compile(r"--ui-side-now-")
SETS_MODE = re.compile(r"dataset\.mode\s*=(?!=)|setAttribute\(\s*[\"']data-mode")


def served(root: Path) -> str:
    paths = [path for name in FOLDERS for path in sorted((root / name).glob("**/*.js"))]
    return "\n".join(read(path) for path in paths if path.is_file() and path.stat().st_size <= MAX_BYTES)
