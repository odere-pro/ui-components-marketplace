---
description: "How to make the live docs site in SvelteKit: the build, the sub-folder, the head, Markdown, code colours, search and documents."
tags: [reference, docs-kit]
timestamp: 2026-12-29T23:30:00Z
---

# Live docs in Svelte

Bottom line: SvelteKit with the static adapter writes the pages. It writes 1 start script into each page, and the `csp` setting puts the hash of that script into a policy. Use Svelte only when the repository has it or the request names it.

## Static build

1. Write `vite.config.js`. SvelteKit 3 takes its config in the plugin.
   ```js
   export default defineConfig({
     plugins: [sveltekit({
       adapter: adapter({ pages: 'build', assets: 'build', strict: true }),
       prerender: { crawl: false, entries: ['*'] },
     })],
   });
   ```
   Add the `csp` setting of [The policy](#the-policy) to the same call.
2. Write `src/routes/+layout.ts` with 2 lines: `export const prerender = true;` and `export const trailingSlash = 'always';`.
3. Add `"imports": { "#lib/*": "./src/lib/*" }` to `package.json`. SvelteKit 3 has no `$lib`.
4. Write the whole thread in `src/routes/+page.svelte`. It is the 1 scroll page.
5. Import `@odere-pro/ui-components-kit-css/theme.css` 1 time, in `src/routes/+layout.svelte`.
6. Read the props of each component in `node_modules/@odere-pro/ui-components-kit-svelte/dist/facts/<Component>.md`.
7. Run `vite build`, then `npx svelte-kit sync && npx svelte-check --fail-on-warnings` for the types. The pages are in `build/`.

## The policy

SvelteKit writes its start script into the `body` of each page, and no setting moves it to a file. The strict policy of [build-limits.md](build-limits.md) refuses that script, so the page does not start.

1. Add the `csp` setting to the plugin call in `vite.config.js`:
   ```js
   csp: {
     mode: 'hash',
     directives: {
       'default-src': ['self'],
       'style-src-attr': ['unsafe-hashes', 'sha256-S8qMpvofolR8Mpjy4kQvEm7m1q8clzU4dfDH0AmvZjo='],
     },
   },
   ```
2. Build the site. Each page then has a `meta` policy with `script-src 'self'` and the hash of its start script.
3. Run `check`. It computes the hash of each script in the page, and it compares the hash with the policy.
4. Open a page in a browser, and read the console. A message about the policy is a fault.

- A script in the page with no hash in the policy is `LD-33`. A site with no `csp` setting has that finding on each page.
- The line `style-src-attr` is for the route announcer of SvelteKit. The client script adds this `div` with a `style` attribute, so `check` does not see it.
- The hash of that line is for `@sveltejs/kit` 3.7.0. After an upgrade, the console message of the browser gives the new hash.
- Do not add `'unsafe-inline'`. It permits each script that an attacker puts into a page.
- The form is proven in 1 build on 2026-12-30: 8 pages with no `LD-33`, and no console message at 1440 px and at 375 px.

## Sub-folder

- The build writes relative addresses for its own files: `./_app/` on the home page and `../_app/` on a document page. The start script reads the sub-folder from the address of the page. Thus these files load in a sub-folder with no setting.
- Send each link and each `src` that you write through 1 helper, such as `withBase` of [framework-astro.md](framework-astro.md). The value of the sub-folder for it is not proven in a build.

## Scripts of the head

- `src/app.html` cannot import the text of a script. Serve each of the 2 scripts as a file from an endpoint, such as `src/routes/mode.js/+server.ts`:
  ```ts
  import { mode } from '@odere-pro/ui-components-kit-core';

  export const prerender = true;

  export const GET = () =>
    new Response(mode.prePaint, { headers: { 'Content-Type': 'text/javascript' } });
  ```
- Load the 2 files in the root layout. A Frame with `sideControls` needs the second script, with the text `sideColumns.prePaint`:
  ```svelte
  <svelte:head>
    {@html `<script src="${withBase(root, 'mode.js')}"></script>`}
    {@html `<script src="${withBase(root, 'side-columns.js')}"></script>`}
  </svelte:head>
  ```
- The kit example writes the text of the 2 scripts into the page. The strict Content Security Policy (CSP) of [build-limits.md](build-limits.md) refuses that form.
- Call `mode.bindModeSwitches(document, mode.browserEnv(window))` in `onMount` of the shell component.
- The `src/app.html` of the build has `<div style="display: contents">`. Do not copy the attribute. Put the rule in a CSS file.
- Write the `title` and the description in the `<svelte:head>` of each page. From `src/app.html`, they are equal on each page. Preload the text font in the `head`: see "Known limits".

## Markdown

```svelte
<script lang="ts">
  import { markdown } from '@odere-pro/ui-components-kit-core';
  import { parseMarkdown } from '@odere-pro/ui-components-kit-markdown';
  const { label, text } = $derived(documentOf(name));
  const tree = $derived(parseMarkdown(text));
  const texts = { ...markdown.fixtures.default.texts, headingLink: 'Link to {heading}' };
</script>
<Markdown id="document" {tree} {texts} part="1" />
```

- Load the text of a file with `import text from './sent-orders.md?raw';`. Svelte reads `{}` in a quoted attribute as code, so keep a text such as `'Link to {heading}'` in the script.
- The README of `parseMarkdown` names 2 options: 1 for a relative address, and 1 for 2 trees on 1 page.

## Colours of the code

- Put each word in a `span` with `data-code`, in a CopyButton. The kit has the colours, and the facts file `CopyButton.md` lists the 4 values.
  ```svelte
  <CopyButton {...copyTexts} language={code.language} description={code.description}>
    <pre><code
        >{#each code.pieces as [text, mark], i (i)}<span data-code={mark}>{text}</span>{/each}</code
      ></pre>
  </CopyButton>
  ```
- The server render writes each `span` into the page, so the browser adds no colour. For your own classes, put the colours in a CSS file, with `--ui-` variables only.

## Search index

- The build writes each result into the page, as data of the SearchDialog. No request goes out. Make the groups from the same data files as the page: parts and sections, commands, questions, rows, documents.
- Put the SearchDialog in the main snippet. Give each search Button `data-ui-search-open`, as the facts file `SearchDialog.md` says:
  ```svelte
  <Button label="Search the docs" class="live-docs-search-again" {...opener} />
  <SearchDialog id={searchId} {...searchFor(isHome)} />
  ```

## Document pages

1. Write 1 route for each document, such as `src/routes/sent-orders/+page.svelte`. The build writes `build/sent-orders/index.html`.
2. Draw the same Frame as the home page, with `sideControls` and `rightWideOnly`. Put these 4 components in it:
   ```svelte
   {#snippet nav()}<AppNav label="Documents" menuLabel="List of documents" items={documentLinks(name)} />{/snippet}
   <Breadcrumbs label="Path" items={[{ label: 'Store orders docs', href: homeHref }, { label }]} />
   <Markdown id="document" {tree} {texts} part="1" />
   {#snippet outline()}<Toc part="1" label={`Sections of ${label}`} items={tree.sections} />{/snippet}
   ```
3. End the page with a PageFoot. `nav` and `outline` are snippets of the wrapper `DocsSite.svelte` of the example.

## Known limits

- The proven versions are `svelte` 5.63.0, `@sveltejs/kit` 3.7.0, `@sveltejs/adapter-static` 4.0.2 and `vite` 8.4.4.
- `whileShown` is not an export of the Svelte package: its `exports` have only `.` and `./*.svelte`. The example copies the file `while-shown.ts`.
- The example has 6 numbered parts, its own part ids, and a PartEnd with previous and next links. Do not copy its thread.
- The links between its pages are Storybook addresses, from `documents.ts`. Write them again with the helper.
- Each built page of the kit example has 3 inline scripts and 1 `style` attribute. A site with the 2 endpoints and the `csp` setting has 1: the start script.
- Proven in 1 build on 2026-12-30: the 2 head scripts as files, and a policy that permits the start script.
- Not proven in a build: a setting for the sub-folder.
- Not proven in a build: 1 route with a parameter for all documents, a highlighter, and a search index as a file.
- The Markdown component gives `<pre><code class="language-bash">` with no `span`, thus that block has no colours.
- The preload of the text font is not proven in a build: no built page has the link. The built name has a hash, such as `_app/immutable/assets/Geist-Variable.DMWlAKXs.woff2`.
- The home page loads 12 scripts with 115.95 kilobytes (KB) compressed, by `build.log`. The check LD-34 permits 30 KB.
- The pages hold the server render only. An attribute that a script sets, such as `aria-current` of the scrollspy, is not in them.
