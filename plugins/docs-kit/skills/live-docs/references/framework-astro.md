---
description: "How to make the live docs site in Astro: the build, the sub-folder, the head, Markdown, code colours, search and documents."
tags: [reference, docs-kit]
timestamp: 2026-12-29T23:30:00Z
---

# Live docs in Astro

Bottom line: Astro is the default framework. The snippets come from 2 sites with the 1.0.0 packages: the kit example "Live docs" and a site with the strict policy.

## Static build

1. Write `astro.config.mjs`. [build-limits.md](build-limits.md) gives the reason for the last 2 settings.
   ```js
   export default defineConfig({
     site: 'https://example.github.io', base: '/store-orders',
     output: 'static', trailingSlash: 'always',
     build: { inlineStylesheets: 'never' },
     vite: { build: { assetsInlineLimit: 0 } },
   });
   ```
2. Write the whole thread in `src/pages/index.astro`. It is the 1 scroll page.
3. Import `@odere-pro/ui-components-kit-css/theme.css` 1 time, in the layout of the app.
4. Read the props of each component in `node_modules/@odere-pro/ui-components-kit-astro/dist/facts/<Component>.md`.
5. Run `astro build`. The pages are in `dist/`, and each component adds its script as a file of `dist/_astro/`.
6. Add `.astro/`, `dist/` and `node_modules/` to `.gitignore`. Astro writes its types to `.astro/` at each build.

## Sub-folder

- With no `base`, each address of the kit example starts with `/_astro/`. Such an address fails in a sub-folder.
- Send each link and each `src` that you write through 1 helper:
  ```ts
  const OUTSIDE = /^([a-z][a-z0-9+.-]*:|#)/i;
  export function withBase(base: string, path: string): string {
    if (OUTSIDE.test(path)) return path;
    return `${base.replace(/\/+$/, '')}/${path.replace(/^\/+/, '')}`;
  }
  ```
- Call it with the value of Astro: `withBase(import.meta.env.BASE_URL, 'favicon.svg')`. It does not change `#docs` or a link to another site.

## Scripts of the head

- The kit example writes `<script is:inline set:html={mode.prePaint} />` in the `head`. A strict Content Security Policy (CSP) refuses this form.
- Load each script as a file, through the helper. Put the policy of [build-limits.md](build-limits.md) first after the charset:
  ```astro
  <meta charset="utf-8" />
  <meta http-equiv="Content-Security-Policy" content={CSP} />
  <script is:inline src={withBase(import.meta.env.BASE_URL, 'theme-init.js')}></script>
  ```
- The site with the strict policy serves 2 files from endpoints: `src/pages/mode.js.ts` and `src/pages/columns.js.ts`. [build-limits.md](build-limits.md) has the endpoint.
- The first file has `mode.prePaint`. The second has `sideColumns.prePaint`, because the Frame has `sideControls`.
- Write no `style` attribute, and give the `html` element no `data-mode`.
- Preload the text font. The site with the strict policy imports the file of the CSS package with `?url`:
  ```astro
  ---
  import textFont from '../../node_modules/@odere-pro/ui-components-kit-css/fonts/geist/Geist-Variable.woff2?url';
  ---
  <link rel="preload" href={textFont} as="font" type="font/woff2" crossorigin />
  ```
- The path goes through `node_modules`, because the `exports` of the CSS package do not name the folder `fonts`. This is a kit gap.

## Markdown

```astro
---
import { markdown } from '@odere-pro/ui-components-kit-core';
import { parseMarkdown } from '@odere-pro/ui-components-kit-markdown';
import text from './sent-orders.md?raw';
const tree = parseMarkdown(text);
const texts = { ...markdown.fixtures.default.texts, headingLink: 'Link to {heading}' };
---
<Markdown id="document" tree={tree} texts={texts} part="1" />
```

- The Markdown component writes no HTML of the text. The README of `parseMarkdown` names 2 options: 1 for a relative address, and 1 for 2 trees on 1 page.

## Colours of the code

- For code that the page writes: put each word in a `span` with `data-code`, in a CopyButton. The kit has the colours, and the facts file `CopyButton.md` lists the 4 values.
  ```astro
  <CopyButton {...copyTexts} language={language} description={description}
    ><pre><code>{pieces.map(([text, mark]) => <span data-code={mark}>{text}</span>)}</code></pre></CopyButton
  >
  ```
- For a highlighter: the site with the strict policy calls `createShikiHighlighter({ theme: 'css-variables' })` of `@astrojs/markdown-remark/shiki`. It changes each token to a class, and it stops the build when the text of a block differs.
- Put the colours in a CSS file, with `--ui-` variables only: `.code-command { color: var(--ui-color-seal); }`.

## Search index

- The 2 sites write each result into the page at the build, as data of the SearchDialog. No request goes out.
- Make the groups from the same data files as the page: parts and sections, commands, questions, rows, documents.
  ```ts
  { label: 'Commands', items: commands.map(({ command, task }) => ({
    label: command, href: `${page}#${rowId(command)}`, context: task, filter: 'command' })) },
  ```
- On a document page, `page` is the address of the home page. Send it through the helper.
- Put the SearchDialog in the main column. The facts file `SearchDialog.md` says how a Button of the page opens it.

## Document pages

1. Write 1 page file for each document, such as `src/pages/sent-orders.astro`, with its own `title` and description. The build writes `dist/sent-orders/index.html`.
2. Draw the same Frame as the home page, with `sideControls` and `rightWideOnly`. Put these 4 components in it:
   ```astro
   <AppNav slot="nav" label="Documents" menuLabel="List of documents" items={documentLinks(name)} />
   <Breadcrumbs label="Path" items={[{ label: 'Store orders docs', href: homeHref }, { label }]} />
   <Markdown id="document" tree={tree} texts={texts} part="1" />
   <Toc slot="right" part="1" label={`Sections of ${label}`} items={tree.sections} />
   ```
3. End the page with a PageFoot. `nav` is a slot of the wrapper `DocsSite.astro` of the example, in the left column.
4. For many documents, write 1 file with `getStaticPaths`. The site with the strict policy has `src/pages/docs/[...slug].astro`.

## Known limits

- The example has 6 numbered parts, its own part ids, and a PartEnd with previous and next links. Do not copy its thread.
- The links between its pages are Storybook addresses, from `documents.ts`. Write them again with the helper.
- Astro 7.5.2 built the kit example with no warning. Its 2 head scripts are the only inline code of the built pages.
- `bindOnPages` of `src/page-binds.ts` is in the package, but not in its `exports`. An app cannot import it.
- The Markdown component gives `<pre><code class="language-bash">` with no `span`. A highlighter for it is not proven in a build: the site with the strict policy draws its own tree of the text.
- The site with the strict policy also writes the index to a file, from the endpoint `src/pages/search.json.ts`. Its build on 2026-12-29 has `search.json`.
- The facts file `SearchDialog.md` gives the form for results that come later. Read it before you load the file.
- The same build has the 2 head scripts as files and the preload of the text font. The built name of the font has a hash.
