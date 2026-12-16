/**
 * «Субтитры к записям» — настройка игры (ART-96 п. 3, ART-103; прогон, этап 10), как «уменьшить
 * движение»: галочка в «Настройках», хранится у игрока. Пока в записях нет звука (K8), реплики идут
 * субтитром всегда, независимо от галочки: иначе запись нечем «услышать».
 */
import { useSyncExternalStore } from 'react';

const KEY = 'bunker.subtitles';
/** Есть ли в сборке звук записей (K8): появится — субтитры станут по галочке. */
export const RECORDS_HAVE_SOUND = false;

const subs = new Set<() => void>();

/** Галочка «Субтитры к записям»: по умолчанию включена. */
export function subtitlesOn(): boolean {
  try {
    return localStorage.getItem(KEY) !== '0';
  } catch {
    return true;
  }
}

export function setSubtitles(on: boolean): void {
  try {
    localStorage.setItem(KEY, on ? '1' : '0');
  } catch {
    // Хранилище недоступно — настройка действует до перезагрузки.
  }
  for (const f of subs) f();
}

/** Показывать ли субтитры сейчас: без звука — всегда. */
export const subtitlesShown = () => !RECORDS_HAVE_SOUND || subtitlesOn();

export function useSubtitles(): boolean {
  return useSyncExternalStore(
    (f) => {
      subs.add(f);
      return () => subs.delete(f);
    },
    subtitlesShown,
    () => true,
  );
}
