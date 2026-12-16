import type { Group, Intersection } from 'three';

/** Модуль вещи из `design/props-web/laptop47` (копия как есть; описание — в шапке модуля). */
export interface Laptop47Data {
  ready: Promise<unknown>;
  loadMapSet(set: 'full' | 'low'): Promise<unknown>;
  mapSet: 'full' | 'low';
  stats: { triangles: number; meshes: number; mapSet: string; texMB: number };
  /** Ширина, глубина, высота базы сзади и спереди, толщина крышки, ось петель, длина крышки — м. */
  dims: {
    W: number;
    D: number;
    HB: number;
    HF: number;
    LT: number;
    hingeY: number;
    hingeZ: number;
    lidDepth: number;
  };
  /** Наклейка HEXON на дне и ярлык бюро на крышке: середина и размер, м. */
  sticker: { x: number; z: number; w: number; h: number; scale: number };
  label: { x: number; z: number; w: number; h: number };
  /** Угол открытия крышки, рад (0 — закрыта). */
  lidAngle: number;
  setLidAngle(a: number): void;
  animateLid(a: number, opt?: { ms?: number; settle?: boolean }): Promise<boolean>;
  lidMoving(): boolean;
  /** `btn_pad_l`, `btn_pad_r`, `btn_power`. */
  keys: string[];
  setKeyPressed(name: string, down: boolean): boolean;
  pressKey(name: string, ms?: number): boolean;
  keyDepth(name: string): number;
  keyFromHit(hit: Intersection | undefined): string | null;
  dispose(): void;
}

export type Laptop47 = Group & { userData: Laptop47Data };

export function buildLaptop47(
  three: typeof import('three'),
  opts?: Record<string, unknown>,
): Laptop47;
