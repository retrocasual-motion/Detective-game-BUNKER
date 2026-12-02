import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { ANSWERS } from '../e2e/answers.ts';

/**
 * P-10: в коде страницы нет ответов дела — пароли, логин кабинета, адрес ящика и хранилища, коды.
 * Их знает только сервер; игрок находит их в материалах. Ревью 20.11 (F1) нашло адрес ящика в коде
 * сайтов — этот тест не даст вернуть такое снова. Смотрит и общий код (`shared/src`): он тоже уходит
 * в браузер (RV-83). Собранную игру проверяет дымовой прогон против сборки.
 */
const files = (dir: string): string[] =>
  readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    if (statSync(p).isDirectory()) return files(p);
    return /\.(ts|tsx)$/.test(f) && !/\.test\.tsx?$/.test(f) ? [p] : [];
  });

describe('в коде страницы нет ответов дела (P-10)', () => {
  const src = import.meta.dirname;
  const roots = { 'game-web/src': src, 'shared/src': join(src, '../../shared/src') };
  for (const [name, root] of Object.entries(roots))
    it(`ни один файл ${name} не содержит ответов`, () => {
      const found = files(root).flatMap((f) => {
        const text = readFileSync(f, 'utf8').toLowerCase();
        return ANSWERS.filter((a) => text.includes(a.toLowerCase())).map(
          (a) => `${f.slice(root.length + 1)}: ${a}`,
        );
      });
      expect(found).toEqual([]);
    });
});
