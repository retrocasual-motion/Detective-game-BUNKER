/**
 * Медиа из папки `bunker-media` (T-…, автор 25.11): тяжёлые файлы (текстуры, звук, видео) лежат вне
 * git (ART-10). Сервер игры отдаёт их по `/api/media/<имя>` — только из этого списка, не всю папку:
 * в ней черновики, маски и запасные сборки (у P-A по клею проступают лишние клетки знака — A-226).
 * Нет папки или файла (CI, чужая машина) — 404; игра рисует вместо текстуры заглушку.
 */
/**
 * `material` — что должно быть у игрока, чтобы файл отдавался (RV-67, P-10): медиа — по открытому, а
 * не любому вошедшему.
 */
export const MEDIA: Readonly<Record<string, { path: string; type: string; material: string }>> = {
  /** Наклейка на дне ноутбука Адама (A-283, ART-58, L947): T-B, PNG с прозрачностью 1652 × 1302. */
  'sticker-47': {
    path: 'assets/07_evidence_3d/47_laptop_sticker/sticker_47_v3_rgba.png',
    type: 'image/png',
    material: '47',
  },
  ...stubs(),
};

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
 * масками, карта света доски, описания кадров (`lite.json`, `live.json`, `desk.json`). Лежат в медиа вне git одной папкой; сервер отдаёт по `/api/room/<имя>` только имена этого
 * вида — в папке рядом черновики и запасные сборки. Не привязаны к материалу дела: комната видна
 * любому вошедшему игроку. Нет папки (CI, чужая машина) — 404, игра рисует серую комнату.
 */
export const ROOM_MEDIA_DIR = 'probes/3d/desk_demo/lite';

const ROOM_FILE =
  /^(?:(?:lite|live|desk)\.json|(?:room|plate)_(?:on|off)\.webp|(?:path|fly)_(?:on|off)_[1-8]\.webp|(?:pd|pm|fd|fm)_[0-8]\.png|light_(?:on|off)\.png)$/;

/**
 * Живые части комнаты (T-36): участки кадров — цепочка лампы, огонёк и лоток дисковода, лампа
 * вызова, письма лотка «Входящие», трубка и кнопки телефона; их же участки на опорных кадрах пути
 * (`lp_…`) и подлёта (`lq_…`), телефон крупно (`ph3_…`).
 */
const ROOM_LIVE_FILE =
  /^(?:(?:chain_bg|led|ring|inbox|hs|ph3_rg|ph3_hs)_(?:on|off)\.webp|chain_fg_(?:on|off)\.png|tray_(?:on|off)_d[01]\.webp|(?:key|ph3_key)_(?:on|off)_(?:h0|h1|rg)\.webp|lp_(?:t0|t1|rg|hs|ib)_(?:on|off)_[1-8]\.webp|lq_(?:t0|t1|led|rg|hs|ib)_(?:on|off)_[1-8]\.webp)$/;

/** Резкая фактура пробки для доски вблизи (`plate.ck` в `lite.json`). */
export const ROOM_CORK = 'cork_d.jpg';

/** Файл кадров комнаты по имени: путь в папке медиа и тип; чужое имя — null. */
export function roomFile(name: string): { path: string; type: string } | null {
  // Фактура пробки вблизи — общая карта демо, лежит рядом с папкой кадров.
  if (name === ROOM_CORK) return { path: 'probes/3d/desk_demo/tex/cork_d.jpg', type: 'image/jpeg' };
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
