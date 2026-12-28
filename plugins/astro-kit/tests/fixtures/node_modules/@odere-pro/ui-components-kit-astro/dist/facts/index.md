# The components of @odere-pro/ui-components-kit-astro

These files hold the facts of version 0.6.0. Read this index, pick the components, then read the file of each one before you write code.

## Rules for each component

- Each component takes the native HTML attributes of its root element, such as `id`, `class` and `data-*`.
- A component adds its own style and script. Import the theme 1 time, in the layout of the app: `import "@odere-pro/ui-components-kit-css/theme.css";`. The Frame and the DocLayout import it for you.
- A component holds no text of its own. Each text comes from a prop or a slot.
- The build stops with a message when a prop has a problem, such as an empty label.
- An event is a DOM `CustomEvent` that bubbles. Listen on the component or on `document`.

## Theme

The file `theme.md` lists each colour, size and motion variable and tells how to change them.

## Patterns: components that work together

| Pattern | What it is for | File |
| --- | --- | --- |
| Chat with an agent | The pattern for a chat with an agent: the messages, the field to write in, the working state and 1 change to decide on, with do and do not. | `patterns/agent-chat.md` |
| Agent task view | The pattern for an agent task view: TaskCard list and one ReviewPanel, with do and do not. | `patterns/agent-task-view.md` |
| App screen | The pattern for a screen of an app: navigation at the side, 1 page title, the figures, then the work, with do and do not. | `patterns/app-screen.md` |
| Document page | The pattern for a document page: a DocLayout with navigation and outline, with do and do not. | `patterns/document-page.md` |
| Filter a table | The pattern to filter a table: a FilterBar above a DataTable, or above a Table with a control in each row, with do and do not. | `patterns/filter-a-table.md` |

## Layouts

| Component | What it is for | File |
| --- | --- | --- |
| DocLayout | The layout of a document, a guide or a settings page: navigation on the left, the title and the text, and an optional outline on the right. | `DocLayout.md` |
| Frame | The outer layout of an app screen: navigation on the left or at the top, the content in the middle, and an optional column on the right. | `Frame.md` |
| Part | A major unit of a long document, with a small label, a title and an opening sentence. | `Part.md` |
| Section | A topic inside a Part of a document, with a title that a link can go to. | `Section.md` |

## Components

| Component | What it is for | File |
| --- | --- | --- |
| AgentAura | A line and a soft light around a control while an agent works on it. | `AgentAura.md` |
| AgentLabel | The name of an agent with the bot icon and the word Agent, to show which agent does the work. | `AgentLabel.md` |
| AgentLine | A quiet line at the top of a card of an agent: the word Agent, the state in words and the run time. | `AgentLine.md` |
| AgentState | The state of an agent in words with a colour mark: working, waiting for input, error or done. | `AgentState.md` |
| AppNav | The links between the pages of an app: a list in the side column or 1 line in a top bar, and a menu button on a phone. | `AppNav.md` |
| Autocomplete | A text field with suggestions that filter while the user types, for a list that is too long to read. | `Autocomplete.md` |
| Badge | A short word with a colour mark that tells the result of a row or an item: pass, fail, review, draft. | `Badge.md` |
| BarChart | A bar for each step or day, with 1 marked bar that has the number: the peak, or the measured value against a target. | `BarChart.md` |
| BulletChart | A row for each measure, with a bar for the value now and a dashed line for its own target. | `BulletChart.md` |
| Button | A control that starts an action on the page: save, delete, run, open a dialog. | `Button.md` |
| ButtonGroup | A named row of Buttons that belong together: the actions of 1 item, or Buttons that are on or off. | `ButtonGroup.md` |
| Callout | A note, a tip or a warning in a text that the reader must not miss. | `Callout.md` |
| Card | A block that keeps the parts of one item together: a label, a title, a text, more content and its buttons. | `Card.md` |
| ChangePreview | A change that an agent plans, shown as a diff with Apply and Discard before anything happens. | `ChangePreview.md` |
| ChatBubble | A message of the user in a chat, with a fill that shows which words are their own. | `ChatBubble.md` |
| Checkbox | A box that turns one option of a form on or off, or picks many options of a group. | `Checkbox.md` |
| CheckboxGroup | A question with a short list of answers in a form, where the user picks as many as needed. | `CheckboxGroup.md` |
| Composer | The field under a chat where the user writes to an agent, sends the text and stops the agent. | `Composer.md` |
| CopyButton | A button above a code block that copies its text and tells the user the result. | `CopyButton.md` |
| DataTable | A table that a CSV text fills at build time, with a badge or an agent state for known cell texts, and rows that a FilterBar can filter. | `DataTable.md` |
| Dialog | A question or a short form over the page, that the user must answer before the work goes on. | `Dialog.md` |
| Divider | A thin line between 2 topics of a text that have no heading between them. | `Divider.md` |
| EmptyState | A block that takes the place of an empty list or view: it tells why there is no data, and one button starts the next step. | `EmptyState.md` |
| ErrorNote | An error in the place where it happened: what went wrong, what the user can do, and an optional button to try again. | `ErrorNote.md` |
| ErrorSummary | The errors of a form in one block at its top, with a link to each field. | `ErrorSummary.md` |
| Field | A form field for a short text, a number, a day or a time, with its label, help text and error message. | `Field.md` |
| Figure | A picture, a drawing or a chart in a page, with a caption under it. | `Figure.md` |
| FileField | A form field where the user chooses 1 or more files, on the native file input of the browser. | `FileField.md` |
| FilterBar | A row of chips that shows only the rows of a table or the cards of a list with 1 value, and tells how many show. It can also search by name. | `FilterBar.md` |
| InlineDiff | The changed parts of 1 file, where the user accepts or rejects each part and can undo each decision. | `InlineDiff.md` |
| Kicker | A very short label above a heading that tells where the part sits, such as its number or its group. | `Kicker.md` |
| Lead | One larger sentence under a heading that tells the reader the point of the page or the part. | `Lead.md` |
| Legend | The names of the colours and lines of a chart that you draw yourself. | `Legend.md` |
| LineChart | A line for 1 value over time, with the number of today at its end. | `LineChart.md` |
| Link | A text that takes the user to another page, another site or another place on the page. | `Link.md` |
| List | The items of a text: with bullets, with numbers, or with the box of a task. | `List.md` |
| Markdown | The full text of a Markdown file, drawn with the parts of the library: tables, code, callouts, tasks and footnotes. | `Markdown.md` |
| Menu | A button that opens a short list of actions, for the actions that have no place of their own on the page. | `Menu.md` |
| ModeSwitch | A button that changes the page between the dark mode and the light mode, and keeps the choice for the next visit. | `ModeSwitch.md` |
| MultiSelect | A form field for several choices in a small space: a button with a summary that opens a panel of check boxes. | `MultiSelect.md` |
| Option | A radio button with its label: 1 choice of a group that the page draws. | `Option.md` |
| OptionGroup | A question with a short list of answers in a form, where the user picks 1. | `OptionGroup.md` |
| PageTitle | The large title of an app screen, with 1 opening sentence, on a soft ink background. | `PageTitle.md` |
| PartNav | A numbered list of links to the parts of a long page, that marks the part in view. | `PartNav.md` |
| Popover | A button that opens a small panel with any content, while the page behind it stays in use. | `Popover.md` |
| ProgressBar | A bar that shows how much of a task is done, or how much of a long page the reader has read. | `ProgressBar.md` |
| ProgressLog | A list of the steps of an agent, where the user opens a step to see its tool call. | `ProgressLog.md` |
| ProvenanceBadge | A small mark that says which agent wrote the text under it, such as Written by agent-2. | `ProvenanceBadge.md` |
| Quote | The words of another text or another person, with a line at their start. | `Quote.md` |
| ReviewPanel | The review of 1 task of an agent: the changed files, the changes of the file in view, and a commit button. | `ReviewPanel.md` |
| SearchDialog | A search window over the page that a key shortcut or a button opens, with results in groups. | `SearchDialog.md` |
| Select | A form field with 1 choice out of many, on the native select of the browser. | `Select.md` |
| Slider | A form field for a value on a scale, on the native range input of the browser, with the value next to the label. | `Slider.md` |
| StatTiles | A row of 2 to 6 main numbers, each with a name and a short text that explains it. | `StatTiles.md` |
| Table | A short table whose cells you write in the page, with a caption and number columns. | `Table.md` |
| TaskCard | A card for 1 task of an agent: its state, age, branch and diff size, with a button that opens the review. | `TaskCard.md` |
| TextArea | A form field for a text of more than 1 line, on the native textarea of the browser. | `TextArea.md` |
| Toast | A short message at the edge of the page that says an action is done, with a button to undo it. | `Toast.md` |
| Toc | A list of links to the sections of 1 part of a document, that marks the section in view. | `Toc.md` |
| ToolCallCard | One tool call of an agent with its state, its input and its output. | `ToolCallCard.md` |
| Tooltip | A short text hint for one control, on hover and on keyboard focus. | `Tooltip.md` |
| VisuallyHidden | Words that only a screen reader reads, for a meaning that the page shows in another way. | `VisuallyHidden.md` |
| WorkSummary | One line that sums up the work of an agent: run time, files read, files changed and commands. It opens the log. | `WorkSummary.md` |
