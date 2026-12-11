import type { ContainerId } from '@bunker/shared';
import { describe, expect, it } from 'vitest';
import { footprints } from '../desk3d/Occluders.tsx';
import { overlap, sizeOf } from '../desk3d/world.ts';
import { roomFor } from './camera.ts';
import { clipNear, deskObjects, screenRect, stackSpot } from './decor.ts';

describe('отсечение у зрителя', () => {
  it('квадрат, наполовину за зрителем, обрезается по плоскости', () => {
    const out = clipNear(
      [
        [0, 0, -10],
        [10, 0, -10],
        [10, 0, 10],
        [0, 0, 10],
      ],
      0,
    );
    expect(out.every((p) => p[2] <= 0)).toBe(true);
    expect(out).toHaveLength(4);
  });

  it('целиком за зрителем — пусто', () => {
    expect(
      clipNear(
        [
          [0, 0, 5],
          [1, 0, 5],
          [1, 1, 5],
        ],
        0,
      ),
    ).toEqual([]);
  });
});

describe('вещи на столе не заходят друг в друга (автор 25.11: «никаких пересечений»)', () => {
  const r = roomFor({ width: 1366, height: 768 });
  const col = () => '#808080';
  /** Углы основания коробки на столе (x, z) после поворота. */
  const base = (b: (typeof objs)[number]['boxes'][number]) => {
    const pts: [number, number][] = [
      [b.min[0], b.min[2]],
      [b.max[0], b.min[2]],
      [b.max[0], b.max[2]],
      [b.min[0], b.max[2]],
    ];
    if (!b.yaw || !b.pivot) return pts;
    const [cx, cz] = b.pivot;
    const c = Math.cos(b.yaw);
    const s = Math.sin(b.yaw);
    return pts.map(([x, z]): [number, number] => [
      cx + (x - cx) * c + (z - cz) * s,
      cz - (x - cx) * s + (z - cz) * c,
    ]);
  };
  /** Пересекаются ли два выпуклых многоугольника (разделяющая ось), с допуском 1 мм. */
  const meets = (a: [number, number][], b: [number, number][]) => {
    for (const poly of [a, b])
      for (let i = 0; i < poly.length; i++) {
        const [x1, z1] = poly[i] as [number, number];
        const [x2, z2] = poly[(i + 1) % poly.length] as [number, number];
        const n = [z1 - z2, x2 - x1];
        const proj = (q: [number, number][]) =>
          q.map(([x, z]) => x * (n[0] ?? 0) + z * (n[1] ?? 0));
        const pa = proj(a);
        const pb = proj(b);
        const tol = 0.001 * r.p * Math.hypot(n[0] ?? 0, n[1] ?? 0);
        if (Math.max(...pa) <= Math.min(...pb) + tol || Math.max(...pb) <= Math.min(...pa) + tol)
          return false;
      }
    return true;
  };
  // Высота: y растёт вниз (deskY — столешница); пересечение — общий отрезок по высоте.
  const tall = (b: (typeof objs)[number]['boxes'][number]) => [b.min[1], b.max[1]] as const;
  const objs = deskObjects(
    r,
    col,
    ['L1', 'L2', 'L3'],
    ['scene', 'protocols'],
    'fresh',
    'envelope',
    'box',
  );
  const states: [string, ReturnType<typeof deskObjects>][] = [
    ['начало дела', deskObjects(r, col, [], [], 'none', 'envelope', 'none')],
    ['письма, коробка банка, эпилог', objs],
    ['всё вскрыто, кассета', deskObjects(r, col, ['L1'], undefined, 'none', 'out', 'open')],
    // Короб пачек (вскрыта «Документация») рядом с ещё не вскрытым коробом вещдоков.
    [
      'короб пачек и короб вещдоков',
      deskObjects(r, col, [], ['bunker'], 'none', 'envelope', 'none'),
    ],
  ];
  // Части лотка и письма в нём — одна вещь.
  const group = (key: string) => (key.startsWith('inbox') ? 'inbox' : key);
  for (const [name, list] of states)
    it(name, () => {
      const hits: string[] = [];
      for (let i = 0; i < list.length; i++)
        for (let j = i + 1; j < list.length; j++) {
          const a = list[i];
          const b = list[j];
          if (!a || !b || group(a.key) === group(b.key)) continue;
          // Эпилог кладут поверх стопки конвертов (как и было).
          if ([a.key, b.key].includes('epilogue')) continue;
          for (const ba of a.boxes)
            for (const bb of b.boxes) {
              const [a0, a1] = tall(ba);
              const [b0, b1] = tall(bb);
              if (Math.min(a1, b1) - Math.max(a0, b0) <= 0.001 * r.p) continue;
              if (meets(base(ba), base(bb))) hits.push(`${a.key} × ${b.key}`);
            }
        }
      expect([...new Set(hits)]).toEqual([]);
    });
});

describe('открытая папка (UNP-A, автор 26.11)', () => {
  const r = roomFor({ width: 1366, height: 768 });
  const col = () => '#000000';
  const keys = (folders?: ContainerId[]) =>
    deskObjects(
      r,
      col,
      [],
      ['protocols'],
      'none',
      'envelope',
      'none',
      undefined,
      undefined,
      undefined,
      folders,
    ).map((o) => o.key);
  it('открытую папку рисует 3D-стол (автор 27.11: тянут — едут листы на ней); комната — нет, закрытой тоже нет', () => {
    for (const f of [['protocols'] as ContainerId[], [] as ContainerId[]]) {
      expect(keys(f)).not.toContain('folder-open-protocols');
      expect(keys(f)).not.toContain('envelope-protocols');
    }
  });
});

/**
 * Стопки игры ложатся на свободный стол (T-34g): стартовые листы и опись не заходят на вещи
 * следователя и закрытые папки. Иначе стол сам сдвигает стопку «на ближайшее свободное» и при этом
 * заново сохраняет листы, уже ушедшие на стену (нашлось в прогоне: стопка на 3 мм лежала на папке).
 */
describe('стопки игры — на свободном месте стола', () => {
  const r = roomFor({ width: 1366, height: 768 });
  const col = () => '#000000';
  const all: ContainerId[] = ['bunker', 'scene', 'protocols'];
  const states: [string, ContainerId[]][] = [
    ['начало дела: папки закрыты', []],
    ['вскрыта первая папка', ['bunker']],
    ['вскрыты все папки', all],
  ];
  for (const [name, opened] of states)
    it(name, () => {
      const busy = footprints(r, deskObjects(r, col, [], opened, 'none', 'envelope', 'none'));
      for (const [what, kind] of [
        ['start', 'sheet'],
        ['inventory', 'clipboard'],
      ] as const) {
        const at = stackSpot(what);
        if (!at) throw new Error(`нет места: ${what}`);
        const [w, d] = sizeOf(kind);
        // Как кладёт стол: чуть правее и ближе своего места, листы в стопке — вразбежку до 5 мм.
        const rect = { x: at[0] + 0.018, z: at[1] + 0.006, w: w + 0.01, d: d + 0.01, rot: 0 };
        expect(
          busy.filter((b) => overlap(rect, b)),
          what,
        ).toEqual([]);
      }
    });

  // Раскрытая папка со стопкой ложится на своё место — оно тоже свободно: и когда остальные папки
  // ещё закрыты, и когда раскрыты все (у первой папки рядом встаёт короб пачек 29).
  for (const id of all)
    for (const opened of [[id], all])
      it(`раскрытая папка ${id}: ${opened.length === 1 ? 'остальные закрыты' : 'раскрыты все'}`, () => {
        const busy = footprints(r, deskObjects(r, col, [], opened, 'none', 'envelope', 'none'));
        const at = stackSpot(id);
        if (!at) throw new Error(`нет места: ${id}`);
        const [w, d] = sizeOf('folder');
        const rect = { x: at[0], z: at[1], w, d, rot: 0 };
        expect(busy.filter((b) => overlap(rect, b))).toEqual([]);
        const [sw, sd] = sizeOf('sheet');
        const stack = { x: at[0] + 0.018, z: at[1] + 0.006, w: sw + 0.01, d: sd + 0.01, rot: 0 };
        expect(busy.filter((b) => overlap(stack, b))).toEqual([]);
      });
});

describe('закрытые папки стопкой: до каждой можно дотянуться', () => {
  const col = () => '#000000';
  for (const vp of [
    { width: 1366, height: 768 },
    { width: 1920, height: 1080 },
  ])
    it(`${vp.width}×${vp.height}: бирка и левый край накрытой папки — не под папкой сверху`, () => {
      const r = roomFor(vp);
      const pile = deskObjects(r, col, [], [], 'none', 'envelope', 'none').filter(
        (o) =>
          o.hotspot?.kind === 'container' &&
          ['bunker', 'scene', 'protocols'].includes(o.hotspot.id),
      );
      // Кнопки идут снизу вверх: верхняя папка перекрывает нижние.
      expect(pile.map((o) => o.hotspot?.kind === 'container' && o.hotspot.id)).toEqual([
        'protocols',
        'scene',
        'bunker',
      ]);
      const rects = pile.map((o) => screenRect(o, r.poses.desk, r));
      const inside = (
        pt: { x: number; y: number },
        q: { left: number; top: number; width: number; height: number },
      ) => pt.x >= q.left && pt.x <= q.left + q.width && pt.y >= q.top && pt.y <= q.top + q.height;
      pile.forEach((o, k) => {
        const mine = rects[k];
        if (!mine) throw new Error('нет области');
        const above = rects.slice(k + 1);
        if (!above.length) return;
        if (!o.tagOn) throw new Error(`у накрытой папки нет места бирки: ${o.key}`);
        const t = screenRect({ ...o, hit: o.tagOn }, r.poses.desk, r);
        // Середина бирки — на своей папке и выше папки сверху.
        const tag = { x: t.left + t.width / 2, y: t.top + t.height / 2 };
        expect(inside(tag, mine), `${o.key}: бирка на папке`).toBe(true);
        for (const q of above) expect(inside(tag, q), `${o.key}: бирка под папкой`).toBe(false);
        // Левый край — свободная полоса не уже 28 пикселей (цель щелчка, R5-14).
        const next = above[0];
        if (!next) return;
        expect(next.left - mine.left, `${o.key}: левый край`).toBeGreaterThanOrEqual(28);
        const edge = { x: mine.left + 14, y: mine.top + mine.height / 2 };
        for (const q of above) expect(inside(edge, q), `${o.key}: край под папкой`).toBe(false);
      });
    });
});
