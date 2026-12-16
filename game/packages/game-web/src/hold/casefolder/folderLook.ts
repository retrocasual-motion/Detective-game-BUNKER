import { CASEFOLDER_BASE, type ContainerId } from '@bunker/shared';
import * as THREE from 'three';
import { buildCaseFolder, CASEFOLDER, type CaseFolderGroup } from './casefolder.js';

/**
 * Папка дела бюро — модель `design/props-web/casefolder` (прогон, этап 7; T-39): одна и та же вещь на
 * столе закрытой, в руках и на столе раскрытой «книгой». Здесь — общее: какой раздел у какой папки,
 * толщина пачки, есть ли карты на сервере. Нет карт (CI, чужая машина) — папка рисуется по-старому,
 * кодом: модуль без карт был бы чёрным.
 */

/** Раздел дела у папки игры — своя обложка и свой перечень на изнанке. */
const SECTION: Partial<Record<ContainerId, 1 | 2 | 3>> = { protocols: 1, scene: 2, bunker: 3 };
/** Толщина пачки листов в папке, м, — как у папок 601–603 лёгкой страницы демо. */
const PAPER: Record<1 | 2 | 3, number> = { 1: 0.0026, 2: 0.0034, 3: 0.003 };

export const folderSection = (id: string): 1 | 2 | 3 | null => SECTION[id as ContainerId] ?? null;

const C = CASEFOLDER;
/** Толщина закрытой папки раздела, м. */
export const folderThick = (section: 1 | 2 | 3) => 2 * C.BOARD + PAPER[section];
/** Ширина ленты корешка у раскрытой папки, м (между обложками). */
const tape = (section: 1 | 2 | 3) => (Math.PI * folderThick(section)) / 2;
/**
 * Раскрытая «книгой», м: ширина без закладки и сдвиг середины задней обложки (на ней лежат листы)
 * от середины раскрытой папки. Лента — по средней толщине: у трёх папок разница — доли миллиметра.
 */
export const BOOK_W = 2 * C.W + tape(3);
export const BOOK_BACK = (C.W + tape(3)) / 2;
export const FOLDER_SIZE = { w: C.W, h: C.H, tab: C.TAB[0], board: C.BOARD } as const;
/**
 * Середина вещи по X модуля при раскрытии `a` (0…1), м от середины задней обложки: закрытая — с
 * закладкой справа, раскрытая — ещё и с обложкой слева. Вещь в руках держится серединой в кадре.
 */
export const folderMidX = (section: 1 | 2 | 3, a: number) =>
  C.TAB[0] / 2 - (a * (C.W + tape(section))) / 2;

let seen: Promise<boolean> | null = null;
/** Есть ли у сервера карты папки (один запрос за страницу). */
export function folderMedia(): Promise<boolean> {
  seen ??= fetch(`${CASEFOLDER_BASE}low/back_a.webp`)
    .then((r) => r.ok)
    .catch(() => false);
  return seen;
}

/** Построить папку раздела с лёгким набором карт; чистовой — `userData.loadMapSet('full')`. */
export function buildFolder(
  section: 1 | 2 | 3,
  anisotropy: number,
  onChange: () => void,
): CaseFolderGroup {
  return buildCaseFolder(THREE, {
    section,
    paper: PAPER[section],
    pbrBase: CASEFOLDER_BASE,
    mapSet: 'low',
    lowPower: false,
    anisotropy,
    onChange,
  });
}
