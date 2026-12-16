import { frameScale, ROOM_FRAME, type View } from '@bunker/shared';

/**
 * Комната следователя — готовый кадр из лёгкой страницы демо (ART-127, T-34; прежде — серая заглушка,
 * R-A). Решение автора 08.11 («Стена»): два вида. «Стол» — от первого лица, сидя за столом: стол в
 * перспективе, за ним на стене пробковая доска. «Стена» — доска с рамой во весь кадр (рабочая
 * поверхность). Переход — камера идёт к доске по прямой, вещи стола уходят навстречу, за края кадра.
 *
 * Комната — как в демо, в метрах (`ROOM_M`): стол 1,88 × 0,92 м, верх 0,77 м; стена — в 0,43 м за
 * дальним краем стола; пробка 1,87 × 0,86 м. Камера стола: глаз в 47 см над столом и в 71 см перед
 * ближним краем, вниз 11°, угол 45° по высоте кадра 16 : 9 (вариант автора 03.12).
 *
 * Координаты CSS: x вправо, y вниз, z к зрителю, px; 1 м = p. Начало координат: середина пробки по x и
 * y, дальний край стола по z (стена — в z = wallZ < 0). Камера = сдвиг точки схода · translateZ(p) ·
 * rotateX(−rx) · rotateY(−ry) · translate(−глаз). Доска — DOM размером с экран, увеличенная в s раз
 * (scale). В позе «Стена» глаз стоит в s·p от стены: камера × доска проецируется ровно на экран, и в
 * покое 3D снимается без скачка (текст чёткий, мышь работает как на плоском экране).
 *
 * Кадр снят с запасом: середина 16 : 9 видна целиком в окне любой формы и стоит у нижнего края окна
 * (ниже стол не дорисован). В окне выше 16 : 9 точка схода поэтому ниже середины окна — `Viewport.oy`.
 */

export type Op =
  | ['translate', number, number, number]
  | ['rotateX', number]
  | ['rotateY', number]
  | ['scale', number];

export interface Pose {
  /** Глаз, px. */
  eye: [number, number, number];
  /** Наклон вниз, градусы. */
  rx: number;
  /** Поворот влево, градусы. */
  ry: number;
}

export type Viewport = {
  width: number;
  height: number;
  /** Точка схода ниже середины окна на столько px (середина кадра 16 : 9 стоит у нижнего края окна). */
  oy?: number;
};

/** Комната демо, метры (`lite.json`, `desk.json`; y — вверх от пола, z — от середины стола к зрителю). */
export const ROOM_M = {
  /** Стол: полуширина, глубина, высота столешницы. */
  deskHalfW: 0.94,
  deskDepth: 0.92,
  deskTop: 0.77,
  /** Пробка доски: полуширина, низ, верх. */
  corkHalfW: 0.93574,
  corkBottom: 0.73026,
  corkTop: 1.5928,
  /** Стена — за дальним краем стола на столько. */
  wallGap: 0.88924 - 0.46,
  /** Дальний край стола в координатах демо (z). */
  deskFarZ: -0.46,
  /** Глаз: за столом, у доски, у телефона (координаты демо). */
  eyeDesk: [0, 1.24, 1.17],
  eyeWall: [0, 1.16153, 0.5235862935575902],
  eyePhone: [0.6233048508282097, 1.110964957873614, 0.2620505559163512],
  /** Наклон вниз за столом и у телефона, поворот к телефону (вправо), градусы. */
  pitchDesk: 11,
  pitchPhone: 58,
  yawPhone: 21.772396214971284,
} as const;

/** Середина пробки по высоте, м от пола: начало координат комнаты по y. */
export const CORK_Y = (ROOM_M.corkBottom + ROOM_M.corkTop) / 2;

/** Доска в мире — экран, увеличенный в столько раз: расстояние от глаза у доски до стены, м. */
export const BOARD_SCALE = ROOM_M.eyeWall[2] - ROOM_M.deskFarZ + ROOM_M.wallGap;

/**
 * Перспектива CSS, px (и точек на метр): угол 45° по высоте середины кадра 16 : 9.
 */
export const perspectiveFor = (vp: Viewport): number =>
  (ROOM_FRAME.safeHeight * frameScale(vp)) / 2 / Math.tan(Math.PI / 8);

/** Насколько точка схода ниже середины окна, px. */
export const originShift = (vp: Viewport): number =>
  vp.height / 2 - (ROOM_FRAME.safeHeight * frameScale(vp)) / 2;

/** Стол и комната, px. */
export interface Room {
  p: number;
  /** Окно; `oy` — сдвиг точки схода (нужен `toScreen`). */
  vp: Required<Viewport>;
  /** Половины плоскости доски (DOM размером с экран, увеличенный в BOARD_SCALE раз). */
  boardHalfW: number;
  boardHalfH: number;
  /** Половины пробки. */
  corkHalfW: number;
  corkHalfH: number;
  /** Стена (z < 0): доска висит на ней. */
  wallZ: number;
  /** Верх столешницы (y). */
  deskY: number;
  /** Ближний к игроку край стола (z); дальний — z = 0. */
  deskNear: number;
  deskLeft: number;
  deskRight: number;
  /** Позы камеры: вид «Стол», «Стена» и вплотную к телефону следователя (6a-3). */
  poses: Record<CameraSpot, Pose>;
}

/** Куда смотрит камера: виды комнаты и телефон на столе крупно. */
export type CameraSpot = View | 'phone';

/**
 * Телефон следователя на столе (6a-3, DP-A; места — из кадра демо, `scene.js`): центр (x, z от
 * дальнего края стола), ширина, глубина, высота корпуса, м; `yaw` — поворот корпуса, градусы
 * (передом к следователю, сидящему левее). Верх корпуса — плоскость с кнопками (DOM в той же
 * 3D-сцене, что доска).
 */
export const DESK_PHONE = { x: 0.7, z: 0.53, w: 0.19, d: 0.2324, h: 0.074, scale: 1, yaw: -21.77 };

const rad = (d: number) => (d * Math.PI) / 180;

/** Точка демо (м) → мир CSS (px). */
const fromDemo = ([x, y, z]: readonly [number, number, number], p: number): Pose['eye'] => [
  x * p,
  (CORK_Y - y) * p,
  (z - ROOM_M.deskFarZ) * p,
];

export function roomFor(view: Viewport): Room {
  const vp = { width: view.width, height: view.height, oy: originShift(view) };
  const p = perspectiveFor(vp);
  const wallZ = -ROOM_M.wallGap * p;
  return {
    p,
    vp,
    boardHalfW: (BOARD_SCALE * vp.width) / 2,
    boardHalfH: (BOARD_SCALE * vp.height) / 2,
    corkHalfW: ROOM_M.corkHalfW * p,
    corkHalfH: ((ROOM_M.corkTop - ROOM_M.corkBottom) / 2) * p,
    wallZ,
    deskY: (CORK_Y - ROOM_M.deskTop) * p,
    deskNear: ROOM_M.deskDepth * p,
    deskLeft: -ROOM_M.deskHalfW * p,
    deskRight: ROOM_M.deskHalfW * p,
    poses: {
      desk: { eye: fromDemo(ROOM_M.eyeDesk, p), rx: ROOM_M.pitchDesk, ry: 0 },
      // У доски середина пробки — в середине окна; точка схода общая для всех поз (oy), поэтому глаз
      // стоит ниже середины пробки на oy · s: плоскость стены выглядит так же, как с глазом по центру.
      wall: { eye: [0, vp.oy * BOARD_SCALE, wallZ + BOARD_SCALE * p], rx: 0, ry: 0 },
      phone: {
        eye: fromDemo(ROOM_M.eyePhone, p),
        rx: ROOM_M.pitchPhone,
        ry: -ROOM_M.yawPhone,
      },
    },
  };
}

/**
 * Проход к доске (демо, итерация 25; автор 04.12: «чтобы камера походила вперёд… мимо них, и они за
 * кадром остаются»): у доски глаз стоит над ближним краем стола, и вещи стола закрыли бы доску —
 * поэтому в пути всё, что стоит на столе, уходит навстречу камере на `WALK[...]` метров за весь путь и
 * остаётся за краями кадра. Длина зависит от формы окна: в широком окне по бокам видно больше
 * комнаты (числа сняты полной страницей демо, `lite.json` → `path.wx.ga`).
 */
const WALK: readonly (readonly [number, number])[] = [
  [16 / 9, 0.7853896595013098],
  [1.9, 0.816061114642718],
  [2, 0.8383676274728334],
  [2.1, 0.8585879599119249],
  [2.2, 0.8770043954542973],
  [2.3, 0.893819401819072],
  [2.4, 0.909233157653449],
];

/** На сколько метров вещи стола уходят навстречу камере за весь путь к доске. */
export function walkLength(vp: Viewport): number {
  const first = WALK[0] as readonly [number, number];
  const last = WALK[WALK.length - 1] as readonly [number, number];
  const a = Math.max(first[0], Math.min(last[0], vp.width / vp.height));
  let i = 0;
  while (i < WALK.length - 2 && a > (WALK[i + 1] as readonly [number, number])[0]) i++;
  const [a0, g0] = WALK[i] as readonly [number, number];
  const [a1, g1] = WALK[i + 1] as readonly [number, number];
  return g0 + ((g1 - g0) * (a - a0)) / (a1 - a0);
}

/** Где камера на пути к доске: 0 — за столом, 1 — у доски (по ходу глаза вперёд). */
export function walkU(pose: Pose, room: Room): number {
  const z0 = room.poses.desk.eye[2];
  const z1 = room.poses.wall.eye[2];
  return Math.max(0, Math.min(1, (z0 - pose.eye[2]) / (z0 - z1)));
}

/** Где камера на пути к телефону: 0 — за столом, 1 — у телефона (по ходу глаза вправо). */
export function flyU(pose: Pose, room: Room): number {
  return Math.max(0, Math.min(1, pose.eye[0] / room.poses.phone.eye[0]));
}

/**
 * Камера для вещей стола на пути к доске: вещи ушли навстречу на `walkLength · u` — то же, что глаз
 * ближе к стене на столько же. За столом и на пути к телефону — сама поза.
 */
export function thingsPose(pose: Pose, room: Room): Pose {
  const u = walkU(pose, room);
  if (u <= 0) return pose;
  return {
    ...pose,
    eye: [pose.eye[0], pose.eye[1], pose.eye[2] - walkLength(room.vp) * u * room.p],
  };
}

/** Длительность перехода стол ↔ стена, мс (MOVE-A; плавнее — правка автора 10.11, было 450). */
export const TRANSITION_MS = 600;
/** К телефону и обратно — медленнее (автор 10.12: при 0,6 с наклон камеры укачивает). */
export const PHONE_MS = 800;

/** Доска: на стене, середина пробки — в начале координат по x и y, увеличена в s раз. */
export const boardOps = (room: Room): Op[] => [
  ['translate', 0, 0, room.wallZ],
  ['scale', BOARD_SCALE],
];

export function poseOps({ eye, rx, ry }: Pose, p: number, oy = 0): Op[] {
  return [
    ['translate', 0, oy, p],
    ['rotateX', -rx],
    ['rotateY', -ry],
    ['translate', -eye[0], -eye[1], -eye[2]],
  ];
}

/** Промежуточная поза: t = 0 … 1 (на концах — ровно сами позы, без погрешности сложения). */
export const lerpPose = (a: Pose, b: Pose, t: number): Pose =>
  t <= 0
    ? a
    : t >= 1
      ? b
      : {
          eye: [0, 1, 2].map(
            (i) => (a.eye[i] ?? 0) + ((b.eye[i] ?? 0) - (a.eye[i] ?? 0)) * t,
          ) as Pose['eye'],
          rx: a.rx + (b.rx - a.rx) * t,
          ry: a.ry + (b.ry - a.ry) * t,
        };

/**
 * Плавный разгон и торможение камеры — синусом (правка автора 10.11): пиковая скорость в
 * полтора раза выше средней (у прежней кубической — втрое), движение мягче.
 */
export const easeCamera = (t: number): number => (1 - Math.cos(Math.PI * t)) / 2;

export type Vec3 = [number, number, number];

/** Точка мира → координаты камеры CSS (зритель в z = p), та же цепочка, что poseOps. */
export function toCamera([x, y, z]: Vec3, { eye, rx, ry }: Pose, p: number): Vec3 {
  const dx = x - eye[0];
  const dy = y - eye[1];
  const dz = z - eye[2];
  const cy = Math.cos(rad(-ry));
  const sy = Math.sin(rad(-ry));
  const x1 = dx * cy + dz * sy;
  const z1 = -dx * sy + dz * cy;
  const cx = Math.cos(rad(-rx));
  const sx = Math.sin(rad(-rx));
  const y2 = dy * cx - z1 * sx;
  const z2 = dy * sx + z1 * cx;
  return [x1, y2, z2 + p];
}

/** Координаты камеры → экран (перспектива CSS; точка схода — середина окна, ниже на `vp.oy`). */
export const toScreen = ([x, y, z]: Vec3, p: number, vp: Viewport) => {
  const k = p / (p - z);
  return { x: vp.width / 2 + x * k, y: vp.height / 2 + (vp.oy ?? 0) + y * k };
};

const n = (v: number) => Number(v.toFixed(4));

export const toCss = (ops: Op[]): string =>
  ops
    .map((op) => {
      if (op[0] === 'translate') return `translate3d(${n(op[1])}px, ${n(op[2])}px, ${n(op[3])}px)`;
      if (op[0] === 'scale') return `scale(${n(op[1])})`;
      return `${op[0]}(${n(op[1])}deg)`;
    })
    .join(' ');

/** Координаты камеры → мир: обратное к toCamera. */
function fromCamera([a, b, c]: Vec3, { eye, rx, ry }: Pose, p: number): Vec3 {
  const cx = Math.cos(rad(-rx));
  const sx = Math.sin(rad(-rx));
  const y2 = b;
  const z2 = c - p;
  const dy = y2 * cx + z2 * sx;
  const z1 = -y2 * sx + z2 * cx;
  const cy = Math.cos(rad(-ry));
  const sy = Math.sin(rad(-ry));
  const dx = a * cy - z1 * sy;
  const dz = a * sy + z1 * cy;
  return [eye[0] + dx, eye[1] + dy, eye[2] + dz];
}

/**
 * Точка экрана → точка на доске (в пикселях доски-экрана, от её левого верхнего угла) или
 * null, если луч взгляда не попадает в доску. Нужна, чтобы со стола бросить лист на доску.
 */
export function screenToBoard(
  pt: { x: number; y: number },
  pose: Pose,
  room: Room,
): { x: number; y: number } | null {
  const { p, vp } = room;
  const viewer = fromCamera([0, 0, p], pose, p);
  const onScreen = fromCamera([pt.x - vp.width / 2, pt.y - vp.height / 2 - vp.oy, 0], pose, p);
  const dz = onScreen[2] - viewer[2];
  if (Math.abs(dz) < 1e-9) return null;
  const t = (room.wallZ - viewer[2]) / dz;
  if (t <= 0) return null;
  const wx = viewer[0] + (onScreen[0] - viewer[0]) * t;
  const wy = viewer[1] + (onScreen[1] - viewer[1]) * t;
  const x = wx / BOARD_SCALE + vp.width / 2;
  const y = wy / BOARD_SCALE + vp.height / 2;
  if (x < 0 || y < 0 || x > vp.width || y > vp.height) return null;
  return { x, y };
}
