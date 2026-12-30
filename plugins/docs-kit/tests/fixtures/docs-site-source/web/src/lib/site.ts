import { markdown } from '@odere-pro/ui-components-kit-core';
import makefile from '../../../Makefile?raw';
import readmeText from '../../../README.md?raw';
import api from '../../../api/openapi.json';
import architectureText from '../../../docs/architecture.md?raw';
import asked from '../../../docs/questions.json';
import returnsText from '../../../docs/returns.md?raw';
import run from '../data/results.json';

export const name = 'Store orders';
export const lead = 'Store orders adds up each open order of a store.';
export const searchId = 'docs-search';

export const withBase = (path: string): string =>
  `${import.meta.env.BASE_URL.replace(/\/$/, '')}/${path.replace(/^\//, '')}`;

export const links = [
  { label: 'Code', href: 'https://github.com/example/store-orders' },
  { label: 'Owner', href: 'https://example.com/owner' },
];

export const copyTexts = {
  label: 'Copy',
  done: 'Copied',
  error: 'Select the text and copy it',
  errorLabel: 'Error',
};

export const markdownTexts = { ...markdown.fixtures.default.texts, headingLink: 'Link to {heading}' };

const body = (text: string): string => text.replace(/^---\n[\s\S]*?\n---\n+/, '');
const intro = (text: string): string =>
  body(text)
    .split(/\n{2,}/)
    .find((block) => !block.startsWith('#'))
    ?.trim() ?? '';

export const jobsText = intro(readmeText);
export const partsText = intro(architectureText);

export const commands = [...makefile.matchAll(/^([a-z]+):[^#\n]*## (.+)$/gm)]
  .map(([, target = '', task = '']) => ({ id: target, command: `make ${target}`, task }))
  .filter(({ id }) => id !== 'help');

export const runSteps = ['setup', 'start', 'orders'].map((id) => {
  const found = commands.find((one) => one.id === id);
  if (found === undefined) throw new Error(`no target ${id} in the Makefile`);
  return found;
});

export const endpoints = Object.entries(api.paths).flatMap(([path, methods]) =>
  Object.entries(methods).map(([method, { summary }]) => ({
    method: method.toUpperCase(),
    path,
    summary,
  })),
);

export const tiles = run.results.map(({ name: label, value, goal, verdict }) => ({
  name: label,
  value: String(value),
  detail: `Goal: ${String(goal)}`,
  verdict: { label: verdict, tone: 'pass' as const },
}));

export const questions = asked.questions.map((one, index) => ({
  ...one,
  id: `question-${one.id}`,
  number: `Q${String(index + 1)}`,
}));

export const documents = [
  { name: 'architecture', label: 'Architecture', text: body(architectureText) },
  { name: 'returns', label: 'Returns', text: body(returnsText) },
].map((one) => ({ ...one, href: withBase(`docs/${one.name}/`) }));

type Entry = { id: string; label: string; number: string };

const partOf = (number: string, id: string, title: string, sections: [string, string][]) => ({
  id,
  number,
  title,
  items: sections.map(
    ([entry, label], index): Entry => ({ id: entry, label, number: `${number}.${String(index + 1)}` }),
  ),
});

export const parts = [
  partOf('1', 'idea', 'Idea and results', [
    ['jobs', 'What the service does'],
    ['results', 'The results of the last run'],
  ]),
  partOf('2', 'how-it-works', 'How it works', [['run', 'Run it']]),
  partOf('3', 'architecture', 'Architecture', [['parts', 'The parts of the service']]),
  partOf('4', 'docs', 'Documentation', [
    ['commands', 'Commands'],
    ['endpoints', 'Endpoints'],
    ['documents', 'Documents'],
  ]),
  {
    id: 'faq',
    number: '5',
    title: 'FAQ',
    items: questions.map(({ id, question, number }): Entry => ({ id, label: question, number })),
  },
];

export const partLinks = parts.map(({ id, number, title }) => ({ id, number, label: title }));

export const part = (id: string) => {
  const found = parts.find((one) => one.id === id);
  if (found === undefined) throw new Error(`no part ${id} in the page`);
  return found;
};

export const cards = [
  {
    value: 'run',
    title: 'I want to run it',
    text: 'Install the service and print the open orders.',
    link: { href: '#how-it-works', label: 'Go to How it works' },
  },
  {
    value: 'numbers',
    title: 'I want the numbers',
    text: 'See each result of the last run.',
    link: { href: '#results', label: 'Go to The results of the last run' },
  },
];

export const searchFilters = [
  { value: '', label: 'All' },
  { value: 'part', label: 'Parts' },
  { value: 'command', label: 'Commands' },
  { value: 'endpoint', label: 'Endpoints' },
  { value: 'document', label: 'Documents' },
];

export const searchGroups = (page: string) => [
  {
    label: 'Parts',
    items: parts.flatMap(({ id, number, title, items }) => [
      { label: `${number} ${title}`, href: `${page}#${id}`, filter: 'part' },
      ...items.map((item) => ({
        label: `${item.number} ${item.label}`,
        href: `${page}#${item.id}`,
        context: title,
        filter: 'part',
      })),
    ]),
  },
  {
    label: 'Commands',
    items: commands.map(({ id, command, task }) => ({
      label: command,
      href: `${page}#command-${id}`,
      context: task,
      filter: 'command',
    })),
  },
  {
    label: 'Endpoints',
    items: endpoints.map(({ method, path, summary }) => ({
      label: `${method} ${path}`,
      href: `${page}#endpoints`,
      context: summary,
      filter: 'endpoint',
    })),
  },
  {
    label: 'Documents',
    items: documents.map(({ label, href }) => ({ label, href, filter: 'document' })),
  },
];

const commit = (process.env.GITHUB_SHA ?? 'local').slice(0, 7);

export const pageFoot = {
  name: `${name} docs`,
  version: {
    text: 'Built from commit {version} of {date}',
    label: commit,
    href: `${links[0]!.href}/commit/${commit}`,
    date: new Date().toISOString().slice(0, 10),
  },
  topLabel: 'Back to the top',
  topHref: '#main',
};
