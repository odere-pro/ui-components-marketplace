import { expect } from 'storybook/test';
import Tag from './Tag.astro';

export default { component: Tag, args: { text: 'New' } };

export const Default = {
  play: async ({ canvas }) => {
    await expect(canvas.getByText('New')).toBeVisible();
  },
};
