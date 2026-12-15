import { create } from 'zustand';
import { postAction } from '../api.ts';
import { useGame } from '../store.ts';
import { FRAME_COUNT } from './frames.ts';

/**
 * Камера инженера в режиме просмотра (24; A-268, решения автора 17.11 — «как телефон»: вплотную
 * экран живой, кнопки на корпусе). Устроена по референсам компактных камер 2009 года (Canon
 * PowerShot SD1200 / IXUS 95, Sony W290): ◀ ▶ — кадр, DISP — информация (простая → подробная с
 * датой и временем → без информации), рычажок T — увеличить (×2…×10), W — уменьшить и таблица по
 * девять кадров, MENU — меню: «Slideshow» и настройки (только то, что работает — A-269).
 * «Подробная» — это «свойства» (ОСМОТР 24 свойства → L973), увеличение — «увеличить»
 * (ОСМОТР 24 увеличить → L905): движок открывает их при первом нажатии.
 *
 * Модель камеры (прогон, этап 5; ART-77): отдельной кнопки DISP нет — надпись DISP несёт стрелка
 * «вверх» (при просмотре кадра она переключает сведения); ещё четыре кнопки — ▶ (слайд-шоу, пуск
 * и стоп), «домой» (таблица кадров), спуск (к текущему кадру) и питание (погасить экран). Новых
 * экранов и текстов у них нет, материалов дела они не открывают.
 *
 * Экран (прогон, этап 13; ART-108, ART-109): кнопки корпуса и нажатия на экран — одни действия.
 * Меню — колонка вкладок слева и строки «название ◀ значение ▶»: «вверх / вниз» идут по строкам
 * подряд через обе вкладки, «влево / вправо» меняют значение, SET — пуск слайд-шоу или следующее
 * значение. При увеличении стрелки двигают рамку «где я на снимке» — как её тянут по экрану.
 */

export type CamMode = 'single' | 'index' | 'menu';
/** 0 — простая информация, 1 — подробная (дата и время), 2 — без информации. */
export type Disp = 0 | 1 | 2;

export const MENU = [
  // Только то, что работает (автор 17.11: «всё остальное можно убрать»).
  { tab: 'play', title: 'Slideshow', items: ['Start'] },
  { tab: 'setup', title: 'Settings', items: ['Mute', 'LCD Brightness', 'Language'] },
] as const;
export type MenuItem = (typeof MENU)[number]['items'][number];
const ZOOMS = [1, 2, 4, 6, 8, 10];
/** Яркость экрана: значения строки «LCD Brightness» и множитель яркости. */
export const BRIGHT = [
  { name: 'Dark', k: 0.74 },
  { name: 'Normal', k: 1 },
  { name: 'Bright', k: 1.2 },
] as const;

/** Язык экрана камеры (Set up → Language): как у камер того времени — английский или русский. */
export type Lang = 'en' | 'ru';
const WORDS: Record<string, string> = {
  Slideshow: 'Слайд-шоу',
  Mute: 'Без звука',
  'LCD Brightness': 'Яркость экрана',
  Language: 'Язык',
  Settings: 'Настройки',
  Start: 'Пуск',
  'MENU Exit': 'MENU Выход',
  'BACK/NEXT': 'НАЗАД/ДАЛЕЕ',
  On: 'Вкл.',
  Off: 'Выкл.',
  Dark: 'Темно',
  Normal: 'Обычно',
  Bright: 'Ярко',
};
/** Надпись на экране камеры на выбранном языке. */
export const say = (lang: Lang, s: string) => (lang === 'ru' ? (WORDS[s] ?? s) : s);

interface Cam {
  frame: number;
  mode: CamMode;
  /** Ступень увеличения (индекс ZOOMS): 0 — без увеличения. */
  zoom: number;
  disp: Disp;
  tab: 0 | 1;
  item: number;
  slideshow: boolean;
  /** Экран погашен кнопкой питания: действуют только питание и ▶ (обе включают). */
  off: boolean;
  /** Где смотрят увеличенный снимок: середина окна в долях кадра (0…1 по ширине и высоте). */
  pan: readonly [number, number];
  /** Settings: без звука (писк кнопок), яркость экрана (номер в BRIGHT), язык. */
  mute: boolean;
  bright: number;
  lang: Lang;
  reset(): void;
  /** Нажатия на экран: вкладка меню; строка (выбрать; «Start» — сразу пуск); «◀ ▶» у значения. */
  pickTab(t: 0 | 1): void;
  pick(item: number): void;
  change(item: number, dir: -1 | 1): void;
  /** Нажатие на миниатюру — открыть кадр. */
  open(frame: number): void;
  /** Рамку «где я на снимке» повели: середина окна — в долях кадра. */
  panTo(x: number, y: number): void;
  left(): void;
  right(): void;
  up(): void;
  down(): void;
  set(): void;
  display(): void;
  menu(): void;
  tele(): void;
  wide(): void;
  /** ▶ — слайд-шоу: идёт — остановить (кадр остаётся), не идёт — запустить. */
  play(): void;
  /** «Домой» — таблица кадров: открыть или закрыть. */
  home(): void;
  /** Спуск — к текущему кадру: без меню, таблицы, слайд-шоу и увеличения. */
  shutter(): void;
  /** Питание — погасить экран; включить — на последнем кадре. */
  power(): void;
}

let showT: ReturnType<typeof setInterval> | null = null;

const has = (id: string) => useGame.getState().materials.some((m) => m.id === id);
/** Открыть материал камеры движком (один раз). */
async function ask(value: string, id: string) {
  if (has(id)) return;
  const r = await postAction('ОСМОТР', '24', value).catch(() => null);
  if (r?.released.length) useGame.getState().addFound(r.released, '24', []);
}

export const zoomOf = (k: number) => ZOOMS[k] ?? 1;

/** Значение строки меню, как оно написано на экране (по-английски; перевод — `say`). */
export function menuValue(c: Pick<Cam, 'mute' | 'bright' | 'lang'>, it: MenuItem): string {
  if (it === 'Mute') return c.mute ? 'On' : 'Off';
  if (it === 'LCD Brightness') return BRIGHT[c.bright]?.name ?? 'Normal';
  if (it === 'Language') return c.lang === 'en' ? 'English' : 'Русский';
  return '';
}

/** Середина окна не выходит за кадр: при ×4 окно — четверть кадра, середина — от 1/8 до 7/8. */
export function clampPan(x: number, y: number, zoom: number): [number, number] {
  const half = 0.5 / zoomOf(zoom);
  const inside = (v: number) => Math.min(1 - half, Math.max(half, v));
  return [inside(x), inside(y)];
}
/** Шаг рамки стрелкой — половина окна. */
const PAN_STEP = 0.5;

export const useCamera = create<Cam>((set, get) => {
  const stopShow = () => {
    if (showT) clearInterval(showT);
    showT = null;
    if (get().slideshow) set({ slideshow: false });
  };
  const step = (d: number) =>
    set({
      frame: ((get().frame - 1 + d + FRAME_COUNT) % FRAME_COUNT) + 1,
      zoom: 0,
      pan: [0.5, 0.5],
    });
  const startShow = () => {
    set({ mode: 'single', zoom: 0, pan: [0.5, 0.5], slideshow: true });
    showT = setInterval(() => step(1), 3000);
  };
  const nudge = (dx: number, dy: number) => {
    const { pan, zoom } = get();
    const w = PAN_STEP / zoomOf(zoom);
    set({ pan: clampPan(pan[0] + dx * w, pan[1] + dy * w, zoom) });
  };
  /** Значение строки: `dir` — «◀» или «▶»; `wrap` — SET (по кругу). */
  const turn = (it: MenuItem, dir: -1 | 1, wrap: boolean) => {
    if (it === 'Mute') set({ mute: !get().mute });
    else if (it === 'Language') set({ lang: get().lang === 'en' ? 'ru' : 'en' });
    else if (it === 'LCD Brightness') {
      const n = BRIGHT.length;
      const k = get().bright + dir;
      set({ bright: wrap ? (k + n) % n : Math.min(n - 1, Math.max(0, k)) });
    }
  };
  /** По строкам меню подряд, через обе вкладки. */
  const walk = (d: -1 | 1) => {
    const { tab, item } = get();
    const k = item + d;
    if (k >= 0 && k < MENU[tab].items.length) return set({ item: k });
    const t = tab === 0 ? 1 : 0;
    set({ tab: t, item: d > 0 ? 0 : MENU[t].items.length - 1 });
  };
  return {
    // Камера открывается на последнем снятом кадре — как настоящая в режиме просмотра.
    frame: FRAME_COUNT,
    mode: 'single',
    zoom: 0,
    disp: 0,
    tab: 0,
    item: 0,
    slideshow: false,
    off: false,
    pan: [0.5, 0.5],
    mute: true,
    bright: 1,
    lang: 'en',
    pickTab(t) {
      if (get().off || get().mode !== 'menu') return;
      set({ tab: t, item: 0 });
    },
    pick(item) {
      if (get().off || get().mode !== 'menu') return;
      const it = MENU[get().tab].items[item];
      if (!it) return;
      set({ item });
      if (it === 'Start') startShow();
    },
    change(item, dir) {
      if (get().off || get().mode !== 'menu') return;
      const it = MENU[get().tab].items[item];
      if (!it || it === 'Start') return;
      set({ item });
      turn(it, dir, false);
    },
    open(frame) {
      if (get().off || frame < 1 || frame > FRAME_COUNT) return;
      stopShow();
      set({ frame, mode: 'single', zoom: 0, pan: [0.5, 0.5] });
    },
    panTo(x, y) {
      const { off, mode, zoom } = get();
      if (off || mode !== 'single' || !zoom) return;
      set({ pan: clampPan(x, y, zoom) });
    },
    reset() {
      stopShow();
      set({ mode: 'single', zoom: 0, pan: [0.5, 0.5], tab: 0, item: 0 });
    },
    left() {
      if (get().off) return;
      stopShow();
      const { mode, zoom, tab, item } = get();
      if (mode === 'menu') turn(MENU[tab].items[item] ?? 'Start', -1, false);
      else if (mode === 'index' || !zoom) step(-1);
      else nudge(-1, 0);
    },
    right() {
      if (get().off) return;
      stopShow();
      const { mode, zoom, tab, item } = get();
      if (mode === 'menu') turn(MENU[tab].items[item] ?? 'Start', 1, false);
      else if (mode === 'index' || !zoom) step(1);
      else nudge(1, 0);
    },
    up() {
      if (get().off) return;
      stopShow();
      const { mode, zoom } = get();
      if (mode === 'menu') walk(-1);
      else if (mode === 'index') step(-3);
      else if (zoom) nudge(0, -1);
      // При просмотре кадра стрелка «вверх» — DISP: сведения о кадре.
      else get().display();
    },
    down() {
      if (get().off) return;
      stopShow();
      const { mode, zoom } = get();
      if (mode === 'menu') walk(1);
      else if (mode === 'index') step(3);
      else if (zoom) nudge(0, 1);
    },
    set() {
      if (get().off) return;
      stopShow();
      const { mode, tab, item } = get();
      if (mode === 'index') {
        set({ mode: 'single' });
        return;
      }
      if (mode !== 'menu') return;
      const name = MENU[tab].items[item];
      if (name === 'Start') startShow();
      else if (name) turn(name, 1, true);
    },
    display() {
      if (get().off) return;
      stopShow();
      const disp = ((get().disp + 1) % 3) as Disp;
      set({ disp });
      if (disp === 1) void ask('свойства', 'L973');
    },
    menu() {
      if (get().off) return;
      stopShow();
      set({
        mode: get().mode === 'menu' ? 'single' : 'menu',
        zoom: 0,
        pan: [0.5, 0.5],
        tab: 0,
        item: 0,
      });
    },
    tele() {
      if (get().off) return;
      stopShow();
      const { mode, zoom } = get();
      if (mode === 'menu') return;
      if (mode === 'index') {
        set({ mode: 'single' });
        return;
      }
      const next = Math.min(ZOOMS.length - 1, zoom + 1);
      set({ zoom: next, pan: clampPan(...get().pan, next) });
      void ask('увеличить', 'L905');
    },
    wide() {
      if (get().off) return;
      stopShow();
      const { mode, zoom } = get();
      if (mode === 'menu') return;
      if (zoom) set({ zoom: zoom - 1, pan: clampPan(...get().pan, zoom - 1) });
      else if (mode === 'single') set({ mode: 'index' });
    },
    play() {
      if (get().off) return get().power();
      if (get().slideshow) return get().reset();
      stopShow();
      startShow();
    },
    home() {
      if (get().off) return;
      stopShow();
      set({
        mode: get().mode === 'index' ? 'single' : 'index',
        zoom: 0,
        pan: [0.5, 0.5],
        tab: 0,
        item: 0,
      });
    },
    shutter() {
      if (get().off) return;
      get().reset();
    },
    power() {
      if (get().off) {
        get().reset();
        set({ off: false, frame: FRAME_COUNT });
      } else {
        stopShow();
        set({ off: true });
      }
    },
  };
});

/** Отложили камеру — просмотр с начала (кадр остаётся). */
export const stopCamera = () => useCamera.getState().reset();
