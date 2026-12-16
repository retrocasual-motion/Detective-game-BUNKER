import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import {
  blocks,
  dayRange,
  defaultView,
  exportFiles,
  hasValue,
  inline,
  knownValues,
  lanes,
  logItems,
  marks,
  NO_PLACE,
  options,
  panView,
  postsLabel,
  rowHas,
  serverData,
  sessions,
  sortLog,
  span,
  technical,
  ticks,
  tokens,
  valueRe,
  zoomView,
} from './server.ts';

const dir = '../../../playtest/packs/v3.4-2026-11-18/locked';
const mat = (id: string) => {
  const f = readdirSync(dir).find((x) => x.startsWith(`${id}__`)) ?? '';
  const body = readFileSync(`${dir}/${f}`, 'utf8').replace(/\r\n?/g, '\n');
  return { id, title: /^# (.+)$/m.exec(body)?.[1] ?? id, body };
};
const H = 3600;

describe('программа «Сервер объекта VL-31» (A-272) — из L214, L215, L387–L390', () => {
  const d = serverData(mat('L214').body);

  it('журнал событий — таблица §2; состояние, узел связи, пометка бюро — свои разделы', () => {
    expect(d.log.length).toBeGreaterThan(20);
    expect(d.log[0]).toMatchObject({ time: '04:50:12', terminal: 'техническая', account: '02' });
    expect(d.log[0]?.at).toBe(4 * H + 50 * 60 + 12);
    expect(d.state).toContain('Режим тревоги');
    expect(d.stateHead).toContain('Состояние на 13.10.2009');
    expect(d.node).toContain('Внешние отправки');
    expect(d.note).toContain('Время — часы сервера объекта');
  });

  it('значения колонок — из таблицы; «канал» и несколько терминалов в строке', () => {
    const terms = options(d.log, 'terminal');
    expect(terms).toContain('узел связи');
    expect(terms).toContain('кухня / склад');
    expect(options(d.log, 'account')).toEqual(
      expect.arrayContaining(['05', 'администратор', 'канал']),
    );
  });

  it('терминал технической — без заголовка; экспорты — по именам файлов', () => {
    expect(technical(mat('L215').body)).not.toMatch(/^# /);
    expect(exportFiles([mat('L388'), mat('L389'), mat('L390')]).map((f) => f.name)).toEqual([
      'exp_000231',
      'exp_000247',
      'exp_000262',
    ]);
  });

  it('время строки: момент и промежуток', () => {
    expect(span('08:43:10')).toEqual({ at: 8 * H + 43 * 60 + 10, to: 8 * H + 43 * 60 + 10 });
    expect(span('11:31–11:36')).toEqual({ at: 11 * H + 31 * 60, to: 11 * H + 36 * 60 });
    expect(span('—')).toEqual({ at: null, to: null });
  });

  it('журнал: плашки часов — не строки; подтверждения подряд свёрнуты, одиночное — нет', () => {
    const items = logItems(d.log);
    const hours = items.flatMap((i) => (i.kind === 'hour' ? [i.label] : []));
    expect(hours.slice(0, 5)).toEqual(['04:00', '05:00', '06:00', '07:00', '08:00']);
    expect(new Set(hours).size).toBe(hours.length);
    const groups = items.flatMap((i) => (i.kind === 'group' ? [i] : []));
    // Три поста подряд после сводки № 26; строки выгрузки с перечнем постов — № 27 и № 28.
    expect(groups.map((g) => [g.time, g.posts])).toEqual([
      ['08:43–08:44', 3],
      ['11:31–11:36', 4],
      ['19:01–19:04', 4],
    ]);
    expect(groups[0]?.rows.map((r) => r.terminal)).toEqual([
      'радиопост',
      'кухня / склад',
      'медкабинет',
    ]);
    // Подтверждение технической (08:47:20) идёт не подряд — отдельной строкой.
    expect(
      items.some((i) => i.kind === 'row' && i.row.time === '08:47:20' && i.row.account === 'канал'),
    ).toBe(true);
    // «узел связи, телефон» — один терминал, не два поста.
    expect(items.some((i) => i.kind === 'row' && i.row.terminal === 'узел связи, телефон')).toBe(
      true,
    );
    // Ни одна строка не пропала.
    const shown = items.reduce(
      (n, i) => n + (i.kind === 'row' ? 1 : i.kind === 'group' ? i.rows.length : 0),
      0,
    );
    expect(shown).toBe(d.log.length);
  });

  it('только отмеченные: свёртки нет, видны сами строки', () => {
    const items = logItems(d.log, (r) => rowHas(r, 'медкабинет'));
    expect(items.every((i) => i.kind !== 'group')).toBe(true);
    const rows = items.flatMap((i) => (i.kind === 'row' ? [i.row.time] : []));
    expect(rows).toEqual(['08:44:31', '08:45:05', '11:31–11:36', '19:01–19:04']);
  });

  it('сортировка по заголовку: время назад, «кто» по значению; равные — как в выгрузке', () => {
    const back = sortLog(d.log, { key: 'time', dir: -1 });
    expect(back[0]?.time).toBe('19:01–19:04');
    const who = sortLog(d.log, { key: 'account', dir: 1 });
    expect(who[0]?.account).toBe('—');
    const admins = who.filter((r) => r.account === 'администратор').map((r) => r.n);
    expect(admins).toEqual([...admins].sort((a, b) => a - b));
  });

  it('«3 поста», «5 постов», «21 пост»', () => {
    expect([1, 2, 4, 5, 11, 21, 22].map(postsLabel)).toEqual([
      '1 пост',
      '2 поста',
      '4 поста',
      '5 постов',
      '11 постов',
      '21 пост',
      '22 поста',
    ]);
  });

  it('отметка значения: целиком, не внутри времени, даты, числа и слова', () => {
    const known = knownValues(d.log);
    expect(known).toEqual(expect.arrayContaining(['05', 'администратор', 'узел связи', 'телефон']));
    expect(known).not.toContain('—');
    const re = valueRe(known);
    const vals = (t: string) => tokens(t, re).flatMap((x) => (x.value ? [x.value] : []));
    expect(vals('сеанс пользователя 05 — просмотр и экспорт')).toEqual(['05']);
    expect(vals('13.10.2009 08:05:44')).toEqual([]);
    expect(vals('05.10, 09.10')).toEqual([]);
    expect(vals('C-05 · партия 0418')).toEqual([]);
    expect(vals('пользователи 01, 02, 03, 04, 05.')).toEqual(['02', '03', '05']);
    expect(vals('вызов: дежурная линия офиса')).toEqual([]);
    expect(vals('служебный канал «офис»: нет связи')).toEqual(['канал', 'офис']);
    // Длинное значение раньше короткого: «удалённый терминал офиса» — одно значение.
    expect(vals('удалённый терминал офиса')).toEqual(['удалённый терминал офиса']);
    expect(tokens('вход', re)).toEqual([{ text: 'вход' }]);
    // Слова текста не теряются.
    const t = 'изменение параметров учётной записи 05, код операции 47';
    expect(
      tokens(t, re)
        .map((x) => x.text)
        .join(''),
    ).toBe(t);
    expect(hasValue('подпись «координатор»', 'координатор')).toBe(true);
    const fives = d.log.filter((r) => rowHas(r, '05'));
    expect(fives.map((r) => r.time)).toEqual([
      '08:02:10',
      '08:05:44',
      '08:41:05',
      '08:43:10',
      '11:30:15',
      '19:00:20',
    ]);
  });

  it('лента: дорожки — места журнала; «телефон» — часть узла связи; строки без места — своя', () => {
    const all = lanes(d.log);
    expect(all).toEqual([
      'кабинет руководителя',
      'узел связи',
      'координатор',
      'медкабинет',
      'радиопост',
      'кухня / склад',
      'техническая',
      'удалённый терминал офиса',
      NO_PLACE,
    ]);
    const m = marks(d.log, all);
    // Строка с четырьмя постами — метка на каждой из четырёх дорожек.
    expect(m.filter((x) => x.row.time === '11:31–11:36').map((x) => x.lane)).toEqual([
      'медкабинет',
      'радиопост',
      'кухня / склад',
      'техническая',
    ]);
    expect(m.filter((x) => x.row.time === '07:35:02').map((x) => x.lane)).toEqual(['узел связи']);
    expect(m.filter((x) => x.lane === NO_PLACE).length).toBe(2);
  });

  it('лента: сеансы — только «вход» и «выход» журнала; нет выхода — полоса без конца', () => {
    const s = sessions(d.log, lanes(d.log));
    expect(
      s.map((x) => [x.lane, x.account, x.from, x.to, x.locks.map((l) => [l.from, l.to])]),
    ).toEqual([
      [
        'кабинет руководителя',
        'администратор',
        6 * H + 58 * 60 + 40,
        8 * H + 41 * 60 + 40,
        [[8 * H + 30 * 60 + 12, 8 * H + 41 * 60]],
      ],
      ['узел связи', 'администратор', 7 * H + 34 * 60 + 20, 7 * H + 49 * 60 + 50, []],
      ['узел связи', '03', 9 * H + 9 * 60 + 40, null, []],
    ]);
  });

  it('лента: обзор — целые часы журнала; масштаб и сдвиг — в его границах', () => {
    const range = dayRange(d.log);
    expect(range).toEqual({ from: 4 * H, to: 20 * H });
    const v = defaultView(range);
    expect(v).toEqual({ from: 6.5 * H, to: 9.5 * H });
    const near = zoomView(v, range, 0.5, 0.5);
    expect(near.to - near.from).toBe(1.5 * H);
    expect((near.from + near.to) / 2).toBe(8 * H);
    const far = zoomView(v, range, 100, 0.5);
    expect(far).toEqual(range);
    expect(zoomView(v, range, 0.0001, 0.5).to - zoomView(v, range, 0.0001, 0.5).from).toBe(600);
    expect(panView(v, range, -10)).toEqual({ from: 4 * H, to: 7 * H });
    expect(ticks(v).map((t) => t / H)).toEqual([6.5, 7, 7.5, 8, 8.5, 9, 9.5]);
  });

  it('текст материала — блоками: плашки, таблицы, абзацы, списки; слова не меняются', () => {
    const node = blocks(d.node);
    expect(node.filter((b) => b.kind === 'plate').map((b) => b.kind === 'plate' && b.text)).toEqual(
      [
        'Внешние отправки',
        'Очередь запросов в офис (маршрут 01)',
        'Папка экспорта (стандартный инструмент экспорта программы)',
      ],
    );
    const t = node.find((b) => b.kind === 'table');
    expect(t?.kind === 'table' && t.head).toEqual([
      'Дата, время',
      'Пользователь',
      'Маршрут',
      'Идентификатор',
      'Объём',
      'Результат',
    ]);
    expect(t?.kind === 'table' && t.rows.length).toBe(6);
    const state = blocks(d.state);
    expect(state).toHaveLength(1);
    const first = state[0];
    expect(first?.kind === 'list' && first.items[1]).toBe(
      'Защищённый режим — не активен. Дверь объекта — закрыта; открытие — с терминала администратора.',
    );
    const l387 = blocks(technical(mat('L387').body));
    expect(l387[0]?.kind).toBe('text');
    expect(l387.filter((b) => b.kind === 'plate')).toHaveLength(3);
    const exp = blocks(technical(mat('L388').body));
    const head = exp.find((b) => b.kind === 'text' && b.text.includes('Шапка экспорта'));
    expect(head?.kind === 'text' && inline(head.text)[0]).toEqual({
      text: 'Шапка экспорта:',
      strong: true,
    });
  });
});
