import { type ActionInput, norm, pyRegex, type Rule } from '@bunker/engine';
import { PORTION_2 } from '@bunker/shared';

/**
 * Поля замков вещдоков второй порции, которые игра называет не номером (экран блокировки ноутбука 47
 * и телефона 48; `laptop/LockScreen.tsx`, `phone/PhoneLock.tsx`).
 */
const PORTION_2_FIELDS = ['ноутбук', 'телефон'];

/**
 * Номер вещдока второй порции отдельным словом: «48 экран блокировки», «51 и 42» — да; «A-24»,
 * «листы 19–24» — нет.
 */
const PORTION_2_TOKEN = new RegExp(
  `(?<![\\w.\\-–—])(${[...PORTION_2].join('|')})(?![\\w.\\-–—])`,
  'u',
);

/**
 * Действие над вещдоком, который ещё в камере хранения (AUD-6, SD5-A): сервер его не исполняет,
 * как не отдаёт закрытое (P-10). Вещдок — либо номер в цели, либо правило, которое говорит только
 * о вещдоках второй порции (замки ноутбука и телефона): его цель подходит к вещдоку и не подходит
 * ни к одному материалу первой порции. Общие правила («увеличить» что угодно, адреса) не считаются.
 */
export function awaitsDelivery(rules: readonly Rule[], firstIds: readonly string[]) {
  const fits = (r: Rule, s: string) => pyRegex(r.target).test(norm(s));
  const probes = [...PORTION_2, ...PORTION_2_FIELDS];
  const bound = rules.filter(
    (r) => probes.some((s) => fits(r, s)) && !firstIds.some((s) => fits(r, s)),
  );
  return (input: Pick<ActionInput, 'action' | 'target'>) =>
    PORTION_2_TOKEN.test(input.target) ||
    bound.some((r) => r.action === input.action && fits(r, input.target));
}
