import { roomUrl } from '@bunker/shared';
import { useSyncExternalStore } from 'react';

/**
 * Фон экрана входа ноутбука (ART-101 п. 2): фото гор в сумерках. Не материал дела — отдаётся вместе с
 * кадрами комнаты. Грузится один раз, заранее — вместе с моделью ноутбука на столе (`warmLockBg`), чтобы
 * в руках фон был сразу: и живому экрану, и картинке экрана на модели. Нет файла (CI, чужая машина) —
 * тёмный градиент.
 */
export const LOCK_BG = 'laptop_lock_bg.png';

let image: HTMLImageElement | null = null;
let asked = false;
const subs = new Set<() => void>();

function load() {
  if (asked || typeof Image === 'undefined') return;
  asked = true;
  const im = new Image();
  im.decoding = 'async';
  const done = () => {
    image = im;
    for (const f of subs) f();
  };
  // Отдаём уже раскодированной: первый показ экрана — без заминки на разбор большого файла.
  im.onload = () => void (im.decode ? im.decode().then(done, done) : done());
  im.src = roomUrl(LOCK_BG);
}

/** Начать загрузку заранее (стол с ноутбуком показан). */
export const warmLockBg = load;

/** Картинка фона, когда загрузилась; до того и без медиа — null. */
export function useLockBg(): HTMLImageElement | null {
  return useSyncExternalStore(
    (f) => {
      subs.add(f);
      load();
      return () => subs.delete(f);
    },
    () => image,
    () => null,
  );
}
