import { execFileSync } from 'node:child_process';

const git = (...args: string[]): string =>
  execFileSync('git', args, { encoding: 'utf-8' }).trim();

export const commit = git('rev-parse', '--short=7', 'HEAD');
export const commitDate = git('log', '-1', '--format=%cs', 'HEAD');
