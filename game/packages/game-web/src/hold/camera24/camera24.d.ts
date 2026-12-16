import type { Group, Intersection, Texture } from 'three';

/** Размеры камеры, м (описание — в шапке модуля). */
export const CAMERA24: { W: number; H: number; T: number; R: number };

/** Модуль вещи из `design/props-web/camera24` (копия как есть; описание — в шапке модуля). */
export interface Camera24Data {
  ready: Promise<unknown>;
  loadMapSet(set: 'full' | 'low'): Promise<unknown>;
  mapSet: 'full' | 'low';
  stats: { triangles: number; meshes: number; mapSet: string; texMB: number };
  dims: typeof CAMERA24;
  /** Картинка на матрице (светится сама); `uv1` 0…1, верх — к верху камеры. */
  setScreenTexture(tex: Texture | null): void;
  /** Двенадцать кнопок: `btn_up` … `btn_power`. */
  keys: string[];
  setKeyPressed(name: string, down: boolean): boolean;
  pressKey(name: string, ms?: number): boolean;
  keyDepth(name: string): number;
  keyFromHit(hit: Intersection | undefined): string | null;
  dispose(): void;
}

export type Camera24 = Group & { userData: Camera24Data };

export function buildCamera24(
  three: typeof import('three'),
  opts?: Record<string, unknown>,
): Camera24;
