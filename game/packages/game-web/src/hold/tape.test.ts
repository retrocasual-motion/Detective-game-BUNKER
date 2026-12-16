import { describe, expect, it } from 'vitest';
import { type TapeMove, tapeStep } from './tape.ts';

const idle: TapeMove = { t: 10, playing: false, wind: 0, toStart: false };

describe('ход ленты проигрывателя L462', () => {
  it('стоит — стоит', () => {
    expect(tapeStep(idle, 36, 0.5)).toEqual(idle);
  });

  it('пуск: секунда в секунду; доиграла — стоп на конце', () => {
    expect(tapeStep({ ...idle, playing: true }, 36, 0.5).t).toBeCloseTo(10.5);
    expect(tapeStep({ ...idle, t: 35.9, playing: true }, 36, 0.5)).toEqual({
      ...idle,
      t: 36,
      playing: false,
    });
  });

  it('перемотку держат: в 22 раза быстрее, во время воспроизведения — в 12; не дальше краёв записи', () => {
    expect(tapeStep({ ...idle, wind: 1 }, 36, 0.5).t).toBeCloseTo(21);
    expect(tapeStep({ ...idle, wind: -1 }, 36, 0.25).t).toBeCloseTo(4.5);
    expect(tapeStep({ ...idle, wind: 1, playing: true }, 36, 0.5).t).toBeCloseTo(16);
    expect(tapeStep({ ...idle, wind: -1 }, 36, 5).t).toBe(0);
    expect(tapeStep({ ...idle, wind: 1 }, 36, 5).t).toBe(36);
  });

  it('перемотка воспроизведение не останавливает — отпустили, запись идёт дальше', () => {
    const s = tapeStep({ ...idle, wind: 1, playing: true }, 36, 5);
    expect(s.playing).toBe(true);
    expect(tapeStep({ ...s, t: 20, wind: 0 }, 36, 1).t).toBeCloseTo(21);
  });

  it('красная клавиша: лента уходит в начало по 90 с в секунду и встаёт на нуле', () => {
    const a = tapeStep({ ...idle, t: 30, toStart: true }, 36, 0.1);
    expect(a.t).toBeCloseTo(21);
    expect(a.toStart).toBe(true);
    expect(tapeStep(a, 36, 1)).toEqual({ t: 0, playing: false, wind: 0, toStart: false });
  });
});
