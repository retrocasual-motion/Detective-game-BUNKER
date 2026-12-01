import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { AccessRules } from '@bunker/engine';
import { PORTION_2 } from '@bunker/shared';
import { describe, expect, it } from 'vitest';
import { awaitsDelivery } from '../src/portion.ts';

/** Правила настоящего пакета (тот же, из которого собирается игра). */
const pack = join(import.meta.dirname, '../../../../playtest/packs/v3.4-2026-11-18');
const rules = (JSON.parse(readFileSync(join(pack, 'gm/access.json'), 'utf-8')) as AccessRules)
  .rules;
const first = [
  ...Array.from({ length: 52 }, (_, i) => String(i + 1).padStart(2, '0')).filter(
    (id) => !PORTION_2.has(id),
  ),
  'L163',
  'L214',
  'L462',
  'L985',
  'L991',
];
const waits = awaitsDelivery(rules, first);

describe('действия над вещдоками до звонка (AUD-6)', () => {
  it('вещдоки второй порции: номер в цели и замки ноутбука и телефона', () => {
    for (const [action, target] of [
      ['ОСМОТР', '24'],
      ['ОСМОТР', '50'],
      ['ОСМОТР', '48 экран блокировки'],
      ['ОСМОТР', '47 наклейка на дне ноутбука'],
      ['ОСМОТР', '51 и 42'],
      ['ОСМОТР', '43'],
      ['ПАРОЛЬ', 'ноутбук'],
      ['ПАРОЛЬ', 'телефон'],
    ] as const)
      expect(waits({ action, target }), `${action} | ${target}`).toBe(true);
  });

  it('бумаги первой порции, сайты, диск и заключение — не ждут', () => {
    for (const [action, target] of [
      ['ОСМОТР', '29'],
      ['ОСМОТР', '29 П-01 картон'],
      ['ОСМОТР', 'L991 · папка A-24, пачка П-02'],
      ['ОСМОТР', 'П-05, листы 19–24'],
      ['ОСМОТР', '52__конверт_прил_7_сервер.md'],
      ['ОСМОТР', '13'],
      ['ОСМОТР', '22'],
      ['ОСМОТР', 'L462'],
      ['АДРЕС', 'браузер'],
      ['ПАРОЛЬ', 'сеансы'],
      ['ПАРОЛЬ', 'e.pierce'],
      ['ПАРОЛЬ', 'архив газеты'],
      ['РЕШИТЬ', 'дело'],
    ] as const)
      expect(waits({ action, target }), `${action} | ${target}`).toBe(false);
  });
});
