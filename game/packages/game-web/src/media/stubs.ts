import { stubNames } from '@bunker/shared';

/**
 * В сборке для разработки — предупреждение в консоли: какие заглушки медиа ещё стоят (ART-117).
 * Сборка выпуска с ними не проходит — `vite.config.ts` (`stubGuard`) и `pnpm release:check`.
 */
export function warnStubs() {
  const left = stubNames();
  if (left.length)
    console.warn(
      `Заглушки медиа (${left.length}) — заменить настоящими до выпуска:\n${left.map((x) => `  · ${x}`).join('\n')}`,
    );
}
