import react from '@vitejs/plugin-react';
import { defineConfig, type Plugin } from 'vite';
import { stubNames } from '../shared/src/media.ts';

const apiPort = Number(process.env.API_PORT ?? 8787);

/**
 * Заглушки медиа (ART-117): сборка выпуска (`BUNKER_RELEASE=1`) падает, если в списке медиа или среди
 * собранных файлов осталось имя с `.stub`, и печатает список. Обычная сборка (CI, Docker для проверки,
 * дымовой прогон) только предупреждает: до настоящих кадров заглушки в игре стоят законно (T-24).
 */
function stubGuard(): Plugin {
  return {
    name: 'bunker-stub-guard',
    apply: 'build',
    generateBundle(_options, bundle) {
      const left = [
        ...stubNames().map((x) => `медиа: ${x}`),
        ...Object.keys(bundle)
          .filter((f) => f.includes('.stub.'))
          .map((f) => `файл сборки: ${f}`),
      ];
      if (!left.length) return;
      const list = left.map((x) => `  · ${x}`).join('\n');
      if (process.env.BUNKER_RELEASE === '1')
        this.error(`Сборка выпуска: остались заглушки медиа (${left.length}).\n${list}`);
      this.warn(`Заглушки медиа (${left.length}) — заменить до выпуска:\n${list}`);
    },
  };
}

export default defineConfig({
  plugins: [react(), stubGuard()],
  server: {
    // Только свой компьютер, по IPv4: имя localhost Vite вешает на ::1, а там, где ::1 закрыт (VPN,
    // брандмауэр), страница не открывается вовсе (T-59). Браузер по имени localhost сюда попадает.
    host: '127.0.0.1',
    port: Number(process.env.WEB_PORT ?? 5173),
    strictPort: true,
    // Правила и закрытые материалы (server.json) и пакет игрока — не для браузера даже в разработке.
    fs: {
      deny: ['.env', '.env.*', '*.{crt,pem}', '**/content/dist/server.json', '**/playtest/**'],
    },
    proxy: { '/api': { target: `http://localhost:${apiPort}`, changeOrigin: false } },
  },
});
