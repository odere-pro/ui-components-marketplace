import type { PageLoad } from './$types';

const stores: Record<string, string> = { one: 'Harbour', two: 'Station' };

export const load: PageLoad = ({ params }) => ({ id: params.id, store: stores[params.id] ?? '' });
