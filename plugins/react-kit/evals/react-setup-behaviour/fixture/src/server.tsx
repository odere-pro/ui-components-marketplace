import { renderToString } from 'react-dom/server';
import App from './App.tsx';

export const page = () => `<!doctype html>${renderToString(<App />)}`;
