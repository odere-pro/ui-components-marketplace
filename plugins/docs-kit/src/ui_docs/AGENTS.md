---
description: "Checks of a live docs site: the commands sources, spec, blocks, check and pages."
tags: [agents, ui_docs]
timestamp: 2026-12-29T22:27:02Z
---

# ui_docs

**Bottom line:** This package has 5 commands: `sources`, `spec`, `blocks`, `check` and `pages`. Each one reads files only, prints plain text and exits 0 on pass, 1 on a finding and 2 on bad input.

## Why

A docs site is true only when each fact comes from the project, and it keeps its idea only when code checks its shape. Code finds the sources, checks the spec file, compares the built pages with the spec and the sources, and checks the publish set-up. The package holds no prop of a component, because the app can have another version.

## How

| File | What it holds |
|---|---|
| `__init__.py` | The stop for a Python that is older than 3.11 |
| `__main__.py` | `python3 -m ui_docs` starts `cli.main` |
| `cli.py` | The parser and the 5 commands |
| `conftest.py` | The test helpers `fixtures` and `bare` |
| `files.py` | `folder`, `read`, `rel`, `Lines`, `Place`, `plural`, and `BadInput` for exit 2 |
| `rule.py` | `Finding`: a code, a place and a text |
| `sources.py` | `sources`: 12 kinds of source, each with its path and its count |
| `spec_file.py` | `load`: the file `live-docs.toml` as parts, sections, cards and links, each with its line |
| `spec.py` | The checks `SP-01` to `SP-11` of the spec file, and its notes |
| `blocks.py` | `BLOCKS`: the closed list of blocks. The checks `BL-01` and `BL-02` against the installed facts |
| `site.py` | `load`: the built pages as nodes with their attributes, text and line |
| `rules.py` | The checks `LD-1`, `LD-16`, `LD-18` and `LD-33` for 1 page, and `LD-33` for the styles. A script in the page passes when a `meta` policy before it holds the hash of its text |
| `links.py` | The checks `LD-29` for the links and `LD-34` for the size of the scripts |
| `project.py` | The checks `LD-28` against `results.json` and `LD-30` against the commit in `.git`, and the repository name |
| `shape.py` | `Shell`: the Frame, the side columns, the part lists, the parts and the section lists of the home page |
| `shape_rules.py` | The checks `SH-01` to `SH-08`, `SH-10` to `SH-12` and `SH-14` |
| `shape_foot.py` | The check `SH-09` for the name and the foot of the left column |
| `shape_css.py` | The check `SH-13` for the CSS in the source folder of the site |
| `workflow.py` | `parse`: a workflow file as tables and lists, or `NotRead` |
| `pages_flow.py` | The checks `PG-02` to `PG-05` and `PG-09` for 1 workflow |
| `pages.py` | `report`: the checks `PG-01`, `PG-06`, `PG-07` and `PG-08`, and the output of `pages` |

- **Requirements:** `DK-00` is the readers and the Python version, and `DK-01` is sources. `DK-02` is the checks of facts, `DK-03` is spec and `DK-04` is blocks. `DK-05` is the shape of the pages, `DK-06` is pages and `DK-10` is the examples of the skills.
- **Own copies:** `files.py` and `rule.py` are small modules of this package. They are not twins of the modules of the library plugins, and no test compares them.
- **The codes:** the reference `spec.md` of `live-docs` lists `SP`, and `codes.md` of `live-docs-check` lists `BL`, `LD` and `SH`. The reference `pages.md` of `live-docs-publish` lists `PG`. A new code goes into its list in the same change.

### sources

- **Kinds:** readme, tasks, command line, API schema, server of the Model Context Protocol (MCP), results, test results, decisions, diagrams, documents, app and repository.
- **App:** a `package.json` that needs `astro`, `@sveltejs/kit`, `svelte` or `react`. The line names the `@odere-pro` library of that framework, or says that the app has none.
- **MCP server:** a file `.mcp.json`, or a package that needs `mcp`, `fastmcp` or `@modelcontextprotocol/sdk`.
- **Repository:** the name comes from the `url` of the remote `origin` in `.git/config` of the folder `--root`. Code does not look in a folder above it, so the result is the same in a copy.

### spec

- **Lines:** `tomllib` gives no line. `spec_file.py` reads the line of each `[[part]]`, `[[part.section]]`, `[[part.card]]` and `[[link]]` header, in the order of the file. A table in the inline form has the line 1.
- **Thread:** the kinds are `landing`, `idea`, `how-it-works`, `architecture`, `docs` and `faq`. `faq` is optional. The id of a part on the page is its kind.
- **Notes:** a note does not change the exit code. It tells the skill to ask the owner for the outside links, or to give a value in an acceptance line.

### check

- **Not checked:** `check` names `LD-28` with no `--data`, `LD-30` with no `--root` and `SH-01` to `SH-14` with no `--spec`. If the option is given and the check cannot run, the exit code is 1. A spec with a fault of `SP-01` to `SP-04` stops the shape checks, so run `spec` first.
- **Marks:** each class and attribute that a shape check reads comes from the pages in `tests/fixtures/kit-pages`. The 3 libraries draw the same marks, so 1 set of checks fits them.
- **Results:** `LD-28` reads the value next to the name: the first `dd`, the cells of the same row or the next element. It accepts a rounded number, a share as a percentage and a separator in the thousands.
- **Commit and paths:** `LD-30` accepts 7 to 40 hexadecimal characters in a `footer`, also with no digit. `LD-29` compares the case of each letter, because GitHub Pages does.
- **Size of the scripts:** `LD-34` follows the static imports and the scripts of an `astro-island`. It does not count a script that `import()` loads later. The limit of 30 kilobytes (KB) is for Astro. For a spec with `svelte` or `react`, the size is a note and no finding. The scripts of the built kit example have 116 KB and 169 KB there.
- **Previous and next:** `SH-07` finds a link with `data-part="previous"` or `"next"`, and a link with `rel` `prev` or `next`. A PartEnd with only a link to the source is right.
- **Foot of the left column:** `SH-09` reads 4 marks in the left column. They are a PartNav, a ProgressBar, a link to another host and the mode control. The foot is the smallest box that holds the last 3. It holds no PartNav, and no element comes after it. `SH-09` finds a left column with no name of the site too, and `SH-11` a left column with no search opener.
- **Mode control:** an element with `data-ui-mode`, or a `button` with a name that ends with "mode". The owner wants an icon only, so `SH-09` finds text that shows in the button. The name is the `aria-label`, or the text of a child with the class `ui-visually-hidden`.
- **Mode control and the kit:** kit 1.0.0 has no icon form of the ModeSwitch, so its ModeSwitch is a finding. A Button with `iconAlone` and local icons is right.
- **Local CSS for the foot:** the Frame of kit 1.0.0 has no foot, so a site needs its own CSS. A selector with a class of the site and `[data-slot='left']` is right. Only a class that starts with `ui-` in a selector is a finding.
- **CSS:** `SH-13` reads each `.css` file and each `style` block of a `.astro`, `.svelte`, `.vue` or `.html` file in the folder of the spec file. It skips `node_modules`, `dist`, `build`, `public`, `static` and each folder with a dot. A declaration of a `--ui-` variable can hold a colour. Code does not find a colour name such as `red`.
- **Not in code:** the picture of a toggle icon and the picture of the mode icon. Also 1 line for each item of a side column, and each width. A browser proves them.

### pages

- **Site folder:** the folder of the first `live-docs.toml`, or `--site`.
- **Workflow of the site:** a file in `.github/workflows` that uses a Pages action and names the site folder. A workflow that uses a Pages action and does not name it is `PG-08`.
- **Reader:** `workflow.py` knows tables, lists, lists and tables on 1 line, text blocks and comments. An anchor, a tag, a tab or a second document gives `PG-09`. A workflow that code cannot read is a finding and not a pass.
- **Only on main:** the deploy job has an `if` that names `main`, or each trigger of the workflow has `branches: [main]`.
- **Base:** the first `base: '<text>'` in `astro.config.*`, `svelte.config.*` or `vite.config.*` of the site folder. A base from a variable is `PG-06`, because code cannot read it. A repository with a name that ends with `.github.io` has the base `/`.
- **Not in code:** the Pages setting of the repository on GitHub. The skill reads it with `gh`.
