import { lockContent, noteParts } from '../phone/content.ts';
import type { PhoneImage } from '../phone/images.ts';
import { FONT_OS } from '../theme/fonts.ts';
import type { Painter } from './texture.ts';

const KEYS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', '⌫'];
const ABC: Readonly<Record<string, string>> = {
  2: 'abc',
  3: 'def',
  4: 'ghi',
  5: 'jkl',
  6: 'mno',
  7: 'pqrs',
  8: 'tuv',
  9: 'wxyz',
};

/**
 * Что горит на экране телефона, пока его вертят в руках: экран блокировки — тот же вид и те же места,
 * что на живом экране (`PhoneView`, `PhoneLock`; ART-105, ART-106): чёрная строка состояния с жёлтым
 * временем, обои (фото L949; нет файла — жёлтая стена кодом), время и дата одной строкой, плашки
 * уведомлений из 48; внизу — «Enter passcode» с точками и клавишами или, когда код уже введён,
 * «slide to unlock» (PN-A). Размеры — в точках живого экрана 240 × 400, на холсте — в масштабе.
 */
export function paintPhoneFace(
  unlocked: boolean,
  body48: string,
  time: string,
  date: string,
  images: ReadonlyMap<PhoneImage, HTMLImageElement>,
) {
  const notes = lockContent(body48).notifications;
  return ({ ctx, w, h }: Painter) => {
    const s = w / 240;
    const font = (px: number, weight = '') => `${weight}${px * s}px ${FONT_OS}`;
    const box = (x: number, y: number, bw: number, bh: number) =>
      ctx.fillRect(x * s, y * s, bw * s, bh * s);
    const round = (x: number, y: number, bw: number, bh: number, r: number) => {
      ctx.beginPath();
      ctx.roundRect(x * s, y * s, bw * s, bh * s, r * s);
    };
    const fade = (y0: number, y1: number, stops: [number, string][]) => {
      const g = ctx.createLinearGradient(0, y0 * s, 0, y1 * s);
      for (const [at, c] of stops) g.addColorStop(at, c);
      return g;
    };

    // Обои: ширина — 118 % экрана, по вертикали — на 18 % свободного места (как на живом экране).
    const wall = images.get('wall');
    ctx.fillStyle = '#2a221a';
    ctx.fillRect(0, 0, w, h);
    if (wall?.naturalWidth) {
      const iw = w * 1.18;
      const ih = (iw * wall.naturalHeight) / wall.naturalWidth;
      ctx.drawImage(wall, (w - iw) / 2, (h - ih) * 0.18, iw, ih);
    } else {
      ctx.fillStyle = fade(0, 400, [
        [0, '#e0bb45'],
        [1, '#a9842a'],
      ]);
      ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = 'rgb(40 26 14 / 50%)';
      ctx.beginPath();
      ctx.ellipse(134 * s, 154 * s, 48 * s, 42 * s, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = 'rgb(60 44 26 / 42%)';
      ctx.beginPath();
      ctx.ellipse(130 * s, 300 * s, 82 * s, 115 * s, 0, 0, Math.PI * 2);
      ctx.fill();
    }

    // Строка состояния: ступеньки сигнала, «E», конверт, батарея, время жёлтым.
    ctx.fillStyle = '#000';
    box(0, 0, 240, 16);
    ctx.fillStyle = '#fff';
    for (let i = 0; i < 5; i++) box(4 + i * 4, 13.5 - (3 + i * 2), 3, 3 + i * 2);
    ctx.strokeStyle = '#fff';
    ctx.lineWidth = s;
    ctx.strokeRect(29.5 * s, 2.5 * s, 10 * s, 11 * s);
    ctx.textAlign = 'center';
    ctx.font = font(9, '700 ');
    ctx.fillText('E', 34.5 * s, 3.4 * s);
    ctx.textAlign = 'right';
    ctx.font = font(10, '700 ');
    ctx.fillStyle = '#ffcc33';
    ctx.fillText(time, 236 * s, 2.6 * s);
    const tx = 236 - ctx.measureText(time).width / s - 5;
    ctx.strokeRect((tx - 18 + 0.5) * s, 3.5 * s, 17 * s, 8 * s);
    ctx.fillStyle = '#fff';
    box(tx - 16, 5, 11, 5);
    if (notes.length) {
      const mx = tx - 18 - 5 - 12;
      ctx.lineWidth = 1.2 * s;
      ctx.strokeRect((mx + 0.6) * s, 4.1 * s, 10.8 * s, 7.8 * s);
      ctx.beginPath();
      ctx.moveTo((mx + 1) * s, 4.5 * s);
      ctx.lineTo((mx + 6) * s, 8.5 * s);
      ctx.lineTo((mx + 11) * s, 4.5 * s);
      ctx.stroke();
    }

    // Время и дата одной строкой.
    ctx.shadowColor = '#000';
    ctx.shadowBlur = 3 * s;
    ctx.shadowOffsetY = s;
    ctx.textAlign = 'left';
    ctx.fillStyle = '#fff';
    ctx.font = font(26);
    ctx.fillText(time, 8 * s, 20 * s);
    ctx.textAlign = 'right';
    ctx.fillStyle = '#eee';
    ctx.font = font(10);
    ctx.fillText(date, 232 * s, 32 * s);
    ctx.shadowColor = 'transparent';
    ctx.shadowBlur = 0;
    ctx.shadowOffsetY = 0;

    // Плашки уведомлений.
    let y = 51;
    for (const n of notes) {
      round(8, y, 224, 23, 5);
      ctx.fillStyle = fade(y, y + 23, [
        [0, 'rgb(58 58 58 / 80%)'],
        [1, 'rgb(10 10 10 / 80%)'],
      ]);
      ctx.fill();
      ctx.lineWidth = s;
      ctx.strokeStyle = '#666';
      ctx.stroke();
      const call = /missed/i.test(n.title);
      ctx.strokeStyle = call ? '#ff5a4f' : '#7fc0ff';
      ctx.lineWidth = 1.3 * s;
      if (call) {
        ctx.beginPath();
        ctx.arc(22 * s, (y + 11.5) * s, 4.6 * s, 0, Math.PI * 2);
        ctx.moveTo(19.2 * s, (y + 14.3) * s);
        ctx.lineTo(24.8 * s, (y + 8.7) * s);
        ctx.stroke();
      } else {
        ctx.strokeRect(17.2 * s, (y + 8.2) * s, 9.6 * s, 6.6 * s);
        ctx.beginPath();
        ctx.moveTo(17.5 * s, (y + 8.5) * s);
        ctx.lineTo(22 * s, (y + 12.1) * s);
        ctx.lineTo(26.5 * s, (y + 8.5) * s);
        ctx.stroke();
      }
      const { who, what } = noteParts(n.title);
      ctx.textAlign = 'left';
      ctx.fillStyle = '#fff';
      ctx.font = font(10.5, '700 ');
      ctx.fillText(who, 34 * s, (y + 5.2) * s);
      const ww = ctx.measureText(who).width;
      ctx.font = font(10.5);
      ctx.fillText(what, 34 * s + ww, (y + 5.2) * s);
      if (n.when) {
        ctx.textAlign = 'right';
        ctx.fillStyle = '#b9b9b9';
        ctx.font = font(9);
        ctx.fillText(n.when, 224 * s, (y + 6.4) * s);
      }
      y += 26;
    }

    if (unlocked) {
      // «slide to unlock»: дорожка и ползунок.
      ctx.fillStyle = fade(328, 400, [
        [0, 'rgb(0 0 0 / 0%)'],
        [0.3, 'rgb(0 0 0 / 67%)'],
        [1, 'rgb(0 0 0 / 80%)'],
      ]);
      box(0, 328, 240, 72);
      round(20, 354, 200, 34, 6);
      ctx.fillStyle = fade(354, 388, [
        [0, 'rgb(27 28 31 / 90%)'],
        [1, 'rgb(51 53 58 / 90%)'],
      ]);
      ctx.fill();
      ctx.lineWidth = s;
      ctx.strokeStyle = '#666';
      ctx.stroke();
      round(24, 358, 44, 26, 4);
      ctx.fillStyle = fade(358, 384, [
        [0, '#fbfbfb'],
        [1, '#b9bcc1'],
      ]);
      ctx.fill();
      ctx.textAlign = 'center';
      ctx.fillStyle = '#555';
      ctx.font = font(15);
      ctx.fillText('➜', 46 * s, 362 * s);
      ctx.fillStyle = '#aaa';
      ctx.font = font(13);
      ctx.fillText('slide to unlock', 143 * s, 363.5 * s);
    } else {
      // «Enter passcode», четыре точки, клавиши 3 × 4.
      ctx.fillStyle = fade(233, 400, [
        [0, 'rgb(0 0 0 / 0%)'],
        [0.18, 'rgb(0 0 0 / 67%)'],
        [1, 'rgb(0 0 0 / 80%)'],
      ]);
      box(0, 233, 240, 167);
      ctx.textAlign = 'center';
      ctx.fillStyle = '#fff';
      ctx.font = font(12);
      ctx.fillText('Enter passcode', 120 * s, 244.5 * s);
      ctx.strokeStyle = '#fff';
      ctx.lineWidth = 1.5 * s;
      for (let i = 0; i < 4; i++) {
        ctx.beginPath();
        ctx.arc((88.5 + i * 21) * s, 268 * s, 5.25 * s, 0, Math.PI * 2);
        ctx.stroke();
      }
      const kw = (240 - 44 - 6) / 3;
      KEYS.forEach((k, i) => {
        if (!k) return;
        const kx = 22 + (i % 3) * (kw + 3);
        const ky = 279 + Math.floor(i / 3) * 29;
        round(kx, ky, kw, 26, 4);
        ctx.fillStyle = fade(ky, ky + 26, [
          [0, 'rgb(59 59 59 / 85%)'],
          [1, 'rgb(17 17 17 / 87%)'],
        ]);
        ctx.fill();
        ctx.lineWidth = s;
        ctx.strokeStyle = 'rgb(102 102 102 / 67%)';
        ctx.stroke();
        const abc = ABC[k] ?? '';
        ctx.font = font(16);
        const dw = ctx.measureText(k).width;
        ctx.font = font(8);
        const aw = abc ? ctx.measureText(abc).width + 3 * s : 0;
        const left = (kx + kw / 2) * s - (dw + aw) / 2;
        ctx.textAlign = 'left';
        ctx.fillStyle = '#fff';
        ctx.font = font(16);
        ctx.fillText(k, left, (ky + 5) * s);
        if (abc) {
          ctx.fillStyle = '#aaa';
          ctx.font = font(8);
          ctx.fillText(abc, left + dw + 3 * s, (ky + 12.5) * s);
        }
      });
    }
    ctx.textAlign = 'start';
  };
}
