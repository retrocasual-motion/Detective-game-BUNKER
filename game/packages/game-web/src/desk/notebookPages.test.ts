import { NOTEBOOK_MAX } from '@bunker/shared';
import { describe, expect, it } from 'vitest';
import {
  ARC_TILT,
  arcAt,
  arcFrames,
  arcPose,
  arriveAway,
  arriveTimeAt,
  BASELINE,
  bookBox,
  canNext,
  firstAtLine,
  HAND,
  LEAVE_MS,
  lastAtLine,
  lastWrittenPage,
  leaveAway,
  leaveFrames,
  leaveTimeAt,
  notebookText,
  PAGE,
  PAGE_LINES,
  padTo,
  pageCount,
  SIZES,
  shiftOf,
  smoother,
  trimTail,
} from './notebookPages.ts';

describe('записи блокнота — сплошным текстом', () => {
  it('прежние страницы склеиваются по порядку, каждая с новой строки', () => {
    expect(notebookText({ notebook: 'запись' })).toBe('запись');
    expect(notebookText({ notebook: 'старое', notebookPages: ['а', 'б', ''] })).toBe('а\nб\n');
    expect(notebookText({ notebookPages: [] })).toBe('');
    expect(notebookText(null)).toBe('');
  });
  it('склейка не длиннее того, что помещает сохранение', () => {
    const pages = Array.from({ length: 300 }, () => 'х'.repeat(400));
    expect(notebookText({ notebookPages: pages })).toHaveLength(NOTEBOOK_MAX);
  });
  it('пустые строки в конце не копятся; внутри записи остаются', () => {
    expect(trimTail('а\n\nб\n\n \n')).toBe('а\n\nб');
    expect(trimTail('\n\n')).toBe('');
  });
  it('пишут на любой строке: до неё дописываются пустые', () => {
    expect(padTo('', 1, 4)).toBe('\n\n\n\n');
    expect(padTo('запись', 1, 3)).toBe('запись\n\n\n');
    // Строка уже есть — текст тот же.
    expect(padTo('а\nб', 2, 1)).toBe('а\nб');
    // Не помещается — не дописывается.
    expect(padTo('х'.repeat(NOTEBOOK_MAX - 1), 1, 3)).toBeNull();
  });
});

describe('страницы — раскладкой', () => {
  it('17 строк на странице; пустой блокнот — одна страница', () => {
    expect(PAGE_LINES).toBe(17);
    expect(pageCount(0)).toBe(1);
    expect(pageCount(17)).toBe(1);
    expect(pageCount(18)).toBe(2);
    expect(pageCount(35)).toBe(3);
  });
  it('открывается на последней странице с записью', () => {
    expect(lastWrittenPage(0)).toBe(0);
    expect(lastWrittenPage(17)).toBe(0);
    expect(lastWrittenPage(18)).toBe(1);
  });
  it('вперёд — только если дальше есть страница или на этой писали', () => {
    expect(canNext(0, 1, 0)).toBe(false);
    expect(canNext(0, 1, 1)).toBe(true);
    expect(canNext(0, 20, 20)).toBe(true);
    // Чистая страница за записью: с неё дальше не листают.
    expect(canNext(1, 18, 5)).toBe(false);
    expect(canNext(1, 20, 20)).toBe(true);
  });
  it('знак по строке: конец записи на странице и начало страницы', () => {
    // Текст в три знака на строке: строка курсора после k знаков.
    const lineAt = (k: number) => Math.floor(k / 3);
    expect(lastAtLine(20, lineAt, 0)).toBe(2);
    expect(lastAtLine(20, lineAt, 2)).toBe(8);
    expect(lastAtLine(20, lineAt, 99)).toBe(20);
    expect(firstAtLine(20, lineAt, 0)).toBe(0);
    expect(firstAtLine(20, lineAt, 2)).toBe(6);
    expect(firstAtLine(20, lineAt, 99)).toBe(20);
  });
});

describe('книжка на экране', () => {
  // Книжка меньше и у края (правка автора 16.12, T-60): было 80 % высоты окна и 70 от правого края.
  it('при кадре 1280 × 720: высота 68 % окна, справа 15, низ над строкой кнопок, шаг строки ≈ 23', () => {
    const b = bookBox(1280, 720);
    expect(b.h).toBeCloseTo(489.6, 5);
    expect(b.right).toBeCloseTo(15.4, 1);
    // Строка кнопок — в единицах интерфейса (0,7 единицы кадра, но не мельче 0,8 px).
    expect(b.bottom).toBeCloseTo(41.6, 5);
    expect(b.w).toBeCloseTo(376.2, 1);
    expect(b.coverW).toBeCloseTo(336.1, 1);
    expect(b.line).toBeCloseTo(23.08, 2);
    // 17 строк от первой строки бумаги помещаются на листе.
    expect(PAGE.first + (PAGE_LINES - 1) * PAGE.step).toBeLessThan(PAGE.h);
  });
  it('узкое окно — книжка не шире половины', () => {
    const b = bookBox(900, 900);
    expect(b.w).toBeLessThan(450);
  });
});

describe('почерк трёх размеров', () => {
  it('у обычного заглавная — 0,40 шага строки; мелкий и крупный — в долях 0,50 и 0,86 от 0,66', () => {
    expect((SIZES[1] ?? 0) * HAND.cap).toBeCloseTo(0.4, 5);
    expect((SIZES[0] ?? 0) / (SIZES[1] ?? 1)).toBeCloseTo(0.5 / 0.66, 5);
    expect((SIZES[2] ?? 0) / (SIZES[1] ?? 1)).toBeCloseTo(0.86 / 0.66, 5);
  });
  it('базовая линия — над строкой бумаги на любом размере', () => {
    for (const k of SIZES) {
      // Где браузер ставит базовую линию в строке, плюс сдвиг записи.
      const base = 0.5 + ((HAND.ascent - HAND.descent) / 2) * k + shiftOf(k);
      expect(base).toBeCloseTo(1 - BASELINE, 5);
    }
  });
  it('крупный почерк: хвосты не задевают буквы строки ниже', () => {
    const k = SIZES[2] ?? 0;
    const tail = -BASELINE + HAND.descent * k;
    const top = 1 - BASELINE - HAND.cap * k;
    expect(tail).toBeLessThan(top);
  });
});

describe('появление AR-C2', () => {
  it('кривая smootherstep: края 0 и 1, середина 0,5, без рывка у краёв', () => {
    expect(smoother(0)).toBe(0);
    expect(smoother(1)).toBe(1);
    expect(smoother(0.5)).toBeCloseTo(0.5, 6);
    expect(smoother(0.02)).toBeLessThan(0.001);
  });
  it('из-за правого нижнего края с наклоном — на место без наклона', () => {
    expect(arcAt(0)).toEqual({ dx: 560, dy: 320, rot: ARC_TILT });
    const end = arcAt(1);
    expect(end.dx).toBeCloseTo(0, 6);
    expect(end.dy).toBe(0);
    expect(end.rot).toBe(0);
    // Дуга: вниз книжка уходит раньше, чем вправо.
    const mid = arcAt(0.5);
    expect(mid.dx / 560).toBeGreaterThan(mid.dy / 320);
  });
  it('уход — та же дуга своим ходом: трогается сразу, разгоняется, кончается за краем', () => {
    expect(leaveAway(0)).toBe(0);
    expect(leaveAway(1)).toBe(1);
    // Через четверть времени книжка уже заметно сдвинулась (прежде почти стояла).
    expect(arcPose(leaveAway(0.25)).dx).toBeGreaterThan(80);
    for (let t = 0.1; t <= 1; t += 0.1)
      expect(leaveAway(t) - leaveAway(t - 0.1)).toBeGreaterThan(0.02);
    const f = leaveFrames(1.5);
    expect(f[0]?.transform).toBe('translate(0.00px, 0.00px) rotate(0.000deg)');
    expect(f.at(-1)?.transform).toBe(arcFrames(1.5)[0]?.transform);
    expect(LEAVE_MS).toBeGreaterThanOrEqual(400);
  });
  it('закрыли посреди прихода, вернули посреди ухода — книжка продолжает с того же места дуги', () => {
    for (const away of [0, 0.1, 0.37, 0.8, 1]) {
      expect(leaveAway(leaveTimeAt(away))).toBeCloseTo(away, 6);
      expect(arriveAway(arriveTimeAt(away))).toBeCloseTo(away, 5);
    }
  });
  it('кадры идут подряд и только приближают книжку', () => {
    const f = arcFrames(1.5);
    expect(f[0]?.offset).toBe(0);
    expect(f.at(-1)?.offset).toBe(1);
    expect(f.at(-1)?.transform).toBe('translate(0.00px, 0.00px) rotate(0.000deg)');
    const xs = f.map((k) => Number(/translate\(([\d.]+)px/.exec(k.transform)?.[1]));
    for (let i = 1; i < xs.length; i++) expect(xs[i] ?? 0).toBeLessThanOrEqual(xs[i - 1] ?? 0);
    expect(xs[0]).toBeCloseTo(840, 1);
  });
});
