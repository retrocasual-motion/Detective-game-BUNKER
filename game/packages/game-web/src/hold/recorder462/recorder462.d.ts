import type { Group, Intersection } from 'three';

/** Модуль вещи из `design/props-web/recorder462` (копия как есть; описание — в шапке модуля). */
export interface Recorder462Data {
  ready: Promise<unknown>;
  mapsOk?: boolean;
  loadMapSet(set: 'full' | 'low'): Promise<unknown>;
  stats: { triangles: number; meshes: number; mapSet: string; texMB: number };
  dims: Record<string, unknown>;
  keys: string[];
  setKeyPressed(name: string, down: boolean): boolean;
  pressKey(name: string, ms?: number): boolean;
  setKeyLatched(name: string, on: boolean): boolean;
  keyDepth(name: string): number;
  keyFromHit(hit: Intersection | undefined): string | null;
  sliderFromHit(hit: Intersection | undefined): boolean;
  setSlider(v: number): void;
  setTapeTime(sec: number): void;
  setCounterZero(sec: number): void;
  tapeTime(): number;
  counterValue(): number;
  setLamp(on: boolean): void;
  lampOn(): boolean;
  dispose(): void;
}

export type Recorder462 = Group & { userData: Recorder462Data };

export function buildRecorder462(
  three: typeof import('three'),
  opts?: Record<string, unknown>,
): Recorder462;
