---
description: "The limits of the build of a docs site: the policy, the font, the sub-folder, the code colours, the size and the search index."
tags: [reference, docs-kit]
timestamp: 2026-12-29T18:00:00Z
---

# Build limits

Bottom line: the result is static files that load nothing from another host, with no script and no style in the page itself. `check` proves most of it.

The examples are for Astro, the default. [framework-svelte.md](framework-svelte.md) and [framework-react.md](framework-react.md) say what differs, and what no build proves there.

## The policy

A strict Content Security Policy (CSP) allows only files of the site: `default-src 'self'`. Set it from the first day, because it is hard to add later.

1. Set `build: { inlineStylesheets: 'never' }` and `vite: { build: { assetsInlineLimit: 0 } }` in the Astro config. Without them, Astro writes small styles and scripts into the page.
2. Serve each script of the `head` as a file. Write an endpoint with the text of the installed package, so the text cannot become old:

   ```ts
   import { mode } from '@odere-pro/ui-components-kit-core';

   export const GET = () =>
     new Response(mode.prePaint, { headers: { 'Content-Type': 'text/javascript' } });
   ```

3. Save it as `src/pages/mode.js.ts`, and load it in the `head` with `is:inline` and a `src`. Give it no `defer` and no `type="module"`: it must run before the first paint.
4. Do the same for each other script that a heading "Needs" wants in the `head`, such as the script of the side columns.
5. Write no `style` attribute and no `onclick`. Change a `--ui-` variable in a CSS file.
6. Take fonts, pictures and scripts from the site. The page sends no measure of use.

The command `facts` of the library plugin finds a script of the mode in such an endpoint and in `public`.

- A script in the page passes only when a `meta` policy before it holds the hash of its text. `check` computes that hash.
- SvelteKit needs this form for its start script: see [framework-svelte.md](framework-svelte.md#the-policy).
- `check` reads the built files only. It does not see a `style` attribute that a script adds in the browser, so read the browser console too.

## The text font

- Preload the text font of the site in the `head`, with a `link` that has `rel="preload"`, `as="font"` and `crossorigin`.
- With no preload, the text shows in another font first. A reload then has a small layout shift.
- Take the address of the font file from the build, because its name has a hash. [framework-astro.md](framework-astro.md) has a form that a build proves.
- `check` does not find a missing preload. Look at a reload in the browser.

## The sub-folder

- GitHub Pages serves a project in a sub-folder. Set `base` in the Astro config, such as `/store-orders`.
- Write each link and each `src` with `import.meta.env.BASE_URL`. Astro does not change a link that you write by hand.
- Give the same value to `check` with `--base`.

## The colours of the code

- Colour each code block at the build, not in the browser.
- A highlighter that writes a `style` attribute on each word breaks the policy. Use its form with classes, and put the colours in a CSS file.
- The facts of the Markdown and the CopyButton say which markup they read.
- Run the highlighter 1 time for each language before the first page. A highlighter with a time limit can leave the first block with no colour and give no error.

## The size

- The scripts of 1 page have 30 kilobytes (KB) or less, compressed. `check` adds the scripts of the page and their static imports.
- The limit is for Astro. For a spec with `svelte` or `react`, `check` prints the size as a note and not as a finding.
- If a page has more, look for a package that only 1 part needs. Load it with `import()` when the reader opens that part.

## The search index

1. Make the index from the same data files as the pages, in an endpoint such as `src/pages/search.json.ts`.
2. Put the parts, the sections, the commands, the questions, the rows and the documents in it. Each entry has a kind, a title, a place and an address.
3. Load it from the site when the search opens. No request goes to another host.
4. If the facts of the search component have a form for results of a server, use that form for the file.
5. If a filter hides the row of a result, set the filter back and show the row.
