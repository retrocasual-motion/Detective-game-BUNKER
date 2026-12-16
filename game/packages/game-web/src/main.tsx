import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { initInput } from './input.ts';
import { warnStubs } from './media/stubs.ts';
import { Gate } from './menu/Login.tsx';
import { initMotion } from './motion.ts';
import { loadFonts } from './theme/fonts.ts';
import { initKeys } from './theme/keys.ts';
import './theme/fonts.css';
import './theme/tokens.css';
import './app.css';
import './theme/h1.css';

initMotion();
initInput();
initKeys();
if (import.meta.env.DEV) warnStubs();

const root = document.getElementById('root');
if (root) {
  // Сначала шрифты (ART-116): надписи на вещах рисуются в текстуру один раз — нужным шрифтом.
  void loadFonts().then(() => {
    createRoot(root).render(
      <StrictMode>
        <Gate />
      </StrictMode>,
    );
  });
}
