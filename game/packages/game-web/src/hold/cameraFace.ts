import { FRAME_COUNT } from '../camera/frames.ts';
import { FONT_OS } from '../theme/fonts.ts';

/**
 * Что горит на экране камеры, пока её вертят в руках: тот же вид, что у живого экрана вплотную
 * (`camera/CameraScreen.tsx`), красками — кадр-заглушка с номером (снимков в сборке нет, K8), счёт
 * «11/11», таблица по девять, меню. Рисуется в логических 400 × 300; `k` — во сколько раз холст
 * крупнее.
 */
export interface CamFace {
  frame: number;
  mode: 'single' | 'index' | 'menu';
  disp: 0 | 1 | 2;
  slideshow: boolean;
}

export function paintCameraFace(ctx: CanvasRenderingContext2D, k: number, c: CamFace) {
  const [w, h] = [400, 300];
  ctx.save();
  ctx.scale(k, k);
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, w, h);
  ctx.textBaseline = 'middle';
  if (c.mode === 'index') {
    const page = Math.floor((c.frame - 1) / 9);
    const [gw, gh, gap] = [116, 82, 12];
    for (let i = 0; i < 9; i++) {
      const n = page * 9 + i + 1;
      if (n > FRAME_COUNT) break;
      const x = 14 + (i % 3) * (gw + gap);
      const y = 12 + Math.floor(i / 3) * (gh + gap);
      ctx.fillStyle = '#3a3d42';
      ctx.fillRect(x, y, gw, gh);
      ctx.fillStyle = 'rgb(255 255 255 / 45%)';
      ctx.font = `700 26px ${FONT_OS}`;
      ctx.textAlign = 'center';
      ctx.fillText(String(n), x + gw / 2, y + gh / 2);
      if (n === c.frame) {
        ctx.strokeStyle = '#ff9a1f';
        ctx.lineWidth = 3;
        ctx.strokeRect(x - 1.5, y - 1.5, gw + 3, gh + 3);
      }
    }
  } else {
    const g = ctx.createLinearGradient(0, 0, w * 0.6, h);
    g.addColorStop(0, '#4a4d52');
    g.addColorStop(0.6, '#2a2c30');
    g.addColorStop(1, '#1d1e21');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = 'rgb(255 255 255 / 14%)';
    ctx.font = `700 96px ${FONT_OS}`;
    ctx.textAlign = 'center';
    ctx.fillText(String(c.frame), w / 2, h / 2);
  }
  if (c.mode === 'menu') {
    ctx.fillStyle = 'rgb(0 0 0 / 78%)';
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#fff';
    ctx.font = `600 16px ${FONT_OS}`;
    ctx.textAlign = 'left';
    ctx.fillText('MENU', 16, 22);
    ctx.fillStyle = '#ff9a1f';
    ctx.fillRect(12, 40, w - 24, 2);
  } else if (c.disp !== 2) {
    // Значок просмотра и счёт кадров.
    ctx.strokeStyle = '#fff';
    ctx.lineWidth = 1.2;
    ctx.strokeRect(11, 9, 20, 14);
    ctx.fillStyle = '#fff';
    ctx.beginPath();
    ctx.moveTo(18, 12);
    ctx.lineTo(25, 16);
    ctx.lineTo(18, 20);
    ctx.fill();
    ctx.font = `600 16px ${FONT_OS}`;
    ctx.textAlign = 'right';
    ctx.fillText(`${c.frame}/${FRAME_COUNT}`, w - 12, 17);
  }
  if (c.slideshow) {
    ctx.fillStyle = '#fff';
    ctx.font = `600 14px ${FONT_OS}`;
    ctx.textAlign = 'center';
    ctx.fillText('Slideshow', w / 2, h - 18);
  }
  ctx.restore();
}
