import { A4_W, mediaUrl, SHEET_MAPS, SHEET_SHADOW_PAD, sheetMedia } from '@bunker/shared';
import { NoColorSpace, SRGBColorSpace, type Texture, TextureLoader } from 'three';

/**
 * Карты листа дела (T-38; `DESK_ROOM_TASK.md`, раздел 6): цвет с прозрачностью по форме бумаги, рельеф и
 * тень по форме листа. Грузятся по мере надобности — когда лист лёг на стол; один раз за страницу.
 * Нет карт (лист ещё не нарисован, CI, чужая машина) — null: лист рисуется текстом, как прежде.
 */
export interface SheetLook {
  map: Texture;
  normal: Texture | null;
  shadow: Texture | null;
  /** Размер бумаги, м. */
  w: number;
  d: number;
  /** Поле тени вокруг бумаги, м. */
  pad: number;
}

const cache = new Map<string, Promise<SheetLook | null>>();
const loader = new TextureLoader();

const load = (name: string, srgb: boolean, anisotropy: number): Promise<Texture | null> =>
  new Promise((done) => {
    loader.load(
      mediaUrl(name),
      (t) => {
        t.colorSpace = srgb ? SRGBColorSpace : NoColorSpace;
        t.anisotropy = anisotropy;
        done(t);
      },
      undefined,
      () => done(null),
    );
  });

/** Есть ли у листа картинка (по списку; сам файл может не прийти). */
export const hasSheetMaps = (id: string): boolean => !!sheetMedia(id);

export function sheetLook(id: string, anisotropy: number): Promise<SheetLook | null> {
  let p = cache.get(id);
  if (!p) {
    const names = sheetMedia(id);
    const s = SHEET_MAPS[id];
    p =
      names && s
        ? Promise.all([
            load(names.color, true, anisotropy),
            names.normal ? load(names.normal, false, anisotropy) : null,
            names.shadow ? load(names.shadow, true, 1) : null,
          ]).then(([map, normal, shadow]) => {
            if (!map) return null;
            const w = A4_W * s.wk;
            return {
              map,
              normal,
              shadow,
              w,
              d: (w * s.px[1]) / s.px[0],
              pad: (SHEET_SHADOW_PAD / s.px[0]) * w,
            };
          })
        : Promise.resolve(null);
    cache.set(id, p);
  }
  return p;
}
