export interface Line {
  price: number;
  count: number;
}

export function total(lines: Line[]): number {
  return lines.reduce((sum, line) => sum + line.price * line.count, 0);
}

export function count(lines: Line[]): number {
  return lines.reduce((sum, line) => sum + line.count, 0);
}
