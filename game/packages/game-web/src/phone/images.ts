import { mediaUrl, PHONE_ICONS, roomUrl } from '@bunker/shared';
import { useSyncExternalStore } from 'react';

/**
 * Картинки экрана телефона 48 (ART-105): обои — фото L949 (пока заглушка Z-B, ART-117: лента и
 * подпись нарисованы в самом файле) и четыре значка «дешёвое 3D». Грузятся один раз, заранее — вместе
 * с моделью телефона на столе (`warmPhoneImages`), чтобы в руках экран был сразу: и живой разметке,
 * и картинке экрана на модели. Нет файла (CI, чужая машина) — обои и значки рисует код.
 */
export type PhoneImage = 'wall' | (typeof PHONE_ICONS)[number];

/** Обои телефона в списке медиа: файл материала 48. */
export const PHONE_WALL = 'PH_wall_woman_yellow.stub';

const url = (key: PhoneImage) =>
  key === 'wall' ? mediaUrl(PHONE_WALL) : roomUrl(`phone_ic_${key}.png`);

const KEYS: readonly PhoneImage[] = ['wall', ...PHONE_ICONS];
const images = new Map<PhoneImage, HTMLImageElement>();
const subs = new Set<() => void>();
let asked = false;

function load() {
  if (asked || typeof Image === 'undefined') return;
  asked = true;
  for (const key of KEYS) {
    const im = new Image();
    im.decoding = 'async';
    const done = () => {
      images.set(key, im);
      for (const f of subs) f();
    };
    // Отдаём уже раскодированной: первый показ экрана — без заминки на разбор файла.
    im.onload = () => void (im.decode ? im.decode().then(done, done) : done());
    im.src = url(key);
  }
}

/** Начать загрузку заранее (стол с телефоном показан). */
export const warmPhoneImages = load;

const subscribe = (f: () => void) => {
  subs.add(f);
  load();
  return () => subs.delete(f);
};

/** Картинка, когда загрузилась; до того и без медиа — null. */
export function usePhoneImage(key: PhoneImage): HTMLImageElement | null {
  return useSyncExternalStore(
    subscribe,
    () => images.get(key) ?? null,
    () => null,
  );
}

/** Все картинки разом — для экрана на модели: меняется, когда пришла любая. */
export function usePhoneImages(): ReadonlyMap<PhoneImage, HTMLImageElement> {
  useSyncExternalStore(
    subscribe,
    () => images.size,
    () => 0,
  );
  return images;
}
