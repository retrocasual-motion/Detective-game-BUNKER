import { describe, expect, it } from 'vitest';
import {
  addBlank,
  closeTab,
  follow,
  fromSaved,
  goBack,
  goFwd,
  newTab,
  normAddress,
  openAddress,
  TABS_MAX,
  type Tabs,
  toSaved,
} from './tabs.ts';

const HOME = 'blackwood-chronicle.com/arhiv';
const start = (): Tabs => ({ tabs: [newTab(HOME)], at: 0 });
const urls = (s: Tabs) => s.tabs.map((t) => t.url);

describe('вкладки браузера компьютера (ART-98)', () => {
  it('сайт из материала — новой вкладкой; уже открытый — переход на его вкладку', () => {
    let s = openAddress(start(), 'vaultline-program.com');
    expect(urls(s)).toEqual([HOME, 'vaultline-program.com']);
    expect(s.at).toBe(1);
    s = openAddress(s, 'skycell-mobile.com');
    s = openAddress(s, 'https://www.VAULTLINE-program.com/');
    expect(urls(s)).toHaveLength(3);
    expect(s.at).toBe(1);
  });

  it('пустая вкладка «＋» — адрес открывается в ней', () => {
    let s = addBlank(start());
    expect(s.at).toBe(1);
    s = openAddress(s, 'aspen-bank.com');
    expect(urls(s)).toEqual([HOME, 'aspen-bank.com']);
    expect(s.at).toBe(1);
  });

  it('назад и вперёд — у каждой вкладки свои', () => {
    let s = openAddress(start(), 'vaultline-program.com');
    s = follow(s, 'vaultline-program.com/cabinet');
    s = follow(s, 'vaultline-program.com/storage');
    expect(s.tabs[1]?.back).toEqual(['vaultline-program.com', 'vaultline-program.com/cabinet']);
    expect(s.tabs[0]?.back).toEqual([]);
    s = goBack(s);
    expect(s.tabs[1]?.url).toBe('vaultline-program.com/cabinet');
    expect(s.tabs[1]?.fwd).toEqual(['vaultline-program.com/storage']);
    s = goFwd(s);
    expect(s.tabs[1]?.url).toBe('vaultline-program.com/storage');
    // У первой вкладки истории нет — «назад» ничего не меняет.
    const first = { ...s, at: 0 };
    expect(goBack(first)).toBe(first);
    // Новый переход стирает «вперёд».
    s = follow(goBack(s), 'vaultline-program.com/x');
    expect(s.tabs[1]?.fwd).toEqual([]);
  });

  it('закрыли вкладку — другие остались; последнюю — осталась одна пустая', () => {
    let s = openAddress(openAddress(start(), 'a.com'), 'b.com');
    s = closeTab(s, 1);
    expect(urls(s)).toEqual([HOME, 'b.com']);
    expect(s.at).toBe(1);
    s = closeTab(s, 0);
    expect(urls(s)).toEqual(['b.com']);
    expect(s.at).toBe(0);
    s = closeTab(s, 0);
    expect(urls(s)).toEqual(['']);
  });

  it('вкладок не больше предела: новая встаёт на место самой левой неактивной', () => {
    let s = start();
    for (let k = 0; k < TABS_MAX + 2; k++) s = openAddress(s, `site-${k}.com`);
    expect(s.tabs).toHaveLength(TABS_MAX);
    expect(s.tabs[s.at]?.url).toBe(`site-${TABS_MAX + 1}.com`);
    expect(addBlank(s)).toBe(s);
  });

  it('сохранение и обратно: адреса, история, открытая вкладка', () => {
    let s = openAddress(start(), 'vaultline-program.com');
    s = follow(s, 'vaultline-program.com/cabinet');
    const saved = toSaved(s);
    expect(saved).toEqual({
      tabs: [
        { url: HOME },
        { url: 'vaultline-program.com/cabinet', back: ['vaultline-program.com'] },
      ],
      tab: 1,
    });
    const again = fromSaved(saved.tabs, saved.tab, HOME);
    expect(urls(again)).toEqual(urls(s));
    expect(again.at).toBe(1);
    expect(again.tabs[1]?.back).toEqual(['vaultline-program.com']);
    // Сохранения нет — одна вкладка с архивом; номер вкладки вне списка — последняя.
    expect(urls(fromSaved(undefined, undefined, HOME))).toEqual([HOME]);
    expect(fromSaved(saved.tabs, 9, HOME).at).toBe(1);
  });

  it('адрес сравнивается без протокола, www и хвостовой косой', () => {
    expect(normAddress(' HTTPS://www.Aspen-Bank.com/ ')).toBe('aspen-bank.com');
  });
});
