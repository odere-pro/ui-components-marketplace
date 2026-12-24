import Tag from './Tag.astro';
import { samples } from './samples';

export default { component: Tag };

export const Default = { args: { text: 'New' } };
export const Danger = { args: samples.danger };
