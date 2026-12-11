/**
 * Ход ленты проигрывателя микрокассет (L462; `design/props-web/recorder462/VSCODE_TASK.md`, п. 2;
 * числа — со страницы вещи): запись идёт секунда в секунду; перемотка — пока держат, в 22 раза
 * быстрее (во время воспроизведения — в 12); красная клавиша уводит ленту в начало записи по 90 с
 * ленты в секунду. Чистый расчёт — проверяется отдельно.
 */

export interface TapeMove {
  /** Место в записи, с. */
  t: number;
  playing: boolean;
  /** Перемотку держат: −1 — назад, +1 — вперёд. */
  wind: -1 | 0 | 1;
  /** Лента уходит в начало записи (красная клавиша). */
  toStart: boolean;
}

export const WIND_RATE = 22;
export const WIND_RATE_PLAYING = 12;
export const TO_START_RATE = 90;
/** Шаг перемотки с клавиатуры, с. */
export const WIND_STEP = 5;

/** Что станет с лентой через `dt` секунд; `dur` — длина записи. */
export function tapeStep(s: TapeMove, dur: number, dt: number): TapeMove {
  if (s.toStart) {
    const t = Math.max(0, s.t - TO_START_RATE * dt);
    return { t, playing: false, wind: 0, toStart: t > 0 };
  }
  if (s.wind) {
    const rate = s.wind * (s.playing ? WIND_RATE_PLAYING : WIND_RATE);
    return { ...s, t: Math.max(0, Math.min(dur, s.t + rate * dt)) };
  }
  if (!s.playing) return s;
  const t = s.t + dt;
  // Запись доиграла — стоп, клавиша пуска отпускается.
  return t < dur ? { ...s, t } : { ...s, t: dur, playing: false };
}
