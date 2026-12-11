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

const { useCamera } = await import('./camera.ts');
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
