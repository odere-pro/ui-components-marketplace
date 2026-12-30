---
description: "The changes of each plugin, for each version."
tags: [changelog, root]
timestamp: 2026-12-23T12:00:00Z
---

# Changelog

This file lists the changes of each plugin release. The owner sets the tags.

## Not released

### docs-kit 0.1.2: the recipes of the shell

A fresh session made the live docs site of this repository with `live-docs`. The site had 3 faults that the owner refused before, and the reference had no recipe for them.

- `layout.md` has the CSS for the buttons of the side columns. The icon shows the state, and the button has no fill.
- `layout.md` has the CSS for the pressed mode button. Kit 1.0.0 fills it, so the dark mode showed a white box.
- `layout.md` has the new section "The items of a side column": 1 line for each item, with the full name in `title`.
- The 3 rows `G-1`, `G-3` and `G-8` of `mistakes.md` now say "fill it", not "local code is permitted".
- The summary of `live-docs` names each gap of the kit that the site does not fill.
- `framework-astro.md` adds `.astro/` to `.gitignore`.
- A new test runs the check of the site CSS on each CSS block of `layout.md`. No block has a `SH-13` finding.
- `docs-evals.md` has the record of the 3 eval passes: 31 of 36 behaviour runs passed with version 0.1.1.
- 2 graders were too narrow, and the scaffold of `live-docs-old-version` had 2 packages with wrong facts. The 3 are corrected, with 2 new tests.
- `check` now permits a script in the page when a `meta` policy before it holds the hash of the script. Before, `LD-33` refused each such script.
- `framework-svelte.md` has the policy recipe for SvelteKit: the `csp` setting, a hash for the route announcer, and the 2 head scripts as files.
- `framework-react.md` has the 2 head scripts as files, and 2 faults that 1 run found in a browser.
- `layout.md` says to give the ProgressBar no `detail`, so the landing area shows no part text.
- `docs-evals.md` has the 3 clean-room runs with version 0.1.2.

### docs-kit 0.1.1: the foot of the left column

- The CSS of the foot in `layout.md` of `live-docs` has 3 changed lines. The foot now goes down to the bottom edge of the left column. Before, a long list of documents showed under the foot.
- `mistakes.md` has the new row R-4 for this fault.
- No command and no check changes. `docs/docs-evals.md` has the record of the checks in a browser at 1280, 800 and 320 px.
- The judge of the eval case `live-docs-check-no-trigger` accepts an answer that finds no README. The start folder of the case is empty, so the first run failed for the wrong reason.
- `live-docs` names the reference of the framework in step 2, and step 8 reads the facts of the shell components. A first eval run wrote a Svelte shell with no read of the two.
- `live-docs-publish` goes on when `gh` does not answer. It keeps the tag of each action, names what `gh` did not read in the 1 summary, and pushes nothing while `pages` prints `PG-05`.
- 6 eval cases have a time limit of their own: 1200 s for a whole site, and 600 s for a part. The first run stopped 4 cases at 300 s.
- The eval cases of the 2 check skills and of the publish skill start from a repository at the commit of the built pages. Git ignores the built folder there, and the scratch commit has no signature.
- The new fixture `docs-site-source` is the source of the built pages of `docs-orders`. It builds with version 1.0.0 of the kit, and its build passes `check` with the spec. The 2 publish cases use it.
- The judge lines of `live-docs-blocks`, `live-docs-check-faults`, `live-docs-check-shape` and `live-docs-publish-ready` name the list of blocks and the faults that follow from a planted fault.
- `live-docs-publish` ends its 1 summary with the question as the last line. A second eval run asked for the yes in a list, with no question.
- The React and Svelte eval cases find the text of the framework reference and of a facts file in the trace. A session reads them with `Read` or with `cat`, and the old graders accepted only `Read`.
- The pattern for a check that did not run ignores the case of the letters. It also accepts the words "nothing has been built".
- The judge of `live-docs-check-faults` has 3 short claims. The 7 planted faults stay as 7 regex graders, and a new grader refuses a fault of the shape.
- The judge of `live-docs-one-shot` permits the question for the links of the owner, which the skill asks for. The judge of `live-docs-blocks` permits a reason after the list.

### docs-kit 0.1.0: the plugin

- The new plugin `docs-kit` is the home of the skills for a live docs site in each library ([ADR 0005](docs/adr/0005-a-plugin-for-live-docs-in-each-library.md)). It needs `design-principles` and `astro-kit`.
- The skill `astro-docs` of `astro-kit` is here now, with the name `live-docs`. Its commands are `python3 -m ui_docs sources` and `python3 -m ui_docs check`.
- 3 new commands. `spec` checks the file `live-docs.toml` against the fixed thread, and `blocks` lists the closed list of blocks. `pages` checks the set-up for GitHub Pages.
- `check --spec` has 14 new checks for the shape of the pages: `SH-01` to `SH-14`. `sources` finds 6 more kinds of source.
- `LD-30` accepts a commit with no digit.
- 3 skills. `live-docs` makes the site in one shot from a spec file and a closed list of blocks. `live-docs-check` reports, and `live-docs-publish` publishes to GitHub Pages after 1 question.
- The site is always 1 scroll page with the fixed thread. It has a landing area, then the idea, how it works, the architecture, the documentation and optional questions.
- 21 eval cases are written. No case ran with a model.

### astro-kit 1.0.5: the docs skill leaves

- The skill `astro-docs` and the command `docs` are in the plugin `docs-kit` now. Install `docs-kit` to make a live docs site.

### astro-kit 1.0.4: the proof with version 1.0.0 from npm

- No skill and no command changes. `shop-clean` passes the type check, the build and its page tests with the packages from npm.
- The record has the 7 eval cases that did not run before.

### react-kit 1.0.3: the proof with version 1.0.0 from npm

- No skill and no command changes. `shop-clean` passes as in `astro-kit`.

### svelte-kit 1.0.3: the proof with version 1.0.0 from npm

- No skill and no command changes. `shop-clean` passes as in `astro-kit`.
- The test app has a `tsconfig.json`. Without it, `svelte-check` finds no package.

### astro-kit 1.0.3: input that stopped a command

- `docs check` stopped with an error when `results.json` had the value `NaN`. It now prints `not checked: LD-28`.
- `facts` stopped when `public` or `static` had a folder or a lost link with a name such as `chart.js`. It now reads files only.

### react-kit 1.0.2: input that stopped a command

- The same change in `facts`.

### svelte-kit 1.0.2: input that stopped a command

- The same change in `facts`.

### astro-kit 1.0.2: the skill astro-docs

- The new skill `astro-docs` makes or checks a live docs site for a project, with each fact from its code. It needs version 1.0.0 of the packages.
- `docs sources` lists the sources of facts of a project with their counts, and names each kind with none.
- `docs check` checks a built docs site with 8 checks, from `LD-1` to `LD-34`.

### astro-kit 1.0.1: the skills follow version 1.0.0

- The skills, the test page and the eval cases say what is true for version 1.0.0. An example is the switch: a test finds it by its label and reads `aria-pressed`.
- `facts` tells the script of the mode and the script of the side columns apart. It prints a finding when a component has `sideControls` and no file has `sideColumns.prePaint`.
- `facts` finds both scripts also as a file that the app serves, such as `public/mode.js`. A site with a strict policy needs that form.
- `AK-01` finds a `nav` for breadcrumbs or pages, a `meter`, and the roles `progressbar`, `dialog`, `alertdialog`, `tooltip` and `separator`. It names a component only when the installed facts have it.
- `AK-05` knows that a Markdown with `omitTitle` has no `h1`. `AK-08` accepts the HTML attribute `size`.
- `theme` prints no `TH-03` for a size on 1 part of the page, such as `--ui-width-text` on a text.
- 2 new eval cases: `astro-upgrade-removed` and `astro-compose-document`.

### react-kit 1.0.1: the skills follow version 1.0.0

- The same changes as in `astro-kit`, with the codes `RK-01`, `RK-05` and `RK-08`. `facts` asks for `sideColumns.prePaint` only when the app renders on a server.
- `react-build` no longer says that each form control works in 2 ways. The facts of the TagField name 1 way.
- 2 new eval cases: `react-upgrade-removed` and `react-compose-document`.

### svelte-kit 1.0.1: the skills follow version 1.0.0

- The same changes as in `astro-kit`, with the codes `SV-01`, `SV-05` and `SV-08`.
- 2 new eval cases: `svelte-upgrade-removed` and `svelte-compose-document`.

### design-principles 0.3.1: the forms of a colour

- The README and the skill `design-review` name each form that `contrast` reads: hex, `rgb()`, `rgba()`, `hsl()`, `hsla()` and `oklch()`.

### astro-kit 1.0.0: the parts of version 1.0.0

- The plugin has the major and minor number of the packages, as ADR 0004 says. No skill changes in this version.
- The test apps and the examples use the facts of version 1.0.0. The texts of the Part and the TaskCard say better when to use them.
- An app that moves from 0.6.0 to 1.0.0 must change its ModeSwitch: `label` replaces `dark`, `light`, `toDark` and `toLight`. `AK-08` finds each old prop.

### react-kit 1.0.0: the parts of version 1.0.0

- The same changes. `RK-08` finds each old prop of the ModeSwitch.

### svelte-kit 1.0.0: the parts of version 1.0.0

- The same changes. `SV-08` finds each old prop of the ModeSwitch.

### astro-kit 0.6.3: a removed prop is a fault

- `AK-08` finds a prop that the installed facts mark as `Removed`, such as `dark` of the ModeSwitch. The finding gives the text of the facts, which names the replacement.
- A prop that only a different component removed gives no finding.

### react-kit 0.6.3: a removed prop is a fault

- `RK-08` finds a prop that the installed facts mark as `Removed`, such as `dark` of the ModeSwitch. The finding gives the text of the facts, which names the replacement.
- A prop that only a different component removed gives no finding.
- `RK-12` and `RK-13` give no second finding for a removed prop.

### svelte-kit 0.6.3: a removed prop is a fault

- `SV-08` finds a prop that the installed facts mark as `Removed`, such as `dark` of the ModeSwitch. The finding gives the text of the facts, which names the replacement.
- A prop that only a different component removed gives no finding.
- `SV-13` gives no second finding for a removed prop. `SV-12` finds a snippet with the name of a removed prop.

### astro-kit 0.6.2: the parts of the next version

- `astro-build` finds the need in the tables "Choose by need" of the index. It picks the component that makes a place before the parts in it. `docs/astro-evals.md` of the plugin has the results: no measured gain.
- `AK-01` finds a plain `details`, a plain `kbd` and the role `tablist`, and names the Disclosure, the Kbd and the Tabs. It does so only when the installed facts have them.
- The tests use the facts of the next version of the package, which is not on npm.

### react-kit 0.6.2: the parts of the next version

- `react-build` finds the need in the tables "Choose by need" of the index. It picks the component that makes a place before the parts in it. `docs/react-evals.md` of the plugin has the results: no measured gain.
- `RK-01` finds a plain `details`, a plain `kbd` and the role `tablist`, and names the Disclosure, the Kbd and the Tabs. It does so only when the installed facts have them.
- `RK-14` accepts a place such as `{page}` that the facts of the component name outside the table of props.
- The tests use the facts of the next version of the package, which is not on npm.

### svelte-kit 0.6.2: the parts of the next version

- `svelte-build` finds the need in the tables "Choose by need" of the index. It picks the component that makes a place before the parts in it. `docs/svelte-evals.md` of the plugin has the results: no measured gain.
- `SV-01` finds a plain `details`, a plain `kbd` and the role `tablist`, and names the Disclosure, the Kbd and the Tabs. It does so only when the installed facts have them.
- The tests use the facts of the next version of the package, which is not on npm.

### astro-kit 0.6.1: a check that refused a right answer

- The eval cases `astro-build-settings` and `astro-build-behaviour` accept `formMessages.setMessage` as a way to mark a wrong control. The facts teach this call.
- The 2 build cases ran with a model and the facts of version 0.6.0. `docs/astro-evals.md` of the plugin has the results and the cost.

### react-kit 0.6.1: the results of the build cases

- The 2 build cases ran with a model and the facts of version 0.6.0. `docs/react-evals.md` of the plugin has the results and the cost. No skill changed.

### svelte-kit 0.6.1: the results of the build cases

- The 2 build cases ran with a model and the facts of version 0.6.0. `docs/svelte-evals.md` of the plugin has the results and the cost. No skill changed.

### react-kit 0.6.0: the first version

- 8 skills to build a React app with the `@odere-pro` components: set up, build, compose, theme, review, test, debug and upgrade. It is the counterpart of `astro-kit` and `svelte-kit`.
- 3 commands: `facts`, `audit` and `theme`. The codes `RK-12`, `RK-13` and `RK-14` find what React drops with no error on the page.
- `theme` reads `oklch()`, and `audit` counts the `h1` and the `seal` of a view together with its parts, as in the other 2 library plugins.
- It needs version 0.6.0 of the React package, the first version on npm. The tests use the facts of that version. `react-kit` has the same changes for it as `astro-kit` 0.6.0.
- The 35 eval cases ran with a model and the facts of version 0.5.0. The lowest mean of a case is 0.90. `docs/react-evals.md` of the plugin has the results and the cost.

### astro-kit 0.6.0: the parts of version 0.6.0

- `astro-build` sends a form with the prop `submit` of the Button. If the facts do not name it, the skill still teaches the hidden button.
- `AK-11` also reads `list` and `searchField` of a FilterBar. It finds a FilterBar with no target or with 2, because `table` is no longer a required prop.
- `astro-build` names the ErrorSummary, `filledLabel`, `sendingLabel` and `total`, and `astro-debug` has 2 new symptoms.
- `astro-compose` says that the navigation can go at the top, if the facts of the layout allow it.
- The eval cases `astro-build-behaviour` and `astro-build-settings` accept the prop `submit`.
- The test apps and the examples use the facts of version 0.6.0 from npm.

### svelte-kit 0.6.0: the parts of version 0.6.0

- The same changes in `svelte-build`, `svelte-compose`, `svelte-debug`, `svelte-review`, `SV-11` and the 2 eval cases.

### astro-kit 0.5.3: the `h1` and the `seal` of a whole page

- `AK-05` and `AK-07` count a page together with its layout and its parts. Before, a second `h1` in the layout was a question for the agent.
- `audit` follows a relative import, `@/` and `~/`. It reports nothing for a part that it cannot find.

### svelte-kit 0.5.3: the `h1` and the `seal` of a whole page

- The same change for `SV-05` and `SV-07`. `audit` reads each `+layout.svelte` above the page, with the groups and the `@` reset, and each part that they use.

### astro-kit 0.5.2: `theme` reads `oklch()`

- The command `theme` computes the ratio of an `oklch()` colour. A colour outside sRGB still gives `TH-02` and no ratio, because each screen shows it differently.

### svelte-kit 0.5.2: `theme` reads `oklch()`

- The same change in the command `theme` and in `svelte-theme`.

### design-principles 0.3.0: `contrast` reads `hsl()` and `oklch()`

- The command `contrast` reads `hsl()` and `oklch()`, also with `none`, an angle unit and an alpha.
- An `oklch()` colour outside sRGB gives no ratio, and the message says why. Each screen shows such a colour differently.

### storybook-kit 0.3.4: a monthly check of the sources

- A job of this repo checks each month how old each Storybook source is, and if its page still answers. The job is outside the plugin, so the plugin still opens no network. No skill and no command changed.

### astro-kit 0.5.1: the versions in the upgrade case

- 3 checks of the eval case `astro-upgrade-behaviour` wanted the versions of an older test app, so no answer passed them. They now want 0.5.0 and 0.6.0, the versions of `shop-mixed`. The corrected case scored 1.00 in 3 runs with a model.
- A test compares the versions in each upgrade case with its app.

### svelte-kit 0.5.1: the versions in the upgrade case

- The same correction in `svelte-upgrade-behaviour`. It also scored 1.00 in 3 runs.
- The list of open items no longer says that no eval case has run. `plugins/svelte-kit/docs/svelte-evals.md` has the results of the first run.

### astro-kit 0.5.0: the facts of version 0.5.0

- The test apps and the examples use the facts of version 0.5.0 of the packages. The eval cases have the new version number too, and no model has run them since.
- The packages have 9 more icons, 74 in total. The examples of the facts have a space between 2 parts on 1 line, and the Button of the Tooltip shows its icon.

### svelte-kit 0.5.0: `bind:` for the form controls

- From version 0.5.0 of the packages, a form control gives its value back with `bind:value`, `bind:values` or `bind:checked`. `svelte-build` and `svelte-debug` tell when to use it. An app with version 0.4.0 still reads the form or an event.
- `SV-13` reads the facts of each prop. It finds a `bind:` on the wrong prop of a form control, and it names the right one.
- The same facts, icons and examples as in `astro-kit` 0.5.0.

### astro-kit 0.4.1: the columns of a table on a phone

- `astro-compose` puts the main columns of a table first, and checks at 390 px that they are in view. In a test, the page kept its width, but the status column was not in view. No model has run the new text yet.

### svelte-kit 0.4.1: the columns of a table on a phone

- The same change in `svelte-compose`.

### astro-kit 0.4.0: the new names of the packages

- The packages have new names: `@odere-pro/ui-components-kit-astro`, and the same form for `css`, `core`, `icons`, `markdown` and `tokens`. The skills, the commands and the eval cases use them.
- An app with the old names must change its imports and its `package.json`. The commands do not find the old packages.
- The major and minor number is now the number of the packages.
- The test apps and the examples use the facts of version 0.4.0, the first version on npm. The eval cases have the new version number too, and no model has run them since.

### svelte-kit 0.4.0: the new names of the packages

- The same change for `@odere-pro/ui-components-kit-svelte`.

### svelte-kit 0.1.1: the first eval run with a model

- `plugins/svelte-kit/docs/svelte-evals.md` has the results, the cost and the limits. No skill changed.
- 4 checks refused a right answer, and they accept it now. 2 are in the plugin, and 2 are in the joined cases.

### svelte-kit 0.1.0: the components in a Svelte or SvelteKit app

- 8 skills: `svelte-setup`, `svelte-build`, `svelte-compose`, `svelte-theme`, `svelte-review`, `svelte-test`, `svelte-debug` and `svelte-upgrade`. They read the facts of the installed `@odere-pro/ui-components-kit-svelte`.
- `svelte-review` is the counterpart of `astro-check`. The name `svelte-check` belongs to the type check of the Svelte tools.
- 3 commands: `facts`, `audit` and `theme`. The rules `SV-01` to `SV-11` are the counterparts of `AK-01` to `AK-11`.
- 3 rules are new. They find what fails with a green build:
  - `SV-12`: content that does not show.
  - `SV-13`: a listener or a binding that never runs.
  - `SV-14`: a place in a quoted text.
- 32 eval cases and 3 joined cases. No case has run with a model yet.

### astro-kit 0.3.3: a filter with no table

- `audit` has the new rule `AK-11`: a FilterBar whose `table` is the `id` of no element in the app. The filter then stays hidden, and the build is green.
- `astro-debug` also starts for a part that does not show, and its table of symptoms has that case.
- `astro-compose` says clearly that `design-screen` makes the plan. `astro-setup` gives the content a margin.

### design-principles 0.2.2: plain words start the skill

- `design-agent-ui` also names the question when an assistant must ask before it acts.

### storybook-kit 0.3.3: fewer false findings

- The rule `UP-17` for `--no-open` now has the lowest level. Storybook 10 has the option, and Storybook 11 ignores it with a warning.
- `audit` and `states` do not count a file that has only a context provider as a component.
- `storybook-extend` runs the story that it writes, or says that it is not proven. It knows the non-breaking space that `Intl` writes.
- `storybook-design` takes the names of the settings from its reference.

### All 3 plugins

- On a Python older than 3.11, each command prints 1 clear line and gives exit code 2.
- The README tells how to remove an older `storybook-kit` of a different marketplace.

### astro-kit 0.3.2: the facts of the table filter and of the form messages

- `astro-compose` gives a sort of the rows as the example of a gap. The facts now tell how to filter a table with a button in each row.
- The facts of the test fixture name `formMessages.setMessage` for each form part.

### astro-kit 0.3.1: the new address

- The plugin is now in the marketplace `ui-components-marketplace`. Its skills and commands keep their names.

### design-principles 0.2.1: the new address

- The plugin is now in the marketplace `ui-components-marketplace`. Nothing else changed.

### storybook-kit 0.3.2: the new address

- The plugin is now in the marketplace `ui-components-marketplace`. Nothing else changed.

### astro-kit 0.3.0: it knows the new form parts and overlays

- `AK-01` finds a plain `textarea`, `blockquote` and `hr`, and an input of type `file`, `range` or `radio`.
- `AK-01` also finds a `popover` attribute and the roles `menu`, `combobox` and `slider`. For a `select` it names the Select, not the Field.
- `AK-01` leaves the hidden submit button of a form alone, because Enter needs it.
- `AK-08` finds a prop in lower case that moved to a different component, such as `options` on a Field.
- `astro-build` shows the error of each form part at run time, and a form that Enter sends.
- `astro-debug`, `astro-check`, `astro-test` and `astro-upgrade` know a prop with no effect, a file that does not reach the server, and the keys of a menu.
- 3 new eval cases need the new parts. The old skills pass them too, so they show no gain. [The record](plugins/astro-kit/docs/astro-evals.md) tells why.

### storybook-kit 0.3.1: `states` follows shared props and taken names

- `states` reads the args of a story that come from `const { fixtures } = card`. Before, it gave `not proven` for each of them.
- `states` lists the props that a schema takes from another object with a spread, such as `...formControlProps`. Before, it left them out and did not say so.
- A spread that code cannot follow is now named in the line `other props not read`.

### astro-kit 0.2.0: it uses the other 2 plugins

- The plugin now needs `design-principles` and `storybook-kit`. An install brings both.
- Each skill says where the work of the other plugins starts: the plan and the review of a screen, and the stories and their tests.
- `astro-compose` plans a new screen before the code, and tells how to report a need that no component covers.
- `audit` has 2 new codes. `AK-09` finds an import of a package that `package.json` does not name. `AK-10` finds a grid whose column grows with a table, so a phone page scrolls sideways.
- `astro-debug` knows both symptoms. `astro-build` shows how to give a field its error at run time.

### design-principles 0.2.0: a plan that you can judge from the answer

- `design-screen` now says in its answer the main action, the states to decide, the assumptions and the open points.
- The plugin names no other plugin, so it stays free of any framework.

### storybook-kit 0.3.0: types from other files, and Astro story tests that start

- `states` reads a prop type from another file or package, a type from a schema, and args that stories share.
- `storybook-audit` also runs `states`, so a review finds the prop values with no story.
- `audit` has the new rule `QA-15`: a Vitest config that takes `defineConfig` from the Astro framework. The story tests then do not start.
- `facts` names the framework from `package.json` when the project has no main file yet. The agent then reads the right reference.
- `storybook-config` writes the main file before the Vitest config, and `storybook-debug` knows the symptom of tests that do not start.

### astro-kit 0.1.0: the first version

- 8 skills for an app with the `@odere-pro` components: set up, build, compose, theme, check, test, debug and upgrade.
- 3 read-only commands: `ui_astro.facts`, `ui_astro.audit` and `ui_astro.theme`. They read the facts of the installed version.

### design-principles 0.1.0: the first version

- 4 skills: plan a screen, review an interface, choose colours and design an interface for an agent.
- 69 principles in 8 topics, each with an ID, a source and a way to check it.
- 2 read-only commands: `ui_principles.contrast` and `ui_principles.sources`.

### storybook-kit 0.2.0: it moves to this marketplace

- The plugin moves here from the marketplace `agentic-dev-kit`. Its skills and commands keep their names.
- The new skill `storybook-design` plans the stories before anyone writes them.
- The new command `devkit_storybook.states` lists each closed prop value and the stories that prove it.
- The skills give the command form that works with only this plugin installed.
