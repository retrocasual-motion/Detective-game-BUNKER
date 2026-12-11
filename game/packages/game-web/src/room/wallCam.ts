import type { Camera } from '@bunker/shared';

/**
 * Камера доски, с которой она показана прямо сейчас (в том числе посреди перетекания стол ↔ стена).
 * Доска сообщает её после каждой отрисовки; комната по ней ставит пробку кадра за листами (T-34).
 */
let shown: Camera | null = null;
const subs = new Set<() => void>();

export function showWallCamera(cam: Camera): void {
  if (shown && shown.x === cam.x && shown.y === cam.y && shown.zoom === cam.zoom) return;
  shown = cam;
  for (const f of subs) f();
}

export const wallCameraShown = (): Camera | null => shown;

export function onWallCamera(f: () => void): () => void {
  subs.add(f);
  return () => {
    subs.delete(f);
  };
}
