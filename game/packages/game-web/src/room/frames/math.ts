import { type Camera, ROOM_FRAME, WALL_BOUNDS } from '@bunker/shared';
import { Euler, Matrix4, Quaternion, Vector3 } from 'three';
import { BOARD_SCALE, CORK_Y, type Pose, ROOM_M, type Room } from '../camera.ts';

/**
 * Расчёты кадров комнаты (T-34): камера игры (`Pose`, мир CSS в px) ↔ камера демо (метры, y вверх),
 * место кадра в окне, выбор опорных кадров пути. Отдельно от отрисовки — проверяется тестами.
 */

const NEAR = 0.03;
const FAR = 30;
const rad = (d: number) => (d * Math.PI) / 180;

/** Точка мира CSS (px) → комната демо (м). */
export const toDemo = ([x, y, z]: readonly [number, number, number], p: number): Vector3 =>
  new Vector3(x / p, CORK_Y - y / p, z / p + ROOM_M.deskFarZ);

/** Камера кадра: где стоит и куда смотрит (матрица мира) и проекция — те же, что у CSS-сцены. */
export function frameCamera(
  pose: Pose,
  room: Room,
): { world: Matrix4; proj: Matrix4; eye: Vector3 } {
  const eye = toDemo(pose.eye, room.p);
  // Порядок поворотов — как в демо (YXZ): поворот вокруг вертикали, затем наклон.
  const q = new Quaternion().setFromEuler(new Euler(rad(-pose.rx), rad(pose.ry), 0, 'YXZ'));
  const world = new Matrix4().compose(eye, q, new Vector3(1, 1, 1));
  const { width, height, oy } = room.vp;
  const proj = new Matrix4().set(
    (2 * room.p) / width,
    0,
    0,
    0,
    0,
    (2 * room.p) / height,
    // Точка схода ниже середины окна на oy px.
    (2 * oy) / height,
    0,
    0,
    0,
    -(FAR + NEAR) / (FAR - NEAR),
    (-2 * FAR * NEAR) / (FAR - NEAR),
    0,
    0,
    -1,
    0,
  );
  return { world, proj, eye };
}

/**
 * Кадр как фотография в окне: uv кадра = uv окна · (kx, ky) + (ox, oy). Середина кадра 16 : 9 — по
 * ширине в середине окна, низом у нижнего края окна; запас кадра уходит вверх и в стороны.
 */
export function frameInWindow(room: Room): [number, number, number, number] {
  const { width, height } = room.vp;
  const s = (2 * room.p * Math.tan(Math.PI / 8)) / ROOM_FRAME.safeHeight;
  const kx = width / (s * ROOM_FRAME.width);
  const ky = height / (s * ROOM_FRAME.height);
  return [kx, ky, 0.5 - kx / 2, 0];
}

/** Между какими опорными кадрами стоит камера: `u` — место на пути (0…1), `count` — число шагов. */
export function keyAt(u: number, count: number): { i: number; f: number } {
  const x = Math.max(0, Math.min(1, u)) * count;
  const i = Math.min(count - 1, Math.floor(x));
  return { i, f: x - i };
}

/** Плавная ступень (как smoothstep в шейдере). */
export const ss = (a: number, b: number, x: number): number => {
  const q = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return q * q * (3 - 2 * q);
};

/** Единиц мира доски на метр стены: мир доски по высоте — пробка. */
export const BOARD_UNITS =
  (WALL_BOUNDS.bottom - WALL_BOUNDS.top) / (ROOM_M.corkTop - ROOM_M.corkBottom);

/**
 * Поправка плиты доски под камеру доски. Плоскость доски (DOM размером с экран) висит на стене, а её
 * содержимое игрок двигает и приближает своей камерой: пробка плиты должна идти за листами. Точка
 * стены, куда попал луч взгляда (м от середины пробки, y вниз), — «показанная»; настоящая точка
 * плиты = показанная · k + (dx, dy). Для вида «вся доска» — k = 1, сдвига нет.
 */
export function plateFix(room: Room, cam: Camera): { k: number; dx: number; dy: number } {
  const { width, height } = room.vp;
  const perMetre = cam.zoom * BOARD_UNITS;
  const cx = (WALL_BOUNDS.left + WALL_BOUNDS.right) / 2;
  const cy = (WALL_BOUNDS.top + WALL_BOUNDS.bottom) / 2;
  return {
    k: room.p / (BOARD_SCALE * perMetre),
    dx: ((width / 2 - cam.x) / cam.zoom - cx) / BOARD_UNITS,
    dy: ((height / 2 - cam.y) / cam.zoom - cy) / BOARD_UNITS,
  };
}
