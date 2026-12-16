import { mediaUrl, SERVER_LOG_ID } from '@bunker/shared';
import { useMemo } from 'react';
import { FileIcon } from '../laptop/apps.tsx';
import { PC_GRID } from '../laptop/grid.ts';
import type { Viewport } from '../room/camera.ts';
import { frameToScreen } from '../room/frame.ts';
import { useGame } from '../store.ts';
import { type Kind, PC_ICONS, SCREEN_H, SCREEN_W, savedWindows } from './PcView.tsx';
import { FRAMES, IDLE_PLAY_MS, useIdle } from './VideoPlayer.tsx';
import './pc.css';

/**
 * Экран монитора в комнате (ART-100, прогон, этап 10): в кадрах комнаты экран нарисован заранее, а на
 * нём должно стоять то, что открыто у игрока, — в новом деле проигрыватель с вводным фильмом на
 * паузе. Поэтому поверх экрана в кадре лежит уменьшенный рабочий стол: обои, значки, окна на своих
 * местах, у проигрывателя — кадр записи; через 15 секунд без действий на кадре проступает бледный
 * «▶». Это картинка: мышь проходит сквозь неё к монитору, текста в окнах нет — на таком размере его
 * не прочесть. Показывается только когда камера стоит у стола (во время хода камеры экран — из кадра).
 */

/** Углы экрана в кадре комнаты (точки кадра): левый верхний, правый верхний, правый нижний, левый нижний. */
const QUAD = [
  [3138, 1058],
  [3983, 1070],
  [3950, 1572],
  [3122, 1535],
] as const;

type Pt = { x: number; y: number };

/** `matrix3d`: прямоугольник w × h (от левого верхнего угла) → четырёхугольник на экране. */
export function quadMatrix(w: number, h: number, q: readonly [Pt, Pt, Pt, Pt]): string {
  const [p0, p1, p2, p3] = q;
  const dx1 = p1.x - p2.x;
  const dx2 = p3.x - p2.x;
  const dx3 = p0.x - p1.x + p2.x - p3.x;
  const dy1 = p1.y - p2.y;
  const dy2 = p3.y - p2.y;
  const dy3 = p0.y - p1.y + p2.y - p3.y;
  const den = dx1 * dy2 - dx2 * dy1 || 1e-9;
  const g = (dx3 * dy2 - dx2 * dy3) / den;
  const k = (dx1 * dy3 - dx3 * dy1) / den;
  const a = p1.x - p0.x + g * p1.x;
  const b = p3.x - p0.x + k * p3.x;
  const d = p1.y - p0.y + g * p1.y;
  const e = p3.y - p0.y + k * p3.y;
  const m = [a / w, d / w, 0, g / w, b / h, e / h, 0, k / h, 0, 0, 1, 0, p0.x, p0.y, 0, 1];
  return `matrix3d(${m.map((v) => Number(v.toFixed(8))).join(',')})`;
}

/** Содержимое окна — общими пятнами: строки, плитки, полосы. */
function Body({ kind, frame, idle }: { kind: Kind; frame: string | undefined; idle: boolean }) {
  if (kind === 'video')
    return (
      <div className="pcm-body pcm-video">
        <div className="pcm-frame">
          {frame && <img src={mediaUrl(frame)} alt="" draggable={false} />}
          {idle && <span className="pcm-play" data-testid="pcm-play" />}
        </div>
        <div className="pcm-bar" />
      </div>
    );
  return <div className={`pcm-body pcm-${kind}`} />;
}

const { gridAt, settle, snapToGrid } = PC_GRID;

export function PcMiniature({ vp }: { vp: Viewport }) {
  const saved = useGame((g) => g.state?.pc);
  const disc = useGame((g) => g.materials.some((m) => m.id === SERVER_LOG_ID) && !g.discInserting);
  const idle = useIdle(IDLE_PLAY_MS);
  const wins = useMemo(
    () =>
      savedWindows(saved)
        .filter((p) => !p.min)
        .sort((a, b) => a.z - b.z),
    [saved],
  );
  const icons = useMemo(() => {
    const list = PC_ICONS.filter((i) => i.key !== 'terminal' || disc);
    const pos = settle(
      PC_ICONS.map((i) => i.key),
      saved?.icons ?? {},
    );
    const placed = list.flatMap((i) => (pos[i.key] ? [pos[i.key] as Pt] : []));
    return list.map((i, k) => {
      const at = pos[i.key] ?? snapToGrid(gridAt(k), placed);
      if (!pos[i.key]) placed.push(at);
      return { ...i, at };
    });
  }, [saved, disc]);
  const q = QUAD.map(([x, y]) => frameToScreen(vp, x, y)) as [Pt, Pt, Pt, Pt];
  const top = wins[wins.length - 1];
  return (
    <div
      className="pcm"
      data-testid="pc-miniature"
      data-top={top?.win.kind ?? ''}
      aria-hidden
      style={{ width: SCREEN_W, height: SCREEN_H, transform: quadMatrix(SCREEN_W, SCREEN_H, q) }}
    >
      <div className="pcm-wall" />
      <div className="pcm-banner" />
      {icons.map((i) => (
        <div key={i.key} className="pcm-icon" style={{ left: i.at.x, top: i.at.y }}>
          <FileIcon type={i.type} size={32} />
          <span className="pcm-name" />
        </div>
      ))}
      {wins.map((p) => (
        <div
          key={p.win.id}
          className={`pcm-win${p === top ? ' pcm-win-on' : ''}`}
          data-kind={p.win.kind}
          style={
            p.max
              ? { left: 0, top: 22, width: SCREEN_W, height: SCREEN_H - 56 }
              : { left: p.x, top: p.y, width: p.w, height: p.h }
          }
        >
          <div className="pcm-title">
            <i />
            <b />
          </div>
          <Body
            kind={p.win.kind}
            frame={p.win.kind === 'video' ? FRAMES[p.win.ref ?? ''] : undefined}
            idle={idle && p === top}
          />
        </div>
      ))}
      <div className="pcm-taskbar">
        <i />
        {wins.map((p) => (
          <b key={p.win.id} />
        ))}
      </div>
      <div className="pcm-glass" />
    </div>
  );
}
