type Box = { id: string; name: string; detail: string; holds: string; where: string; link: string; x: number; y: number };

export const boxes: readonly Box[] = [
  { id: 'skill', name: 'Skill', detail: 'SKILL.md', holds: 'The steps that the agent follows, and when the skill starts', where: 'plugins/<plugin>/skills', link: 'skills', x: 1, y: 89 },
  { id: 'references', name: 'References', detail: 'Markdown', holds: 'Dated rules, sources and examples that a step reads', where: 'plugins/<plugin>/skills/<skill>/references', link: 'start', x: 322, y: 1 },
  { id: 'code', name: 'Code', detail: 'python3 -m', holds: 'Commands that read files only and print facts', where: 'plugins/<plugin>/src', link: 'plugin-commands', x: 322, y: 177 },
  { id: 'facts', name: 'Facts', detail: 'npm package', holds: 'The props, slots and events of the installed version', where: 'node_modules/@odere-pro/<package>/dist/facts', link: 'what', x: 643, y: 177 },
  { id: 'evals', name: 'Eval cases', detail: 'prompt and graders', holds: 'Requests that test if a skill starts and does its job', where: 'plugins/<plugin>/evals', link: 'counts', x: 643, y: 1 },
];

export const caption = 'The parts of a plugin and how a skill uses them';

const WIDTH = 220;
const HEIGHT = 88;

const boxOf = ({ name, detail, x, y }: Box): string =>
  `<rect x="${x}" y="${y}" width="${WIDTH}" height="${HEIGHT}" rx="8"/>` +
  `<text x="${x + WIDTH / 2}" y="${y + 38}" data-name="">${name}</text>` +
  `<text x="${x + WIDTH / 2}" y="${y + 62}">${detail}</text>`;

const calls = [
  { path: 'M221 115L314 58', text: 'reads', x: 252, y: 72 },
  { path: 'M221 151L314 208', text: 'runs', x: 252, y: 204 },
  { path: 'M542 221H635', text: 'reads', x: 588, y: 211 },
  { path: 'M643 45H550', text: 'tests', x: 596, y: 35 },
];

const callOf = ({ path, text, x, y }: (typeof calls)[number]): string =>
  `<path d="${path}" marker-end="url(#diagram-arrow)"/>` + `<text x="${x}" y="${y}">${text}</text>`;

export const drawing =
  '<svg class="diagram" role="img" aria-labelledby="diagram-title" viewBox="0 0 864 266" width="864" height="266">' +
  '<title id="diagram-title">A skill reads its references and runs the code of its plugin. The code reads the facts of the installed package. The eval cases test the skill.</title>' +
  '<defs><marker id="diagram-arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0L8 4L0 8Z"/></marker></defs>' +
  `<g data-part="calls">${calls.map(callOf).join('')}</g>` +
  `<g data-part="boxes">${boxes.map(boxOf).join('')}</g></svg>`;
