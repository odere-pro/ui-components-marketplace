---
description: "Checks of a live docs site: the commands sources and check."
tags: [agents, ui_docs]
timestamp: 2026-12-29T22:27:02Z
---

# ui_docs

**Bottom line:** This package has 2 commands: `sources` and `check`. Each one reads files only, prints plain text and exits 0 on pass, 1 on a finding and 2 on bad input.

## Why

A docs site is true only when each fact comes from the project. Code finds the sources of the facts and compares the built pages with them. The package holds no prop of a component, because the app can have another version.

## How

| File | What it holds |
|---|---|
| `__init__.py` | The stop for a Python that is older than 3.11 |
| `__main__.py` | `python3 -m ui_docs` starts `cli.main` |
| `cli.py` | The parser and the commands `sources` and `check` |
| `conftest.py` | The test helpers `fixtures` and `bare` |
| `files.py` | `folder`, `read`, `rel`, `Lines`, `Place`, `plural`, and `BadInput` for exit 2 |
| `rule.py` | `Finding`: a code, a place and a text |
| `sources.py` | `sources`: the tasks, the commands, the API schema, the results, the tests and the documents, each with its count |
| `site.py` | `load`: the built pages as nodes with their attributes, text and line |
| `rules.py` | The checks `LD-1`, `LD-16`, `LD-18` and `LD-33` for 1 page, and `LD-33` for the styles |
| `links.py` | The checks `LD-29` for the links and `LD-34` for the size of the scripts |
| `project.py` | The checks `LD-28` against `results.json` and `LD-30` against the commit in `.git` |

- **Requirements:** `DK-00` the readers and the Python version, `DK-01` sources, `DK-02` check, `DK-05` the shape of the pages, `DK-10` the examples of the skills.
- **Own copies:** `files.py` and `rule.py` are small modules of this package. They are not twins of the modules of the library plugins, and no test compares them.
- **Not checked:** `check` names `LD-28` with no `--data` and `LD-30` with no `--root`. If the option is given and the check cannot run, the exit code is 1.
- **Results:** `LD-28` reads the value next to the name: the first `dd`, the cells of the same row or the next element. It accepts a rounded number, a share as a percentage and a separator in the thousands.
- **Paths:** `LD-29` compares the case of each letter, because GitHub Pages does. A file system on macOS does not.
- **Size of the scripts:** `LD-34` follows the static imports and the scripts of an `astro-island`. It does not count a script that `import()` loads later.
