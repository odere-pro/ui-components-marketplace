---
description: "Snippets, events, attachments, classes and texts with braces, for the skill svelte-build."
tags: [reference, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# How a page gives content and gets events

Bottom line: the build and the browser show no error for a wrong snippet, event or binding. The part drops it, so compare each one with the facts file.

| Need | Write | Wrong form, and what the user sees |
|---|---|---|
| Content in a named place | `{#snippet actions()}…{/snippet}` between the tags | `slot="actions"`: the content does not show |
| The main content | The content between the tags. It is the snippet `children` | Content in a component with no `children` in "Slots": it does not show |
| An event | `onconfirm={remove}`, with `on` and the exact name of the table "Events" | `on:confirm` or `onConfirm`: nothing occurs |
| An event with a capital in its name | `onsummaryToggle={open}`, with the same capital | `onsummarytoggle`: nothing occurs |
| Stop the reaction of a part | `event.preventDefault()` before the first `await` | After an `await`: the part has already closed |
| The value of a form part | `bind:value={name}`, if the facts file names that `bind:` for the prop. If it does not, `new FormData(form)`, or `event.target` in `oninput` | A `bind:` that the facts file does not name: the variable never changes |
| The root element of a part | `{@attach note}`. The function gets the element | `use:note`: Svelte does not allow it on a component |
| A class | `class="wide"`, `class={['wide', isOpen && 'open']}` or `class={{ open: isOpen }}` | A class of the page style: see "The style of a class" below |
| A text with a place, such as `{total}` | `count={'{shown} of {total}'}` | `count="{shown} of {total}"`: the page answers with error 500 |
| An icon from `@odere-pro/ui-components-kit-icons` | `{@html add16}` in the snippet | A text: the user sees the code of the icon |

A browser gave each result of the last column, with Svelte 5.63.0 and version 0.4.0 of the library.

## The style of a class

Svelte limits a `<style>` to the elements of its own file. A class that goes to a component is on an element of another file, so the style does not reach it. Put an element of the page around the part:

```svelte
<div class="place"><Button label="Save" class="wide" /></div>

<style>
  .place :global(.wide) {
    inline-size: 100%;
  }
</style>
```

- Use only a class of your own in `:global`. A `ui-` class can change in the next version.
- Look for a `--ui-` variable or a prop first.

## Which check finds what

| Fault | `audit` | `svelte-check` | `vite build` |
|---|---|---|---|
| A wrong value of a prop, such as `variant="primary"` | Yes | Yes | No |
| A prop that no component has | No | Yes | No |
| `on:confirm` or `onConfirm` | Yes | Yes | No |
| `slot="…"` on a child | Yes | Yes | A warning only |
| A snippet that the part does not have | Yes | Yes | No |
| A `bind:` that the part does not have | Yes | Yes | No |
| `"{total}"` in quotes, with no such variable | Yes | Yes | No |
| Content in a part with no `children` | No | No | No |
| An empty label that comes from data | No | No | Only for a page that the build renders |

So a green build proves little here. Run `audit` and `svelte-check`, and look at the page.
