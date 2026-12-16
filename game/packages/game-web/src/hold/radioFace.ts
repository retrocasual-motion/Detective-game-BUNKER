import { clock, type RecEvent, ticksFor } from '../radio/record.ts';
import { FONT_MONO } from '../theme/fonts.ts';

/**
 * Экран регистратора RL-2 на самой стойке (50; модель `radiopost50`, холст 1024 × 287): то же, что
 * в разметке экрана вплотную (`radio/RecorderParts.tsx`) — время, «стоп / воспр.», видимая часть
 * отрезка, обзор всего отрезка с рамкой видимой части, шкала с делениями, полосами звука, метками
 * и точкой перемотки. Пока стойка в руках, шкалу видно здесь (и как её меняет колесо масштаба);
 * вплотную поверх ложится живая разметка.
 */
export interface Rl2View {
  pos: number;
  playing: boolean;
  view: { from: number; to: number };
  win: { from: number; to: number };
  events: readonly RecEvent[];
  marks: readonly { t: number }[];
}

const G = '#7cff8a';
const DIM = '#3f8a48';
const FRAME = '#1d3a22';
const HEAD = '#ff5a4a';

export function paintRl2Screen(ctx: CanvasRenderingContext2D, w: number, h: number, s: Rl2View) {
  const span = Math.max(1, s.view.to - s.view.from);
  const all = Math.max(1, s.win.to - s.win.from);
  const sounds = s.events.filter((e) => !e.background);
  ctx.save();
  ctx.fillStyle = '#0a140c';
  ctx.fillRect(0, 0, w, h);
  ctx.textBaseline = 'top';
  ctx.textAlign = 'left';
  // Строка сверху: время, состояние, видимая часть.
  ctx.fillStyle = G;
  ctx.shadowColor = 'rgb(124 255 138 / 55%)';
  ctx.shadowBlur = 8;
  ctx.font = `700 ${Math.round(h * 0.19)}px ${FONT_MONO}`;
  ctx.fillText(clock(s.pos), w * 0.022, h * 0.06);
  const timeW = ctx.measureText(clock(s.pos)).width;
  ctx.shadowBlur = 0;
  ctx.font = `${Math.round(h * 0.075)}px ${FONT_MONO}`;
  ctx.fillStyle = s.playing ? G : DIM;
  ctx.fillText(s.playing ? '▶ ВОСПР.' : '❚❚ СТОП', w * 0.022 + timeW + w * 0.025, h * 0.15);
  ctx.fillStyle = DIM;
  ctx.textAlign = 'right';
  ctx.fillText(
    `${clock(s.view.from, span < 600)} — ${clock(s.view.to, span < 600)}`,
    w * 0.978,
    h * 0.15,
  );
  ctx.textAlign = 'left';
  // Обзор всего отрезка и рамка видимой части.
  const ox = w * 0.022;
  const ow = w * 0.956;
  const oy = h * 0.31;
  const oh = h * 0.085;
  ctx.strokeStyle = FRAME;
  ctx.lineWidth = 1.5;
  ctx.strokeRect(ox, oy, ow, oh);
  ctx.fillStyle = DIM;
  for (const e of sounds)
    ctx.fillRect(ox + ((e.start - s.win.from) / all) * ow, oy + 2, 1.5, oh - 4);
  ctx.fillStyle = 'rgb(124 255 138 / 12%)';
  const vx = ox + ((s.view.from - s.win.from) / all) * ow;
  const vw = Math.max(4, (span / all) * ow);
  ctx.fillRect(vx, oy - 1, vw, oh + 2);
  ctx.strokeStyle = G;
  ctx.strokeRect(vx, oy - 1, vw, oh + 2);
  ctx.fillStyle = HEAD;
  ctx.fillRect(ox + ((s.pos - s.win.from) / all) * ow - 1.5, oy - 1, 3, oh + 2);
  // Шкала видимой части.
  const sy = h * 0.46;
  const sh = h * 0.42;
  const x = (t: number) => ox + ((t - s.view.from) / span) * ow;
  ctx.fillStyle = FRAME;
  ctx.fillRect(ox, sy, ow, 1.5);
  const ticks = ticksFor(s.view.from, s.view.to);
  ctx.font = `${Math.round(h * 0.062)}px ${FONT_MONO}`;
  ctx.save();
  ctx.beginPath();
  ctx.rect(ox, sy, ow, sh);
  ctx.clip();
  for (const t of ticks.at) {
    const xx = x(t);
    ctx.fillStyle = FRAME;
    for (let y = sy; y < sy + sh; y += 5) ctx.fillRect(xx, y, 1.5, 2);
    ctx.fillStyle = DIM;
    ctx.fillText(clock(t, ticks.seconds).slice(6), xx + 4, sy + sh - h * 0.075);
  }
  ctx.fillStyle = G;
  ctx.shadowColor = 'rgb(124 255 138 / 60%)';
  ctx.shadowBlur = 4;
  for (const e of sounds) {
    if (e.end <= s.view.from || e.start >= s.view.to) continue;
    const a = x(Math.max(s.view.from, e.start));
    const b = x(Math.min(s.view.to, e.end));
    ctx.fillRect(a, sy + sh * 0.14, Math.max(2.5, b - a), sh * 0.62);
  }
  ctx.shadowBlur = 0;
  ctx.fillStyle = '#ffd27a';
  for (const m of s.marks) {
    if (m.t < s.view.from || m.t >= s.view.to) continue;
    const xx = x(m.t);
    ctx.beginPath();
    ctx.moveTo(xx - 7, sy);
    ctx.lineTo(xx + 7, sy);
    ctx.lineTo(xx, sy + 11);
    ctx.fill();
  }
  if (s.pos >= s.view.from && s.pos <= s.view.to) {
    ctx.fillStyle = HEAD;
    ctx.fillRect(x(s.pos) - 1.5, sy, 3, sh);
  }
  ctx.restore();
  ctx.restore();
}
