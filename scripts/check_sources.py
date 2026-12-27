from __future__ import annotations

import argparse
import re
import socket
import sys
import tomllib
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urldefrag
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
TOML = "plugins/storybook-kit/references/sources.toml"
PAGES = "plugins/design-principles/references/*.md"
LINK = re.compile(r"\]\((https://[^)\s]+)\)")
LOST = frozenset({404, 410})
TIMEOUT = 20
WORKERS = 8
OK, GONE, UNKNOWN = "ok", "gone", "not proven"


def ask(url: str) -> int:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; source-check)"})
    with urlopen(request, timeout=TIMEOUT) as answer:
        return int(answer.status)


def addresses(root: Path) -> list[str]:
    toml = root / TOML
    entries = tomllib.loads(toml.read_text(encoding="utf-8")).get("source", []) if toml.is_file() else []
    found = [str(entry["url"]) for entry in entries]
    for page in sorted(root.glob(PAGES)):
        found += LINK.findall(page.read_text(encoding="utf-8"))
    return sorted({urldefrag(url).url for url in found})


def _no_host(error: OSError) -> bool:
    reason = error.reason if isinstance(error, URLError) else error
    return isinstance(reason, socket.gaierror) and reason.errno == socket.EAI_NONAME


def state(url: str, opener: Callable[[str], int]) -> tuple[str, str]:
    try:
        opener(url)
    except HTTPError as error:
        return (GONE if error.code in LOST else UNKNOWN), str(error.code)
    except OSError as error:
        return (GONE, "no such host") if _no_host(error) else (UNKNOWN, type(error).__name__)
    return OK, ""


def main(argv: list[str] | None = None, opener: Callable[[str], int] = ask) -> int:
    parser = argparse.ArgumentParser(description="Ask each source address of the plugins if it still answers.")
    parser.add_argument("--root", type=Path, default=ROOT, help="the folder of the marketplace")
    args = parser.parse_args(argv)
    urls = addresses(args.root)
    if not urls:
        print("check-sources: no source address found", file=sys.stderr)
        return 2
    with ThreadPoolExecutor(WORKERS) as pool:
        states = list(pool.map(lambda url: state(url, opener), urls))
    for url, (kind, detail) in zip(urls, states, strict=True):
        if kind != OK:
            print(f"{kind} {url}: {detail}")
    kinds = [kind for kind, _ in states]
    print(f"check-sources: {len(urls)} addresses, {kinds.count(GONE)} gone, {kinds.count(UNKNOWN)} not proven")
    return 1 if GONE in kinds or OK not in kinds else 0


if __name__ == "__main__":
    sys.exit(main())
