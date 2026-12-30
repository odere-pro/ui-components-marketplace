---
description: "How to make the live docs site in React with Vite: the build, the sub-folder, the head, Markdown, code colours, search and documents."
tags: [reference, docs-kit]
timestamp: 2026-12-29T23:30:00Z
---

# Live docs in React

Bottom line: a script of the site renders each page on the server and writes it as a file. Use React only when the repository has it or the request names it.

## Static build

1. Write `vite.config.js`:
   ```js
   export default defineConfig({
     base: './', plugins: [react()],
     build: { minify: process.env.NODE_ENV === 'production' },
     ssr: { noExternal: [/^@odere-pro\//] },
   });
   ```
2. Write `build.js`. It builds the client, builds `src/server.tsx`, then loads the server bundle:
   ```js
   await build({ build: { outDir: site } });
   await build({ build: { outDir: `${site}/server`, ssr: 'src/server.tsx' } });
   const { pages, render, headScripts } = await import(new URL(`${site}/server/server.js`, import.meta.url));
   ```
3. In `render`, call `renderToReadableStream` of `react-dom/server` for each page of `src/site.tsx`. Wait for `allReady`.
4. Put the text in the template `index.html`, at `<!--page-->`. Stop the build when the render fails or writes to `console.error`.
   Give `replace` a function: `.replace('<!--page-->', () => body)`. A string reads `$$` and `$&` as patterns. A `$` of the page text then changes, and the hydration fails.
5. Write the whole thread in the home page, the path `/` of `src/site.tsx`. It is the 1 scroll page.
6. Import `@odere-pro/ui-components-kit-css/theme.css` 1 time, in `src/client.tsx`. That file calls `hydrateRoot`.
7. Read the props of each component in `node_modules/@odere-pro/ui-components-kit-react/dist/facts/<Component>.md`.
8. Run `NODE_ENV=production node build.js`, then `npx tsc --noEmit` for the types. `dist/server/` is not a part of the site.

## Sub-folder

- `base: './'` makes each asset address relative. `build.js` adds `../` for each folder of the page path:
  ```js
  const up = '../'.repeat(page.path.split('/').filter(Boolean).length) || './';
  const text = template.replaceAll('"./assets/', `"${up}assets/`);
  ```
- The home page then has `./assets/`, and `documents/sent-orders/` has `../../assets/`. The files load in a sub-folder with no setting. The client finds its page from the end of the address, with `pageAt(location.pathname)`.
- Send each link and each `src` that you write through 1 helper, such as `withBase` of [framework-astro.md](framework-astro.md). The value of the sub-folder for it is not proven in a build.

## Scripts of the head

- `src/server.tsx` exports the text of the 2 scripts, each with a file name. A Frame with `sideControls` needs the second script:
  ```ts
  export const headScripts = [
    { file: 'mode.js', text: mode.prePaint },
    { file: 'side-columns.js', text: sideColumns.prePaint },
  ];
  ```
- `build.js` writes each one as a file of the site. It writes a `<script src>` for each at `<!--head-scripts-->` of the template, with the `up` of the page:
  ```js
  for (const { file, text } of headScripts) writeFileSync(`${site}${file}`, `${text}\n`);
  const scripts = headScripts.map(({ file }) => `<script src="${up}${file}"></script>`).join('\n');
  ```
- The kit example writes the 2 scripts as plain `<script>` elements with their text. The strict Content Security Policy (CSP) of [build-limits.md](build-limits.md) refuses that form.
- The form with `dangerouslySetInnerHTML` of the facts is for an app where React draws the `html` element.
- Call `mode.bindModeSwitches(document, mode.browserEnv(window))` in a `useEffect` of the app. A call before the hydration ends does not hold: React draws the button again.
- The template has `<div id="root" style="display: contents">`. Do not copy the attribute. Put the rule in a CSS file. Preload the text font in the `head`: see "Known limits".

## Markdown

```tsx
const texts = { ...markdown.fixtures.default.texts, headingLink: 'Link to {heading}' };
export default function DocumentPage({ name }: Props) {
  const { label, text } = documentOf(name);
  const tree = parseMarkdown(text);
  return <Markdown id="document" tree={tree} texts={texts} part="1" />;
}
```

- `markdown` comes from the core package, and `parseMarkdown` from `@odere-pro/ui-components-kit-markdown`. Load the text of a file with `import text from './sent-orders.md?raw';`. The `tsconfig.json` has `"types": ["vite/client"]`.
- The README of `parseMarkdown` names 2 options: 1 for a relative address, and 1 for 2 trees on 1 page.

## Colours of the code

- Put each word in a `span` with `data-code`, in a CopyButton. The kit has the colours, and the facts file `CopyButton.md` lists the 4 values.
  ```tsx
  <CopyButton {...copyTexts} language={language} description={description}>
    <pre><code>{pieces.map(([text, mark], i) => (
      <span key={`${String(i)}-${text}`} data-code={mark}>{text}</span>
    ))}</code></pre>
  </CopyButton>
  ```
- The server render writes each `span` into the page, so the browser adds no colour. For your own classes, put the colours in a CSS file, with `--ui-` variables only.

## Search index

- The build writes each result into the page, as data of the SearchDialog. No request goes out. Make the groups from the same data files as the page: parts and sections, commands, questions, rows, documents.
- Put the SearchDialog in the main content. Give each search Button `data-ui-search-open`, as the facts file `SearchDialog.md` says:
  ```tsx
  <Button label="Search the docs" className="live-docs-search-again" {...opener} />
  <SearchDialog id={searchId} {...searchFor(isHome)} />
  ```

## Document pages

1. Add 1 entry for each document to the list of pages in `src/site.tsx`:
   ```tsx
   const documentPage = (name: DocumentName, description: string): Page => ({
     path: `/documents/${name}/`, title: `${documentOf(name).label} - ${SITE}`, description, document: name,
   });
   ```
2. `build.js` writes `dist/documents/sent-orders/index.html`, with the `title` and the description of the entry.
3. Draw the same Frame as the home page, with `sideControls` and `rightWideOnly`. Put an AppNav of the documents, the Breadcrumbs, the Markdown and a Toc in it. End with a PageFoot.

## Known limits

- The proven versions are `react` and `react-dom` 19.3.1, `vite` 8.4.4 and `@vitejs/plugin-react` 6.4.0.
- `useRoot` and `useShown` are not exports of the React package: its `exports` have only `.`, `./Icon` and `./<Component>`. The build takes them from the file path `node_modules/@odere-pro/ui-components-kit-react/dist/use-root.js`.
- The example has 6 numbered parts, its own part ids, and a PartEnd with previous and next links. Do not copy its thread.
- The links between its pages are Storybook addresses, from `documents.ts`. Write them again with the helper.
- A browser opened the pages of 1 site on 2026-12-30. The hydration of `src/client.tsx` works, and so do the columns, the mode, the search and the copy.
- Each built page of the kit example has 2 inline scripts and 1 `style` attribute. That site has none, with the 2 head scripts as files.
- That site has no policy in its pages. A server that sent `default-src 'self'` as a header showed no refused file on 2 pages.
- The client script has 168985 bytes after `gzip`, and Vite gives a warning for its size. The check LD-34 permits 30 kilobytes (KB).
- Not proven in a build: the value of the sub-folder in a link, a highlighter, and a search index as a file.
- The Markdown component gives `<pre><code class="language-bash">` with no `span`, thus that block has no colours.
- The preload of the text font is not proven in a build: no built page has the link. The built name has a hash, such as `assets/Geist-Variable-DMWlAKXs.woff2`.
