/**
 * Блокнот следователя — служебная книжка (прогон, этап 9; T-41; `vscode-tasks/NOTEBOOK_TASK.md`).
 * Записи хранятся сплошным текстом (`notebook`), страницы считаются раскладкой под размер почерка:
 * на странице 17 строк бумаги, почерк крупнее — текст перетекает на следующие страницы. Здесь —
 * числа фото книжки, размеры почерка, счёт страниц и дуга появления; всё без экрана (проверяется
 * тестами). Строки меряет сам блокнот — тем же шрифтом и той же шириной, что у записи.
 */
import { NOTEBOOK_MAX } from '@bunker/shared';
import { frameUnit, uiUnit } from '../theme/unit.ts';

/** Строк на странице — как на фото (`notebook_page.png`). */
export const PAGE_LINES = 17;

/** Страница книжки на фото, точки исходного файла (1500 × 1952). */
export const PAGE = {
  w: 1500,
  h: 1952,
  /** Первая строка бумаги и шаг строк. */
  first: 266,
  step: 92,
  /** Запись — от красного поля до правого края листа. */
  left: 294,
  right: 1400,
  /** Номер страницы: правый край, базовая линия, кегль. */
  noRight: 1380,
  noBase: 170,
  noSize: 64,
} as const;

/** Обложка на фото, точки исходного файла (1305 × 1901): строка «Имя» на табличке. */
export const COVER = { w: 1305, h: 1901, nameBase: 584, nameLeft: 500, nameRight: 990 } as const;

/** Меньшие файлы (`_low`) — вдвое меньше; их хватает, пока книжка на экране не выше этого. */
export const LOW_H = 976;

/** Marck Script: доли кегля — верх и низ строки шрифта, высота заглавной. */
export const HAND = { ascent: 0.864, descent: 0.385, cap: 0.637 } as const;

/** Базовая линия записи — на 0,13 шага выше строки бумаги. */
export const BASELINE = 0.13;

/**
 * Три размера почерка (CT-A): высота почерка в шагах строки — 0,50 / 0,66 / 0,86. У обычного
 * заглавная — 0,40 шага; остальные считаются от него. Здесь — кегль в шагах строки.
 */
export const SIZES = [0.5, 0.66, 0.86].map((k) => (0.4 * k) / 0.66 / HAND.cap) as readonly number[];
export const SIZE_DEFAULT = 1;

/**
 * На сколько шагов строки опустить запись, чтобы базовая линия легла над строкой бумаги: браузер
 * ставит её в середину строки со сдвигом на полуразность верха и низа шрифта.
 */
export const shiftOf = (k: number) => 1 - BASELINE - 0.5 - ((HAND.ascent - HAND.descent) / 2) * k;

/** Высота книжки — доля окна (не выше 68 % высоты и 50 % ширины) и отступ от правого края. */
export const BOOK_H = { vh: 0.68, vw: 0.5 } as const;
export const BOOK_RIGHT = 0.012;

/** Где книжка на экране (как в стилях): высота, ширина страницы и обложки, шаг строки, поля. */
export function bookBox(vw: number, vh: number) {
  // Дуга прихода — в единицах кадра; низ книжки — над строкой кнопок, в единицах интерфейса.
  const u = frameUnit(vw, vh);
  const h = Math.min(BOOK_H.vh * vh, BOOK_H.vw * vw);
  return {
    u,
    h,
    w: (h * PAGE.w) / PAGE.h,
    coverW: (h * COVER.w) / COVER.h,
    line: (h * PAGE.step) / PAGE.h,
    right: BOOK_RIGHT * vw,
    bottom: 52 * uiUnit(vw, vh),
  };
}

/** Записи блокнота сплошным текстом; прежние страницы — подряд, каждая с новой строки. */
export function notebookText(
  s: { notebook?: string; notebookPages?: string[] } | null | undefined,
): string {
  if (s?.notebookPages?.length) return s.notebookPages.join('\n').slice(0, NOTEBOOK_MAX);
  return s?.notebook ?? '';
}

/** Без пустых строк в конце: щёлкнули ниже записи и ушли — чистые строки не копятся. */
export const trimTail = (t: string) => t.replace(/\s+$/, '');

/**
 * Дописать пустые строки, чтобы последней стала строка `row` (счёт с нуля): пишут на любой строке
 * и на чистой странице. `lines` — сколько строк текст занимает сейчас. Не помещается — null.
 */
export function padTo(text: string, lines: number, row: number): string | null {
  const add = row - (lines - 1);
  if (add <= 0) return text;
  if (text.length + add > NOTEBOOK_MAX) return null;
  return text + '\n'.repeat(add);
}

/** Сколько страниц занимает запись из `lines` строк (пустой блокнот — одна). */
export const pageCount = (lines: number) => Math.max(1, Math.ceil(lines / PAGE_LINES));

/** Последняя страница с записью (`written` — строк до последнего знака; 0 — пусто). */
export const lastWrittenPage = (written: number) =>
  written > 0 ? Math.floor((written - 1) / PAGE_LINES) : 0;

/**
 * Можно ли листать вперёд со страницы `at`: дальше есть страница, или на этой уже писали — тогда
 * откроется чистая.
 */
export const canNext = (at: number, lines: number, written: number) =>
  at < pageCount(lines) - 1 || written > at * PAGE_LINES;

/**
 * Последний знак, после которого курсор ещё стоит не ниже строки `line`: `lineAt(k)` — строка
 * курсора после k знаков (не убывает). Половинным делением — мерить строки дорого.
 */
export function lastAtLine(len: number, lineAt: (k: number) => number, line: number): number {
  let lo = 0;
  let hi = len;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (lineAt(mid) <= line) lo = mid;
    else hi = mid - 1;
  }
  return lo;
}

/** Первый знак, перед которым курсор стоит уже на строке `line` или ниже. */
export function firstAtLine(len: number, lineAt: (k: number) => number, line: number): number {
  let lo = 0;
  let hi = len;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (lineAt(mid) >= line) hi = mid;
    else lo = mid + 1;
  }
  return lo;
}

// ── Появление AR-C2: по дуге из-за правого нижнего края ──

/** Приход, мс. */
export const ARRIVE_MS = 450;
/**
 * Уход, мс (правка автора 16.12, T-60): та же дуга, но своим ходом. Прежде уход был приходом
 * задом наперёд в полтора раза быстрее: первую треть книжка почти стояла, потом за 0,1 с
 * вылетала за край — читалось как «пропала». Теперь она трогается сразу и разгоняется.
 */
export const LEAVE_MS = 420;
/** Разгон ухода: удаление от места — время в этой степени. */
export const LEAVE_POW = 1.6;
/** Листание страницы, мс: лист поворачивается вокруг корешка. */
export const FLIP_MS = 280;
/** «Меньше движения»: только проявление и исчезновение. */
export const FADE_MS = 150;
/** Наклон в начале дуги, градусы по часовой. */
export const ARC_TILT = 9;

export const smoother = (t: number) => t * t * t * (t * (6 * t - 15) + 10);

/**
 * Книжка на дуге: `t` — время прихода 0…1; сдвиг — в единицах кадра 1280 × 720 (вправо и вниз),
 * наклон — градусы. Числа — из макета `notebook_AR-C2_final2.gif`.
 */
export function arcAt(t: number): { dx: number; dy: number; rot: number } {
  return arcPose(1 - smoother(unit(t)));
}

const unit = (t: number) => Math.min(1, Math.max(0, t));

/** Книжка на дуге по удалению от места: 0 — лежит на месте, 1 — за правым нижним краем. */
export function arcPose(away: number): { dx: number; dy: number; rot: number } {
  const s = unit(away);
  return {
    dx: Math.sin((s * Math.PI) / 2) * 560,
    dy: s ** 2 * 320,
    rot: s * ARC_TILT,
  };
}

/** Удаление книжки от места на приходе: `t` — доля времени прихода. */
export const arriveAway = (t: number) => 1 - smoother(unit(t));
/** Удаление книжки от места на уходе: `t` — доля времени ухода. */
export const leaveAway = (t: number) => unit(t) ** LEAVE_POW;
/** Доля времени ухода, на которой книжка удалена на `away` (уходит с того места, где была). */
export const leaveTimeAt = (away: number) => unit(away) ** (1 / LEAVE_POW);
/** Доля времени прихода, на которой книжка удалена на `away` (вернули посреди ухода). */
export function arriveTimeAt(away: number): number {
  const s = unit(away);
  let lo = 0;
  let hi = 1;
  for (let k = 0; k < 30; k++) {
    const mid = (lo + hi) / 2;
    if (arriveAway(mid) > s) lo = mid;
    else hi = mid;
  }
  return (lo + hi) / 2;
}

/** Кадры дуги для анимации браузера: `u` — точек экрана в единице кадра. */
export function arcFrames(u: number, steps = 30): { offset: number; transform: string }[] {
  return frames(u, steps, arriveAway);
}

/** Кадры ухода: с места — за край, с разгоном. */
export function leaveFrames(u: number, steps = 30): { offset: number; transform: string }[] {
  return frames(u, steps, leaveAway);
}

function frames(u: number, steps: number, away: (t: number) => number) {
  return Array.from({ length: steps + 1 }, (_, i) => {
    const t = i / steps;
    const { dx, dy, rot } = arcPose(away(t));
    return {
      offset: t,
      transform: `translate(${(dx * u).toFixed(2)}px, ${(dy * u).toFixed(2)}px) rotate(${rot.toFixed(3)}deg)`,
    };
  });
}
