/**
 * Проверка перед выпуском (ART-117): в списке медиа и в файлах игры не должно остаться заглушек —
 * имён с `.stub`. Запуск: `pnpm release:check` (в папке `game/`). Остались — список и код выхода 1.
 * Ту же проверку делает сборка выпуска: `BUNKER_RELEASE=1 pnpm build` (`vite.config.ts`).
 */
import { readdirSync } from 'node:fs';
import { join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { stubNames } from '../../shared/src/media.ts';

const root = fileURLToPath(new URL('..', import.meta.url));

/** Файлы игры с `.stub.` в имени: исходники, `public/` и собранный `dist/`. */
export function stubFiles(dirs = ['src', 'public', 'dist']): string[] {
  const found: string[] = [];
  const walk = (dir: string) => {
    let entries: import('node:fs').Dirent[];
    try {
      entries = readdirSync(dir, { withFileTypes: true });
    } catch {
      return;
    }
    for (const e of entries) {
      const p = join(dir, e.name);
      if (e.isDirectory()) walk(p);
      else if (e.name.includes('.stub.')) found.push(relative(root, p).replaceAll('\\', '/'));
    }
  };
  for (const d of dirs) walk(join(root, d));
  return found;
}

const left = [...stubNames().map((x) => `медиа: ${x}`), ...stubFiles().map((x) => `файл: ${x}`)];
if (left.length) {
  console.error(
    `Выпуск остановлен: остались заглушки (${left.length}).\n${left.map((x) => `  · ${x}`).join('\n')}\nКогда приходит настоящий файл — строку заглушки убрать из packages/shared/src/media.ts (stubs).`,
  );
  process.exit(1);
}
console.log('Заглушек нет — можно выпускать.');
