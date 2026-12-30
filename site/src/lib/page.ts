import type { SearchDialogProps } from '@odere-pro/ui-components-kit-core';
import { withBase } from './base';
import { commandId, decisions, makeTargets, pluginCommands, skills } from './data';
import { commit, commitDate } from './version';

export const siteName = 'ui-components-marketplace';
export const lead =
  'A Claude Code marketplace of plugins that teach an agent to design, build, test and document user interfaces.';
export const repository = 'https://github.com/odere-pro/ui-components-marketplace';

export const links = [
  { label: 'LinkedIn', href: 'https://www.linkedin.com/in/oleksander-derechei/' },
  { label: 'Blog', href: 'https://medium.com/@odere.pub' },
  { label: 'Code', href: repository },
  { label: 'Components', href: 'https://github.com/odere-pro/ui-components-kit' },
];

type Entry = { id: string; title: string };
export type DocsPart = { id: string; number: string; title: string; sections: Entry[] };

export const parts: DocsPart[] = [
  {
    id: 'idea',
    number: '1',
    title: 'Idea and results',
    sections: [
      { id: 'what', title: 'What the plugins do for an agent' },
      { id: 'counts', title: 'The marketplace in numbers' },
    ],
  },
  {
    id: 'how-it-works',
    number: '2',
    title: 'How it works',
    sections: [
      { id: 'install', title: 'Add the marketplace and install a plugin' },
      { id: 'start', title: 'Start a skill with a request' },
    ],
  },
  {
    id: 'architecture',
    number: '3',
    title: 'Architecture',
    sections: [
      { id: 'parts', title: 'The parts of a plugin' },
      { id: 'decisions', title: 'The decisions' },
    ],
  },
  {
    id: 'docs',
    number: '4',
    title: 'Documentation',
    sections: [
      { id: 'skills', title: 'The plugins and their skills' },
      { id: 'plugin-commands', title: 'The commands of the plugins' },
      { id: 'make-targets', title: 'The commands of the repository' },
      { id: 'api-and-mcp', title: 'API and MCP' },
      { id: 'documents', title: 'Documents' },
    ],
  },
];

export const part = (id: string): DocsPart => {
  const found = parts.find((one) => one.id === id);
  if (found === undefined) throw new Error(`no part ${id} in the page`);
  return found;
};

export const section = (partId: string, id: string) => {
  const owner = part(partId);
  const index = owner.sections.findIndex((one) => one.id === id);
  if (index < 0) throw new Error(`no section ${id} in the part ${partId}`);
  const title = owner.sections[index]!.title;
  return { id, title, level: 3, number: `${owner.number}.${String(index + 1)}`, linkLabel: `Link to ${title}` };
};

export const entries = (one: DocsPart) =>
  one.sections.map(({ id, title }, index) => ({ id, label: title, number: `${one.number}.${String(index + 1)}` }));

export const partLinks = parts.map(({ id, number, title }) => ({ id, number, label: title }));

export const readers = [
  {
    value: 'install',
    title: 'I want to install a plugin',
    text: 'Add the marketplace and install the plugin for your framework.',
    link: { href: '#how-it-works', label: 'Go to part 2' },
  },
  {
    value: 'skills',
    title: 'I want to find a skill',
    text: 'See each plugin, each skill and what it does.',
    link: { href: '#skills', label: 'Go to the skills' },
  },
  {
    value: 'repository',
    title: 'I work on this repository',
    text: 'Find each make target and the rules of the gate.',
    link: { href: '#make-targets', label: 'Go to the make targets' },
  },
  {
    value: 'decisions',
    title: 'I want the decisions',
    text: 'Read why the plugins are split as they are.',
    link: { href: '#decisions', label: 'Go to the decisions' },
  },
];

export const homeHref = withBase('/');
export const documentHref = (slug: string): string => withBase(`docs/${slug}/`);

const groupsFrom = (page: string): SearchDialogProps['groups'] => [
  {
    label: 'Parts',
    items: parts.flatMap(({ id, number, title, sections }) => [
      { label: `${number}. ${title}`, href: `${page}#${id}`, filter: 'part' },
      ...sections.map((one, index) => ({
        label: `${number}.${String(index + 1)} ${one.title}`,
        href: `${page}#${one.id}`,
        context: title,
        filter: 'part',
      })),
    ]),
  },
  {
    label: 'Skills',
    items: skills.map(({ name, plugin, id }) => ({
      label: name,
      href: `${page}#${id}`,
      context: plugin,
      filter: 'skill',
    })),
  },
  {
    label: 'Commands',
    items: [...pluginCommands, ...makeTargets].map((one) => ({
      label: one.command,
      href: `${page}#${commandId(one)}`,
      context: one.group,
      filter: 'command',
    })),
  },
  {
    label: 'Documents',
    items: decisions.map(({ slug, title }) => ({ label: title, href: documentHref(slug), filter: 'document' })),
  },
];

export const searchId = 'docs-search';

export const searchFor = (isHome: boolean): SearchDialogProps => ({
  label: 'Search the docs',
  fieldLabel: 'Search parts, skills, commands and documents',
  closeLabel: 'Close the search',
  resultsLabel: 'Results',
  count: 'Results: {shown}',
  emptyText: 'Nothing matches. Try the name of a skill or a command.',
  controlKey: 'Ctrl',
  filtersLabel: 'Type of result',
  filters: [
    { value: '', label: 'All' },
    { value: 'part', label: 'Parts' },
    { value: 'skill', label: 'Skills' },
    { value: 'command', label: 'Commands' },
    { value: 'document', label: 'Documents' },
  ],
  groups: groupsFrom(isHome ? '' : homeHref),
  omitButton: true,
  markFirst: true,
});

export const pageFoot = {
  name: `${siteName} docs`,
  version: {
    text: 'Built from commit {version} of {date}',
    label: commit,
    href: `${repository}/commit/${commit}`,
    date: commitDate,
  },
  topLabel: 'Back to top',
  topHref: '#main',
};

export const copyTexts = { label: 'Copy', done: 'Copied', error: 'Select the text', errorLabel: 'Error' };
