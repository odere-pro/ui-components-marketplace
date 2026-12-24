import { z } from 'astro/zod';

const tones = ['plain', 'warning', 'danger'] as const;
export const tag = z.object({ text: z.string(), tone: z.enum(tones).optional() });
export type TagProps = z.infer<typeof tag>;
