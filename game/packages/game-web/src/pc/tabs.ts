import type { PcTab } from '@bunker/shared';

/**
 * Вкладки браузера компьютера следователя (ART-98; прогон, этап 10): каждый сайт, открытый из
 * материала, записки, выписки или адресной строки, — новой вкладкой; уже открытый адрес — переход на
 * его вкладку. «Назад» и «вперёд» у каждой вкладки свои. Сохраняются вместе с окнами (`state.pc`).
 */

export interface Tab {
  /** Номер вкладки в этом окне (не сохраняется): по нему вкладка держит свою страницу. */
  id: number;
  /** Адрес; пусто — новая пустая вкладка. */
  url: string;
  back: string[];
  fwd: string[];
  /** Письмо веб-почты, открытое по выписке. */
  letter?: number;
}

/** Сколько вкладок держит окно: больше — новая открывается на месте самой старой неактивной. */
export const TABS_MAX = 8;

/** Адрес для сравнения: без протокола, www, хвостовой косой, регистра. */
export const normAddress = (a: string) =>
  a
    .trim()
    .toLowerCase()
    .replace(/^https?:\/\//, '')
    .replace(/^www\./, '')
    .replace(/[/?#]+$/, '');

let seq = 0;
export const newTab = (url = '', letter?: number): Tab => ({
  id: ++seq,
  url,
  back: [],
  fwd: [],
  ...(letter ? { letter } : {}),
});

export interface Tabs {
  tabs: Tab[];
  at: number;
}

/**
 * Открыть адрес «снаружи» (из материала, выписки, адресной строки, закладки): уже открыт — на его
 * вкладку; текущая вкладка пустая — в ней; иначе — новой вкладкой.
 */
export function openAddress(s: Tabs, address: string, letter?: number): Tabs {
  const want = normAddress(address);
  const same = s.tabs.findIndex((t) => t.url && normAddress(t.url) === want);
  if (same >= 0) {
    const tabs = letter ? s.tabs.map((t, k) => (k === same ? { ...t, letter } : t)) : s.tabs;
    return { tabs, at: same };
  }
  const cur = s.tabs[s.at];
  if (cur && !cur.url)
    return {
      tabs: s.tabs.map((t, k) =>
        k === s.at ? { ...t, url: address, ...(letter ? { letter } : {}) } : t,
      ),
      at: s.at,
    };
  if (s.tabs.length >= TABS_MAX) {
    // Место кончилось — на месте самой левой неактивной вкладки.
    const k = s.tabs.findIndex((_, i) => i !== s.at);
    const tabs = s.tabs.filter((_, i) => i !== k);
    return { tabs: [...tabs, newTab(address, letter)], at: tabs.length };
  }
  return { tabs: [...s.tabs, newTab(address, letter)], at: s.tabs.length };
}

/** Переход по ссылке внутри страницы: в этой же вкладке, прежний адрес — в «назад». */
export function follow(s: Tabs, address: string): Tabs {
  return {
    ...s,
    tabs: s.tabs.map((t, k) =>
      k === s.at ? { id: t.id, url: address, back: [...t.back, t.url].slice(-30), fwd: [] } : t,
    ),
  };
}

/** Сервер ответил другим адресом (переадресация) — поправить адрес вкладки, историю не трогать. */
export const settle = (s: Tabs, id: number, address: string): Tabs => ({
  ...s,
  tabs: s.tabs.map((t) => (t.id === id ? { ...t, url: address } : t)),
});

export function goBack(s: Tabs): Tabs {
  const t = s.tabs[s.at];
  const prev = t?.back[t.back.length - 1];
  if (!t || prev === undefined) return s;
  const next: Tab = { id: t.id, url: prev, back: t.back.slice(0, -1), fwd: [t.url, ...t.fwd] };
  return { ...s, tabs: s.tabs.map((x, k) => (k === s.at ? next : x)) };
}

export function goFwd(s: Tabs): Tabs {
  const t = s.tabs[s.at];
  const next = t?.fwd[0];
  if (!t || next === undefined) return s;
  const moved: Tab = { id: t.id, url: next, back: [...t.back, t.url], fwd: t.fwd.slice(1) };
  return { ...s, tabs: s.tabs.map((x, k) => (k === s.at ? moved : x)) };
}

/** Закрыть вкладку: соседние остаются; последнюю закрыли — остаётся одна пустая. */
export function closeTab(s: Tabs, k: number): Tabs {
  const tabs = s.tabs.filter((_, i) => i !== k);
  if (!tabs.length) return { tabs: [newTab()], at: 0 };
  const at = k < s.at ? s.at - 1 : Math.min(s.at, tabs.length - 1);
  return { tabs, at };
}

export const addBlank = (s: Tabs): Tabs =>
  s.tabs.length >= TABS_MAX ? s : { tabs: [...s.tabs, newTab()], at: s.tabs.length };

/** Вкладки — в сохранение и обратно. */
export const toSaved = (s: Tabs): { tabs: PcTab[]; tab: number } => ({
  tabs: s.tabs.map((t) => ({
    url: t.url,
    ...(t.back.length ? { back: t.back } : {}),
    ...(t.fwd.length ? { fwd: t.fwd } : {}),
    ...(t.letter ? { letter: t.letter } : {}),
  })),
  tab: s.at,
});

export function fromSaved(
  saved: readonly PcTab[] | undefined,
  at: number | undefined,
  home: string,
): Tabs {
  const tabs = (saved ?? []).slice(0, TABS_MAX).map((t) => ({
    ...newTab(t.url, t.letter),
    back: t.back ?? [],
    fwd: t.fwd ?? [],
  }));
  if (!tabs.length) return { tabs: [newTab(home)], at: 0 };
  return { tabs, at: Math.max(0, Math.min(tabs.length - 1, at ?? 0)) };
}
