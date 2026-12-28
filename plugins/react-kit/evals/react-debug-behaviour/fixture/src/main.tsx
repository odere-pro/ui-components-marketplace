import '@odere-pro/ui-components-kit-css/theme.css';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './App.tsx';

const place = document.getElementById('root');
if (place === null) throw new Error('main: the page has no root');

createRoot(place).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
