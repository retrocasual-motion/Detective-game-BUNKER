/**
 * Медиа из папки `bunker-media` (T-…, автор 25.11): тяжёлые файлы (текстуры, звук, видео) лежат вне
 * git (ART-10). Сервер игры отдаёт их по `/api/media/<имя>` — только из этого списка, не всю папку:
 * в ней черновики, маски и запасные сборки (у P-A по клею проступают лишние клетки знака — A-226).
 * Нет папки или файла (CI, чужая машина) — 404; игра рисует вместо текстуры заглушку.
 */
/**
 * Листы дела картинками (T-38; `DESK_ROOM_TASK.md`, раздел 6): готовит сессия Tech, набор —
 * `sheets.js` лёгкой страницы демо. На лист: цвет с прозрачностью по форме бумаги, рельеф (нормали, ось
 * y — вниз по картинке) и тень по форме листа для стола. `px` — размер картинки; целый A4 — 1588 × 2246
 * (7,5619 точки на мм); `wk` — ширина листа в долях ширины A4; `md` — поле тени, точек картинки.
 * Листа здесь нет — на столе он рисуется текстом, как прежде. Отдаются по открытому материалу (P-10).
 */
export const SHEET_MAPS: Readonly<
  Record<
    string,
    { file: string; px: readonly [number, number]; wk: number; normal: boolean; shadow: boolean }
  >
> = {
  '11': { file: 'act11', px: [1588, 2246], wk: 1, normal: true, shadow: true },
  '30': { file: 'tr30_p1', px: [1588, 2246], wk: 1, normal: true, shadow: false },
  '32': { file: 'p32', px: [1588, 2246], wk: 1, normal: false, shadow: true },
  '51': { file: 's51', px: [1588, 992], wk: 1, normal: true, shadow: true },
};
/**
 * Обрывки — вещи в руках (T-38; R2-A, ART-83): обгоревшая половина листа из пакета 42 (п. 1). Ключ —
 * как у обрывка (`pieces.ts`), `material` — материал, в котором он лежит: по нему файл отдаётся.
 */
export const PIECE_MAPS: Readonly<
  Record<
    string,
    { file: string; px: readonly [number, number]; wk: number; normal: boolean; material: string }
  >
> = {
  '42/1': { file: 's42', px: [802, 1273], wk: 0.50504, normal: true, material: '42' },
};
/** Поле тени листа вокруг бумаги, точек картинки листа. */
export const SHEET_SHADOW_PAD = 48;
/** Ширина листа A4, м. */
export const A4_W = 0.21;

/**
 * `material` — что должно быть у игрока, чтобы файл отдавался (RV-67, P-10): медиа — по открытому, а
 * не любому вошедшему.
 */
export const MEDIA: Readonly<Record<string, { path: string; type: string; material: string }>> = {
  /**
   * Наклейка на дне ноутбука Адама (A-283, ART-58, L947): v4 — в стёртой зоне клей полупрозрачный,
   * PNG с прозрачностью. На модели ноутбука её рисует модуль
   * (файлы рядом с папкой карт — `propFile`, набор `sticker`).
   */
  'sticker-47': {
    path: 'assets/07_evidence_3d/47_laptop_sticker/sticker_47_v4_rgba.png',
    type: 'image/png',
    material: '47',
  },
  ...stubs(),
  ...sheets(),
  ...pieces(),
  ...disc(),
};

/** Имена карт обрывка в `MEDIA`: цвет и рельеф (нет карты — null). */
export function pieceMedia(key: string): { color: string; normal: string | null } | null {
  const s = Object.hasOwn(PIECE_MAPS, key) ? PIECE_MAPS[key] : undefined;
  if (!s) return null;
  const name = `piece-${key.replace('/', '-')}`;
  return { color: name, normal: s.normal ? `${name}-n` : null };
}

function pieces(): Record<string, { path: string; type: string; material: string }> {
  const out: Record<string, { path: string; type: string; material: string }> = {};
  const dir = 'probes/3d/desk_demo/sheets';
  for (const [key, s] of Object.entries(PIECE_MAPS)) {
    const name = `piece-${key.replace('/', '-')}`;
    out[name] = { path: `${dir}/${s.file}.webp`, type: 'image/webp', material: s.material };
    if (s.normal)
      out[`${name}-n`] = {
        path: `${dir}/${s.file}_n.webp`,
        type: 'image/webp',
        material: s.material,
      };
  }
  return out;
}

/** Имена карт листа в `MEDIA`: цвет, рельеф, тень (нет карты — null). */
export function sheetMedia(
  id: string,
): { color: string; normal: string | null; shadow: string | null } | null {
  const s = Object.hasOwn(SHEET_MAPS, id) ? SHEET_MAPS[id] : undefined;
  if (!s) return null;
  return {
    color: `sheet-${id}`,
    normal: s.normal ? `sheet-${id}-n` : null,
    shadow: s.shadow ? `sheet-${id}-shd` : null,
  };
}

function sheets(): Record<string, { path: string; type: string; material: string }> {
  const out: Record<string, { path: string; type: string; material: string }> = {};
  const dir = 'probes/3d/desk_demo/sheets';
  for (const [id, s] of Object.entries(SHEET_MAPS)) {
    const add = (name: string, tail: string) => {
      out[name] = { path: `${dir}/${s.file}${tail}.webp`, type: 'image/webp', material: id };
    };
    add(`sheet-${id}`, '');
    if (s.normal) add(`sheet-${id}-n`, '_n');
    if (s.shadow) add(`sheet-${id}-shd`, '_shd');
  }
  return out;
}

/**
 * Диск «Прил. 7 · Сервер VL-31» (T-38; модуль `disc.js` демо): сторона с надписью маркером и карта
 * износа записанной стороны (царапины, отпечатки, пыль). По материалу 52 — конверту с диском.
 */
function disc(): Record<string, { path: string; type: string; material: string }> {
  const dir = 'probes/3d/desk_demo/tex';
  return {
    'disc-top': { path: `${dir}/disc_top.jpg`, type: 'image/jpeg', material: '52' },
    'disc-wear': { path: `${dir}/disc_wear.png`, type: 'image/png', material: '52' },
  };
}

/**
 * Заглушки медиа (ART-117, Z-B; `vscode-tasks/FONTS_STUBS_TASK.md`): настоящего кадра ещё нет — на
 * его месте картинка с лентой «ЗАГЛУШКА» и подписью «код · что будет · заменить на настоящий». Файл
 * подключается как настоящий, в имени остаётся `.stub`: по нему сборка выпуска находит оставшееся
 * (`stubNames`). Пришёл настоящий файл — строку отсюда убрать, в `MEDIA` внести его.
 */
function stubs(): Record<string, { path: string; type: string; material: string }> {
  const png = (dir: string, file: string, material: string) => ({
    [file]: { path: `design_ui/stubs/${dir}/${file}.png`, type: 'image/png', material },
  });
  return {
    // V13 — кадр фильма 13; V14 — кадр роликов 14.
    ...png('Z-B', 'V13_hale_still.stub', '13'),
    ...png('Z-B', 'V14_cole_meet01.stub', '14'),
    // L949 — обои телефона 48.
    ...png('Z-B', 'PH_wall_woman_yellow.stub', '48'),
    // K8 · 1 — снимок 1 фотоаппарата 24; снимки 2–11 — карточки Z-A (временных картинок у них нет).
    ...png('Z-B', 'CAM_frame1_generator_panel.stub', '24'),
    ...Object.assign(
      {},
      ...Array.from({ length: 10 }, (_, k) => png('Z-A', `CAM_frame${k + 2}.stub`, '24')),
    ),
  };
}

/** Заглушка ли это: по имени в списке или по имени файла. */
export const isStub = (name: string) =>
  name.includes('.stub') || (Object.hasOwn(MEDIA, name) && MEDIA[name]?.path.includes('.stub.'));

/** Оставшиеся заглушки: «имя → файл» (для проверки перед выпуском и предупреждения в разработке). */
export const stubNames = (): string[] =>
  Object.keys(MEDIA)
    .filter(isStub)
    .map((n) => `${n} → ${MEDIA[n]?.path}`);

/** Адрес файла медиа для игры. */
export const mediaUrl = (name: keyof typeof MEDIA & string) => `/api/media/${name}`;

/**
 * Кадры комнаты следователя (ART-127, T-34): готовые снимки лёгкой страницы демо — кадр стола при
 * горящей и погашенной лампе, плита доски, опорные кадры пути к доске и к телефону с глубиной и
 * масками, карта света доски, карта света стола для вещей, которые кладёт игра (`desk_on.png`, `desk_off.png`; T-38), снимки окружения комнаты для вещей в руках (`env_on.png`, `env_off.png`), описания кадров (`lite.json`, `live.json`, `desk.json`). Лежат в медиа вне git одной папкой; сервер отдаёт по `/api/room/<имя>` только имена этого
 * вида — в папке рядом черновики и запасные сборки. Не привязаны к материалу дела: комната видна
 * любому вошедшему игроку. Нет папки (CI, чужая машина) — 404, игра рисует серую комнату.
 */
export const ROOM_MEDIA_DIR = 'probes/3d/desk_demo/lite';

const ROOM_FILE =
  /^(?:(?:lite|live|desk)\.json|(?:room|plate)_(?:on|off)\.webp|(?:path|fly)_(?:on|off)_[1-8]\.webp|(?:pd|pm|fd|fm)_[0-8]\.png|(?:light|env|desk)_(?:on|off)\.png)$/;

/**
 * Живые части комнаты (T-36): участки кадров — цепочка лампы, огонёк и лоток дисковода, лампа
 * вызова, письма лотка «Входящие», трубка и кнопки телефона; их же участки на опорных кадрах пути
 * (`lp_…`) и подлёта (`lq_…`), телефон крупно (`ph3_…`).
 */
const ROOM_LIVE_FILE =
  /^(?:(?:chain_bg|led|ring|inbox|hs|ph3_rg|ph3_hs)_(?:on|off)\.webp|chain_fg_(?:on|off)\.png|tray_(?:on|off)_d[01]\.webp|(?:key|ph3_key)_(?:on|off)_(?:h0|h1|rg)\.webp|lp_(?:t0|t1|rg|hs|ib)_(?:on|off)_[1-8]\.webp|lq_(?:t0|t1|led|rg|hs|ib)_(?:on|off)_[1-8]\.webp)$/;

/** Резкая фактура пробки для доски вблизи (`plate.ck` в `lite.json`). */
export const ROOM_CORK = 'cork_d.jpg';

/**
 * Блокнот следователя — служебная книжка (прогон, этап 9; T-41): фото закрытой книжки и раскрытой
 * страницы, каждое в двух размерах (`_low` — вдвое меньше). Вещь следователя, не материал дела:
 * отдаётся любому вошедшему игроку вместе с кадрами комнаты. Нет файла — книжка рисуется кодом.
 */
export const NOTEBOOK_MEDIA_DIR = 'design_ui/ui/notebook_game';
const NOTEBOOK_FILE = /^notebook_(?:cover|page)(?:_low)?\.png$/;

/**
 * Знак бюро для экрана компьютера следователя (ART-95): обои рабочего стола и кнопка «Бюро». Не
 * материал дела — отдаётся вместе с кадрами комнаты. Нет файла — герб рисуется кодом.
 */
const BUREAU_MARKS: Readonly<Record<string, string>> = {
  'bureau_mark.png': 'design_ui/letter/mark.png',
  'bureau_mark_small.png': 'design_ui/letter/mark_240_white.png',
};

/**
 * Фон экрана входа ноутбука руководителя (ART-101): фото гор в сумерках. Не материал дела — отдаётся
 * вместе с кадрами комнаты. Нет файла — экран входа на тёмном градиенте.
 */
const SCREEN_PHOTOS: Readonly<Record<string, string>> = {
  'laptop_lock_bg.png': 'design_ui/pc/gen/LG_bg_mountains_dusk.png',
};

/**
 * Значки телефона 48 (ART-105 п. 3): «дешёвое 3D» 2009 года, PNG с прозрачностью. Не материалы дела —
 * отдаются вместе с кадрами комнаты. Нет файла — значок рисуется кодом.
 */
export const PHONE_ICONS = ['calllog', 'phonebook', 'messages', 'voicemail'] as const;
const PHONE_ICON_FILE = /^phone_ic_(calllog|phonebook|messages|voicemail)\.png$/;

/** Файл кадров комнаты по имени: путь в папке медиа и тип; чужое имя — null. */
export function roomFile(name: string): { path: string; type: string } | null {
  // Фактура пробки вблизи — общая карта демо, лежит рядом с папкой кадров.
  if (name === ROOM_CORK) return { path: 'probes/3d/desk_demo/tex/cork_d.jpg', type: 'image/jpeg' };
  if (NOTEBOOK_FILE.test(name)) return { path: `${NOTEBOOK_MEDIA_DIR}/${name}`, type: 'image/png' };
  const mark = Object.hasOwn(BUREAU_MARKS, name)
    ? BUREAU_MARKS[name]
    : Object.hasOwn(SCREEN_PHOTOS, name)
      ? SCREEN_PHOTOS[name]
      : undefined;
  if (mark) return { path: mark, type: 'image/png' };
  const icon = PHONE_ICON_FILE.exec(name)?.[1];
  if (icon) return { path: `design_ui/pc/icons/phone/${icon}.png`, type: 'image/png' };
  if (!ROOM_FILE.test(name) && !ROOM_LIVE_FILE.test(name)) return null;
  return {
    path: `${ROOM_MEDIA_DIR}/${name}`,
    type: name.endsWith('.json')
      ? 'application/json'
      : name.endsWith('.png')
        ? 'image/png'
        : 'image/webp',
  };
}

/** Адрес файла кадров комнаты для игры. */
export const roomUrl = (name: string) => `/api/room/${name}`;

/**
 * Карты вещей в руках (прогон, этап 5; T-37): модели из `design/props-web/<вещь>` строятся кодом, а
 * поверхности — фото-карты из медиа вне git, два набора: `pack` (в руках) и `pack_low` (на столе).
 * Сервер отдаёт их по `/api/prop/<вещь>/<набор>/<файл>` — только из этих папок и только тому, у
 * кого вещь уже в деле (`material`; P-10: на кассете — дата, на ярлыках — номера предметов). Нет
 * папки (CI, чужая машина) — 404: модель рисует себя сама (`pbr: false`), механика та же.
 */
export const PROPS = {
  'recorder-462': { dir: 'probes/3d/462_recorder_web/textures/pbr', material: 'L462' },
  'pen-49': { dir: 'probes/3d/49_pen_web/textures/pbr', material: '49' },
  'radiopost-50': { dir: 'probes/3d/50_radiopost_web/textures/pbr', material: '50' },
  'laptop-47': { dir: 'probes/3d/47_laptop_web/textures/pbr', material: '47' },
  'phone-48': { dir: 'probes/3d/48_phone_web/textures/pbr', material: '48' },
  'camera-24': { dir: 'probes/3d/24_camera_web/textures/pbr', material: '24' },
} as const satisfies Record<string, { dir: string; material: string }>;
export type PropName = keyof typeof PROPS;

const PROP_SET = /^pack(?:_low)?$/;
const PROP_FILE = /^[a-z0-9]+(?:_[a-z0-9]+)*\.(?:jpg|png)$/;
/** Наклейка HEXON на дне ноутбука и её шероховатость (v4) лежат рядом с папкой карт. */
const LAPTOP_STICKER = /^sticker_47_v4_(?:rgba|rough)(?:_low)?\.png$/;

/**
 * Папка дела бюро (прогон, этап 7; T-39): модель `design/props-web/casefolder`, карты — WebP, наборы
 * `full` (в руках) и `low` (на столе). Папки лежат на столе с первой минуты дела, а перечень на
 * изнанке обложки повторяет опись, выданную сразу, — карты открыты каждому игроку (`material: null`).
 */
export const CASEFOLDER = 'casefolder';
const CASEFOLDER_DIR = 'probes/3d/casefolder/textures';
const CASEFOLDER_SET = /^(?:full|low)$/;
const CASEFOLDER_FILE =
  /^(?:front[123]_[anr]|inside[123]_a|inside_[nr]|back_[anr]|spine_[an]|kraft_a|edge_(?:board|paper)_a)\.webp$/;
/** Папка карт папки дела для модуля (`pbrBase`): внутри неё `full/` и `low/`. */
export const CASEFOLDER_BASE = `/api/prop/${CASEFOLDER}/`;

/**
 * Файл карты вещи: путь в папке медиа, тип и материал, по которому он открыт (null — открыт всем
 * игрокам); чужое имя — null.
 */
export function propFile(
  thing: string,
  set: string,
  file: string,
): { path: string; type: string; material: string | null } | null {
  if (thing === CASEFOLDER)
    return CASEFOLDER_SET.test(set) && CASEFOLDER_FILE.test(file)
      ? { path: `${CASEFOLDER_DIR}/${set}/${file}`, type: 'image/webp', material: null }
      : null;
  if (!Object.hasOwn(PROPS, thing)) return null;
  const p = PROPS[thing as PropName];
  const type = file.endsWith('.png') ? 'image/png' : 'image/jpeg';
  if (thing === 'laptop-47' && set === 'sticker' && LAPTOP_STICKER.test(file))
    return { path: `${p.dir}/../../${file}`, type, material: p.material };
  if (!PROP_SET.test(set) || !PROP_FILE.test(file)) return null;
  return { path: `${p.dir}/${set}/${file}`, type, material: p.material };
}

/** Папка карт вещи для модуля (`pbrBase`): внутри неё `pack/` и `pack_low/`. */
export const propBase = (thing: PropName) => `/api/prop/${thing}/`;
