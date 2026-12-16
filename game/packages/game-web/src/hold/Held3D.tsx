import { Canvas, invalidate, type ThreeEvent, useFrame, useThree } from '@react-three/fiber';
import {
  type ReactNode,
  type PointerEvent as ReactPointerEvent,
  type RefObject,
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  useSyncExternalStore,
} from 'react';
import { type Group, type Object3D, PerspectiveCamera, Quaternion, Vector3 } from 'three';
import { softPage } from '../desk3d/soft.ts';
import { useFreeArea } from '../device/deviceView.tsx';
import { useEscLayer } from '../esc.ts';
import { watchGl } from '../glLost.tsx';
import { wheelIntent, zoomFactor } from '../input.ts';
import { reducedMotion } from '../motion.ts';
import { MouseHints, PathBack } from '../ui/h1.tsx';
import { MAX_DT, SETTLED } from './animate.ts';
import { clampPitch, orient } from './orient.ts';
import { HAND_CAM_Z, type PropFrame, propMinZ, propScale } from './props/frame.ts';
import { HandLight } from './props/stage.tsx';
import { zoomStep } from './zoom.ts';

/**
 * Вещь в руках (этап 4a, решения автора 09.11): без меню и кнопок — всё руками.
 * Зажать и тянуть — вращать; колесо — ближе к той точке, что под курсором (не общий зум);
 * правая кнопка — как было, зажатое колесо — сдвинуть вещь (правка автора 10.11; прежде
 * «как было» — средняя); щелчок по самой вещи (печать, экран) — вскрыть или включить;
 * щелчок мимо, ✕ или Esc — положить. Лист и конверт только переворачиваются (лицо/оборот) и
 * ложатся ровно — читать всегда удобно; предметы вертятся свободно.
 */

export type HoldMode = 'free' | 'flip';

/**
 * Работа с частью вещи вплотную (стойка радиопоста, автор 12.11): вещь встаёт лицом, камера
 * подъезжает к этой части, вращение и приближение колесом выключены. Мировые координаты части
 * лицом к камере: центр, ширина, высота, z — где её лицевая плоскость; lift — насколько поднять её
 * над серединой (доля кадра), чтобы снизу осталось место для листа описания.
 */
export interface Focus {
  name: string;
  x?: number;
  y?: number;
  z?: number;
  w?: number;
  h?: number;
  lift?: number;
  /**
   * Рамка — по живому экрану (useScreenAnchor), а не по числам: камера подъезжает к экрану, пока
   * вещь разворачивается (телефон, ноутбук — WM-B).
   */
  track?: boolean;
  /** Какую долю кадра занять по ширине и высоте (по умолчанию 0,9 и 0,62). */
  fill?: [number, number];
  /**
   * Вещь-модель (T-37): как она стоит вплотную — не обязательно лицом (у проигрывателя клавиши на
   * боковой грани). Углы — как у поворота в руках, `roll` — крен вокруг оси «на зрителя» (кассету
   * кладут набок, чтобы прочесть дату).
   */
  pose?: { yaw: number; pitch: number; roll?: number };
  /**
   * Точка вещи-модели, к которой подъезжает камера, — в метрах модели (в её позе в руках); `w` и
   * `h` тогда тоже в метрах. Без неё рамка — в единицах сцены, как у прежних вещей.
   */
  at?: [number, number, number];
  /**
   * Рамка — к живому экрану вещи-модели (камера): на экране разметка, а не текстура, и граница
   * приближения текстур (0,16 мм на пиксель) не действует — иначе интерфейс вышел бы мелким.
   */
  close?: boolean;
}

/** Что творит мышь — общее для DOM-обёртки и сцены. */
interface Gesture {
  /** Сдвиг с прошлого кадра, px. */
  dx: number;
  dy: number;
  /** Сколько протянули с нажатия, px: больше порога — это был не щелчок. */
  moved: number;
  /** Отпустили — лист ложится к ближайшей стороне. */
  released: boolean;
  /** Прокрутки за кадр: точка и сила (> 0 — отдалить). */
  wheel: { x: number; y: number; zoom: number }[];
  reset: boolean;
  /** Сдвиг зажатым колесом с прошлого кадра, px. */
  panX: number;
  panY: number;
  /** За часть вещи взялись (тянут край картона) — вещь не вращается. */
  part: boolean;
}

/** Порог «щелчок, а не протяжка», px. */
const CLICK_PX = 5;
const CAM_Z = HAND_CAM_Z;
const MIN_Z = 1.2;
const ROT_PER_PX = 0.009;
/** Наклон вверх-вниз слабее поворота влево-вправо. */
const PITCH_SOFT = 0.75;
const ZOOM_STEP = 1.2;

const Y = new Vector3(0, 1, 0);

// ── Вещь в руках одна: её жест, «уйти» и активные части — на уровне модуля. ──

let gestureNow: RefObject<Gesture> | null = null;
let wrapNow: HTMLDivElement | null = null;

/**
 * Курсор над частью вещи (печать, экран, край картона): ставится на саму сцену — у неё свой
 * курсор «взять», курсор страницы под ним не виден. '' — снова «взять».
 */
export function setPartCursor(cursor: string) {
  if (wrapNow) wrapNow.style.cursor = cursor;
}
let leaveNow: ((then: () => void) => void) | null = null;

/**
 * Живой экран на вещи (регистратор): обычная разметка страницы «приклеена» к плоскости экрана —
 * каждый кадр она ставится и масштабируется по проекции плоскости. w, h — размер плоскости в её
 * координатах.
 */
let screenNow: { obj: Object3D; w: number; h: number } | null = null;
export function useScreenAnchor(ref: RefObject<Object3D | null>, w: number, h: number) {
  useEffect(() => {
    const obj = ref.current;
    if (!obj) return;
    screenNow = { obj, w, h };
    invalidate();
    return () => {
      if (screenNow?.obj === obj) screenNow = null;
      invalidate();
    };
  });
}

/**
 * Щелчок по части вещи — только если мышь почти не двигалась (иначе вещь вращали). Порог — только
 * для мыши: кнопка с клавиатуры срабатывает всегда, и после вращения мышью тоже (RV-37).
 */
export function onClickPart(fn: () => void) {
  return (e?: ThreeEvent<MouseEvent> | { stopPropagation(): void }) => {
    e?.stopPropagation();
    const mouse = !!e && 'nativeEvent' in e && (e.nativeEvent as MouseEvent).detail !== 0;
    if (!mouse || (gestureNow?.current.moved ?? 0) < CLICK_PX) fn();
  };
}

/** Часть вещи берёт протяжку себе (тянут край картона): вещь при этом не вращается. */
export function holdPart() {
  if (gestureNow) gestureNow.current.part = true;
}
/** Часть отпустила протяжку, не дожидаясь кнопки мыши (с клавиши повели дальше — это поворот). */
export function releasePart() {
  if (gestureNow) gestureNow.current.part = false;
}
/** Сколько протянули с нажатия, px (клавиша вещи: больше порога — это уже поворот). */
export const dragPx = () => gestureNow?.current.moved ?? 0;

/**
 * Колесо мыши забрала часть вещи (ручка настройки, колесо масштаба): вещь от него не приближается.
 * Обработчик части в сцене срабатывает раньше обёртки — та пропускает это событие.
 */
let wheelTaken = false;
export function takeWheel() {
  wheelTaken = true;
  setTimeout(() => {
    wheelTaken = false;
  }, 0);
}

/**
 * Сделать то, что убирает сцену (вскрыть, включить): сначала снять вещь, пока сцена жива,
 * потом действие.
 */
/** Нижняя полоса экрана под язычками (блокнот, папка запроса) — `--corner-height`, px. */
const BOTTOM_BAND_PX = 48;

export const afterLeaving = (then: () => void) => (leaveNow ? leaveNow(then) : then());

/**
 * Активная часть вещи (печать, экран): поверх неё — невидимая кнопка, которая идёт за ней по
 * экрану. Её нажимают с клавиатуры (Tab, Enter) и находят автотесты; мышью жмут саму часть.
 */
interface Spot {
  id: string;
  obj: Object3D;
  label: string;
  testId: string;
  onClick: () => void;
  /** Мышь над невидимой кнопкой: она лежит поверх части и забирает наведение у сцены. */
  onHover?: (on: boolean) => void;
  /** Кнопка не ловит мышь (только клавиатура и тесты): наведение и щелчок — у самой части. */
  passive?: boolean;
  /**
   * У части уже есть обычная кнопка в разметке (плеер под ручкой): эта — только отметка места для
   * мыши и автотестов, клавиатура и читалки её не видят.
   */
  silent?: boolean;
}
const spots = new Map<string, Spot>();
let spotList: Spot[] = [];
const spotListeners = new Set<() => void>();
/** Расставить кнопки частей по местам сейчас (сцена в руках жива) — см. `placeSpots` в `Rig`. */
let placeNow: (() => void) | null = null;
const changed = () => {
  spotList = [...spots.values()];
  for (const l of spotListeners) l();
  // Новой кнопке части нужно место: сразу — `placeNow` после разметки (Held3D), точно — кадр сцены.
  invalidate();
};

export function useSpot(ref: RefObject<Object3D | null>, spot: Omit<Spot, 'obj'>) {
  const { id, label, testId, passive, silent } = spot;
  const click = useRef(spot.onClick);
  click.current = spot.onClick;
  const hover = useRef(spot.onHover);
  hover.current = spot.onHover;
  // После каждой отрисовки: часть могла появиться позже (стопка переложенных листов) или пропасть.
  useEffect(() => {
    const obj = ref.current;
    const cur = spots.get(id);
    if (!obj) {
      if (cur) {
        spots.delete(id);
        changed();
      }
      return;
    }
    if (
      cur?.obj === obj &&
      cur.label === label &&
      cur.testId === testId &&
      cur.passive === passive &&
      cur.silent === silent
    )
      return;
    spots.set(id, {
      id,
      label,
      testId,
      obj,
      onClick: () => click.current(),
      onHover: (on) => hover.current?.(on),
      passive,
      silent,
    });
    changed();
  });
  useEffect(
    () => () => {
      spots.delete(id);
      changed();
    },
    [id],
  );
}

function Rig({
  gesture,
  mode,
  half,
  onSide,
  buttons,
  onBody,
  focus,
  area,
  screen,
  screenW,
  prop,
  children,
}: {
  gesture: RefObject<Gesture>;
  /** Вещь-модель в метрах: масштаб и границы — по кадру (T-37). */
  prop: PropFrame | null;
  mode: HoldMode;
  focus: Focus | null;
  area: RefObject<{ center: number; width: number }>;
  screen: RefObject<HTMLDivElement | null>;
  /** Ширина разметки экрана в её px (масштаб — по проекции). */
  screenW: number;
  /** Половина размера вещи — дальше камеру не уводим. */
  half: [number, number];
  onSide: (back: boolean) => void;
  buttons: RefObject<Map<string, HTMLButtonElement>>;
  /** Щелчок по самой вещи (не по части с обработчиком). */
  onBody: () => void;
  children: ReactNode;
}) {
  const group = useRef<Group>(null);
  const { camera, size, invalidate: redraw } = useThree();
  // Вещь-модель: единиц сцены на метр — по кадру (как в демо: 55 % высоты или 80 % ширины).
  const unit = prop ? propScale(prop.size, size.width / Math.max(1, size.height)) : 1;
  const lim: [number, number] = prop
    ? [(prop.size[1] * unit) / 2, (prop.size[0] * unit) / 2]
    : half;
  const minZ = prop ? propMinZ(unit, size.height) : MIN_Z;
  // Сцена рисуется по требованию (T-…): кадр — после смены пропсов (вплотную, режим) и на любой
  // ввод (жесты копятся в gesture и забираются кадром). Захват — до stopPropagation разметки.
  useEffect(() => {
    redraw();
  });
  useEffect(() => {
    const kick = (e: Event) => {
      // Мышь и колесо над живым экраном (разметка поверх вещи) сцену не меняют: шкалу регистратора
      // листают, по рабочему столу ноутбука водят — вещь под ними стоит, перерисовывать нечего.
      if (
        (e.type === 'pointermove' || e.type === 'wheel') &&
        (e.target as Element | null)?.closest?.('.held-screen')
      )
        return;
      redraw();
    };
    const opts = { capture: true, passive: true } as const;
    const types = ['pointerdown', 'pointermove', 'pointerup', 'wheel', 'keydown'] as const;
    for (const t of types) window.addEventListener(t, kick, opts);
    return () => {
      for (const t of types) window.removeEventListener(t, kick, opts);
    };
  }, [redraw]);
  const camTarget = useRef(new Vector3(0, 0, CAM_Z));
  // Свободный поворот: два угла без крена (orient.ts).
  const pitch = useRef(0);
  const yaw = useRef(0);
  const roll = useRef(0);
  const side = useRef(false);
  const tmp = useRef(new PerspectiveCamera());

  // Приблизить к точке под курсором: камера едет по лучу через курсор, точка остаётся под ним.
  const zoomAt = (x: number, y: number, zoom: number) => {
    const factor = zoomFactor(zoom, ZOOM_STEP);
    const cam = tmp.current;
    cam.copy(camera as PerspectiveCamera);
    cam.position.copy(camTarget.current);
    cam.updateMatrixWorld();
    const dir = new Vector3(x, y, 0.5).unproject(cam).sub(camTarget.current).normalize();
    const p = camTarget.current.clone().addScaledVector(dir, -camTarget.current.z / dir.z);
    const next = zoomStep(camTarget.current, p, factor, { minZ, maxZ: CAM_Z, half: lim });
    camTarget.current.copy(next);
  };

  const wasFocused = useRef(false);
  /** Поворот позы «вплотную», уже добавленный к углу (чтобы не прибавлять его каждый кадр). */
  const posed = useRef<number | null>(null);
  /** Что уже записано в стили экрана и кнопок: писать только изменения (иначе — раскладка каждый кадр). */
  const written = useRef(new WeakMap<HTMLElement, string>());
  // Кнопки активных частей — за частями; у отвёрнутой от камеры части кнопки нет. `fresh` — только
  // что появившиеся кнопки, до кадра сцены: им ставится одно место, а «видна или отвёрнута» решает
  // кадр — поза вещи к этому мигу может быть прежней (отошли от части, вещь ещё не довернулась).
  const placeSpots = (fresh = false) => {
    for (const s of spots.values()) {
      const b = buttons.current.get(s.id);
      if (!b) continue;
      if (fresh && written.current.has(b)) continue;
      const pos = s.obj.getWorldPosition(new Vector3());
      const normal = new Vector3(0, 0, 1).applyQuaternion(
        s.obj.getWorldQuaternion(new Quaternion()),
      );
      const facing = normal.dot(camera.position.clone().sub(pos)) > 0;
      const p = pos.project(camera);
      const left = (((p.x + 1) / 2) * size.width).toFixed(1);
      const top = (((1 - p.y) / 2) * size.height).toFixed(1);
      if (fresh) {
        b.style.left = `${left}px`;
        b.style.top = `${top}px`;
        continue;
      }
      const place = facing ? `${left} ${top}` : '';
      if (written.current.get(b) === place) continue;
      written.current.set(b, place);
      b.style.display = facing ? 'block' : 'none';
      if (facing) {
        b.style.left = `${left}px`;
        b.style.top = `${top}px`;
      }
    }
  };
  // Новая кнопка получает место сразу, как появилась в разметке (T-57), а не со следующим кадром
  // сцены: до кадра она стояла в углу экрана, и щелчок по ней попадал мимо вещи — вещь клали.
  const placing = useRef(placeSpots);
  placing.current = placeSpots;
  useEffect(() => {
    const place = () => placing.current(true);
    placeNow = place;
    return () => {
      if (placeNow === place) placeNow = null;
    };
  }, []);
  useFrame((_, dt) => {
    const g = gesture.current;
    // Отошли от части — камера обратно, вещь снова в руках целиком.
    if (!focus && wasFocused.current) {
      camTarget.current.set(0, 0, CAM_Z);
      roll.current = 0;
    }
    wasFocused.current = !!focus;
    if (focus) {
      // Вплотную: вещь лицом, камера у части; мышь крутит ручки, а не вещь.
      g.dx = 0;
      g.dy = 0;
      g.panX = 0;
      g.panY = 0;
      g.wheel.length = 0;
      g.reset = false;
      const turn = Math.round((yaw.current - (posed.current ?? 0)) / (2 * Math.PI)) * 2 * Math.PI;
      posed.current = focus.pose?.yaw ?? 0;
      yaw.current = turn + posed.current;
      pitch.current = focus.pose?.pitch ?? 0;
      roll.current = focus.pose?.roll ?? 0;
      const tan = Math.tan((30 * Math.PI) / 360);
      let { x = 0, y = 0, z = 0, w = 1, h = 1 } = focus;
      if (focus.at) {
        // Точка модели — там, где она окажется, когда вещь встанет в позу «вплотную».
        const p = new Vector3(...focus.at)
          .multiplyScalar(unit)
          .applyQuaternion(pose(yaw.current, pitch.current, roll.current));
        x = p.x;
        y = p.y;
        z = p.z;
        w *= unit;
        h *= unit;
      }
      const a = screenNow;
      if (focus.track && a) {
        const c = a.obj.getWorldPosition(new Vector3());
        const tl = a.obj.localToWorld(new Vector3(-a.w / 2, a.h / 2, 0));
        const br = a.obj.localToWorld(new Vector3(a.w / 2, -a.h / 2, 0));
        x = c.x;
        y = c.y;
        z = c.z;
        w = Math.abs(br.x - tl.x);
        h = Math.abs(tl.y - br.y);
      }
      // Свободное место между папкой запроса и блокнотом (они лежат сверху).
      const free = area.current;
      const aspect = free.width / Math.max(1, size.height);
      const [fw, fh0] = focus.fill ?? [0.9, 0.62];
      // Вплотную вещь не заходит на нижнюю полосу, где лежит язычок «Блокнот» (RV-89: на 1366
      // язычок закрывал часы ноутбука): по высоте — не ниже верха язычка, с запасом.
      const fh = Math.min(fh0, 1 - (2 * (BOTTOM_BAND_PX + 10)) / Math.max(1, size.height));
      // Вещь-модель: и вплотную не ближе границы приближения (0,16 мм на пиксель, ART-121).
      const d = Math.max(
        w / (fw * 2 * tan * aspect),
        h / (fh * 2 * tan),
        prop && focus.at && !focus.close ? minZ : 0,
      );
      const perPx = (2 * d * tan) / Math.max(1, size.height);
      camTarget.current.set(
        x - (free.center - size.width / 2) * perPx,
        y - (focus.lift ?? 0) * 2 * d * tan,
        z + d,
      );
    }
    if (g.part) {
      g.dx = 0;
      g.dy = 0;
    }
    if (g.panX || g.panY) {
      // Сдвиг зажатым колесом: вещь едет за мышью (камера — обратно), не дальше края вещи.
      const per = (2 * camTarget.current.z * Math.tan((30 * Math.PI) / 360)) / size.height;
      const t = camTarget.current;
      t.x = Math.max(-lim[0], Math.min(lim[0], t.x - g.panX * per));
      t.y = Math.max(-lim[1], Math.min(lim[1], t.y + g.panY * per));
      g.panX = 0;
      g.panY = 0;
    }
    if (g.dx || g.dy) {
      if (mode === 'flip') yaw.current += g.dx * ROT_PER_PX;
      else {
        yaw.current += g.dx * ROT_PER_PX;
        // Наклон к игроку — мягче поворота: вещь не уходит в неудобный ракурс (правка автора 09.11).
        pitch.current = clampPitch(pitch.current + g.dy * ROT_PER_PX * PITCH_SOFT);
      }
      g.dx = 0;
      g.dy = 0;
    }
    if (g.released) {
      g.released = false;
      // Лист ложится ровно: лицом или оборотом, как ближе.
      if (mode === 'flip') yaw.current = Math.round(yaw.current / Math.PI) * Math.PI;
    }
    for (const w of g.wheel.splice(0)) zoomAt(w.x, w.y, w.zoom);
    if (g.reset) {
      g.reset = false;
      pitch.current = 0;
      yaw.current = Math.round(yaw.current / (2 * Math.PI)) * 2 * Math.PI;
      camTarget.current.set(0, 0, CAM_Z);
    }
    if (!focus) posed.current = null;
    const k = reducedMotion() ? 1 : 1 - Math.exp(-Math.min(dt, MAX_DT) * 12);
    const target =
      mode === 'flip'
        ? new Quaternion().setFromAxisAngle(Y, yaw.current)
        : pose(yaw.current, pitch.current, roll.current);
    group.current?.quaternion.slerp(target, k);
    camera.position.lerp(camTarget.current, k);
    camera.updateMatrixWorld();
    // Ещё едет — нужен следующий кадр; доехала — сцена стоит, пока что-то не изменится.
    const q = group.current?.quaternion;
    if (
      camera.position.distanceTo(camTarget.current) > SETTLED ||
      (q && q.angleTo(target) > SETTLED)
    )
      redraw();
    // Какой стороной вещь к игроку: у листа — лицо или оборот, у вещи-модели — по повороту вокруг
    // своей оси (папка дела — модель, T-39: обложку открывают только с лица).
    const back = Math.cos(yaw.current) < 0;
    if (back !== side.current) {
      side.current = back;
      onSide(back);
    }
    // Живой экран — по проекции плоскости, когда она встала лицом к камере.
    const el = screen.current;
    if (el) {
      const a = screenNow;
      let place = '';
      let scale = '';
      if (focus && a) {
        const q = a.obj.getWorldQuaternion(new Quaternion());
        const n = new Vector3(0, 0, 1).applyQuaternion(q);
        if (n.z > 0.999) {
          const tl = a.obj.localToWorld(new Vector3(-a.w / 2, a.h / 2, 0)).project(camera);
          const br = a.obj.localToWorld(new Vector3(a.w / 2, -a.h / 2, 0)).project(camera);
          const left = ((tl.x + 1) / 2) * size.width;
          const right = ((br.x + 1) / 2) * size.width;
          const top = ((1 - tl.y) / 2) * size.height;
          // Сдвиг и масштаб одним transform (без left/top — без раскладки); округление — чтобы
          // камера, подъехавшая почти до места, не двигала экран на доли пикселя каждый кадр.
          const k = ((right - left) / screenW).toFixed(4);
          place = `translate(${left.toFixed(1)}px, ${top.toFixed(1)}px) scale(${k})`;
          scale = k;
        }
      }
      if (written.current.get(el) !== place) {
        written.current.set(el, place);
        if (place) el.style.transform = place;
        // Масштаб — и разметке экрана: сетка пикселей ноутбука идёт в точках экрана игрока.
        if (scale) el.style.setProperty('--screen-scale', scale);
        el.style.visibility = place ? 'visible' : 'hidden';
      }
    }
    placeSpots();
  });

  // Вся вещь — попадание: щелчок по бумаге или корпусу не «мимо» и вещь не кладёт; кладёт только
  // щелчок по пустому месту (ST4-NOMENU; R3-02 — R3F ловит лучом лишь меши с обработчиками).
  // Вплотную щелчок по корпусу мимо части — как прежде, снова вещь в руках (onBody).
  return (
    // biome-ignore lint/a11y/noStaticElementInteractions: 3D-группа, не DOM; с клавиатуры — кнопки частей и ✕
    <group
      ref={group}
      onClick={(e) => {
        e.stopPropagation();
        if (gesture.current.moved < CLICK_PX) onBody();
      }}
    >
      {prop ? <group scale={unit}>{children}</group> : children}
    </group>
  );
}

const Z = new Vector3(0, 0, 1);
/** Поворот вещи: два угла без крена (`orient`) и, если надо, крен вокруг её оси «на зрителя». */
const pose = (yaw: number, pitch: number, roll: number) =>
  roll
    ? orient(yaw, pitch).multiply(new Quaternion().setFromAxisAngle(Z, roll))
    : orient(yaw, pitch);

export interface Held3DProps {
  mode: HoldMode;
  half: [number, number];
  label: string;
  /** Подпись внизу (лист пачки «18 из 41»). */
  caption?: string;
  onClose: () => void;
  /** Работа с частью вещи вплотную; Esc, щелчок мимо или ✕ — onUnfocus (снова вещь в руках). */
  focus?: Focus | null;
  onUnfocus?: () => void;
  /** Разметка живого экрана (useScreenAnchor) и её ширина в px. */
  screen?: ReactNode;
  screenW?: number;
  /** Правая кнопка на экране — его (меню файла на ноутбуке), а не «отойти». */
  screenMenu?: boolean;
  /** Что ещё лежит поверх сцены вплотную (лист описания). */
  extra?: ReactNode;
  /** Кнопка действия внизу, пока вещь в руках («Вставить диск в компьютер», A-272). */
  action?: ReactNode;
  /** Цель на столе за вещью (дисковод для диска в руках, UX-3): своя разметка, поверх сцены. */
  overlay?: ReactNode;
  /**
   * Вещь-модель из `design/props-web` (T-37): размеры в метрах — сцена сама подбирает масштаб,
   * границы сдвига и приближения (не ближе 0,16 мм на пиксель) и ставит свет рук вместо ровного.
   */
  prop?: PropFrame;
  children: ReactNode;
}

/** Сцена с вещью и жесты мыши; сама вещь — children (формы из shapes.tsx). */
export default function Held3D({
  mode,
  half,
  label,
  caption,
  onClose: close,
  focus = null,
  onUnfocus,
  screen,
  screenW = 1000,
  screenMenu = false,
  extra,
  action,
  overlay,
  prop,
  children,
}: Held3DProps) {
  const screenEl = useRef<HTMLDivElement>(null);
  const free = useFreeArea();
  const area = useRef(free);
  area.current = free;
  const gesture = useRef<Gesture>({
    dx: 0,
    dy: 0,
    moved: 0,
    released: false,
    wheel: [],
    reset: false,
    panX: 0,
    panY: 0,
    part: false,
  });
  const wrap = useRef<HTMLDivElement>(null);
  const buttons = useRef(new Map<string, HTMLButtonElement>());
  const list = useSyncExternalStore(
    (l) => {
      spotListeners.add(l);
      return () => spotListeners.delete(l);
    },
    () => spotList,
  );
  // Кнопки только что появились в разметке — по местам до того, как их увидит мышь или тест.
  // biome-ignore lint/correctness/useExhaustiveDependencies: расставить — именно когда сменился список
  useLayoutEffect(() => {
    placeNow?.();
  }, [list]);
  // Положить: сначала убрать вещь, пока сцена жива, потом сцену.
  const [leaving, setLeaving] = useState(false);
  const leave = (then: () => void) => {
    setLeaving(true);
    requestAnimationFrame(() => requestAnimationFrame(then));
  };
  gestureNow = gesture;
  leaveNow = leave;
  wrapNow = wrap.current;
  const onClose = () => {
    if (focus && onUnfocus) {
      onUnfocus();
      return;
    }
    if (!leaving) leave(close);
  };
  const closeNow = useRef(onClose);
  closeNow.current = onClose;

  // Esc — верхний слой (2b-П1): лист, вынутый из вещи, закрывается первым, вещь — вторым. В поле
  // ввода (подпись метки) Esc — его.
  useEscLayer(true, () => closeNow.current());

  // Протяжку ведём по окну: кнопка может уйти за край вещи и даже экрана.
  const onPointerDown = (e: ReactPointerEvent) => {
    const g = gesture.current;
    // Правая кнопка — вернуть как было (правка автора 10.11; прежде — средняя); вплотную —
    // отойти: снова вещь в руках (правка автора 17.11).
    if (e.button === 2) {
      e.preventDefault();
      if (focus && onUnfocus) onUnfocus();
      else g.reset = true;
      return;
    }
    // Зажатое колесо — сдвинуть вещь (правка автора 10.11).
    if (e.button === 1) {
      e.preventDefault();
      let at = { x: e.clientX, y: e.clientY };
      const pan = (ev: PointerEvent) => {
        // Кнопку отпустили вне окна (Alt+Tab) — протяжка кончилась (R3-08).
        if (ev.buttons === 0) return stop();
        g.panX += ev.clientX - at.x;
        g.panY += ev.clientY - at.y;
        at = { x: ev.clientX, y: ev.clientY };
      };
      const stop = () => {
        window.removeEventListener('pointermove', pan);
        window.removeEventListener('pointerup', stop);
        window.removeEventListener('pointercancel', stop);
        window.removeEventListener('blur', stop);
      };
      window.addEventListener('pointermove', pan);
      window.addEventListener('pointerup', stop);
      window.addEventListener('pointercancel', stop);
      window.addEventListener('blur', stop);
      return;
    }
    if (e.button !== 0) return;
    g.moved = 0;
    let last = { x: e.clientX, y: e.clientY };
    const move = (ev: PointerEvent) => {
      // Кнопку отпустили вне окна (Alt+Tab) — вещь не крутится дальше за мышью (R3-08).
      if (ev.buttons === 0) return up();
      g.dx += ev.clientX - last.x;
      g.dy += ev.clientY - last.y;
      g.moved += Math.abs(ev.clientX - last.x) + Math.abs(ev.clientY - last.y);
      last = { x: ev.clientX, y: ev.clientY };
    };
    const up = () => {
      g.released = true;
      g.part = false;
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', up);
      window.removeEventListener('pointercancel', up);
      window.removeEventListener('blur', up);
    };
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
    window.addEventListener('pointercancel', up);
    window.addEventListener('blur', up);
  };

  return (
    <div
      ref={(el) => {
        wrap.current = el;
        wrapNow = el;
      }}
      role="application"
      className="held"
      data-testid="held"
      data-side="front"
      data-focus={focus?.name ?? ''}
      aria-label={label}
      onPointerDown={onPointerDown}
      onWheel={(e) => {
        const r = wrap.current?.getBoundingClientRect();
        if (!r) return;
        if (wheelTaken) {
          wheelTaken = false;
          return;
        }
        // Тачпад (TP-C): два пальца — сдвинуть вещь (как зажатое колесо), щипок — приблизить.
        const intent = wheelIntent(e);
        if ('pan' in intent) {
          gesture.current.panX -= intent.pan[0];
          gesture.current.panY -= intent.pan[1];
          return;
        }
        gesture.current.wheel.push({
          x: ((e.clientX - r.left) / r.width) * 2 - 1,
          y: -((e.clientY - r.top) / r.height) * 2 + 1,
          zoom: intent.zoom,
        });
      }}
      // Колесо-кнопка в браузере включает автопрокрутку — здесь она не нужна.
      onMouseDown={(e) => {
        if (e.button === 1) e.preventDefault();
      }}
      onContextMenu={(e) => e.preventDefault()}
    >
      <Canvas
        camera={{ position: [0, 0, CAM_Z], fov: 30 }}
        dpr={[1, 2]}
        // Без видеокарты сглаживания краёв нет (T-55): у программной отрисовки оно удваивает цену
        // кадра — вещь в руках шла 70–110 мс на кадр вместо 30–60.
        gl={{ antialias: !softPage() }}
        frameloop="demand"
        onCreated={watchGl}
        onPointerMissed={(e) => {
          // Только щелчок левой: правая — «как было» или «отойти» (её «мимо» — не «положить»).
          if (e.type !== 'click') return;
          if (gesture.current.moved < CLICK_PX) onClose();
        }}
      >
        {prop ? (
          <HandLight frame={prop} />
        ) : (
          <>
            <ambientLight intensity={0.8} />
            <directionalLight position={[2, 3, 5]} intensity={1.3} />
            <directionalLight position={[-3, -1, -4]} intensity={0.6} />
          </>
        )}
        <Rig
          prop={prop ?? null}
          gesture={gesture}
          mode={mode}
          half={half}
          buttons={buttons}
          onBody={() => {
            if (focus && onUnfocus) onUnfocus();
          }}
          focus={focus}
          area={area}
          screen={screenEl}
          screenW={screenW}
          onSide={(back) => {
            if (wrap.current) wrap.current.dataset.side = back ? 'back' : 'front';
          }}
        >
          {leaving ? null : children}
        </Rig>
      </Canvas>
      {screen && (
        <div
          ref={screenEl}
          className="held-screen"
          style={{ width: screenW }}
          // Экран — интерфейс: щелчок по нему не «мимо»; правая кнопка — отойти (как везде вплотную).
          onPointerDown={(e) => {
            if (e.button !== 2 || screenMenu) e.stopPropagation();
          }}
          onWheel={(e) => e.stopPropagation()}
        >
          {screen}
        </div>
      )}
      {list.map((s) => (
        <button
          key={s.id}
          ref={(b) => {
            if (b) buttons.current.set(s.id, b);
            else buttons.current.delete(s.id);
          }}
          type="button"
          className={s.passive ? 'held-spot held-spot-passive' : 'held-spot'}
          data-testid={s.testId}
          aria-label={s.label}
          aria-hidden={s.silent || undefined}
          tabIndex={s.silent ? -1 : undefined}
          onClick={onClickPart(s.onClick)}
          onPointerEnter={() => s.onHover?.(true)}
          onPointerLeave={() => s.onHover?.(false)}
        />
      ))}
      {caption && (
        <p className="held-caption" data-testid="held-caption">
          {caption}
        </p>
      )}
      {focus && extra}
      {/* Кнопка — интерфейс, не «мимо»: щелчок по ней вещь не кладёт. */}
      {action && (
        <div className="held-action-wrap" onPointerDown={(e) => e.stopPropagation()}>
          {action}
        </div>
      )}
      {overlay}
      {focus ? (
        // Вплотную к экрану или части вещи (DV-B2, ART-81): поверх экрана ничего нет — подпись внизу
        // слева, «▼ Отодвинуть» по центру нижней строки.
        <>
          <p className="h1-device-name" data-testid="held-where">
            <span>{label.split(/ (?:из|—|·) /)[0]}</span>
            {screen ? <span>Экран</span> : null}
          </p>
          <button
            type="button"
            className="h1-btn h1-device-back"
            data-testid="held-close"
            aria-label="Отодвинуть (Esc)"
            onPointerDown={(e) => e.stopPropagation()}
            onClick={onClose}
          >
            <span className="nav-glyph">▼</span>
            Отодвинуть
          </button>
        </>
      ) : (
        <>
          {/* Путь вместо ✕ (IN-E, ART-81): «ESC Стол / вещь» — это и есть «положить». */}
          <PathBack name={label} label="Положить" testId="held-close" onBack={onClose} />
          <MouseHints
            items={[
              { button: 'left', text: 'Вращать' },
              { button: 'wheel', text: 'Ближе' },
              { button: 'right', text: 'Как было' },
            ]}
          />
        </>
      )}
    </div>
  );
}
