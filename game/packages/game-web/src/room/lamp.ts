import { create } from 'zustand';
import { reducedMotion } from '../motion.ts';
import type { LampLook } from './decor.ts';

/**
 * Лампа на столе (автор 25.11): цепочка — навели, она чуть подаётся; щёлкнули или потянули вниз —
 * цепочка уходит вниз, щёлкает выключатель, свет меняется, пружина возвращает цепочку, и та качается.
 * Времена — физически верные, из демо (решение автора 08.12, `DESK_ROOM_TASK.md`, раздел 4): вниз
 * 110 мс, свет загорается за 110 мс и гаснет за 230 (нить остывает дольше), возврат 130 мс, качание
 * с периодом 0,8 с. Не сохраняется: каждый раз лампа горит.
 */
export const useLamp = create<LampLook & { hover: boolean; th: number }>(() => ({
  on: true,
  pull: 0,
  /** Отклонение цепочки от отвеса, рад. */
  th: 0,
  hover: false,
}));

/** Насколько цепочка подаётся при наведении. */
export const HOVER_PULL = 0.15;
/** Цепочка подаётся под мышью и отпускается, мс. */
const HOVER_MS = 110;
/** Рывок: вниз до щелчка (с нуля), мс. */
const DOWN_MS = 110;
/** Пружина возвращает цепочку, мс. */
const BACK_MS = 130;
/** Свет лампы: длительность и постоянная спада (нить накаливания), мс. */
export const LAMP_LIGHT = { on: { ms: 110, tau: 30 }, off: { ms: 230, tau: 65 } } as const;
/** Маятник: период, с; затухание свободной цепочки и цепочки в руке; толчок при отпускании. */
const PERIOD_S = 0.8;
const DAMP = 1.5;
const DAMP_HELD = 9;
const KICK = 0.42;
/** Когда качание считается кончившимся: отклонение (рад) и скорость (рад/с). */
const STILL_TH = 1e-3;
const STILL_W = 8e-3;
/** Самый большой наклон цепочки в руке, рад. */
const TH_MAX = 0.14;

/**
 * Свет лампы через `ms` после щелчка: `from` — каким был (0…1), `on` — куда идёт. Быстро в начале,
 * с хвостом — как у нити накаливания.
 */
export function lampLightAt(from: number, on: boolean, ms: number): number {
  const { ms: D, tau } = on ? LAMP_LIGHT.on : LAMP_LIGHT.off;
  const to = on ? 1 : 0;
  if (ms >= D) return to;
  const t = Math.max(0, ms);
  return to + (from - to) * Math.exp(-t / tau) * (1 - t / D);
}

/** Шаг маятника: угол и скорость через dt секунд (цель — куда тянет рука или отвес). */
export function swingStep(
  th: number,
  w: number,
  goal: number,
  dt: number,
  held: boolean,
): { th: number; w: number } {
  const W2 = (2 * Math.PI) / PERIOD_S;
  const G = held ? DAMP_HELD : DAMP;
  // Мелкими шагами: редкий кадр (слабая машина) не раскачивает маятник.
  const n = Math.max(1, Math.ceil(dt / 0.008));
  const h = dt / n;
  for (let i = 0; i < n; i++) {
    w += (-W2 * W2 * (th - goal) - 2 * G * w) * h;
    th += w * h;
  }
  return { th, w };
}

const sw = { w: 0, goal: 0, held: false, busy: false };
/** Плавный ход цепочки (наведение или рывок): шаг кадра; true — закончен. */
let move: ((now: number) => boolean) | null = null;
let running = false;
let last = 0;

const restPull = () => (useLamp.getState().hover ? HOVER_PULL : 0);

function run() {
  if (running) return;
  running = true;
  last = performance.now();
  const tick = (now: number) => {
    // Редкий кадр (слабая машина, догружаются кадры второго состояния лампы) — маятник идёт по
    // настоящему времени, мелкими шагами (`swingStep`): при прежнем пределе 0,1 с он на таких кадрах
    // отставал и вставал позже (T-40e). Предел 0,3 с — от долгой паузы (вкладка в фоне).
    const dt = Math.min(0.3, Math.max(0, (now - last) / 1000));
    last = now;
    if (move?.(now)) move = null;
    const s = useLamp.getState();
    const next = swingStep(s.th, sw.w, sw.goal, dt, sw.held);
    sw.w = next.w;
    // Размах меньше десятой доли точки экрана — качания уже не видно: цепочка встала.
    const still = Math.abs(next.th - sw.goal) <= STILL_TH && Math.abs(next.w) <= STILL_W;
    if (still && !sw.held) {
      sw.w = 0;
      if (s.th !== sw.goal) useLamp.setState({ th: sw.goal });
    } else if (next.th !== s.th) useLamp.setState({ th: next.th });
    if (!move && still && !sw.held) {
      running = false;
      return;
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

export function lampHover(on: boolean) {
  const s = useLamp.getState();
  if (s.hover === on) return;
  useLamp.setState({ hover: on });
  if (sw.busy || sw.held) return;
  const to = on ? HOVER_PULL : 0;
  if (reducedMotion()) {
    useLamp.setState({ pull: to });
    return;
  }
  const p0 = s.pull;
  const t0 = performance.now();
  move = (now) => {
    const u = Math.min(1, (now - t0) / HOVER_MS);
    useLamp.setState({ pull: p0 + (to - p0) * u * u * (3 - 2 * u) });
    return u >= 1;
  };
  run();
}

/** Тянут мышью: `pull` 0…1 — насколько вниз; `side` — насколько увели вбок (рад, цепочка идёт за рукой). */
export function lampDrag(pull: number, side = 0) {
  if (sw.busy) return;
  move = null;
  sw.held = true;
  sw.goal = reducedMotion() ? 0 : Math.max(-TH_MAX, Math.min(TH_MAX, side));
  useLamp.setState({ pull: Math.max(0, Math.min(1, pull)) });
  if (!reducedMotion()) run();
}

/** Отпустили, не дотянув: цепочка возвращается и качается. */
export function lampRelease() {
  sw.held = false;
  if (sw.busy) return;
  if (reducedMotion()) {
    sw.goal = 0;
    useLamp.setState({ pull: restPull(), th: 0 });
    return;
  }
  back(useLamp.getState().pull, performance.now());
}

/** Пружина возвращает цепочку из `p1`; толчок — она качнётся. */
function back(p1: number, t1: number) {
  sw.goal = 0;
  sw.w -= KICK * p1;
  move = (now) => {
    const u = Math.min(1, Math.max(0, (now - t1) / BACK_MS));
    const e = 1 - (1 - u) ** 3;
    useLamp.setState({ pull: p1 + (restPull() - p1) * e });
    if (u >= 1) sw.busy = false;
    return u >= 1;
  };
  run();
}

/** Отпустили или щёлкнули: дотянуть до щелчка, переключить, вернуть цепочку. */
export function lampTug() {
  sw.held = false;
  if (reducedMotion()) {
    sw.goal = 0;
    sw.w = 0;
    useLamp.setState((s) => ({ on: !s.on, pull: s.hover ? HOVER_PULL : 0, th: 0 }));
    return;
  }
  if (sw.busy) return;
  sw.busy = true;
  const p0 = useLamp.getState().pull;
  const t0 = performance.now();
  const down = DOWN_MS * (1 - p0);
  /** Когда щёлкнул выключатель и сколько цепочку держат внизу, пока меняется свет. */
  let clicked = 0;
  let hold = 0;
  move = (now) => {
    if (!clicked) {
      const t = now - t0;
      if (t < down) {
        const u = t / down;
        useLamp.setState({ pull: p0 + (1 - p0) * u * u });
        return false;
      }
      const on = !useLamp.getState().on;
      useLamp.setState({ pull: 1, on });
      hold = on ? LAMP_LIGHT.on.ms : LAMP_LIGHT.off.ms;
      clicked = now;
      return false;
    }
    if (now - clicked < hold) return false;
    back(1, clicked + hold);
    return false;
  };
  run();
}
