import { lazy, Suspense } from 'react';
import { roomShownOnce } from '../room/shown.ts';
import { useGame } from '../store.ts';

// Сцена 3D (three.js) — отдельным куском: стол открывается быстро. Кусок подгружается заранее —
// первая вещь в руках без ожидания ~1 МБ кода (R3-09): когда браузер свободен, но не позже полутора
// секунд после первого кадра комнаты. Одного «когда свободен» мало: после входа стол ещё грузит свои
// вещи (модели, картинки листов — этап 6 прогона), браузер занят, и кусок начинал грузиться только
// по щелчку — вещь в руках ждала его несколько секунд (прогон, этап 7: так падали тесты «после
// перезагрузки» ноутбука, телефона и стойки).
const loadScene = () => import('./HeldScene.tsx');
const HeldScene = lazy(loadScene);
if (typeof window !== 'undefined') {
  const idle = window.requestIdleCallback ?? ((fn: () => void) => window.setTimeout(fn, 2000));
  idle(() => void loadScene());
  void roomShownOnce().then(() => window.setTimeout(() => void loadScene(), 1500));
}

/**
 * Вещь в руках (этап 4a): конверт и коробка архива (A-260), изъятые устройства. Вещь вертят и
 * приближают мышью; щелчок по печати вскрывает конверт (документы выходят карточками и
 * вешаются на стену), щелчок по экрану включает устройство (в 4a — лист материала; экраны
 * устройств — этап 4c).
 */
export function HeldView() {
  const held = useGame((g) => g.held);
  if (!held) return null;
  return (
    <Suspense fallback={<div className="held held-loading" />}>
      <HeldScene key={`${held.type}:${held.id}`} held={held} />
    </Suspense>
  );
}
