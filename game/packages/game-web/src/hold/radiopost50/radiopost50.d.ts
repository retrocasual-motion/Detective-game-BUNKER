import type { Group, Intersection, Texture } from 'three';

/** Модуль вещи из `design/props-web/radiopost50` (копия как есть; описание — в шапке модуля). */
export interface Radiopost50Data {
  ready: Promise<unknown>;
  mapsOk?: boolean;
  loadMapSet(set: 'full' | 'low'): Promise<unknown>;
  stats: { triangles: number; meshes: number; mapSet: string; texMB: number };
  dims: typeof RADIO50;
  size: [number, number, number];
  keys: string[];
  setKeyPressed(name: string, down: boolean): boolean;
  pressKey(name: string, ms?: number): boolean;
  keyDepth(name: string): number;
  keyFromHit(hit: Intersection | undefined): string | null;
  /** 'knob_tune' | 'sw_mode' | 'jog' | 'antenna' | 'plate_installer' | 'label_bureau' | клавиша | null. */
  partFromHit(hit: Intersection | undefined): string | null;
  setTuning(v: number): void;
  tuning(): number;
  turnKnob(dv: number): void;
  setMode(m: 'manual' | 'search'): void;
  mode(): 'manual' | 'search';
  modeT(): number;
  turnJog(a: number): void;
  jogAngle(): number;
  setAntenna(open: boolean): void;
  antennaOpen(): boolean;
  antennaT(): number;
  setPower(on: boolean): void;
  power(): boolean;
  setSignal(v: number): void;
  setEnv(texture: Texture | null, k?: number | null): void;
  screenCanvas: HTMLCanvasElement;
  screenChanged(): void;
  dispose(): void;
}

export type Radiopost50 = Group & { userData: Radiopost50Data };

/** Размеры стойки, мм (от центра лицевой панели своего прибора: x вправо, y вверх). */
export const RADIO50: {
  W: number;
  D: number;
  gap: number;
  rx: number;
  rec: number;
  psu: number;
  scale: { x0: number; x1: number; y0: number; y1: number; t0: number; t1: number };
  knob: { x: number; y: number; r: number; skirt: number; h: number; turns: number };
  sw: { x: number; y: number };
  plate: { x: number; y: number; w: number; h: number };
  screen: { x0: number; x1: number; h: number };
  keys: { x: number[]; y: number; w: number; h: number };
  jog: { x: number; y: number; r: number; h: number };
  antenna: { x: number; z: number; len: number; n: number };
  label: { w: number; h: number; x: number; z: number };
};

export function buildRadiopost50(
  three: typeof import('three'),
  opts?: Record<string, unknown>,
): Radiopost50;
