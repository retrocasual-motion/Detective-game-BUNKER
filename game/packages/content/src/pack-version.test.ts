import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { DEFAULT_PACK_DIR } from './build.ts';

/**
 * Один пакет на всех (RV-83): игра собирается из `DEFAULT_PACK_DIR`, а тесты других пакетов читают
 * материалы по своим путям. Сменили пакет игры — все пути в тестах обязаны смениться вместе с ним,
 * иначе забытый тест проверяет старый пакет и остаётся зелёным.
 */
const packages = join(import.meta.dirname, '../..');
const files = (dir: string): string[] =>
  readdirSync(dir).flatMap((f) => {
    if (['node_modules', 'dist', 'review', 'test-results'].includes(f)) return [];
    const p = join(dir, f);
    if (statSync(p).isDirectory()) return files(p);
    return /\.(ts|tsx)$/.test(f) ? [p] : [];
  });

describe('версия пакета игрока — одна (RV-83)', () => {
  it('все пути к playtest/packs в коде и тестах — пакет игры', () => {
    const game = DEFAULT_PACK_DIR.split('/').pop();
    const other = files(packages).flatMap((f) =>
      [...readFileSync(f, 'utf8').matchAll(/playtest\/packs\/(v[\w.-]+)/g)]
        .map((m) => m[1])
        .filter((v) => v !== game)
        .map((v) => `${f.slice(packages.length + 1)}: ${v}`),
    );
    expect(other).toEqual([]);
  });
});
