import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const postAction = vi.fn(async () => ({ reply: '', released: [] }));
vi.mock('../api.ts', () => ({
  PAGE_ID: 'p-test',
  postAction,
  putState: vi.fn(async () => {}),
  getState: vi.fn(),
  getMaterials: vi.fn(),
  getExcerpts: vi.fn(async () => []),
  ackExcerpts: vi.fn(async () => {}),
}));

const { clampPan, menuValue, useCamera, zoomOf } = await import('./camera.ts');
const { FRAME_COUNT } = await import('./frames.ts');
const cam = () => useCamera.getState();

describe('кнопки модели камеры (прогон, этап 5; ART-77)', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    postAction.mockClear();
    cam().reset();
    useCamera.setState({ off: false, frame: FRAME_COUNT, disp: 0 });
  });
  afterEach(() => {
    cam().reset();
    vi.useRealTimers();
  });

  it('▶ — слайд-шоу: пуск (кадр раз в 3 с) и стоп — кадр остаётся', () => {
    useCamera.setState({ frame: 4, zoom: 2, mode: 'index' });
    cam().play();
    expect(cam()).toMatchObject({ slideshow: true, mode: 'single', zoom: 0, frame: 4 });
    vi.advanceTimersByTime(6100);
    expect(cam().frame).toBe(6);
    cam().play();
    expect(cam()).toMatchObject({ slideshow: false, mode: 'single', frame: 6 });
    vi.advanceTimersByTime(6100);
    expect(cam().frame).toBe(6);
  });

  it('«домой» — таблица кадров: открыть и закрыть; меню и увеличение закрываются', () => {
    useCamera.setState({ zoom: 3 });
    cam().home();
    expect(cam()).toMatchObject({ mode: 'index', zoom: 0 });
    cam().home();
    expect(cam().mode).toBe('single');
    cam().menu();
    cam().home();
    expect(cam().mode).toBe('index');
  });

  it('спуск — к текущему кадру: без меню, таблицы, слайд-шоу и увеличения', () => {
    useCamera.setState({ frame: 5 });
    cam().menu();
    cam().shutter();
    expect(cam()).toMatchObject({ mode: 'single', frame: 5, zoom: 0 });
    cam().play();
    cam().shutter();
    expect(cam()).toMatchObject({ slideshow: false, frame: 5 });
    cam().home();
    cam().shutter();
    expect(cam().mode).toBe('single');
  });

  it('питание — гасит экран и слайд-шоу; включает на последнем кадре', () => {
    useCamera.setState({ frame: 3 });
    cam().play();
    cam().power();
    expect(cam()).toMatchObject({ off: true, slideshow: false });
    vi.advanceTimersByTime(9000);
    expect(cam().frame).toBe(3);
    cam().power();
    expect(cam()).toMatchObject({ off: false, frame: FRAME_COUNT, mode: 'single', zoom: 0 });
  });

  it('экран погашен — действуют только питание и ▶ (обе включают)', () => {
    useCamera.setState({ frame: 3 });
    cam().power();
    const before = { ...cam() };
    for (const k of [
      'left',
      'right',
      'up',
      'down',
      'set',
      'display',
      'menu',
      'tele',
      'wide',
      'home',
      'shutter',
    ] as const)
      cam()[k]();
    expect(cam()).toMatchObject({
      off: true,
      frame: before.frame,
      mode: before.mode,
      zoom: before.zoom,
      disp: before.disp,
    });
    cam().play();
    expect(cam()).toMatchObject({ off: false, frame: FRAME_COUNT, slideshow: false });
  });

  it('стрелка «вверх» при просмотре кадра — DISP; в таблице — ряд выше', () => {
    cam().up();
    expect(cam().disp).toBe(1);
    cam().home();
    useCamera.setState({ frame: 5 });
    cam().up();
    expect(cam()).toMatchObject({ frame: 2, disp: 1 });
  });

  it('ни одна из четырёх кнопок не обращается к движку (материалов не открывает)', () => {
    cam().play();
    cam().play();
    cam().home();
    cam().home();
    cam().shutter();
    cam().power();
    cam().power();
    expect(postAction).not.toHaveBeenCalled();
  });
});

describe('экран камеры (прогон, этап 13; ART-108, ART-109)', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    postAction.mockClear();
    cam().reset();
    useCamera.setState({
      off: false,
      frame: FRAME_COUNT,
      disp: 0,
      mute: true,
      bright: 1,
      lang: 'en',
    });
  });
  afterEach(() => {
    cam().reset();
    vi.useRealTimers();
  });

  it('меню: «вверх / вниз» идут по строкам подряд через обе вкладки', () => {
    cam().menu();
    expect(cam()).toMatchObject({ mode: 'menu', tab: 0, item: 0 });
    cam().down();
    expect(cam()).toMatchObject({ tab: 1, item: 0 });
    cam().down();
    cam().down();
    expect(cam()).toMatchObject({ tab: 1, item: 2 });
    cam().down();
    expect(cam()).toMatchObject({ tab: 0, item: 0 });
    cam().up();
    expect(cam()).toMatchObject({ tab: 1, item: 2 });
  });

  it('меню: «влево / вправо» меняют значение — яркость до края, без круга; SET — по кругу', () => {
    cam().menu();
    cam().down();
    // Mute: любая стрелка переключает.
    cam().right();
    expect(cam().mute).toBe(false);
    cam().left();
    expect(cam().mute).toBe(true);
    cam().down();
    cam().right();
    cam().right();
    expect(menuValue(cam(), 'LCD Brightness')).toBe('Bright');
    cam().left();
    cam().left();
    cam().left();
    expect(menuValue(cam(), 'LCD Brightness')).toBe('Dark');
    cam().set();
    cam().set();
    cam().set();
    expect(menuValue(cam(), 'LCD Brightness')).toBe('Dark');
    cam().down();
    cam().set();
    expect(cam().lang).toBe('ru');
    expect(menuValue(cam(), 'Language')).toBe('Русский');
    // Вкладка и строка остались: стрелки не листают вкладки.
    expect(cam()).toMatchObject({ mode: 'menu', tab: 1, item: 2 });
  });

  it('меню: «Start» — пуск слайд-шоу (SET и нажатие на строку); стрелки его не запускают', () => {
    cam().menu();
    cam().right();
    cam().left();
    expect(cam()).toMatchObject({ mode: 'menu', slideshow: false });
    cam().set();
    expect(cam()).toMatchObject({ mode: 'single', slideshow: true });
    cam().menu();
    expect(cam().slideshow).toBe(false);
    cam().pick(0);
    expect(cam()).toMatchObject({ mode: 'single', slideshow: true });
  });

  it('нажатия на экран: вкладка, строка, «◀ ▶» у значения — только в меню', () => {
    cam().pickTab(1);
    cam().change(0, 1);
    expect(cam()).toMatchObject({ tab: 0, mute: true });
    cam().menu();
    cam().pickTab(1);
    expect(cam()).toMatchObject({ tab: 1, item: 0 });
    cam().pick(2);
    expect(cam()).toMatchObject({ item: 2, lang: 'en' });
    cam().change(1, 1);
    expect(cam()).toMatchObject({ item: 1, bright: 2 });
    cam().change(1, 1);
    expect(cam().bright).toBe(2);
    cam().change(0, -1);
    expect(cam().mute).toBe(false);
  });

  it('нажатие на миниатюру открывает кадр; чужой номер — ничего', () => {
    cam().home();
    cam().open(4);
    expect(cam()).toMatchObject({ mode: 'single', frame: 4, zoom: 0 });
    cam().open(FRAME_COUNT + 1);
    cam().open(0);
    expect(cam().frame).toBe(4);
  });

  it('увеличение: рамка «где я» не выходит за кадр; стрелки двигают её, а не листают', () => {
    useCamera.setState({ frame: 5 });
    cam().tele();
    cam().tele();
    expect(zoomOf(cam().zoom)).toBe(4);
    expect(cam().pan).toEqual([0.5, 0.5]);
    cam().panTo(0, 1);
    expect(cam().pan).toEqual([0.125, 0.875]);
    cam().right();
    expect(cam().frame).toBe(5);
    expect(cam().pan).toEqual([0.25, 0.875]);
    cam().up();
    expect(cam().pan).toEqual([0.25, 0.75]);
    expect(cam().disp).toBe(0);
    // Меньше увеличение — окно шире, середина остаётся внутри кадра.
    cam().panTo(1, 1);
    cam().wide();
    expect(cam().pan).toEqual([0.75, 0.75]);
    cam().wide();
    expect(cam()).toMatchObject({ zoom: 0, pan: [0.5, 0.5] });
    // Без увеличения рамки нет — тянуть нечего.
    cam().panTo(0, 0);
    expect(cam().pan).toEqual([0.5, 0.5]);
  });

  it('clampPan: при ×2 середина окна — от четверти до трёх четвертей', () => {
    expect(clampPan(0, 0.9, 1)).toEqual([0.25, 0.75]);
    expect(clampPan(0.4, 0.6, 1)).toEqual([0.4, 0.6]);
    expect(clampPan(0.2, 0.8, 0)).toEqual([0.5, 0.5]);
  });
});
