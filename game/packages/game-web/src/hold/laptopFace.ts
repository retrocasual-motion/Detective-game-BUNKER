import { FONT_OS } from '../theme/fonts.ts';
import type { Painter } from './texture.ts';

/**
 * Что горит на экране ноутбука, пока его вертят в руках (правка автора 10.11): экран уже включён —
 * экран входа (a.cole, сетка 3×3, «Нарисуйте ключ», «Подсказка»); после первого входа — экран
 * приветствия (профиль, a.cole, «Войти»). Тот же вид и те же места, что на живом экране (`LockScreen`,
 * ART-101): фото гор в сумерках с затемнением, нет медиа — тёмный градиент. Щелчок по экрану продолжает.
 * Размеры — в точках живого экрана 1024 × 640, на холсте — в масштабе.
 */
export function paintLaptopFace(unlocked: boolean, bg: HTMLImageElement | null = null) {
  return ({ ctx, w, h, text }: Painter) => {
    const s = w / 1024;
    const cx = w / 2;
    backdrop(ctx, w, h, bg);
    const label = (
      str: string,
      y: number,
      px: number,
      color: string,
      weight = '',
      shadow = true,
    ) => {
      ctx.fillStyle = color;
      ctx.shadowColor = shadow ? '#000' : 'transparent';
      ctx.shadowBlur = shadow ? 3 * s : 0;
      ctx.shadowOffsetY = shadow ? s : 0;
      text(str, cx, y * s, w, `${weight}${Math.round(px * s)}px ${FONT_OS}`, px * 1.35 * s);
      ctx.shadowColor = 'transparent';
      ctx.shadowBlur = 0;
      ctx.shadowOffsetY = 0;
    };
    ctx.textAlign = 'center';
    if (!unlocked) {
      avatar(ctx, cx, 111.5 * s, 36 * s, 2 * s);
      label('a.cole', 169, 20, '#e6ecf4');
      // Сетка 3×3: шаг 100, как у живой.
      ctx.fillStyle = '#c9d3df';
      for (let i = 0; i < 9; i++) {
        ctx.beginPath();
        ctx.arc(
          cx + ((i % 3) - 1) * 100 * s,
          (348.5 + (Math.floor(i / 3) - 1) * 100) * s,
          7 * s,
          0,
          Math.PI * 2,
        );
        ctx.fill();
      }
      label('Нарисуйте ключ', 507, 16, '#c9d3df');
      label('Подсказка', 548, 14, '#8fb4ff');
      const tw = ctx.measureText('Подсказка').width;
      ctx.fillRect(cx - tw / 2, 564 * s, tw, Math.max(1, s));
    } else {
      // Ключ уже введён: экран приветствия — профиль, a.cole и «Войти» (правка автора 10.11).
      avatar(ctx, cx, 271 * s, 66 * s, 2 * s);
      label('a.cole', 358, 20, '#e6ecf4');
      const bw = 140 * s;
      const bh = 33 * s;
      const by = 404 * s;
      const g = ctx.createLinearGradient(0, by, 0, by + bh);
      g.addColorStop(0, '#4b4f56');
      g.addColorStop(1, '#32353a');
      ctx.fillStyle = g;
      ctx.fillRect(cx - bw / 2, by, bw, bh);
      ctx.strokeStyle = '#8a8f98';
      ctx.lineWidth = Math.max(1, s);
      ctx.strokeRect(cx - bw / 2, by, bw, bh);
      label('Войти', 412, 14, '#fff', '700 ', false);
    }
    label('VAULTLINE · рабочее место руководителя программы', 609, 12, '#8a95a5', '', false);
    ctx.textAlign = 'start';
  };
}

/** Фон: фото (вписано с обрезкой, как `cover`) или градиент; поверх — затемнение сверху вниз. */
function backdrop(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
  bg: HTMLImageElement | null,
) {
  if (bg?.naturalWidth) {
    const k = Math.max(w / bg.naturalWidth, h / bg.naturalHeight);
    const dw = bg.naturalWidth * k;
    const dh = bg.naturalHeight * k;
    ctx.drawImage(bg, (w - dw) / 2, (h - dh) / 2, dw, dh);
  } else {
    const g = ctx.createRadialGradient(w / 2, h * 0.34, 0, w / 2, h * 0.34, w * 0.74);
    g.addColorStop(0, '#24364f');
    g.addColorStop(1, '#070b12');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
  }
  const dim = ctx.createLinearGradient(0, 0, 0, h);
  dim.addColorStop(0, 'rgba(5, 9, 15, 0.35)');
  dim.addColorStop(1, 'rgba(5, 9, 15, 0.65)');
  ctx.fillStyle = dim;
  ctx.fillRect(0, 0, w, h);
}

/**
 * Стандартная картинка учётной записи (A-283): круг, в нём силуэт человека — голова и плечи, как на
 * экране входа (`LockScreen`, `UserPicture`); знака нет.
 */
function avatar(ctx: CanvasRenderingContext2D, cx: number, cy: number, r: number, line: number) {
  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fillStyle = '#1b2a40';
  ctx.fill();
  ctx.clip();
  ctx.fillStyle = '#8fa3bd';
  ctx.beginPath();
  ctx.arc(cx, cy - r * 0.24, r * 0.34, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.moveTo(cx - r * 0.72, cy + r);
  ctx.bezierCurveTo(cx - r * 0.72, cy + r * 0.4, cx - r * 0.4, cy + r * 0.2, cx, cy + r * 0.2);
  ctx.bezierCurveTo(cx + r * 0.4, cy + r * 0.2, cx + r * 0.72, cy + r * 0.4, cx + r * 0.72, cy + r);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
  ctx.strokeStyle = '#8fa3bd';
  ctx.lineWidth = line;
  ctx.beginPath();
  ctx.arc(cx, cy, r + line / 2, 0, Math.PI * 2);
  ctx.stroke();
}
