import type { Group, Texture } from 'three';

/** Размеры телефона, м (описание — в шапке модуля). */
export const PHONE48: {
  W: number;
  L: number;
  T: number;
  R: number;
  yFront: number;
  screen: { x0: number; x1: number; z0: number; z1: number };
  keys: { z: number; side: number; pill: [number, number]; mid: number };
};

/** Модуль вещи из `design/props-web/phone48` (копия как есть; описание — в шапке модуля). */
export interface Phone48Data {
  ready: Promise<unknown>;
  loadMapSet(set: 'full' | 'low'): Promise<unknown>;
  mapSet: 'full' | 'low';
  stats: { triangles: number; meshes: number; mapSet: string; texMB: number };
  dims: typeof PHONE48;
  /** Картинка интерфейса на матрице (светится сама); `uv1` 0…1, верх — к динамику. */
  setScreenTexture(tex: Texture | null): void;
  /** `key_call`, `key_back`, `key_end`. */
  keys: string[];
  setKeyPressed(name: string, down: boolean): boolean;
  pressKey(name: string, ms?: number): boolean;
  keyDepth(name: string): number;
  dispose(): void;
}

export type Phone48 = Group & { userData: Phone48Data };

export function buildPhone48(
  three: typeof import('three'),
  opts?: Record<string, unknown>,
): Phone48;
