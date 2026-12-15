import { describe, expect, it } from 'vitest';
import { ICON_H, ICON_W, LAP_GRID, makeGrid, PC_GRID } from './grid.ts';

describe('сетка рабочего стола', () => {
  it('у компьютера — 12 × 9 на 1280 × 766, поля слева и справа равны', () => {
    const first = PC_GRID.cellAt(0, 0);
    const last = PC_GRID.cellAt(11, 8);
    expect(first.x).toBe(1280 - (last.x + ICON_W));
    expect(Math.abs(first.y - (766 - (last.y + ICON_H)))).toBeLessThanOrEqual(1);
    expect(PC_GRID.gridAt(9)).toEqual(PC_GRID.cellAt(1, 0));
  });

  it('у ноутбука — 10 × 6 на 1024 × 606: шаг столбцов 100 px, как в образце', () => {
    const a = LAP_GRID.cellAt(0, 0);
    const b = LAP_GRID.cellAt(1, 0);
    expect(b.x - a.x).toBe(100);
    expect(a.x).toBe(1024 - (LAP_GRID.cellAt(9, 5).x + ICON_W));
    // По умолчанию — столбцами: седьмой значок встаёт во второй столбец.
    expect(LAP_GRID.gridAt(6)).toEqual(b);
  });

  it('отпустили на занятую клетку — встаёт в ближайшую свободную', () => {
    const g = makeGrid({ w: 400, h: 300, cols: 4, rows: 3, pad: 0 });
    const taken = [g.cellAt(1, 1)];
    const at = g.snapToGrid({ x: g.cellAt(1, 1).x + 9, y: g.cellAt(1, 1).y }, taken);
    expect(at).toEqual(g.cellAt(2, 1));
    expect(g.snapToGrid(g.cellAt(3, 2), taken)).toEqual(g.cellAt(3, 2));
  });

  it('места от прежней сетки переезжают в клетки нынешней и не слипаются', () => {
    // Сохранение компьютерной сетки 1280 × 766 — на ноутбуке 1024 × 606.
    const saved = { a: PC_GRID.cellAt(11, 8), b: PC_GRID.cellAt(11, 8), c: PC_GRID.cellAt(0, 0) };
    const out = LAP_GRID.settle(
      ['a', 'b', 'c'],
      Object.fromEntries(Object.entries(saved).map(([k, p]) => [k, LAP_GRID.clamp(p)])),
    );
    expect(out.a).toEqual(LAP_GRID.cellAt(9, 5));
    expect(out.b).not.toEqual(out.a);
    expect(out.c).toEqual(LAP_GRID.cellAt(0, 0));
  });

  it('значок при протяжке не уходит за край стола', () => {
    expect(LAP_GRID.clamp({ x: -50, y: 9000 })).toEqual({ x: 0, y: 606 - ICON_H });
    expect(LAP_GRID.clamp({ x: 5000, y: -3 })).toEqual({ x: 1024 - ICON_W, y: 0 });
  });
});
