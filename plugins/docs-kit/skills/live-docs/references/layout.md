---
description: "The joins of the shell of a live docs site: the numbers, the Frame, the left column, the search, the buttons and the widths."
tags: [reference, docs-kit]
timestamp: 2026-12-29T23:30:00Z
---

# Layout

Bottom line: the shell is 1 Frame of the kit with 2 side columns. Its parts join through equal numbers. Look at each width in both modes, because no code sees the look.

## The numbers

| Join | Rule | What finds a fault |
|---|---|---|
| A part and its entries | The number of the PartNav entry, the `data-part` of the Part and the part of its Toc are equal | SH-02 |
| The place of a part | Each Part is in `main`, in the order of the spec | SH-02 |
| The title of a part | "1." before the title. The landing has no number | A picture |
| A section and the Toc | "1.1" before the title of the section and in the Toc | A picture |
| The lists of a part | Exactly 1 PartMenu in the part, and 1 Toc in the right column | SH-04 |
| The first heading | The PageTitle is before part 1, and it has the only `h1` | SH-05 |

- Use the kind as the id of a part, such as `#docs`. The PartNav entry links to it.
- Give a part its number and its title only. Add no Kicker and no Lead.

## The Frame and its 2 scripts

1. Use 1 Frame with `leftLabel`, `rightLabel`, `sideControls` and `rightWideOnly`. SH-01 finds a Frame with 1 of them missing.
2. Put the PartNav in the left column, and 1 Toc for each part in the right column.
3. Put 1 PartMenu in each part. With `rightWideOnly`, it shows when the right column does not.
4. Load 2 scripts of the core package in the `head`: `mode.prePaint` and `sideColumns.prePaint`.
5. Serve each script as a file of the site, because the policy refuses an inline script.

The 2 scripts run before the first paint. [build-limits.md](build-limits.md) shows how to serve and load such a file. With no script, the columns change their width once after each load, and the other mode can show first.

## The left column

The left column has 6 things in this order:

- At the top: the name of the site, the search button and the part list.
- In the foot: the progress, the outside links and the mode.

1. Put all content of the left column in 1 box, `.side`.
2. Show the name of the site with a Kicker, `.side-name`. SH-09 finds a left column with no name.
3. Put a search button after the name, `.side-search`. SH-11 finds a left column with no search opener.
4. Put the PartNav in its own box, `.side-parts`.
5. Put the foot last, `.side-foot`. The next section gives its rules.

A Frame that is less than 880 px wide shows the left column as a bar of 1 line at the top. The bar has no room for the 6 things, so it shows 3 buttons: the part list, the search and the mode.

6. Add a Popover with `iconAlone` and a second PartNav in it, `.side-list`. It shows only in the bar.
7. In the bar, do not show the name, the part list, the progress and the links.
8. Look at 375 px. The bar has 1 line, and the page starts directly below it.

## The foot of the left column

1. Put the ProgressBar, the outside links and the mode button in 1 box. The ProgressBar is the dotted variant.
   Give it no `detail` and no `detailTemplate`. With them, the landing area shows "Part 1 of 4", and no part is current there.
2. Make the box the last element of the left column, and hold it at the bottom.
3. Take each outside link from `[[link]]` of the spec.
4. With only the repository link, ask the owner for the other links in the 1 summary.

Kit 1.0.0 has no foot in the Frame: it puts all content of the left column at the top. This is a gap of the kit, so the site needs local CSS until the kit has a foot. Name the gap in the report.

```css
.side {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: var(--ui-space-5);
  min-block-size: calc(100dvh - var(--ui-space-7) - var(--ui-space-6));
}
.side-search {
  align-self: flex-start;
  white-space: nowrap;
}
.side-foot {
  position: sticky;
  inset-block-end: calc(-1 * var(--ui-space-6));
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--ui-space-4);
  margin-block: auto calc(-1 * var(--ui-space-6));
  padding-block: var(--ui-space-5) var(--ui-space-6);
  background: var(--ui-color-side);
}
.side-bar {
  inline-size: 100%;
}
.side-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0 var(--ui-space-5);
  margin: 0;
  padding: 0;
  list-style: none;
}
.side-list,
.search-again {
  display: none;
}
@container ui-frame (width >= 880px) {
  :root[data-left-collapsed] .search-again {
    display: inline-flex;
  }
}
@container ui-frame (width < 880px) {
  .side {
    flex: 1;
    flex-direction: row;
    align-items: center;
    gap: var(--ui-space-4);
    min-inline-size: 0;
    min-block-size: 0;
  }
  .side-search {
    order: 1;
    align-self: center;
    margin-inline-start: auto;
  }
  .side-foot {
    position: static;
    flex: none;
    order: 2;
    margin: 0;
    padding: 0 var(--ui-space-5) 0 0;
    background: none;
  }
  .side-name,
  .side-parts,
  .side-bar,
  .side-links {
    display: none;
  }
  .side-list {
    display: inline-flex;
  }
}
```

- `.side-bar` is the ProgressBar, and `.side-links` is the list of the outside links.
- Keep the order of the rules. A rule of the site for the same class after the last block wins over it.
- The first 3 rules are for a wide Frame. With no rule for a narrow Frame, the tall box of the wide form is in the bar. Then the bar shows a part of it only.
- The example `Examples/Live docs` in the Storybook of the kit has the same form.
- A site with the strict policy can have another form with the same result: a grid on the left column of the Frame. Its selector is a class of the site and `[data-slot='left']`.
- The CSS names only own classes and variables of the kit. SH-13 finds a `.ui-` selector, a fixed colour or a fixed font size.
- SH-09 finds a wrong order, a foot with no box of its own, and a missing link of the spec.
- The 3 lines with `--ui-space-6` take the box down to the bottom edge of the column. The left column of the Frame has that space as its bottom padding. With `inset-block-end: 0`, a long list shows in the space under the box, and the box hides a part of the last line of the list.
- No code sees that the foot is at the bottom. Look at 1440 px with a short part list, and at a document page with a list that is longer than the screen.

## The search

- Use the SearchDialog. Command+K on a Mac and Control+K on other computers open it.
- Put the dialog outside the left column. A dialog inside a closed column cannot open.
- Put 1 opener in the left column, after the name of the site.
- Put a second opener in the main column, `.search-again`. It shows only while the left column is closed.
- SH-11 finds no SearchDialog, a dialog in the left column, no opener in the left column, and no opener outside it.

## The mode button

> "Icon only"

- The owner wants a small button with a moon or a sun. Its name for a screen reader is "Dark mode".
- Kit 1.0.0 has no such form. Its ModeSwitch shows the `label` as text, and its icon package has no moon and no sun.
- This is a kit gap, and local code is permitted here until the kit has the form. Name the gap in the report.

1. Put a Button with `iconAlone` and the `label` "Dark mode" in an element with the attribute `data-ui-mode`.
2. Draw the moon and the sun as 2 local `svg` icons in the Button, each with `aria-hidden`.
3. Show 1 icon for each value of `aria-pressed`, with CSS of the site.
4. Give the pressed button the usual colours. Kit 1.0.0 fills a pressed button, so the dark mode shows a white box.
5. Call `mode.bindModeSwitches` of the core package for the page. It keeps the saved choice and sets `aria-pressed`.
6. Use only variables of the kit for the colours of the local code.

```css
.mode [aria-pressed='true'] .mode-moon,
.mode [aria-pressed='false'] .mode-sun {
  display: none;
}
:root .side .mode button[aria-pressed='true'] {
  background: var(--ui-color-fill-quiet);
  color: var(--ui-color-text);
  forced-color-adjust: auto;
}
:root .side .mode button[aria-pressed='true'] > svg {
  color: var(--ui-color-text);
}
```

- `.mode` is the element with `data-ui-mode`, and `.mode-moon` and `.mode-sun` are the 2 icons.
- The selector starts with `:root`, because the kit also fills the pressed button under a pointer.
- SH-09 finds text that shows in the button, and a button with no name for a screen reader.
- The ModeSwitch of kit 1.0.0 shows its text, so SH-09 finds it.
- The form is proven in 1 build of each library. In Svelte, call the function in `onMount`. In React, call it in a `useEffect`, after the hydration.

## The buttons of the side columns

> "preserve proper light dark colours, when right is open right part filled, collapsed right part is empty, right part is smaller, and for the left part left part is open filled, collapse empty, left part is smaller"

| Column | The small part of the icon | Column open | Column closed |
|---|---|---|---|
| Left | On the left | Filled | Empty |
| Right | On the right | Filled | Empty |

- The icon shows the state: a frame with a small part and a large part. The whole button has no fill for the state.
- The button keeps the usual colours of the light and the dark mode. It is no black box in the light mode and no white box in the dark mode.
- Use the buttons that the Frame draws with `sideControls`. Write no own control: SH-14 finds one.
- Kit 1.0.0 fills the whole button of an open column, and its icon is the same in both states. This is a kit gap.
- The site needs local CSS for it, because the owner refused the filled button. Name the gap in the report.

1. Give the Frame a class of the site, such as `docs-frame`.
2. Add these rules to the CSS of the site.

```css
:root .docs-frame[data-ui-side-controls] > [data-part$='-toggle'] > button[aria-expanded='true'] {
  background: var(--ui-color-fill-quiet);
  color: var(--ui-color-text);
  forced-color-adjust: auto;
}
:root .docs-frame[data-ui-side-controls] > [data-part$='-toggle'] > button[aria-expanded='true'] > svg {
  background: linear-gradient(currentcolor, currentcolor) no-repeat 3px 4px / 3px 8px;
  color: var(--ui-color-text);
}
:root .docs-frame[data-ui-side-controls] > [data-part='right-toggle'] > button[aria-expanded='true'] > svg {
  background-position: 10px 4px;
}
```

- The first rule gives the button of an open column the colours of a closed one.
- The 2 other rules fill the small part of the icon. It is 3 px wide and 8 px tall, at 3 px in the left icon and at 10 px in the right one.
- The selector has the element `button` and no class of the kit. SH-13 finds a `.ui-` selector.
- The selector starts with `:root`, because the kit also fills the button under a pointer.
- The form is proven in 1 build of each library with kit 1.0.0, in both modes and both states of each column.
- Test in the browser that `aria-expanded` of each button is equal to the state of its column.
- The picture of the icon is a check for a person: both modes, and both states of each column.

## The items of a side column

> "the sidebars list items should be one line"

- Each item of a side column has 1 line. A long name ends with "…", and its full text is in `title`.
- The AppNav of kit 1.0.0 wraps a long name, and it sets no `title`. This is a kit gap, so the site needs local code.
- A document page needs this code: the names of its list are the titles of the documents.

1. Add this rule to the CSS of the site.
2. Add the script to the document page. It gives a cut name its `title`, and it runs again after a change of the width.

```css
.side [data-ui-app-nav] [data-part='link'] > span {
  display: block;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
```

```js
const nameCutLabels = () => {
  for (const link of document.querySelectorAll('.side [data-ui-app-nav] [data-part="link"]')) {
    const text = link.querySelector('span');
    if (text !== null && text.scrollWidth > text.clientWidth) link.title = text.textContent ?? '';
    else link.removeAttribute('title');
  }
};
void document.fonts.ready.then(nameCutLabels);
window.addEventListener('resize', nameCutLabels);
```

- The rule cuts the text and not the link, so nothing cuts the focus ring.
- The script waits for the fonts, because the width of a name changes with the font.
- Test in the browser at 1440 px: each item is 1 line, and a cut item has its `title`.

## The widths to look at

Look at each width in the light and in the dark mode: 10 looks in all.

| Width | What to look at |
|---|---|
| 1440 px | 3 columns. The left column starts at 277 px and the right at 307 px. Each item of a side column has 1 line |
| 1280 px | 3 columns still. Each head cell of a table has 1 line, and the cells of a row align on their first line |
| 800 px | 1 column with a top bar of 1 line: the part list button, the search and the mode. The right column does not show, and each part shows its PartMenu |
| 375 px | The top bar has 1 line and cuts no content. A command in a cell keeps its letters together. A diagram has readable text and scrolls in its own box |
| 320 px | The page does not scroll to the side. Each bar of a chart has its number, and no number covers another one |

Take a picture of the left column, of the commands table and of the top of the page. Put each one next to the same picture of the model site. If you do not have the model site, show the 3 pictures to the owner in the summary.

## The verdicts of the owner

The newest verdict wins. A verdict of 2026-12-29 replaces an older one on the same point.

| Words of the owner | On the page |
|---|---|
| "page title is missing, I expect there to have title like a little landing page then sections" | A PageTitle, 1 sentence and the start cards before part 1 |
| "Landing areas only" | The PageTitle with `tallMesh` is for the landing only |
| "main header must have numbers as well" | "1." in the title of a part, "1.1" in a section and in the Toc |
| "no need to add small explanation to under the header"; "remove the grey line under each part title" | A part has its number and its title, and nothing under them |
| "can you make sidebars with a bit bigger initially?" | The columns start at 277 px and 307 px, the values of the kit |
| "the sidebars list items should be one line" | 1 line for each item, with "…" and the full text in `title` |
| "side bars can change width and collapse"; "all toggle buttons must havetoggle state" | `sideControls`, and each button shows its state |
| "use pixelated progressbar" | The dotted ProgressBar in the foot of the left column |
| "add cmd + K search also" | The SearchDialog with its shortcut |
| "full width for any element" | Text and tables take the full column. Set no own width |
| "table headers must have always one line"; "align text in tables vertical, centered text in cells look not great" | The Table of the kit as it is, with no own CSS for cells |
| "pay a lot attention to the table component how it display the data" | Look at each table at 1440 and 375 px |
| "copy button must be in the code block"; "all invocable commanf must be able to be a code block able to copy" | A CopyButton around each block, an InlineCommand for each command |
| "sources in the list looks bad, use encyclopedia style with list" | The sources are a numbered list, not 1 paragraph |
| "as for colours use ui-component-kit colours"; "Do not duplicate components" | No own colour, no own size and no local copy of a kit part |
| "keep glass effect" | The top bar of a phone is the glass bar of the kit |
| "Ilive docs must have no duplicates"; "keep repository lean" | 1 home for each fact, and no download link for a data file |
| "Live docs must cover API and MCP docs on the site as well" | The table `[covers]` of the spec, and a sentence for each way that does not exist |
