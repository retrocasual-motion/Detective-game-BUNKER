// Типы модуля диска (`disc.js` — копия из лёгкой страницы демо, `bunker-media/probes/3d/desk_demo`).
import type { Group, Mesh, MeshPhysicalMaterial, MeshStandardMaterial, Texture } from 'three';

/** Размеры диска, м: радиус, отверстие, толщина. */
export const DISC: { R: number; hole: number; th: number; sh: string; shW: string; shCap: string };

export interface DiscParts {
  /** Диск лежит в плоскости XZ, надписью вверх (+y). */
  group: Group;
  hub: Mesh;
  rim: Mesh;
  data: Mesh;
  top: Mesh;
  band: Mesh;
  /** Записанная сторона: `userData.U.uShL` — сила блика и перелива по свету комнаты (0…1). */
  trackMat: MeshStandardMaterial & { userData: { U: { uShL: { value: number } } } };
  coatMat: MeshPhysicalMaterial;
  clearF: MeshPhysicalMaterial;
  clearT: MeshPhysicalMaterial;
}

export function discBuild(
  three: typeof import('three'),
  opt?: {
    top?: Texture | null;
    wear?: Texture | null;
    /** 'fast' — прозрачные части без преломления (для комнаты); false — без них. */
    clear?: 'fast' | false;
    kind?: 'cd' | 'dvd';
  },
): DiscParts;
