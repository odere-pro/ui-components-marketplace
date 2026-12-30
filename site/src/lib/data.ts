import commandsFile from '../data/commands.json';
import documentsFile from '../data/documents.json';
import pluginsFile from '../data/plugins.json';
import resultsFile from '../data/results.json';

type Shape = Record<string, 'string' | 'number' | 'boolean' | 'array'>;

function strict<T>(file: string, rows: unknown, shape: Shape): T[] {
  if (!Array.isArray(rows) || rows.length === 0) throw new Error(`${file}: no rows. Run make site-facts`);
  for (const row of rows) {
    const keys = Object.keys(row as object).sort();
    const wanted = Object.keys(shape).sort();
    if (keys.join() !== wanted.join()) throw new Error(`${file}: keys ${keys.join()} are not ${wanted.join()}`);
    for (const [key, kind] of Object.entries(shape)) {
      const value = (row as Record<string, unknown>)[key];
      const ok = kind === 'array' ? Array.isArray(value) : typeof value === kind;
      if (!ok) throw new Error(`${file}: the key ${key} is not a ${kind}`);
    }
  }
  return rows as T[];
}

export type Skill = { name: string; description: string };
export type Plugin = {
  name: string;
  version: string;
  description: string;
  dependencies: string[];
  skills: Skill[];
  evals: number;
};
export type Option = { flag: string; help: string; required: boolean };
export type Command = { command: string; name: string; group: string; task: string; options?: Option[] };
export type Decision = { slug: string; title: string; description: string; status: string; text: string };
export type Result = { name: string; value: number; source: string };

export const plugins = strict<Plugin>('plugins.json', pluginsFile, {
  name: 'string',
  version: 'string',
  description: 'string',
  dependencies: 'array',
  skills: 'array',
  evals: 'number',
});

export const pluginCommands = strict<Command>('commands.json plugin', commandsFile.plugin, {
  command: 'string',
  name: 'string',
  group: 'string',
  task: 'string',
  options: 'array',
});

export const makeTargets = strict<Command>('commands.json make', commandsFile.make, {
  command: 'string',
  name: 'string',
  group: 'string',
  task: 'string',
});

export const decisions = strict<Decision>('documents.json', documentsFile, {
  slug: 'string',
  title: 'string',
  description: 'string',
  status: 'string',
  text: 'string',
});

export const results = strict<Result>('results.json', resultsFile.results, {
  name: 'string',
  value: 'number',
  source: 'string',
});

export const skills = plugins.flatMap((plugin) =>
  plugin.skills.map((skill) => ({ ...skill, plugin: plugin.name, id: `skill-${skill.name}` })),
);

export const commandId = (command: Command): string =>
  `command-${command.name.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '').toLowerCase()}`;

export const makeGroups = [...new Set(makeTargets.map((one) => one.group))];

export const slugOf = (text: string): string =>
  text.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
