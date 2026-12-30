const OUTSIDE = /^([a-z][a-z0-9+.-]*:|#)/i;

export function withBase(path: string, base: string = import.meta.env.BASE_URL): string {
  if (OUTSIDE.test(path)) return path;
  return `${base.replace(/\/+$/, '')}/${path.replace(/^\/+/, '')}`;
}
