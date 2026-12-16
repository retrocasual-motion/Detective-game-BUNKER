import { DEVICES_ON_WALL, type DeskItem, deskGroupOf, INVENTORY_ID } from '@bunker/shared';
import { type ThreeEvent, useFrame, useThree } from '@react-three/fiber';
import { type RefObject, useEffect, useMemo, useRef, useState } from 'react';
import {
  Euler,
  type Object3D,
  PerspectiveCamera,
  Quaternion,
  Raycaster,
  Vector2,
  Vector3,
} from 'three';
import { reducedMotion } from '../motion.ts';
import { BOARD_SCALE, type Pose, type Room } from '../room/camera.ts';
import type { DeskObject } from '../room/decor.ts';
import { footprints } from './Occluders.tsx';
import { Paper, type PaperTarget } from './Paper.tsx';
import {
  boardPoint,
  corkBottom,
  deskPoint,
  deskToScreen,
  screenToDesk,
  screenToWall,
  syncCamera,
} from './space.ts';
import { markDeskTook } from './took.ts';
import {
  allowed,
  BOOK_TUCK,
  bookAt,
  bookStack,
  cornersOf,
  drapes,
  FOLDER_PREFIX,
  heights,
  isFolderPiece,
  nearestFree,
  overlap,
  type Piece,
  pileOf,
  plan,
  type Rect,
  scatter,
  sizeOf,
  topAt,
  type Zone,
} from './world.ts';

/**
 * 3D-стол игры (прототип автора 23.11, в игре с 24.11): листы и изъятые устройства, что лежат на
 * столе свободно (`PlayerState.desk`). Каждый кадр каждой вещи говорится, где ей быть (на столе, в
 * руке, у стены, в полёте). Комната и вещи следователя нарисованы игрой (`room/decor.ts`); здесь
 * они — невидимые преграды и заслонки (`Occluders`).
 *
 * Жесты — мышью по самим вещам (решения автора 23–24.11, `game/docs/DECISIONS.md`, DK-…):
 * - вещь: взял — чуть приподнята и плавно идёт над стопками, ни во что не врезаясь; кладётся там,
 *   где отпустили; на устройство лист ложится и полого прогибается по нему (DV-H);
 * - вещь не уходит со стола и не проходит сквозь вещи следователя: упёрлась — скользит вдоль;
 * - навести — чуть подсвечена; зажать и подержать — вместе со всем, что лежит на ней;
 * - щелчок — прочитать (лист) или взять в руки (устройство);
 * - дотащить за задний край стола (WL-A) — встаёт карточкой к доске; отпустить — висит там.
 */

export interface DeskMaterial {
  title: string;
  kind: string;
  body: string;
}

/** Подъём вещи в руке над тем, что под ней, м: чуть-чуть — видно, что взята (автор 23.11). */
const LIFT = 0.02;
/** Нижняя доля промежутка «задний край стола — низ доски», которая ещё считается столом. */
const DESK_SAFE = 0.2;
/** Запас на обратный путь у той же черты, px экрана: чтобы у черты не дёргалось. */
const WALL_HYST = 6;
/** Скорость перехода стол ↔ стена, 1/с (≈ 0,2 с, сразу с места). */
const WALL_RATE = 15;
/** Окно перестало меняться столько, мс, — тогда вещи за краем кадра переезжают в кадр (RS-A). */
const RESIZE_SETTLE_MS = 500;
/** Порог протяжки, px. */
const DRAG_PX = 4;
/** Полёт со стола на доску, мс: потом карточка — на стене игры. */
const FLY_MS = 750;
/**
 * Куда высыпается содержимое без своего места (м): свободное место перед игроком, правее стопки
 * папок (стол кадра комнаты, T-34g; прежде — середина стола, автор 25.11).
 */
const SPILL_AT = { x: 0.33, z: 0.7 };
/** Куда — изъятые устройства: середина у стены, за листами (крупные спереди закрыли бы стол). */
const DEVICES_AT = { x: -0.15, z: 0.3 };
/** Места устройств после вскрытия короба «Изъятое» (автор 26.11, снимок раскладки), м и радианы. */
const DEVICE_SPOTS: Record<string, { x: number; z: number; rot: number }> = {
  // Под стол кадра комнаты (T-34): приёмник — у стены между лампой и коробом 29 (там стоял короб
  // «Изъятое»), перед ним ноутбук; камера, телефон и ручка — левее, перед лампой, друг за другом:
  // мелкое не прячется за высоким приёмником.
  // Стойка — моделью, глубже прежней коробки (T-38): обе вещи — на три сантиметра ближе к игроку.
  '50': { x: -0.14, z: 0.135, rot: 0 },
  '47': { x: -0.12, z: 0.362, rot: 0 },
  '24': { x: -0.4, z: 0.245, rot: 0 },
  '48': { x: -0.4, z: 0.365, rot: -0.35 },
  '49': { x: -0.42, z: 0.475, rot: -0.05 },
};
/**
 * Сдвиг стопки листов от своего места, м (x, z): стартовая стопка и опись — как было; листы папки —
 * по задней обложке «книги», не выходя за её правый и ближний край (T-61: за краем — шнур телефона и
 * стакан; прежде листы свешивались с обложки на 3–8 мм).
 */
const SHEET_AT_SPOT: readonly [number, number] = [0.018, 0.006];
const SHEET_IN_BOOK: readonly [number, number] = [0.006, 0];
/** DV-H (автор 24.11 — в игру): лист ложится на устройство и полого прогибается по нему. */
const DRAPE = true;
/**
 * Устройства, на которые лист не ложится (автор 25.11: «радиопост слишком высокий… на него не
 * нужно класть»; на камеру и ноутбук — пока можно): для листа они — преграда, как вещи следователя.
 */
const TALL = new Set(['radio']);
const tall = (id: string) => TALL.has(DEVICE_KIND[id] ?? '');

/** Изъятые устройства на столе — формы без экранов (DESK_DEVICES). */
export const DEVICE_KIND: Record<string, string> = {
  '48': 'mobile',
  '49': 'pen',
  '24': 'camera',
  '47': 'laptop',
  '50': 'radio',
};

const UP = new Euler(Math.PI / 2, 0, 0);

interface Drag {
  /** Что в руке — снизу вверх. */
  ids: string[];
  /** Где лежали в начале протяжки. */
  base: Map<string, { x: number; z: number }>;
  /**
   * Высота каждой вещи над низом того, что в руке (папка с листами): стопка едет целиком, как лежала
   * (автор 27.11, снимок: листы над папкой разошлись лесенкой в воздухе).
   */
  rel: Map<string, number>;
  /** Точка стола под мышью в начале (на высоте подъёма). */
  grab0: { x: number; z: number };
  /** Сдвиг, который удалось сделать (в зоне). */
  off: { x: number; z: number };
  wall: { x: number; y: number } | null;
  /** Последняя точка доски под мышью — к ней уходит и от неё возвращается. */
  lastWall: { x: number; y: number } | null;
  /** Насколько вещь «на стене»: 0 — в руке над столом, 1 — у доски; меняется плавно. */
  w: number;
  vx: number;
  vz: number;
  /** Устройства, которых взятая вещь касалась в начале (лист под телефоном): не мешают, пока касается. */
  pass: Set<string>;
  /** Можно ли стоять со сдвигом — запомнено на эту протяжку (поиск пути проверяет много мест). */
  cache: Map<string, boolean>;
  cacheKey: string;
}

export { FOLDER_PREFIX, isFolderPiece };
/**
 * Папка на столе: где лежит стопка её листов — середина задней обложки (сохранение `folderAt` или
 * своё место); сама «книга» — левее на `BOOK_BACK` (T-39).
 */
export interface FolderOnDesk {
  id: string;
  label: string;
  x: number;
  z: number;
  rot: number;
  layer: number;
}
export type FolderPlaces = Record<string, { x: number; z: number; rot: number; layer: number }>;

interface Press {
  id: string;
  x0: number;
  y0: number;
  t0: number;
  pile: boolean;
  timer: number;
}

/** Карточка на доске: размер и место — в px доски (как у DOM-стены на виде «Стол»). */
export interface WallFit {
  /** Ширина карточки на доске, px. */
  cardW: number;
  /** Точка под мышью → середина карточки, целиком на пробке. */
  fit: (x: number, y: number) => { x: number; y: number };
}

export function Desk({
  room,
  pose,
  objects,
  materials,
  items,
  spillFrom,
  stackAt,
  wallFit,
  onRead,
  onSave,
  onHang,
  pointer,
  cursorEl,
  enabled,
  folders,
  hide,
  focusId = null,
}: {
  room: Room;
  pose: RefObject<Pose>;
  /** Вещи следователя (нарисованы игрой): преграды. */
  objects: DeskObject[];
  materials: Map<string, DeskMaterial>;
  /** Что лежит на столе (сохранение игрока); без места — только что высыпано. */
  items: readonly DeskItem[];
  /** Откуда высыпается то, у чего ещё нет места (конверт на столе), м. */
  spillFrom: (id: string) => { x: number; z: number } | null;
  /**
   * Где ложится стопка этого листа (VZ-A, A-288): у каждой папки своё место — на ней самой;
   * стартовые листы — своё. null — середина стола, как прежде.
   */
  stackAt: (id: string) => { x: number; z: number; book?: boolean } | null;
  wallFit: RefObject<WallFit>;
  onRead: (id: string) => void;
  /** Раскладка стола изменилась (положили, высыпали): сохранить; папки — где лежат. */
  onSave: (items: DeskItem[], folders: FolderPlaces) => void;
  /** Вещь долетела до доски: повесить на стену игры в эту точку (px доски, середина карточки). */
  onHang: (id: string, at: { x: number; y: number }) => void;
  /** Мышь в координатах экрана — её ведёт страница (протяжка идёт и за край холста). */
  pointer: RefObject<{ x: number; y: number }>;
  /** На чём показывать курсор «взять» (холст мышь не ловит — события идут через сцену). */
  cursorEl: RefObject<HTMLElement | null>;
  /**
   * Стол в покое (ничего не открыто, взгляд на столе): только тогда вещи берут. Луч на выключенном
   * столе обрезан (`compute`), но нажатие может прийти и так — проверка здесь надёжнее.
   */
  enabled: RefObject<boolean>;
  /** Открытые папки, где ещё лежат листы (UNP-A): вещи стола — тянут вместе с листами на них. */
  folders: readonly FolderOnDesk[];
  /**
   * Папка, которую только что открыли и читают (автор 27.11): она и её листы на столе невидимы, пока
   * открыт лист, — закрыли лист, и всё на месте сразу.
   */
  hide: string | null;
  /** Вещь выбрана с клавиатуры (RV-12) — подсвечена, как при наведении мышью. */
  focusId?: string | null;
}) {
  const { camera, scene, invalidate } = useThree();
  const { p } = room;
  // Камера стола — для зоны и протяжки (в покое у стола камера в этой позе).
  const deskCam = useMemo(() => {
    const c = new PerspectiveCamera();
    syncCamera(c, room.poses.desk, room);
    return c;
  }, [room]);

  const [pieces, setPieces] = useState<Piece[]>([]);
  const folderLabel = useMemo(() => new Map(folders.map((f) => [f.id, f.label])), [folders]);
  // Выбрали с клавиатуры — кадр (холст рисует по требованию).
  // biome-ignore lint/correctness/useExhaustiveDependencies: кадр — когда сменился выбор
  useEffect(() => invalidate(), [focusId]);
  const ps = useRef<Piece[]>([]);
  ps.current = pieces;
  const targets = useRef(new Map<string, PaperTarget>());
  const starts = useRef(new Map<string, { pos: Vector3; at: number }>());
  const drag = useRef<Drag | null>(null);
  const press = useRef<Press | null>(null);
  const hoverId = useRef<string | null>(null);
  const flying = useRef(new Map<string, { x: number; y: number; since: number }>());
  const [, setTick] = useState(0);

  const blocked = useMemo(() => footprints(room, objects), [room, objects]);
  const zone: Zone = useMemo(() => {
    const left = room.deskLeft / p + 0.01;
    const right = room.deskRight / p - 0.01;
    const near = room.deskNear / p - 0.01;
    return {
      inside: (x, z) => {
        if (x < left || x > right || z < 0.015 || z > near) return false;
        const s = deskToScreen(deskCam, room, x, z);
        return s.front && s.x > 6 && s.x < room.vp.width - 6 && s.y > 6 && s.y < room.vp.height - 6;
      },
      blocked,
    };
  }, [room, p, deskCam, blocked]);

  // Опись (04) — на планшете с зажимом (OPS-A).
  const kindOf = (id: string) =>
    isFolderPiece(id)
      ? 'folder'
      : id === INVENTORY_ID
        ? 'clipboard'
        : (DEVICE_KIND[id] ?? materials.get(id)?.kind ?? 'sheet');
  const save = (list: readonly Piece[]) =>
    onSave(
      list
        .filter((q) => !isFolderPiece(q.id))
        .map((q) => ({ id: q.id, x: q.x, z: q.z, rot: q.rot, layer: q.layer })),
      Object.fromEntries(
        list
          .filter((q) => isFolderPiece(q.id))
          .map((q) => [
            q.id.slice(FOLDER_PREFIX.length),
            { ...bookStack(q, q.rot), rot: q.rot, layer: q.layer },
          ]),
      ),
    );

  /**
   * Что лежит на вещи следователя — на ближайшее свободное место: листы и устройства — по одному
   * (стопка — вместе), раскрытая папка — со всем, что на ней лежит (без листов ей уходить нельзя).
   * Так бывает, когда на столе появилась вещь (эпилог, коробка из банка, короб пачек) и в старом
   * сохранении: стакан и шнур телефона стали преградой позже (T-61). Ничего не сдвинуто — null.
   */
  const settle = (
    list: readonly Piece[],
    skip: (id: string) => boolean,
    books = true,
  ): Piece[] | null => {
    const shift = new Map<string, { dx: number; dz: number }>();
    const put = (group: readonly Piece[]) => {
      const fix = nearestFree(group, zone, 1.2, 0.01);
      if (fix && (fix.dx || fix.dz)) for (const g of group) shift.set(g.id, fix);
    };
    for (const q of list) {
      if (!books || !isFolderPiece(q.id) || skip(q.id)) continue;
      if (allowed(q, { inside: () => true, blocked })) continue;
      const pile = pileOf(list, q.id);
      if (!pile.some((g) => skip(g.id))) put(pile);
    }
    const stacks = new Map<string, Piece[]>();
    for (const q of list) {
      if (isFolderPiece(q.id) || shift.has(q.id)) continue;
      stacks.set(q.stack, [...(stacks.get(q.stack) ?? []), q]);
    }
    for (const g of stacks.values()) {
      if (g.some((q) => skip(q.id))) continue;
      if (g.some((q) => blocked.some((b) => overlap(q, b)))) put(g);
    }
    if (!shift.size) return null;
    return list.map((q) => {
      const f = shift.get(q.id);
      return f ? { ...q, x: q.x + f.dx, z: q.z + f.dz } : q;
    });
  };

  // ── На столе появилась вещь следователя (эпилог, коробка из банка, короб пачек): листы и
  // устройства, что лежали на её месте, отходят на ближайшее свободное (иначе её не взять). ──
  // biome-ignore lint/correctness/useExhaustiveDependencies: только когда сменились вещи стола
  useEffect(() => {
    const d = drag.current;
    // Только то, что и сейчас лежит на столе: вещи стола и список листов часто меняются одним
    // обновлением (закрыли лист папки — прочитанное ушло на стену, папка сменила вид), а этот
    // пересчёт идёт раньше, чем стол уберёт ушедшие листы, — сохранять их снова нельзя.
    const here = new Set(items.map((it) => it.id));
    const still = (q: Piece) => isFolderPiece(q.id) || here.has(q.id) || flying.current.has(q.id);
    const next = settle(
      ps.current.filter(still),
      (id) => !!d?.ids.includes(id) || flying.current.has(id),
    );
    if (!next) return;
    ps.current = next;
    setPieces(next);
    save(next);
  }, [blocked]);

  // ── Окно стало меньше (вышли из полноэкранного, RV-3; RS-A, автор 27.11): камера держит в кадре
  // стол, видный при 16 : 9 (RS-B, room/camera.ts), — обычно двигать нечего. Что всё же за краем
  // кадра (старое сохранение, очень узкое окно), — в кадр, на ближайшее место, стопка целиком; только
  // когда окно перестало меняться, и сразу, без скольжения: пока тянут окно, стол не «ходит». ──
  const zoneNow = useRef(zone);
  zoneNow.current = zone;
  const snap = useRef<{ ids: Set<string>; until: number }>({ ids: new Set(), until: 0 });
  // Окно меняется (новая комната — новые px мира): всё, что лежит, — на новом месте сразу, вместе со
  // столом; иначе вещи доезжали за столом и «шатались» (автор 27.11).
  /** Что ложится вместе после протяжки (папка с листами): друг друга не держат по кадрам. */
  const landing = useRef<Set<string>>(new Set());
  const lastRoom = useRef(room);
  const roomSnapUntil = useRef(0);
  if (lastRoom.current !== room) {
    lastRoom.current = room;
    roomSnapUntil.current = performance.now() + 300;
  }
  // biome-ignore lint/correctness/useExhaustiveDependencies: только когда сменился кадр стола
  useEffect(() => {
    if (room.vp.width < 300 || room.vp.height < 200) return;
    const timer = window.setTimeout(() => {
      const z = zoneNow.current;
      const d = drag.current;
      const out = (q: Piece) => cornersOf(q).some(([x, zz]) => !z.inside(x, zz));
      const groups = new Map<string, Piece[]>();
      for (const q of ps.current) groups.set(q.stack, [...(groups.get(q.stack) ?? []), q]);
      const shift = new Map<string, { dx: number; dz: number }>();
      for (const g of groups.values()) {
        if (g.some((q) => d?.ids.includes(q.id) || flying.current.has(q.id)) || !g.some(out))
          continue;
        const fix = nearestFree(g, z, 1.2, 0.01);
        if (fix) for (const q of g) shift.set(q.id, fix);
      }
      if (!shift.size) return;
      snap.current = { ids: new Set(shift.keys()), until: performance.now() + 400 };
      const next = ps.current.map((q) => {
        const f = shift.get(q.id);
        return f ? { ...q, x: q.x + f.dx, z: q.z + f.dz } : q;
      });
      ps.current = next;
      setPieces(next);
      save(next);
      invalidate();
    }, RESIZE_SETTLE_MS);
    return () => window.clearTimeout(timer);
  }, [zone]);

  /** Стол уже разложен из сохранения (первая раскладка прошла). */
  const laidOnce = useRef(false);
  // ── Сохранение → стол: что лежит, где; без места — высыпать у конверта. ──
  // biome-ignore lint/correctness/useExhaustiveDependencies: пересчёт — только когда сменился стол игрока
  useEffect(() => {
    const d = drag.current;
    const mine = new Map(ps.current.map((q) => [q.id, q]));
    const busy = (id: string) => !!d?.ids.includes(id) || flying.current.has(id);
    const placed: Piece[] = [];
    const fresh: DeskItem[] = [];
    // Папки — первыми и под листами: листы лежат на них.
    for (const f of folders) {
      const own = mine.get(f.id);
      if (own && busy(f.id)) {
        placed.push(own);
        continue;
      }
      const [w, dd, t] = sizeOf('folder');
      placed.push({
        id: f.id,
        kind: 'folder',
        w,
        d: dd,
        t,
        ...bookAt(f, f.rot),
        rot: f.rot,
        cover: BOOK_TUCK,
        layer: f.layer,
        stack: f.id,
      });
    }
    for (const it of items) {
      const own = mine.get(it.id);
      if (own && busy(it.id)) placed.push(own);
      else if (it.x === undefined || it.z === undefined) fresh.push(it);
      else {
        const kind = kindOf(it.id);
        const [w, dd, t] = sizeOf(kind);
        placed.push({
          id: it.id,
          kind,
          w,
          d: dd,
          t,
          x: it.x,
          z: it.z,
          rot: it.rot ?? 0,
          layer: it.layer,
          stack: own?.stack ?? it.id,
        });
      }
    }
    // Летящие на стену — до прилёта на столе (в сохранении их уже может не быть).
    for (const id of flying.current.keys()) {
      const own = mine.get(id);
      if (own && !placed.some((q) => q.id === id)) placed.push(own);
    }
    let next = placed;
    if (fresh.length) {
      const now = performance.now();
      // Вылетает из конверта, ложится перед игроком — на свободную середину стола (автор 24.11).
      const from = spillFrom(fresh[0]?.id ?? '') ?? SPILL_AT;
      // Устройства — первыми, вторым рядом (дальше от игрока: мельче и не заслоняют), друг на
      // друга не ложатся; листы — перед игроком (их читают), сверху.
      const solid = (kind: string) => Object.values(DEVICE_KIND).includes(kind);
      // Радиопост (на него листы не ложатся) и крупные устройства — первыми: им достаются места у
      // стены (спереди заслонили бы полстола).
      const area = (kind: string) => (TALL.has(kind) ? 1 : 0) + sizeOf(kind)[0] * sizeOf(kind)[1];
      const pick = (dev: boolean) =>
        fresh
          .filter((it) => !!DEVICE_KIND[it.id] === dev)
          .map((it) => ({ id: it.id, kind: kindOf(it.id) }))
          .sort((a, b) => (dev ? area(b.kind) - area(a.kind) : 0));
      // Устройства обходят всё, что уже лежит (стопки, газету): под листами их не было бы видно.
      // Своё место каждого устройства (автор 26.11, снимок): приёмник сзади посередине, ноутбук перед
      // ним, камера и ручка правее, телефон справа. Занято — рядом, как прежде.
      const devs: Piece[] = [];
      const loose: { id: string; kind: string }[] = [];
      for (const it of pick(true)) {
        const at = DEVICE_SPOTS[it.id];
        const [w, d, t] = sizeOf(it.kind);
        const cand: Piece | null = at
          ? {
              id: it.id,
              kind: it.kind,
              w,
              d,
              t,
              x: at.x,
              z: at.z,
              rot: at.rot,
              layer: 0,
              stack: it.id,
            }
          : null;
        const free =
          cand && allowed(cand, zone) && ![...placed, ...devs].some((q) => overlap(q, cand));
        if (cand && free) devs.push(cand);
        else loose.push(it);
      }
      devs.push(...scatter(loose, zone, DEVICES_AT, 11, 0.1, [...placed, ...devs], () => true));
      // Листы — ровной стопкой (DC-B, автор 25.11: стопка «к прочтению», без веера): место — одно,
      // свободное от устройств; первый по описи — сверху. Чуть неровно, как сложенные руками.
      // Каждая группа — своей стопкой на своём месте (VZ-A, ST-B, OPS-A): стартовые листы, опись на
      // планшете, листы папки — не одной кучей.
      const flat = pick(false);
      const groups = new Map<string, typeof flat>();
      for (const it of flat) {
        const g = deskGroupOf(it.id);
        groups.set(g, [...(groups.get(g) ?? []), it]);
      }
      const sheets: Piece[] = [];
      for (const list of groups.values()) {
        // Своё место стопки (папка, стартовые) — ровно на нём, вдоль папки: листы лежат в открытой
        // папке, а не криво поверх неё (автор 26.11). Нет своего места — свободное у середины.
        const own = stackAt(list[0]?.id ?? '');
        const [ox, oz] = own?.book ? SHEET_IN_BOOK : SHEET_AT_SPOT;
        const spot = own
          ? // Чуть правее середины папки: слева виден корешок и край картона.
            { id: list[0]?.id ?? '', x: own.x + ox, z: own.z + oz, rot: 0 }
          : scatter(
              list.slice(0, 1),
              zone,
              SPILL_AT,
              7,
              0.06,
              [...placed, ...devs, ...sheets],
              solid,
            )[0];
        if (!spot) continue;
        sheets.push(
          ...list
            .map((it, k) => {
              const [w, d, t] = sizeOf(it.kind);
              const j = (n: number) => (((k * n) % 9) - 4) * 0.0012;
              return {
                id: it.id,
                kind: it.kind,
                w,
                d,
                t,
                x: spot.x + j(37),
                z: spot.z + j(53),
                rot: spot.rot + j(29) * 4,
                layer: 0,
                stack: spot.id,
              };
            })
            .reverse(),
        );
      }
      // Порядок укладки: что легло позже, то выше — первый лист описи сверху стопки.
      const base = Math.min(...fresh.map((it) => it.layer));
      const laid = [...devs, ...sheets].map((q, k) => ({ ...q, layer: base + k }));
      // Без полёта (автор 26.11: «из воздуха просто падают на стол — так не должно быть»): открытое
      // сразу лежит на своём месте — в папке, у короба, стартовая стопка — справа от газеты.
      void from;
      void now;
      next = [...placed, ...laid];
      save(next);
    }
    // Старое сохранение: вещь лежит там, где теперь преграда (стакан, шнур телефона — T-61).
    // «Книги» — только при первой раскладке: папку открыли — её «книга» ложится на стол на миг
    // раньше, чем из преград уходит она же закрытая, и съезжала бы от самой себя.
    const freed = settle(next, busy, !laidOnce.current);
    if (next.length) laidOnce.current = true;
    if (freed) {
      next = freed;
      save(next);
    }
    // Ушло со стола (на стену, в руки) — его цель больше не нужна.
    const here = new Set(next.map((q) => q.id));
    for (const id of targets.current.keys())
      if (!here.has(id) && !flying.current.has(id)) targets.current.delete(id);
    ps.current = next;
    setPieces(next);
  }, [items, folders]);

  const setCursor = (c: string) => {
    if (cursorEl.current) cursorEl.current.style.cursor = c;
  };

  const target = (id: string): PaperTarget => {
    let t = targets.current.get(id);
    if (!t) {
      t = {
        pos: new Vector3(),
        quat: new Quaternion(),
        scale: 1,
        stiff: 260,
        damp: 0.6,
        deskY: -room.deskY,
        forbidden: false,
        noShadow: false,
        hover: false,
        minY: Number.NEGATIVE_INFINITY,
        cur: new Vector3(),
        onDesk: true,
        drape: null,
        floorY: -room.deskY,
        mode: 'rest',
        carry: 0,
      };
      targets.current.set(id, t);
    }
    return t;
  };

  const onDesk = (t: PaperTarget, x: number, z: number, h: number, rot: number, tx = 0, tz = 0) => {
    t.pos.copy(deskPoint(room, x, z, h));
    t.quat.setFromEuler(new Euler(tx, rot, tz, 'YXZ'));
    t.scale = 1;
    t.noShadow = false;
  };

  const onWall = (t: PaperTarget, piece: Piece, bx: number, by: number, dz: number) => {
    t.pos.copy(boardPoint(room, bx, by, dz));
    t.quat.setFromEuler(UP);
    t.scale = (wallFit.current.cardW * BOARD_SCALE) / (piece.w * p);
    t.noShadow = true;
  };

  /**
   * Новый порядок укладки — сразу и в кадре: иначе один кадр «что под чем» считается по старому
   * порядку, и взятая вещь на миг врезается в соседнюю.
   */
  const relayer = (all: Piece[], layer: Map<string, number>) => {
    const next = all.map((q) => ({ ...q, layer: layer.get(q.id) ?? q.layer }));
    ps.current = next;
    setPieces(next);
  };

  /** Какую вещь взяло последнее нажатие (для проверок). */
  const lastDown = useRef<string | null>(null);
  // ── Нажали на вещь. ──
  const onDown = (id: string, e: ThreeEvent<PointerEvent>) => {
    if (!enabled.current || e.button !== 0 || drag.current || flying.current.has(id)) return;
    // Лист или устройство ближе нарисованной вещи — нажатие наше, не её кнопки (took.ts).
    markDeskTook();
    lastDown.current = id;
    const st: Press = {
      id,
      x0: e.clientX,
      y0: e.clientY,
      t0: performance.now(),
      // Стопку двигают только папкой (автор 27.11: «беру стопкой» удержанием — убрать): взял папку —
      // с ней всё, что на ней лежит; лист — один.
      pile: isFolderPiece(id),
      timer: 0,
    };
    press.current = st;
    if (st.pile) invalidate();
    setCursor('grabbing');
    const move = (ev: PointerEvent) => {
      if (ev.buttons === 0) return up();
      if (!drag.current && Math.hypot(ev.clientX - st.x0, ev.clientY - st.y0) > DRAG_PX) begin(st);
    };
    const up = () => {
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', up);
      window.removeEventListener('pointercancel', up);
      clearTimeout(st.timer);
      press.current = null;
      if (drag.current) drop();
      else if (performance.now() - st.t0 < 600) onRead(id);
      setCursor(hoverId.current ? 'grab' : '');
    };
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
    window.addEventListener('pointercancel', up);
  };

  // ── Протяжка началась: в руке вещь (или с тем, что на ней); она — поверх всего. ──
  const begin = (st: Press) => {
    clearTimeout(st.timer);
    const all = ps.current;
    const group = st.pile ? pileOf(all, st.id) : all.filter((q) => q.id === st.id);
    if (!group.length) return;
    const ids = group.map((q) => q.id);
    const grab0 = screenToDesk(deskCam, room, st.x0, st.y0, LIFT) ?? {
      x: group[0]?.x ?? 0,
      z: group[0]?.z ?? 0,
    };
    // Взял — всегда сверху всего (автор 23.11: «под низ положить нельзя»).
    let top = Math.max(0, ...all.map((q) => q.layer));
    const layer = new Map(ids.map((id) => [id, ++top]));
    const rest = heights(all);
    const low = Math.min(...ids.map((id) => rest.get(id) ?? 0));
    drag.current = {
      ids,
      base: new Map(group.map((q) => [q.id, { x: q.x, z: q.z }])),
      rel: new Map(ids.map((id) => [id, (rest.get(id) ?? 0) - low])),
      grab0,
      off: { x: 0, z: 0 },
      wall: null,
      lastWall: null,
      w: 0,
      vx: 0,
      vz: 0,
      cache: new Map(),
      cacheKey: '',
      pass: new Set(
        all
          .filter((q) => DEVICE_KIND[q.id] && !ids.includes(q.id))
          .filter((q) => group.some((g) => overlap(g, q)))
          .map((q) => q.id),
      ),
    };
    relayer(all, layer);
  };

  // ── Протяжка: вещь идёт за мышью, но только по зоне — упёрлась, скользит вдоль. Считается каждый
  // кадр и ещё раз в момент, когда отпустили: иначе при долгом кадре (слабая машина, программная
  // отрисовка) вещь ложилась там, где её застал прошлый кадр, а не там, где отпустили — и на стену
  // не уходила, если мышь довели до доски быстрее кадра. ──
  const follow = (d: Drag, dt: number) => {
    const all = ps.current;
    const m = pointer.current;
    const floor = screenToDesk(deskCam, room, m.x, m.y, 0);
    // Точка стены под мышью — и в промежутке между столом и доской (к доске её прижмёт fit).
    const bp = screenToWall(deskCam, room, m.x, m.y);
    if (bp) d.lastWall = bp;
    // Стол ↔ стена (автор 24.11): на стену — как только мышь ушла за задний край стола выше
    // нижней доли DESK_SAFE промежутка «край стола — низ доски»; эта доля — ещё стол. Назад —
    // ниже той же черты на WALL_HYST px, чтобы у черты не дёргалось.
    let line = Number.POSITIVE_INFINITY; // стол не под мышью — уже стена
    if (floor) {
      const edge = deskToScreen(deskCam, room, floor.x, 0).y;
      const bottom = bp ? boardPoint(room, bp.x, corkBottom(room)).project(deskCam) : null;
      const bottomY = bottom ? ((1 - bottom.y) / 2) * room.vp.height : edge;
      line = edge - DESK_SAFE * Math.max(0, edge - bottomY);
    }
    // Устройство на стену не уходит (DEVICES_ON_WALL): упирается в задний край стола.
    // Опись на планшете (OPS-A) — вещь стола, тоже не на стену.
    // Папка (с листами на ней) — вещь стола, на стену не уходит.
    const toWall =
      (DEVICES_ON_WALL || !d.ids.some((id) => DEVICE_KIND[id])) &&
      !d.ids.includes(INVENTORY_ID) &&
      !d.ids.some(isFolderPiece);
    if (!toWall) d.wall = null;
    else if (!d.wall && m.y < line && bp) d.wall = bp;
    else if (d.wall && m.y > line + WALL_HYST) d.wall = null;
    else if (d.wall) d.wall = bp ?? d.lastWall;
    // Переход плавный и лёгкий: сразу с места и мягко в конце (автор 24.11).
    const goal = d.wall ? 1 : 0;
    d.w += (goal - d.w) * (reducedMotion() ? 1 : 1 - Math.exp(-dt * WALL_RATE));
    if (Math.abs(goal - d.w) < 0.002) d.w = goal;
    const pt = d.wall ? null : screenToDesk(deskCam, room, m.x, m.y, LIFT);
    if (pt) {
      const rects = d.ids.flatMap((id) => {
        const pc = all.find((q) => q.id === id);
        const b = d.base.get(id);
        return pc && b ? [{ ...pc, x: b.x + d.off.x, z: b.z + d.off.z }] : [];
      });
      const want = { x: pt.x - d.grab0.x, z: pt.z - d.grab0.z };
      // Край стола, вещи следователя и устройства — не пройти: путь к мыши — в обход; над
      // бумагами — проходит. DV-H: лист (без устройств в руке) ложится и на устройства.
      const carriesDevice = d.ids.some((id) => DEVICE_KIND[id]);
      const devices = all.filter(
        (q) =>
          DEVICE_KIND[q.id] && !d.ids.includes(q.id) && (carriesDevice || !DRAPE || tall(q.id)),
      );
      for (const id of d.pass)
        if (!devices.some((q) => q.id === id && rects.some((r) => overlap(r, q))))
          d.pass.delete(id);
      // Устройства на пути — не преграда (автор 26.11: «тяну приёмник вперёд — ноутбук мешает, хочу
      // мимо»): вещь в руке проходит поверх них; отпустили на устройстве — встаёт рядом (drop).
      const obstacles: Piece[] = [];
      void devices;
      const ck = obstacles.map((q) => q.id).join(',');
      if (d.cacheKey !== ck) {
        d.cache = new Map();
        d.cacheKey = ck;
      }
      const full: Zone = { inside: zone.inside, blocked: [...zone.blocked, ...obstacles] };
      const base = rects.map((r) => ({ ...r, x: r.x - d.off.x, z: r.z - d.off.z }));
      const cache = d.cache;
      const ok = (ox: number, oz: number) => {
        const key = `${Math.round(ox * 2000)},${Math.round(oz * 2000)}`;
        let v = cache.get(key);
        if (v === undefined) {
          v = base.every((r) => allowed({ ...r, x: r.x + ox, z: r.z + oz }, full));
          cache.set(key, v);
        }
        return v;
      };
      const next = plan(ok, d.off, want, {
        // В обход — не быстрее мыши плюс 2 см за кадр (угол — за несколько кадров).
        maxPath: Math.hypot(want.x - d.off.x, want.z - d.off.z) + 0.02,
      });
      const mv = { dx: next.x - d.off.x, dz: next.z - d.off.z };
      d.off = next;
      const k = 1 - Math.exp(-dt * 14);
      d.vx += (mv.dx / dt - d.vx) * k;
      d.vz += (mv.dz / dt - d.vz) * k;
    } else {
      d.vx *= 0.8;
      d.vz *= 0.8;
    }
  };

  // ── Отпустили: лежит там, где отпустили (или висит на стене там, где отпустили). ──
  const drop = () => {
    const d = drag.current;
    drag.current = null;
    if (!d) return;
    // Мышь могла уйти дальше с прошлого кадра — место считается по тому, где отпустили.
    follow(d, 1 / 60);
    if (d.wall) {
      sendToWall(d.ids, d.wall);
      return;
    }
    // На устройство не кладут устройство — отпустили на нём, встаёт на ближнее свободное место.
    const all = ps.current;
    const rects = all
      .filter((q) => d.base.has(q.id))
      .map((q) => {
        const b = d.base.get(q.id) ?? q;
        return { ...q, x: b.x + d.off.x, z: b.z + d.off.z };
      });
    // Папка — жёсткая вещь (модель, T-39): на устройство, как и устройство, не ложится.
    const carries = [...d.base.keys()].some((id) => DEVICE_KIND[id] || isFolderPiece(id));
    const devices = all.filter(
      (q) => DEVICE_KIND[q.id] && !d.base.has(q.id) && (carries || !DRAPE || tall(q.id)),
    );
    const fix = nearestFree(rects, { inside: zone.inside, blocked: [...zone.blocked, ...devices] });
    const fx = fix?.dx ?? 0;
    const fz = fix?.dz ?? 0;
    const next = all.map((q) => {
      const b = d.base.get(q.id);
      return b ? { ...q, x: b.x + d.off.x + fx, z: b.z + d.off.z + fz } : q;
    });
    // Положили вместе (папка с листами) — одно движение на всех: ложатся вместе (автор 27.11).
    if (d.ids.length > 1) {
      const land = { dur: 0, t0: 0 };
      for (const id of d.ids) target(id).land = land;
      const ids = new Set(d.ids);
      landing.current = ids;
      window.setTimeout(() => {
        for (const id of d.ids) if (target(id).land === land) target(id).land = undefined;
        if (landing.current === ids) landing.current = new Set();
      }, 1500);
    }
    ps.current = next;
    setPieces(next);
    save(next);
  };

  // ── WL-A: на стену — туда, где отпустили; несколько — чуть вразбежку. ──
  const sendToWall = (ids: string[], at: { x: number; y: number }) => {
    const now = performance.now();
    // Сверху вниз: первым — верхний.
    [...ids].reverse().forEach((id, k) => {
      const { x, y } = wallFit.current.fit(at.x + k * 16, at.y + k * 12);
      flying.current.set(id, { x, y, since: now + k * 60 });
    });
    setTick((t) => t + 1);
  };

  // ── Наведение: чуть подсвечена, и только. ──
  const onOver = (id: string) => {
    if (drag.current) return;
    hoverId.current = id;
    if (!press.current) setCursor('grab');
    invalidate();
  };
  const onOut = (id: string) => {
    if (hoverId.current === id) hoverId.current = null;
    if (!press.current && !drag.current) setCursor('');
    invalidate();
  };

  const hCache = useRef<{
    key: Piece[] | null;
    drag: string;
    h: Map<string, number>;
    d: Map<string, Float32Array>;
  }>({
    key: null,
    drag: '',
    h: new Map(),
    d: new Map(),
  });

  // Для автотестов: где на экране вещи стола (вид «Стол»). Только в разработке (RV-68).
  useEffect(() => {
    if (!import.meta.env.DEV) return;
    const at = (x: number, z: number, h = 0) => {
      const v = deskPoint(room, x, z, h).project(deskCam);
      return { x: ((v.x + 1) / 2) * room.vp.width, y: ((1 - v.y) / 2) * room.vp.height };
    };
    const ray = new Raycaster();
    const ndc = new Vector2();
    const w = window as unknown as { __desk?: unknown };
    w.__desk = {
      // Для проверок: где каждая вещь сейчас и куда идёт (режим, высота цели и текущая).
      motion: () =>
        [...targets.current.entries()].map(([id, t]) => ({
          id,
          mode: t.mode,
          tx: Math.round(t.pos.x),
          tz: Math.round(t.pos.z),
          ty: Math.round(t.pos.y),
          cx: Math.round(t.cur.x),
          cz: Math.round(t.cur.z),
          cy: Math.round(t.cur.y),
          dist: Math.round(t.pos.distanceTo(t.cur)),
        })),
      // Видимая точка вещи: её часть, которую ничего не накрывает (на столе внахлёст).
      grab: (id: string) => {
        const pc = ps.current.find((q) => q.id === id);
        if (!pc) return null;
        const c = Math.cos(pc.rot);
        const sn = Math.sin(pc.rot);
        const pts: [number, number][] = [[0, 0]];
        for (let a = -0.45; a <= 0.451; a += 0.15)
          for (let b = -0.45; b <= 0.451; b += 0.15) pts.push([a, b]);
        let best: { x: number; z: number; far: number } | null = null;
        const top = (hCache.current.h.get(id) ?? 0) + pc.t;
        // Луч из камеры через эту точку экрана первым попадает в саму вещь: её не заслоняет ни
        // вещь следователя, ни устройство повыше перед ней.
        const seen = (x: number, z: number) => {
          const s = at(x, z, top);
          ray.setFromCamera(
            ndc.set((s.x / room.vp.width) * 2 - 1, -(s.y / room.vp.height) * 2 + 1),
            deskCam,
          );
          for (const h of ray.intersectObjects(scene.children, true)) {
            // Невидимые служебные меши (зоны захвата) и тени вещей не заслоняют.
            if (!h.object.visible || h.object.userData.shadow) continue;
            let o: Object3D | null = h.object;
            while (o && !o.name.startsWith('paper-')) o = o.parent;
            // Первым — меш без вещи (заслонка вещи следователя) или другая вещь: не видно.
            return o?.name === `paper-${id}`;
          }
          return false;
        };
        for (const [u, v] of pts) {
          const x = pc.x + u * pc.w * c + v * pc.d * sn;
          const z = pc.z - u * pc.w * sn + v * pc.d * c;
          if (topAt(ps.current, x, z)?.id !== id || !seen(x, z)) continue;
          const far = Math.min(
            1,
            ...ps.current.filter((q) => q.id !== id).map((q) => Math.hypot(q.x - x, q.z - z)),
          );
          if (!best || far > best.far) best = { x, z, far };
        }
        return best ? at(best.x, best.z, top) : null;
      },
      desk: (x: number, z: number) => at(x, z),
      // Высыпанное долетело (полёт из конверта — около секунды после старта, с запасом).
      settled: () => [...starts.current.values()].every((s) => performance.now() > s.at + 1500),
      pieces: () =>
        ps.current
          .filter((q) => !isFolderPiece(q.id))
          .map((q) => ({ id: q.id, x: q.x, z: q.z, w: q.w, d: q.d, rot: q.rot })),
      // Папки на столе (автор 27.11) — отдельно: проверки листов их не считают.
      folders: () =>
        ps.current
          .filter((q) => isFolderPiece(q.id))
          .map((q) => ({ id: q.id, x: q.x, z: q.z, w: q.w, d: q.d, layer: q.layer })),
      blocked: () => blocked,
      lastDown: () => lastDown.current,
      board: (bx: number, by: number) => {
        const v = boardPoint(room, bx, by).project(deskCam);
        return { x: ((v.x + 1) / 2) * room.vp.width, y: ((1 - v.y) / 2) * room.vp.height };
      },
    };
    return () => {
      w.__desk = undefined;
    };
  }, [room, deskCam, blocked, scene]);

  // ── Кадр: камера, затем цель каждой вещи. ──
  useFrame((_, dtRaw) => {
    syncCamera(camera as PerspectiveCamera, pose.current, room);
    const dt = Math.max(1 / 240, Math.min(dtRaw, 1 / 30));
    const all = ps.current;
    const d = drag.current;
    const dragKey = d ? d.ids.join(',') : '';
    const hc = hCache.current;
    if (hc.key !== all || hc.drag !== dragKey) {
      hc.key = all;
      hc.drag = dragKey;
      const list = d ? all.filter((q) => !d.ids.includes(q.id)) : all;
      // DV-H: лист над устройством лежит на своей высоте (по бумагам), а по устройству прогибается.
      // Папка — жёсткая (T-39): по устройству не прогибается, а лежит на нём целиком.
      const soft = (q: Piece) => !DEVICE_KIND[q.id] && !isFolderPiece(q.id);
      const over = DRAPE ? (up: Piece, low: Piece) => soft(up) && !!DEVICE_KIND[low.id] : undefined;
      hc.h = heights(list, over);
      hc.d = DRAPE ? drapes(list, hc.h, soft) : new Map();
    }

    // Протяжка: вещь идёт за мышью (follow).
    if (d) follow(d, dt);

    const now = performance.now();
    const pile = press.current?.pile ? pileOf(all, press.current.id).map((q) => q.id) : [];
    const deskY3 = -room.deskY;
    const onDeskNow = all.filter(
      (q) => !flying.current.has(q.id) && !(d?.wall && d.ids.includes(q.id)),
    );
    const rectNow = (q: Piece) => {
      const c = targets.current.get(q.id)?.cur;
      return c ? { ...q, x: c.x / p, z: c.z / p } : q;
    };
    const bottomNow = (q: Piece) => {
      const c = targets.current.get(q.id)?.cur;
      return c ? (c.y - deskY3) / p - q.t / 2 : 0;
    };
    // На чём лежит (или над чем идёт) вещь в этом месте: верх всего, что под ней ниже по порядку.
    // Что в руке (и что вместе ложится после протяжки), под собой не считается: стопка — одно
    // целое, не лесенка и не «догоняет» папку по кадру на слой.
    const inHand = new Set([...(d?.ids ?? []), ...landing.current]);
    const support = (q: Piece, r: Rect, papersOnly = false) => {
      let top = 0;
      for (const o of onDeskNow)
        if (
          o !== q &&
          !(inHand.has(q.id) && inHand.has(o.id)) &&
          o.layer < q.layer &&
          !(papersOnly && DEVICE_KIND[o.id]) &&
          overlap(r, rectNow(o))
        )
          top = Math.max(top, bottomNow(o) + o.t);
      return top;
    };
    // Над чем идёт то, что в руке (низ стопки): верх бумаг под любой её вещью — здесь и чуть вперёд,
    // куда несут (поднимается заранее). Одно на всю стопку — в этом кадре.
    let baseNow: number | null = null;
    const handBase = (dd: Drag, list: Piece[]) => {
      if (baseNow !== null) return baseNow;
      const sp = Math.hypot(dd.vx, dd.vz);
      const lead = Math.min(0.16, sp * 0.18);
      let under = 0;
      for (const id of dd.ids) {
        const q = list.find((o) => o.id === id);
        const b = dd.base.get(id);
        if (!q || !b) continue;
        const here = { ...q, x: b.x + dd.off.x, z: b.z + dd.off.z };
        const r0 = dd.rel.get(id) ?? 0;
        under = Math.max(under, support(q, here, true) - r0);
        if (sp > 0.02)
          for (const f of [0.35, 0.7, 1])
            under = Math.max(
              under,
              support(
                q,
                {
                  ...here,
                  x: here.x + (dd.vx / sp) * lead * f,
                  z: here.z + (dd.vz / sp) * lead * f,
                },
                true,
              ) - r0,
            );
      }
      baseNow = under;
      return under;
    };
    for (const pc of all) {
      const t = target(pc.id);
      // Высота стола в кадре меняется с окном: тень вещи считается от неё (иначе после смены окна
      // тень оставалась на прежней высоте — висела над вещами).
      t.deskY = deskY3;
      t.forbidden = false;
      t.minY = Number.NEGATIVE_INFINITY;
      t.hover = !d && (hoverId.current === pc.id || focusId === pc.id || pile.includes(pc.id));
      const fly = flying.current.get(pc.id);
      if (fly) {
        if (now < fly.since) continue;
        onWall(t, pc, fly.x, fly.y, 3);
        t.mode = 'air';
        t.stiff = 140;
        t.damp = 1;
        continue;
      }
      if (d?.ids.includes(pc.id)) {
        const k = d.ids.indexOf(pc.id);
        t.stiff = 900;
        t.damp = 1;
        const b = d.base.get(pc.id) ?? { x: pc.x, z: pc.z };
        const x = b.x + d.off.x;
        const z = b.z + d.off.z;
        t.mode = 'hand';
        // Высота — общая для всего, что в руке (handBase): только над бумагами, над устройствами вещь
        // в руке не взлетает (автор 27.11: у приёмника всё «плавало» вверх-вниз) — она и так рисуется
        // поверх всего; отпустили на устройстве — встаёт рядом (drop).
        const h = handBase(d, all) + LIFT + (d.rel.get(pc.id) ?? 0);
        onDesk(t, x, z, h + pc.t / 2, pc.rot);
        t.drape = null;
        t.floorY = deskY3 + support(pc, rectNow(pc), true) * p;
        t.carry = d.w;
        const wa = d.wall ?? d.lastWall;
        if (d.w > 0.001 && wa) {
          // Между столом и доской — смесь двух положений; лицом к себе, вертикально, как карточка
          // доски (автор 24.11: «видеть, куда кладу»); тень гаснет так же плавно.
          const n = d.ids.length - 1 - k;
          const deskPos = t.pos.clone();
          const deskQuat = t.quat.clone();
          const at = wallFit.current.fit(wa.x + n * 16, wa.y + n * 12);
          onWall(t, pc, at.x, at.y, 40 + k * 1.5);
          t.noShadow = false;
          t.pos.lerpVectors(deskPos, t.pos, d.w);
          t.quat.copy(deskQuat.slerp(t.quat, d.w));
          t.scale = 1 + (t.scale - 1) * d.w;
        }
        continue;
      }
      t.carry = 0;
      onDesk(t, pc.x, pc.z, (hc.h.get(pc.id) ?? 0) + pc.t / 2, pc.rot);
      t.mode = 'rest';
      // Переехала в кадр после смены окна (RS-A) — сразу, без скольжения.
      t.snap =
        roomSnapUntil.current > now || (snap.current.until > now && snap.current.ids.has(pc.id));
      t.drape = hc.d.get(pc.id) ?? null;
      const under = support(pc, rectNow(pc), DRAPE && !DEVICE_KIND[pc.id]);
      t.minY = deskY3 + (under + pc.t / 2) * p;
      t.floorY = deskY3 + under * p;
      t.stiff = 300;
      t.damp = 1;
    }

    // Долетели до стены — карточки на стене игры, вещи со стола убраны.
    const arrived: string[] = [];
    // «Уменьшить движение» (RV-6): со стола на доску — сразу.
    const flyMs = reducedMotion() ? 0 : FLY_MS;
    for (const [id, f] of flying.current) if (now - f.since > flyMs) arrived.push(id);
    if (arrived.length) {
      for (const id of arrived) {
        const f = flying.current.get(id);
        flying.current.delete(id);
        targets.current.delete(id);
        if (f) onHang(id, { x: f.x, y: f.y });
      }
      const next = ps.current.filter((q) => !arrived.includes(q.id));
      ps.current = next;
      setPieces(next);
    }
  });

  return (
    <>
      {pieces.map((pc) => {
        const m = materials.get(pc.id);
        return (
          <Paper
            key={pc.id}
            piece={pc}
            title={m?.title ?? folderLabel.get(pc.id) ?? pc.id}
            body={m?.body ?? ''}
            p={p}
            target={target(pc.id)}
            start={starts.current.get(pc.id)}
            onDown={onDown}
            onOver={onOver}
            onOut={onOut}
            hidden={!!hide && (pc.id === `${FOLDER_PREFIX}${hide}` || deskGroupOf(pc.id) === hide)}
          />
        );
      })}
    </>
  );
}
