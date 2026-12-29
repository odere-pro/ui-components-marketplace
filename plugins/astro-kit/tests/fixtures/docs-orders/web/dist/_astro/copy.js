export const copy = (page) => {
  for (const button of page.querySelectorAll('[data-ui-copy] button')) button.hidden = false;
};
