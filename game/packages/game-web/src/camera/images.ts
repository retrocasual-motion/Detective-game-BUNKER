import { mediaUrl } from '@bunker/shared';
import { useSyncExternalStore } from 'react';
import { FRAME_COUNT } from './frames.ts';
import { FLAT_BARS, histBars } from './hist.ts';

/**
 * Снимки камеры 24 (K8). Настоящих снимков в сборке нет: в списке медиа стоят заглушки (ART-117) —
 * кадр 1 — временная картинка с лентой, кадры 2–11 — карточки «К8 · N»; лента и подпись нарисованы
 * в самих файлах. Грузятся один раз, заранее — вместе с моделью камеры на столе
 * (`warmCameraImages`): и живой разметке экрана, и картинке экрана на модели. Нет файла (CI, чужая
 * машина) — на месте снимка серая заглушка с номером, её рисует код.
 */
export const frameFile = (n: number) =>
  n === 1 ? 'CAM_frame1_generator_panel.stub' : `CAM_frame${n}.stub`;

export interface Shot {
  img: HTMLImageElement;
  /** Гистограмма яркости снимка — столбики для «подробно» (DISP). */
  bars: readonly number[];
}

const shots = new Map<number, Shot>();
const subs = new Set<() => void>();
let asked = false;

/** Яркости снимка: уменьшенная копия в холст (64 × 48). */
function barsOf(img: HTMLImageElement): readonly number[] {
  try {
    const c = document.createElement('canvas');
    c.width = 64;
    c.height = 48;
    const ctx = c.getContext('2d', { willReadFrequently: true });
    if (!ctx) return FLAT_BARS;
    ctx.drawImage(img, 0, 0, c.width, c.height);
    return histBars(ctx.getImageData(0, 0, c.width, c.height).data);
  } catch {
    return FLAT_BARS;
  }
}

function load() {
  if (asked || typeof Image === 'undefined') return;
  asked = true;
  for (let n = 1; n <= FRAME_COUNT; n++) {
    const img = new Image();
    img.decoding = 'async';
    const done = () => {
      shots.set(n, { img, bars: barsOf(img) });
      for (const f of subs) f();
    };
    // Отдаём уже раскодированной: первый показ кадра — без заминки на разбор файла.
    img.onload = () => void (img.decode ? img.decode().then(done, done) : done());
    img.src = mediaUrl(frameFile(n));
  }
}

/** Начать загрузку заранее (стол с камерой показан). */
export const warmCameraImages = load;

const subscribe = (f: () => void) => {
  subs.add(f);
  load();
  return () => subs.delete(f);
};

/** Все снимки разом: меняется, когда пришёл любой. Нет снимка — в карте его нет. */
export function useShots(): ReadonlyMap<number, Shot> {
  useSyncExternalStore(
    subscribe,
    () => shots.size,
    () => 0,
  );
  return shots;
}
