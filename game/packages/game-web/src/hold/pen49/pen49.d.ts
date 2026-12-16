import type { Group, Intersection, Texture } from 'three';

/** Модуль вещи из `design/props-web/pen49` (копия как есть; описание — в шапке модуля). */
export interface Pen49Data {
  ready: Promise<unknown>;
  mapsOk?: boolean;
  loadMapSet(set: 'full' | 'low'): Promise<unknown>;
  stats: { triangles: number; meshes: number; mapSet: string; texMB: number };
  dims: Record<string, unknown>;
  keys: string[];
  setKeyPressed(name: string, down: boolean): boolean;
  pressKey(name: string, ms?: number): boolean;
  keyDepth(name: string): number;
  keyFromHit(hit: Intersection | undefined): string | null;
  setEnv(texture: Texture | null, k?: number | null): void;
  setLamp(on: boolean): void;
  blinkLamp(n?: number): void;
  lampOn(): boolean;
  lampBlinking(): boolean;
  dispose(): void;
}

export type Pen49 = Group & { userData: Pen49Data };

export function buildPen49(three: typeof import('three'), opts?: Record<string, unknown>): Pen49;
