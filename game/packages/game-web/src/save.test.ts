import { defaultState, type PlayerState } from '@bunker/shared';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { createSaver } from './save.ts';
import type { SaveStatus } from './store.ts';

const state = (view: PlayerState['view']): PlayerState => ({ ...defaultState([]), view });

/** Ручной put: каждый вызов ждёт, пока тест его разрешит или отклонит. */
function manualPut() {
  const calls: { s: PlayerState; resolve: () => void; reject: () => void }[] = [];
  const put = (s: PlayerState) =>
    new Promise<void>((resolve, reject) => {
      calls.push({ s, resolve, reject: () => reject(new Error('500')) });
    });
  return { put, calls };
}

describe('createSaver', () => {
  let statuses: SaveStatus[];
  beforeEach(() => {
    vi.useFakeTimers();
    statuses = [];
  });
  afterEach(() => vi.useRealTimers());

  it('три изменения за 100 мс → один запрос с последним состоянием', async () => {
    const { put, calls } = manualPut();
    const saver = createSaver(put, 500, (s) => statuses.push(s));
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(50);
    saver.schedule(state('desk'));
    await vi.advanceTimersByTimeAsync(50);
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(500);
    expect(calls.map((c) => c.s.view)).toEqual(['wall']);
  });

  it('новое изменение во время запроса уходит после него, а не параллельно', async () => {
    const { put, calls } = manualPut();
    const saver = createSaver(put, 500, (s) => statuses.push(s));
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(500);
    saver.schedule(state('desk'));
    await vi.advanceTimersByTimeAsync(500);
    expect(calls).toHaveLength(1);
    calls[0]?.resolve();
    await vi.advanceTimersByTimeAsync(0);
    expect(calls.map((c) => c.s.view)).toEqual(['wall', 'desk']);
    calls[1]?.resolve();
    await vi.advanceTimersByTimeAsync(0);
    expect(statuses.at(-1)).toBe('saved');
  });

  it('ошибка → статус error; следующее изменение сохраняет и снимает ошибку', async () => {
    const { put, calls } = manualPut();
    const saver = createSaver(put, 500, (s) => statuses.push(s));
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(500);
    calls[0]?.reject();
    await vi.advanceTimersByTimeAsync(0);
    expect(statuses.at(-1)).toBe('error');
    saver.schedule(state('desk'));
    await vi.advanceTimersByTimeAsync(500);
    calls[1]?.resolve();
    await vi.advanceTimersByTimeAsync(0);
    expect(calls.map((c) => c.s.view)).toEqual(['wall', 'desk']);
    expect(statuses.at(-1)).toBe('saved');
  });

  it('flush отправляет отложенное сразу', async () => {
    const { put, calls } = manualPut();
    const saver = createSaver(put, 500, (s) => statuses.push(s));
    saver.schedule(state('wall'));
    const done = saver.flush();
    expect(calls.map((c) => c.s.view)).toEqual(['wall']);
    calls[0]?.resolve();
    await done;
  });

  it('flush во время запроса шлёт отложенное сразу, не дожидаясь первого', async () => {
    const { put, calls } = manualPut();
    const saver = createSaver(put, 500, (s) => statuses.push(s));
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(500);
    saver.schedule(state('desk'));
    void saver.flush();
    expect(calls.map((c) => c.s.view)).toEqual(['wall', 'desk']);
  });

  it('после ошибки состояние не теряется: flush шлёт его снова', async () => {
    const { put, calls } = manualPut();
    const saver = createSaver(put, 500, (s) => statuses.push(s));
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(500);
    calls[0]?.reject();
    await vi.advanceTimersByTimeAsync(0);
    void saver.flush();
    expect(calls.map((c) => c.s.view)).toEqual(['wall', 'wall']);
  });

  it('после ошибки сохранение повторяется само через 3 с', async () => {
    const { put, calls } = manualPut();
    const saver = createSaver(put, 500, (s) => statuses.push(s));
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(500);
    calls[0]?.reject();
    await vi.advanceTimersByTimeAsync(3000);
    expect(calls.map((c) => c.s.view)).toEqual(['wall', 'wall']);
    calls[1]?.resolve();
    await vi.advanceTimersByTimeAsync(0);
    expect(statuses.at(-1)).toBe('saved');
  });

  it('каждый запрос несёт номер версии, и он растёт', async () => {
    const seqs: number[] = [];
    const saver = createSaver(async (_s, seq) => {
      seqs.push(seq);
    });
    saver.schedule(state('wall'));
    await saver.flush();
    saver.schedule(state('desk'));
    await saver.flush();
    expect(seqs).toHaveLength(2);
    expect(seqs[1] ?? 0).toBeGreaterThan(seqs[0] ?? 0);
  });

  it('отказ сервера по существу (4xx) — «rejected» и без повторов (R2-03)', async () => {
    let n = 0;
    const saver = createSaver(
      async () => {
        n++;
        throw Object.assign(new Error('400'), { status: 400 });
      },
      500,
      (s) => statuses.push(s),
    );
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(500);
    await vi.advanceTimersByTimeAsync(10_000);
    expect(n).toBe(1);
    expect(statuses.at(-1)).toBe('rejected');
  });

  it('RV-48: номер — счётчик страницы с 1, часы устройства не участвуют', async () => {
    vi.setSystemTime(new Date('2099-01-01'));
    const seqs: number[] = [];
    const saver = createSaver(async (_s, seq) => {
      seqs.push(seq);
    });
    saver.schedule(state('wall'));
    await saver.flush();
    vi.setSystemTime(new Date('2001-01-01'));
    saver.schedule(state('desk'));
    await saver.flush();
    expect(seqs).toEqual([1, 2]);
  });

  it('RV-50: отказ 4xx — не тупик: следующее изменение уходит снова', async () => {
    let n = 0;
    const saver = createSaver(
      async () => {
        n++;
        if (n === 1) throw Object.assign(new Error('400'), { status: 400 });
      },
      500,
      (s) => statuses.push(s),
    );
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(500);
    expect(statuses.at(-1)).toBe('rejected');
    saver.schedule(state('desk'));
    await vi.advanceTimersByTimeAsync(500);
    expect(n).toBe(2);
    expect(statuses.at(-1)).toBe('saved');
  });

  it('DEV-A: 409 — «conflict», сохранение останавливается', async () => {
    let n = 0;
    const saver = createSaver(
      async () => {
        n++;
        throw Object.assign(new Error('409'), { status: 409 });
      },
      500,
      (s) => statuses.push(s),
    );
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(500);
    saver.schedule(state('desk'));
    await saver.flush(true);
    await vi.advanceTimersByTimeAsync(10_000);
    expect(n).toBe(1);
    expect(statuses.at(-1)).toBe('conflict');
  });

  it('RV-57: 401 — «signedout», состояние не теряется и уходит при следующей отправке', async () => {
    const sent: PlayerState['view'][] = [];
    let signedIn = false;
    const saver = createSaver(
      async (s) => {
        if (!signedIn) throw Object.assign(new Error('401'), { status: 401 });
        sent.push(s.view);
      },
      500,
      (s) => statuses.push(s),
    );
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(500);
    expect(statuses.at(-1)).toBe('signedout');
    signedIn = true;
    await saver.flush();
    expect(sent).toEqual(['wall']);
  });

  it('RV-56: keepalive — только при закрытии страницы', async () => {
    const closing: boolean[] = [];
    const saver = createSaver(async (_s, _seq, c) => {
      closing.push(c ?? false);
    });
    saver.schedule(state('wall'));
    await saver.flush();
    saver.schedule(state('desk'));
    await saver.flush(true);
    expect(closing).toEqual([false, true]);
  });

  it('T-58: запрос был в пути, когда страницу закрыли, — то же состояние уходит ещё раз, с keepalive', async () => {
    const calls: { view: PlayerState['view']; closing: boolean }[] = [];
    const answers: (() => void)[] = [];
    const saver = createSaver((s, _seq, c) => {
      calls.push({ view: s.view, closing: c ?? false });
      return new Promise<void>((resolve) => {
        answers.push(resolve);
      });
    });
    saver.schedule(state('wall'));
    await vi.advanceTimersByTimeAsync(500);
    // Ответа ещё нет: браузер оборвёт обычный запрос вместе со страницей.
    void saver.flush(true);
    expect(calls).toEqual([
      { view: 'wall', closing: false },
      { view: 'wall', closing: true },
    ]);
    for (const answer of answers) answer();
    await vi.advanceTimersByTimeAsync(0);
    // Ответ пришёл — досылать при закрытии нечего.
    await saver.flush(true);
    expect(calls).toHaveLength(2);
  });

  it('stop — отложенное выброшено, новое не уходит, и при уходе со страницы тоже (R2-04)', async () => {
    const { put, calls } = manualPut();
    const saver = createSaver(put, 500, (s) => statuses.push(s));
    saver.schedule(state('wall'));
    saver.stop();
    saver.schedule(state('desk'));
    await saver.flush();
    await vi.advanceTimersByTimeAsync(5000);
    expect(calls).toHaveLength(0);
    saver.resume();
    saver.schedule(state('desk'));
    await vi.advanceTimersByTimeAsync(500);
    expect(calls.map((c) => c.s.view)).toEqual(['desk']);
  });
});
