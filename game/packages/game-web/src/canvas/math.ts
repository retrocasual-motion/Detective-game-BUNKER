import { boardZoom, type Camera, ZOOM_MAX, ZOOM_MIN } from '@bunker/shared';

export interface Point {
  x: number;
  y: number;
}

/** Камера: мир смещён на (x, y) пикселей экрана и увеличен в zoom раз. */
export const screenToWorld = (p: Point, cam: Camera): Point => ({
  x: (p.x - cam.x) / cam.zoom,
  y: (p.y - cam.y) / cam.zoom,
});

const clampZoom = (z: number) => Math.min(ZOOM_MAX, Math.max(ZOOM_MIN, z));

/** Масштаб вокруг точки экрана: мировая точка под курсором остаётся на месте. */
export function zoomAt(cam: Camera, screenPoint: Point, factor: number): Camera {
  const zoom = clampZoom(cam.zoom * factor);
  const w = screenToWorld(screenPoint, cam);
  return { x: screenPoint.x - w.x * zoom, y: screenPoint.y - w.y * zoom, zoom };
}

export interface Bounds {
  left: number;
  top: number;
  right: number;
  bottom: number;
}

/**
 * Камера не уезжает за край стола (UX-B1): точка мира в центре экрана остаётся на столешнице,
 * а отдалить можно не дальше, чем до всего стола целиком (с небольшим полем).
 */
/**
 * Самый мелкий масштаб — вся доска, как со стола (boardCamera, WB-C): мир доски по высоте — на
 * пробке кадра комнаты (T-34), — но не крупнее 1. Округление — как у boardCamera: вид «вся доска»
 * не поправляется на волосок.
 */
export function minZoomFor(b: Bounds, viewport: { width: number; height: number }): number {
  const fit = boardZoom(viewport, b.bottom - b.top);
  return Math.min(1, clampZoom(Math.round(fit * 1e4) / 1e4));
}

export function clampToBounds(
  cam: Camera,
  b: Bounds,
  viewport: { width: number; height: number },
  /** Что вообще есть вокруг (кадр стены): края экрана за эти пределы не выходят. */
  seen?: Bounds,
): Camera {
  const zoom = Math.max(cam.zoom, minZoomFor(b, viewport));
  // Центр экрана в мире — при текущем x, y и (возможно, поднятом) масштабе.
  const cx = viewport.width / 2;
  const cy = viewport.height / 2;
  const worldCx = (cx - cam.x) / cam.zoom;
  const worldCy = (cy - cam.y) / cam.zoom;
  const range = (lo: number, hi: number, sLo: number, sHi: number, half: number) => {
    const a = Math.max(lo, sLo + half);
    const z = Math.min(hi, sHi - half);
    return a <= z ? ([a, z] as const) : ([(sLo + sHi) / 2, (sLo + sHi) / 2] as const);
  };
  const [x0, x1] = seen
    ? range(b.left, b.right, seen.left, seen.right, cx / zoom)
    : [b.left, b.right];
  const [y0, y1] = seen
    ? range(b.top, b.bottom, seen.top, seen.bottom, cy / zoom)
    : [b.top, b.bottom];
  const wx = Math.min(x1, Math.max(x0, worldCx));
  const wy = Math.min(y1, Math.max(y0, worldCy));
  return { x: cx - wx * zoom, y: cy - wy * zoom, zoom };
}
