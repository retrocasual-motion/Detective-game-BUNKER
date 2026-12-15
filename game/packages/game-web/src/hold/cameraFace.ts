import { BRIGHT, type Lang, MENU, menuValue, say, zoomOf } from '../camera/camera.ts';
import { FRAME_COUNT } from '../camera/frames.ts';
import { FLAT_BARS } from '../camera/hist.ts';
import type { Shot } from '../camera/images.ts';
import { FONT_OS } from '../theme/fonts.ts';

/**
 * Что горит на экране камеры, пока её вертят в руках: тот же вид и те же места, что у живого
 * экрана вплотную (`camera/CameraScreen.tsx`, `camera.css` — менять вместе), красками. Рисуется в
 * логических 320 × 240 (ART-108); `k` — во сколько раз холст крупнее.
 */
export interface CamFace {
  frame: number;
  mode: 'single' | 'index' | 'menu';
  disp: 0 | 1 | 2;
  slideshow: boolean;
  zoom: number;
  pan: readonly [number, number];
  tab: 0 | 1;
  item: number;
  mute: boolean;
  bright: number;
  lang: Lang;
  /** Время съёмки кадра (L973), когда «свойства» открыты. */
  time: string | null;
  shots: ReadonlyMap<number, Shot>;
}

const [W, H] = [320, 240];
const PICK = '#f39a1e';
const GEAR = new Path2D(
  'M6.9 1h2.2l.3 1.8 1.2.5 1.5-1.1 1.6 1.6-1.1 1.5.5 1.2 1.8.3v2.2l-1.8.3-.5 1.2 1.1 1.5-1.6 1.6-1.5-1.1-1.2.5-.3 1.8H6.9l-.3-1.8-1.2-.5-1.5 1.1-1.6-1.6 1.1-1.5-.5-1.2L1.1 9.1V6.9l1.8-.3.5-1.2-1.1-1.5 1.6-1.6 1.5 1.1 1.2-.5ZM8 5.6a2.4 2.4 0 1 0 0 4.8 2.4 2.4 0 0 0 0-4.8Z',
);

type Ctx = CanvasRenderingContext2D;

/** Треугольник-стрелка размером `s` с серединой в (x, y). */
function tri(ctx: Ctx, x: number, y: number, s: number, left = false) {
  const a = s * 0.375;
  const b = s * 0.425;
  ctx.beginPath();
  if (left) {
    ctx.moveTo(x + a, y - b);
    ctx.lineTo(x - a, y);
    ctx.lineTo(x + a, y + b);
  } else {
    ctx.moveTo(x - a, y - b);
    ctx.lineTo(x + a, y);
    ctx.lineTo(x - a, y + b);
  }
  ctx.closePath();
  ctx.fill();
}

/** Серая заглушка с номером на месте снимка. */
function blank(ctx: Ctx, x: number, y: number, w: number, h: number, n: number, thumb: boolean) {
  const g = ctx.createLinearGradient(x, y, x + w, y + h);
  g.addColorStop(0, '#55585c');
  g.addColorStop(1, '#2e3033');
  ctx.fillStyle = g;
  ctx.fillRect(x, y, w, h);
  ctx.fillStyle = thumb ? '#9aa0a6' : 'rgb(255 255 255 / 16%)';
  ctx.font = thumb ? `12px ${FONT_OS}` : `700 72px ${FONT_OS}`;
  ctx.textAlign = 'center';
  ctx.fillText(String(n), x + w / 2, y + h / 2);
}

/** Снимок в прямоугольник — «по размеру с обрезкой»; `z`, `pan` — увеличение и середина окна. */
function shotInto(
  ctx: Ctx,
  img: HTMLImageElement,
  x: number,
  y: number,
  w: number,
  h: number,
  z = 1,
  pan: readonly [number, number] = [0.5, 0.5],
) {
  const [iw, ih] = [img.naturalWidth, img.naturalHeight];
  if (!iw || !ih) return;
  const s = Math.max(w / iw, h / ih);
  const [sw0, sh0] = [w / s, h / s];
  const [sw, sh] = [sw0 / z, sh0 / z];
  const cx = (iw - sw0) / 2 + pan[0] * sw0;
  const cy = (ih - sh0) / 2 + pan[1] * sh0;
  ctx.drawImage(img, cx - sw / 2, cy - sh / 2, sw, sh, x, y, w, h);
}

/** Белая плашка «просмотр» 12 × 10, левый край — x, середина по высоте — y. */
function playMark(ctx: Ctx, x: number, y: number) {
  ctx.save();
  ctx.shadowColor = 'transparent';
  ctx.fillStyle = '#fff';
  ctx.fillRect(x, y - 5, 12, 10);
  ctx.fillStyle = '#000';
  tri(ctx, x + 6, y, 6);
  ctx.restore();
}

export function paintCameraFace(ctx: Ctx, k: number, c: CamFace) {
  const z = zoomOf(c.zoom);
  const shot = c.shots.get(c.frame);
  ctx.save();
  ctx.scale(k, k);
  ctx.filter = `brightness(${BRIGHT[c.bright]?.k ?? 1})`;
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, W, H);
  ctx.textBaseline = 'middle';

  if (c.mode === 'index') {
    const page = Math.floor((c.frame - 1) / 9);
    const [cw, ch] = [(W - 16 - 8) / 3, (H - 26 - 8) / 3];
    for (let i = 0; i < 9; i++) {
      const n = page * 9 + i + 1;
      if (n > FRAME_COUNT) break;
      const x = 8 + (i % 3) * (cw + 4);
      const y = 18 + Math.floor(i / 3) * (ch + 4);
      const s = c.shots.get(n);
      if (s) shotInto(ctx, s.img, x + 2, y + 2, cw - 4, ch - 4);
      else blank(ctx, x + 2, y + 2, cw - 4, ch - 4, n, true);
      if (n === c.frame) {
        ctx.strokeStyle = PICK;
        ctx.lineWidth = 2;
        ctx.strokeRect(x + 1, y + 1, cw - 2, ch - 2);
      }
    }
    playMark(ctx, 6, 9.6);
    ctx.fillStyle = '#fff';
    ctx.font = `11px ${FONT_OS}`;
    ctx.textAlign = 'left';
    ctx.fillText(`${c.frame}/${FRAME_COUNT}`, 24, 9.6);
    ctx.restore();
    return;
  }

  // Снимок (при увеличении — его часть).
  if (shot) shotInto(ctx, shot.img, 0, 0, W, H, z, c.pan);
  else {
    ctx.save();
    ctx.translate(W / 2, H / 2);
    ctx.scale(z, z);
    ctx.translate(-c.pan[0] * W, -c.pan[1] * H);
    blank(ctx, 0, 0, W, H, c.frame, false);
    ctx.restore();
  }

  ctx.shadowColor = '#000';
  ctx.shadowBlur = 2 * k;
  ctx.fillStyle = '#fff';
  ctx.strokeStyle = '#fff';

  if (c.mode === 'menu') {
    ctx.shadowColor = 'transparent';
    ctx.fillStyle = 'rgb(0 0 0 / 53%)';
    ctx.fillRect(0, 0, W, H);
    // Вкладки.
    ctx.fillStyle = 'rgb(0 0 0 / 67%)';
    ctx.fillRect(4, 6, 36, 69);
    for (const t of [0, 1] as const) {
      const y = 9 + t * 33;
      if (t === c.tab) {
        ctx.fillStyle = 'rgb(255 255 255 / 13%)';
        ctx.fillRect(7, y, 30, 30);
        ctx.strokeStyle = PICK;
        ctx.lineWidth = 2;
        ctx.strokeRect(8, y + 1, 28, 28);
      }
      ctx.fillStyle = '#fff';
      if (t === 0) tri(ctx, 22, y + 15, 12);
      else {
        ctx.save();
        ctx.translate(14, y + 7);
        ctx.fill(GEAR, 'evenodd');
        ctx.restore();
      }
    }
    // Заголовок и строки.
    ctx.fillStyle = 'rgb(0 0 0 / 73%)';
    ctx.fillRect(46, 8, 268, 21.2);
    const items = MENU[c.tab].items;
    ctx.fillRect(46, 30, 268, 6 + items.length * 21.2 + (items.length - 1) * 2);
    ctx.fillStyle = '#fff';
    ctx.textAlign = 'left';
    ctx.font = `700 11px ${FONT_OS}`;
    ctx.fillText(say(c.lang, MENU[c.tab].title), 52, 18.6);
    ctx.font = `11px ${FONT_OS}`;
    items.forEach((it, i) => {
      const y = 33 + i * 23.2;
      const mid = y + 10.6;
      if (i === c.item) {
        ctx.strokeStyle = PICK;
        ctx.lineWidth = 2;
        ctx.strokeRect(51, y + 1, 258, 19.2);
      }
      ctx.fillStyle = '#fff';
      ctx.textAlign = 'left';
      ctx.fillText(say(c.lang, it), 58, mid);
      if (it === 'Start') {
        tri(ctx, 301, mid, 7);
        return;
      }
      const v = say(c.lang, menuValue(c, it));
      tri(ctx, 299, mid, 7);
      ctx.textAlign = 'right';
      ctx.fillText(v, 291, mid);
      tri(ctx, 291 - ctx.measureText(v).width - 8, mid, 7, true);
    });
    ctx.fillStyle = '#1f3f8a';
    ctx.fillRect(46, 214, 268, 18);
    ctx.fillStyle = '#fff';
    ctx.textAlign = 'left';
    ctx.font = `10px ${FONT_OS}`;
    ctx.fillText(say(c.lang, 'MENU Exit'), 52, 223);
    ctx.restore();
    return;
  }

  if (z > 1) {
    // Маленький кадр с рамкой «где я» и кратность.
    ctx.save();
    ctx.shadowColor = 'transparent';
    ctx.fillStyle = 'rgb(0 0 0 / 33%)';
    ctx.fillRect(8, 28, 54, 40);
    ctx.lineWidth = 1;
    ctx.strokeRect(8.5, 28.5, 53, 39);
    ctx.strokeStyle = PICK;
    const [rw, rh] = [Math.max(4, 52 / z), Math.max(3, 38 / z)];
    ctx.strokeRect(
      9 + (c.pan[0] - 0.5 / z) * 52 + 0.5,
      29 + (c.pan[1] - 0.5 / z) * 38 + 0.5,
      rw - 1,
      rh - 1,
    );
    ctx.restore();
    ctx.textAlign = 'left';
    ctx.font = `11px ${FONT_OS}`;
    ctx.fillText('Q', 8, 224.8);
    const q = ctx.measureText('Q').width;
    ctx.font = `700 12px ${FONT_OS}`;
    ctx.fillText(`×${z.toFixed(1)}`, 8 + q, 224.8);
    ctx.restore();
    return;
  }

  if (c.disp !== 2) {
    // Сверху: батарея, «12M», плашка просмотра и счёт кадров.
    ctx.lineWidth = 1;
    ctx.strokeRect(6.5, 6.1, 15, 7);
    ctx.fillRect(8, 7.6, 10, 4);
    ctx.fillRect(22, 8.1, 2, 3);
    ctx.font = `700 8px ${FONT_OS}`;
    ctx.textAlign = 'left';
    const m = ctx.measureText('12M').width;
    ctx.strokeRect(28.5, 4.6, m + 5, 10);
    ctx.fillText('12M', 31, 9.9);
    ctx.font = `11px ${FONT_OS}`;
    ctx.textAlign = 'right';
    const count = `${c.frame}/${FRAME_COUNT}`;
    ctx.fillText(count, W - 6, 9.6);
    playMark(ctx, W - 6 - ctx.measureText(count).width - 6 - 12, 9.6);
    ctx.fillStyle = '#fff';
    if (c.disp === 1) {
      // Подробно: номер файла, дата и время съёмки, гистограмма.
      ctx.textAlign = 'left';
      ctx.fillText(`100-${String(c.frame).padStart(4, '0')}`, 6, 219.6);
      ctx.textAlign = 'right';
      if (c.time) ctx.fillText(c.time, W - 6, 219.6);
      ctx.save();
      ctx.shadowColor = 'transparent';
      ctx.fillStyle = 'rgb(0 0 0 / 40%)';
      ctx.fillRect(250, 160, 64, 38);
      ctx.strokeStyle = 'rgb(255 255 255 / 60%)';
      ctx.strokeRect(250.5, 160.5, 63, 37);
      ctx.fillStyle = '#fff';
      (shot?.bars ?? FLAT_BARS).forEach((v, i) => {
        ctx.fillRect(253 + i * 3, 195 - v, 2, v);
      });
      ctx.restore();
    }
    // Снизу: подсказка листания (или слайд-шоу).
    ctx.globalAlpha = 0.9;
    ctx.textAlign = 'left';
    ctx.font = `9px ${FONT_OS}`;
    if (c.slideshow) {
      tri(ctx, 9, 231.6, 6);
      ctx.fillText(say(c.lang, 'Slideshow'), 15, 231.6);
    } else {
      tri(ctx, 9, 231.6, 6, true);
      tri(ctx, 15, 231.6, 6);
      ctx.fillText(say(c.lang, 'BACK/NEXT'), 21, 231.6);
    }
  }
  ctx.restore();
}
