import { DESK_PHONE } from '../room/camera.ts';

/**
 * Телефон следователя (6a-3, DP-A): размеры — из сцены демо (`design/props-web/desk-demo/scene.js`,
 * ART-127): корпус 190 × 232 мм, верх наклонён к следователю (сзади 74 мм, спереди 30), трубка слева
 * вдоль корпуса, справа — экранчик, три служебные клавиши и 12 цифровых. Всё, что лежит на наклонном
 * верхе, задано в его осях: x — вправо, y — вверх по склону (к стене), метры от середины верха.
 *
 * С кадрами комнаты телефон виден в самом кадре; здесь — плоские слои на его верхе в той же 3D-сцене
 * (`PhoneFace`): текст экранчика, зоны щелчка кнопок и трубки. Без кадров (нет медиа) телефон
 * рисуется брусками (`phoneParts` → `decor.ts`), цифры — теми же слоями.
 */

/** Как выглядит телефон сейчас: снята ли трубка, какая кнопка утоплена. */
export interface PhoneLook {
  offHook: boolean;
  pressed: string | null;
  /** Горит ли лампа вызова (входящий звонок, в такт звону; ART-118). */
  ring?: boolean;
}
export const PHONE_IDLE: PhoneLook = { offHook: false, pressed: null };

export type PartColor =
  | 'body'
  | 'ridge'
  | 'handset'
  | 'key'
  | 'bezel'
  | 'lcd'
  | 'cradle'
  | 'lamp'
  | 'lampOn';

/** Брусок: центр (x, z стола), ширина, глубина, высота, высота низа над столом; поворот корпуса. */
export interface Part {
  x: number;
  z: number;
  w: number;
  d: number;
  h: number;
  lift: number;
  color: PartColor;
  /** Поворот вокруг вертикали, градусы, вокруг (pivot). */
  yaw?: number;
  pivot?: [number, number];
}

/** Плоская зона на наклонном верхе: середина (x вправо, y вверх по склону), размер, высота над верхом. */
export interface Spot {
  x: number;
  y: number;
  w: number;
  d: number;
  lift: number;
  /** Экранчик приподнят к следователю: наклон вокруг нижнего края, рад, и где этот край (y). */
  tilt?: { rad: number; y0: number };
}

const { x: CX, z: CZ, w: W, d: L } = DESK_PHONE;
/** Высота корпуса сзади и спереди. */
const HB = DESK_PHONE.h;
const HF = 0.03;
/** Наклон верха и его длина по склону. */
const SLOPE = Math.atan((HB - HF) / L);
const LS = L / Math.cos(SLOPE);

/** Верх телефона в комнате: середина (над столом), наклон, поворот корпуса. */
export const PHONE_TOP = { x: CX, z: CZ, h: (HB + HF) / 2, slope: SLOPE, yaw: DESK_PHONE.yaw };

const X = (u: number) => (u - 0.5) * W;
const Y = (v: number) => (0.5 - v) * LS;
/** Зона по долям верха: u — слева направо, v — от стены к следователю. */
const zone = (u0: number, v0: number, u1: number, v1: number, lift = 0): Spot => ({
  x: X((u0 + u1) / 2),
  y: Y((v0 + v1) / 2),
  w: (u1 - u0) * W,
  d: (v1 - v0) * LS,
  lift,
});

export const KEYS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#'] as const;
/** Столбцы и строки цифровых клавиш, служебные клавиши над ними (доли верха). */
const KU = [
  [0.459, 0.584],
  [0.616, 0.741],
  [0.773, 0.898],
] as const;
const KV = [
  [0.355, 0.446],
  [0.471, 0.561],
  [0.586, 0.677],
  [0.701, 0.79],
] as const;
const FU = [
  [0.4675, 0.5755],
  [0.626, 0.731],
  [0.7825, 0.8885],
] as const;
const FV = [0.248, 0.3] as const;
/** Клавиши над цифрами: стереть знак, сброс всего номера (V1-A), повтор. */
const SOFT = { erase: 0, reset: 1, redial: 2 } as const;
const LCD = [0.438, 0.08, 0.793, 0.177] as const;
/** Планка экранчика: наклонена к следователю на 0,2 рад вокруг нижнего края. */
const DISPLAY = [0.405, 0.045, 0.962, 0.208] as const;
/** Лампа вызова: линза на планке экранчика справа от него (как в кадре комнаты, `live.ring`). */
const RING_LAMP = [0.835, 0.092, 0.93, 0.162] as const;
const KEY_H = 0.0026;
const KEY_PRESSED = 0.0008;
/** Трубка: середина, полуширина, полудлина. */
const HS = { x: X(0.21), y: 0.001, hw: 0.0305, hl: 0.1085 };
/** Снятая трубка (без кадров): приподнята. */
const HS_UP = 0.03;

const keyZone = (k: string, look: PhoneLook): Spot => {
  const i = KEYS.indexOf(k as (typeof KEYS)[number]);
  const u = KU[i % 3] as readonly [number, number];
  const v = KV[Math.floor(i / 3)] as readonly [number, number];
  return zone(u[0], v[0], u[1], v[1], look.pressed === k ? KEY_PRESSED : KEY_H);
};

/** Где надписи и зоны щелчка — на наклонном верхе. */
export function phoneSpots(look: PhoneLook = PHONE_IDLE) {
  const keys = Object.fromEntries(KEYS.map((k) => [k, keyZone(k, look)])) as Record<
    (typeof KEYS)[number],
    Spot
  >;
  const soft = Object.fromEntries(
    Object.entries(SOFT).map(([id, col]) => {
      const u = FU[col] as readonly [number, number];
      return [id, zone(u[0], FV[0], u[1], FV[1], 0.0018)];
    }),
  ) as Record<keyof typeof SOFT, Spot>;
  const bar = zone(...DISPLAY);
  return {
    lcd: {
      ...zone(...LCD, 0.0016),
      tilt: { rad: 0.2, y0: bar.y - bar.d / 2 },
    } satisfies Spot,
    keys,
    soft,
    // Трубка: вся длина (наушник — микрофон), щелчок — снять / положить.
    handset: {
      x: HS.x,
      y: HS.y,
      w: HS.hw * 2,
      d: HS.hl * 2,
      lift: 0.028 + (look.offHook ? HS_UP : 0),
    } satisfies Spot,
    // Корпус: щелчок по нему — ничего, не «мимо телефона» (UX-2, UN-3).
    body: { x: 0, y: 0, w: W, d: LS, lift: 0 } satisfies Spot,
  };
}

/** Точка верха → стол: вправо, к следователю (z) и высота над столом. */
const onDesk = (s: Spot) => ({
  dx: s.x,
  dz: -s.y * Math.cos(SLOPE),
  h: PHONE_TOP.h + s.y * Math.sin(SLOPE),
});

/** Телефон брусками — когда кадров комнаты нет (серая комната). */
export function phoneParts(look: PhoneLook = PHONE_IDLE): Part[] {
  const turn = { yaw: DESK_PHONE.yaw, pivot: [CX, CZ] as [number, number] };
  const part = (s: Spot, h: number, color: PartColor, lift?: number): Part => {
    const at = onDesk(s);
    return {
      x: CX + at.dx,
      z: CZ + at.dz,
      w: s.w,
      d: s.d * Math.cos(SLOPE),
      h,
      lift: lift ?? at.h,
      color,
      ...turn,
    };
  };
  const spots = phoneSpots(look);
  // Корпус ступенями: наклонный верх — четыре бруска разной высоты.
  const steps = 4;
  const body: Part[] = Array.from({ length: steps }, (_, k) => {
    const v0 = k / steps;
    const v1 = (k + 1) / steps;
    const s = zone(0, v0, 1, v1);
    return part(s, onDesk(s).h, 'body', 0);
  });
  return [
    ...body,
    part(zone(...DISPLAY), 0.008, 'bezel'),
    part(spots.lcd, 0.002, 'lcd', onDesk(spots.lcd).h + 0.008),
    part(
      zone(...RING_LAMP),
      0.003,
      look.ring ? 'lampOn' : 'lamp',
      onDesk(zone(...RING_LAMP)).h + 0.008,
    ),
    ...Object.values(spots.soft).map((s) => part(s, 0.0018, 'key')),
    ...KEYS.map((k) => part(spots.keys[k], look.pressed === k ? KEY_PRESSED : KEY_H, 'key')),
    // Рычаг под трубкой и сама трубка.
    part(zone(0.177, 0.097, 0.245, 0.219), 0.004, 'cradle'),
    part(
      spots.handset,
      0.028,
      'handset',
      onDesk(spots.handset).h + (look.offHook ? HS_UP : 0) + 0.002,
    ),
  ];
}
