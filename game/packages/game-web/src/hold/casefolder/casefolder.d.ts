// Типы модуля папки дела (`casefolder.js` — копия `design/props-web/casefolder/casefolder.js`).
import type { Group, Texture } from 'three';

/** Размеры папки, м: обложка `W` × `H`, картон `BOARD`, закладка `TAB` (вылет, начало и конец по высоте). */
export const CASEFOLDER: {
  W: number;
  H: number;
  BOARD: number;
  TAB: [number, number, number];
  STRIP: number;
  R: number;
  RS: number;
  PAPER: [number, number];
  TAPE: number;
  SECTIONS: string[];
};

export interface CaseFolderData {
  ready: Promise<unknown>;
  loadMapSet(set: 'full' | 'low'): Promise<unknown>;
  mapSet: 'full' | 'low';
  /** Раскрытие «книгой», 0…1: обложка откидывается влево и ложится изнанкой вверх. */
  setOpen(a: number): void;
  /** То же плавно (1300 мс на полный ход, если не задано `ms`); false — ход прерван новым. */
  animateOpen(to: number, q?: { ms?: number }): Promise<boolean>;
  openT(): number;
  setTopSheet(t: Texture | null, q?: { w?: number; h?: number; normalMap?: Texture }): void;
  dispose(): void;
  /** `t` — толщина закрытой, `tab` — вылет закладки, `openW` — ширина раскрытой. */
  dims: { w: number; h: number; t: number; tab: number; openW: number };
  section: string;
  parts: { back: Group; paper: Group; front: Group; spine: Group };
}

export type CaseFolderGroup = Group & { userData: CaseFolderData };

/**
 * Папка лежит обложкой вверх: X — ширина (корешок у −X, закладка у +X), Z — высота листа (верх у −Z),
 * Y — вверх, низ на y = 0; середина — середина задней обложки.
 */
export function buildCaseFolder(
  three: typeof import('three'),
  opts?: {
    section?: 1 | 2 | 3;
    /** Толщина пачки листов, м. */
    paper?: number;
    pbrBase?: string;
    mapSet?: 'full' | 'low';
    lowPower?: boolean;
    anisotropy?: number;
    onChange?: () => void;
  },
): CaseFolderGroup;
