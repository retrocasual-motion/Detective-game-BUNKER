/**
 * Невидимая сетка рабочего стола (правки автора 10.11, как в настоящих системах): место над панелью
 * задач делится на клетки ровно, с одинаковыми полями со всех сторон — значок встаёт по центру
 * клетки, в любой угол одинаково. Отпустили — в ближайшую клетку; занята — в ближайшую свободную.
 * У каждой машины своя сетка: у компьютера следователя экран 1280 × 800, у ноутбука — 1024 × 640
 * (прогон, этап 11).
 */

export interface Point {
  x: number;
  y: number;
}

export interface DeskArea {
  /** Место рабочего стола над панелью задач, логические px. */
  w: number;
  h: number;
  cols: number;
  rows: number;
  /** Поле от краёв. */
  pad: number;
}

/** Значок: ширина подписи и высота места под значок с подписью в две строки. */
export const ICON_W = 92;
export const ICON_H = 76;

export interface Grid {
  area: DeskArea;
  /** Место значка в клетке (столбец, строка). */
  cellAt(c: number, r: number): Point;
  /** Ближайшая к месту свободная клетка. */
  snapToGrid(at: Point, taken: Point[]): Point;
  /** По умолчанию — столбцами сверху вниз от левого верхнего угла. */
  gridAt(k: number): Point;
  /** Сохранённые места — в клетки нынешней сетки (могли быть от прежней). */
  settle(keys: string[], saved: Record<string, Point>): Record<string, Point>;
  /** Значок при протяжке не уходит за край стола. */
  clamp(at: Point): Point;
}

export function makeGrid(area: DeskArea): Grid {
  const cellW = (area.w - area.pad * 2) / area.cols;
  const cellH = (area.h - area.pad * 2) / area.rows;
  const cellAt = (c: number, r: number) => ({
    x: Math.round(area.pad + c * cellW + (cellW - ICON_W) / 2),
    y: Math.round(area.pad + r * cellH + (cellH - ICON_H) / 2),
  });
  /** Клетка, ближайшая к месту значка (дробная — для поиска ближайшей свободной). */
  const cellOf = (p: Point) => ({
    c: (p.x - area.pad - (cellW - ICON_W) / 2) / cellW,
    r: (p.y - area.pad - (cellH - ICON_H) / 2) / cellH,
  });
  const snapToGrid = (at: Point, taken: Point[]) => {
    const busy = new Set(
      taken.map((p) => {
        const q = cellOf(p);
        return `${Math.round(q.c)}:${Math.round(q.r)}`;
      }),
    );
    const want = cellOf(at);
    let best: Point | null = null;
    let bestD = Number.POSITIVE_INFINITY;
    for (let c = 0; c < area.cols; c++)
      for (let r = 0; r < area.rows; r++) {
        if (busy.has(`${c}:${r}`)) continue;
        const d = (c - want.c) ** 2 + (r - want.r) ** 2;
        if (d < bestD) {
          bestD = d;
          best = cellAt(c, r);
        }
      }
    return best ?? cellAt(0, 0);
  };
  const gridAt = (k: number) => cellAt(Math.floor(k / area.rows), k % area.rows);
  const settle = (keys: string[], saved: Record<string, Point>) => {
    const out: Record<string, Point> = {};
    const placed: Point[] = [];
    keys.forEach((key, k) => {
      const p = snapToGrid(saved[key] ?? gridAt(k), placed);
      if (saved[key]) out[key] = p;
      placed.push(p);
    });
    return out;
  };
  const clamp = (at: Point) => ({
    x: Math.round(Math.min(area.w - ICON_W, Math.max(0, at.x))),
    y: Math.round(Math.min(area.h - ICON_H, Math.max(0, at.y))),
  });
  return { area, cellAt, snapToGrid, gridAt, settle, clamp };
}

/** Панель задач — 34 px у обеих машин. */
export const TASKBAR_H = 34;

/** Компьютер следователя: экран 1280 × 800, сетка 12 × 9. */
export const PC_GRID = makeGrid({ w: 1280, h: 800 - TASKBAR_H, cols: 12, rows: 9, pad: 6 });

/**
 * Ноутбук руководителя: экран 1024 × 640 (как у модели и образцов ART-102), сетка 10 × 6 — шаг
 * столбцов 100 px, как в образце `S28_IC-C2`; «Корзина» — последняя клетка, правый нижний угол.
 */
export const LAP_GRID = makeGrid({ w: 1024, h: 640 - TASKBAR_H, cols: 10, rows: 6, pad: 12 });
