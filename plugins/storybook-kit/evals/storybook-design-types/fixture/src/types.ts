export type { TagProps } from './schema/tag';
export interface PanelProps extends Busy {
  title: string;
  width?: 'narrow' | 'wide';
}
interface Busy {
  loading?: boolean;
}
