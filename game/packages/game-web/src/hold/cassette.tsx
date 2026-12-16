import { useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef, useState } from 'react';
import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Box3, type Intersection, Object3D, Vector3 } from 'three';
import { create } from 'zustand';
import { reducedMotion } from '../motion.ts';
import { NO_LINKS } from '../paperLinks.tsx';
import { type Media, parseMedia, rowAt } from '../player/media.ts';
import { useGame } from '../store.ts';
import Held3D, { type Focus, useSpot } from './Held3D.tsx';
import type { PropFrame } from './props/frame.ts';
import { useKeys } from './props/keys.ts';
import { useProp } from './props/useProp.ts';
import { buildRecorder462, type Recorder462 } from './recorder462/recorder462.js';
import { type TapeMove, tapeStep, WIND_STEP } from './tape.ts';

/**
 * Проигрыватель микрокассет бюро с кассетой «06.10.08» (A-272, AC-4; L462): из коробки банка.
 * Вид — модель `design/props-web/recorder462` (ART-87…90; прогон, этап 5): корпус 60 × 110 мм,
 * окно с кассетой спереди, клавиши на правой грани, счётчик ленты и лампочка на корпусе, наклейка
 * бюро на спинке. В руках его вертят; щелчок по корпусу — вплотную, под углом, чтобы были видны и
 * окно, и клавиши; щелчок по окну — кассета набок, читать дату. Клавиши нажимают на самой вещи:
 * пуск остаётся утопленным, стоп отпускает его, красная возвращает запись в начало; перемотка —
 * пока держат пустое место прорези у стрелки или ведут сам ползунок. Звука в сборке нет: под
 * проигрывателем — строка записи той точки (K8; звук — на этапе дизайна).
 */

export const CASSETTE_ID = 'L462';

/** Место записи на кассете от её начала, с: счётчик показывает 000 в начале записи. */
const T0 = 300;

/** Охват в руках: 110 мм по высоте, 60 по ширине (как в демо). */
const FRAME: PropFrame = { size: [0.11, 0.06] };

/** Вплотную — под углом: видны и окно с кассетой, и клавиши на правой грани (ракурс `keys`). */
const PLAYER_FOCUS: Focus = {
  name: 'cassette',
  pose: { yaw: -0.85, pitch: 0.22 },
  at: [0, 0, 0],
  w: 0.075,
  h: 0.118,
  lift: 0.16,
  fill: [0.9, 0.5],
};
/** Кассета в окне набок: дата читается строкой (ракурс `date`). */
const DATE_FOCUS: Focus = {
  name: 'cassette-date',
  pose: { yaw: 0.05, pitch: 0.06, roll: -Math.PI / 2 },
  at: [-0.011, 0.0265, 0.011],
  w: 0.05,
  h: 0.034,
  fill: [0.55, 0.5],
};
/** Окно с кассетой на переде вещи, м: щелчок в нём — рассмотреть кассету. */
const WINDOW = { x: [-0.024, 0.002], y: [0.006, 0.047] } as const;

/** Где стоит лента и что с ней делают — общее для модели и листа под ней. */
interface Tape extends TapeMove {
  dur: number;
  play(): void;
  stop(): void;
  /** Перемотку держат: −1 — назад, +1 — вперёд, 0 — отпустили. */
  hold(dir: -1 | 0 | 1): void;
  /** Красная клавиша: стоп, лента быстро уходит в начало записи. */
  rewind(): void;
  /** Шаг с клавиатуры, с. */
  step(d: number): void;
}
const useTape = create<Tape>((set, get) => ({
  t: 0,
  playing: false,
  wind: 0,
  toStart: false,
  dur: 0,
  play() {
    const { t, dur } = get();
    // Кончилась — пуск с начала, как после перемотки.
    set({ playing: true, toStart: false, t: t >= dur ? 0 : t });
  },
  stop() {
    set({ playing: false });
  },
  hold(dir) {
    set({ wind: dir, ...(dir ? { toStart: false } : {}) });
  },
  rewind() {
    set({ playing: false, wind: 0, toStart: get().t > 0 });
  },
  step(d) {
    const { t, dur } = get();
    set({ t: Math.max(0, Math.min(dur, t + d)), toStart: false });
  },
}));

const moving = (s: TapeMove) => s.playing || s.wind !== 0 || s.toStart;

/**
 * Самый длинный шаг ленты, с. Лента идёт по часам, а не по кадрам (T-52): на медленной машине кадр
 * длиннее 0,1 с, и с прежним пределом в 0,1 с запись шла медленнее настоящего времени — строка
 * расшифровки и счётчик отставали (а звук, когда появится, разошёлся бы с ними). Предел остаётся
 * только от скачка: вкладку свернули — кадров не было, вернулись — лента не прыгает на минуту.
 */
const TAPE_DT_MAX = 1;

/** Лента идёт: кадр за кадром, пока её что-то движет; запись доиграла — стоп. */
function useTapeClock() {
  const run = useTape(moving);
  useEffect(() => {
    if (!run) return;
    let raf = 0;
    let last = performance.now();
    const frame = (now: number) => {
      const dt = Math.min(TAPE_DT_MAX, (now - last) / 1000);
      last = now;
      const s = useTape.getState();
      useTape.setState(tapeStep(s, s.dur, dt));
      if (moving(useTape.getState())) raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, [run]);
}

type Part = 'keys' | 'date';

/** Точка на вещи для невидимой кнопки: середина детали, осью Z — наружу от грани с клавишами. */
function anchorAt(dev: Recorder462, name: string, dy = 0): Object3D {
  const o = new Object3D();
  const node = dev.getObjectByName(name);
  if (node) {
    dev.updateMatrixWorld(true);
    const c = new Box3().setFromObject(node).getCenter(new Vector3());
    dev.worldToLocal(c);
    o.position.set(c.x, c.y + dy, c.z);
  }
  o.rotation.y = Math.PI / 2;
  dev.add(o);
  return o;
}

function Player({ part, onPart }: { part: Part | null; onPart: (p: Part) => void }) {
  const dev = useProp('recorder-462', buildRecorder462, { tapeTime: T0 });
  const tape = useTape.getState;
  const cam = useThree((s) => s.camera);
  const canvas = useThree((s) => s.gl.domElement);

  // Лента, счётчик, защёлка пуска и лампочка — по состоянию ленты, без перерисовки React.
  useEffect(() => {
    if (!dev) return;
    const ud = dev.userData;
    ud.setCounterZero(T0);
    let shown = Number.NaN;
    const apply = (s: Tape) => {
      // «Уменьшить движение»: катушки не крутятся плавно — лента встаёт на место раз в секунду.
      const t = reducedMotion() && moving(s) ? Math.floor(s.t) : s.t;
      if (t !== shown) {
        shown = t;
        ud.setTapeTime(T0 + t);
      }
      ud.setKeyLatched('btn_play', s.playing);
      if (ud.lampOn() !== moving(s)) ud.setLamp(moving(s));
      // Что показывает сама вещь — для автотестов и проб: счётчик на корпусе, лампочка, ход ленты.
      const d = canvas.dataset;
      const now = {
        counter: String(ud.counterValue()).padStart(3, '0'),
        lamp: ud.lampOn() ? 'on' : 'off',
        tape: s.toStart
          ? 'to-start'
          : s.wind
            ? s.wind > 0
              ? 'ff'
              : 'rew'
            : s.playing
              ? 'play'
              : 'stop',
      };
      for (const [k, v] of Object.entries(now)) if (d[k] !== v) d[k] = v;
    };
    apply(tape());
    return useTape.subscribe(apply);
  }, [dev, canvas]);

  // Ползунок перемотки под указателем: сколько пикселей экрана — его полный ход «вперёд».
  const slide = (ev: PointerEvent) => {
    const o = dev?.getObjectByName('wind_slider');
    if (!dev || !o) return null;
    const r = canvas.getBoundingClientRect();
    const a = o.localToWorld(new Vector3(0, 0, 0)).project(cam);
    const b = o.localToWorld(new Vector3(0, 0, -0.003)).project(cam);
    const dir: [number, number] = [((b.x - a.x) / 2) * r.width, (-(b.y - a.y) / 2) * r.height];
    const [x0, y0] = [ev.clientX, ev.clientY];
    return {
      move(e: PointerEvent) {
        const v = Math.max(
          -1,
          Math.min(
            1,
            ((e.clientX - x0) * dir[0] + (e.clientY - y0) * dir[1]) /
              Math.max(16, dir[0] * dir[0] + dir[1] * dir[1]),
          ),
        );
        dev.userData.setSlider(Math.abs(v) < 0.02 ? 0.02 * Math.sign(v || 1) : v);
        tape().hold(v > 0.4 ? 1 : v < -0.4 ? -1 : 0);
      },
      end() {
        dev.userData.setSlider(0);
        tape().hold(0);
      },
    };
  };

  const inWindow = (hit: Intersection) => {
    if (!dev) return false;
    const p = dev.worldToLocal(hit.point.clone());
    return (
      p.z > 0 && p.x > WINDOW.x[0] && p.x < WINDOW.x[1] && p.y > WINDOW.y[0] && p.y < WINDOW.y[1]
    );
  };
  const act = (name: string) => {
    if (name === 'btn_play') tape().play();
    else if (name === 'btn_stop') tape().stop();
    else if (name === 'btn_rec') tape().rewind();
    // Запись слышно строкой под проигрывателем — она видна вплотную.
    if (part !== 'keys') onPart('keys');
  };
  const handlers = useKeys(dev, {
    holds: (name) => name === 'btn_ff' || name === 'btn_rew',
    held: (name, down) => {
      tape().hold(down ? (name === 'btn_ff' ? 1 : -1) : 0);
      if (down && part !== 'keys') onPart('keys');
    },
    press: act,
    grab: (hit, ev) => {
      const ud = dev?.userData;
      if (!ud?.sliderFromHit(hit)) return null;
      // Ползунок ещё не вернулся после нажатия у стрелки (T-50): он стоит под указателем на том же
      // месте прорези, у той же стрелки. Это снова нажатие «перемотка», а не «взяли ползунок» —
      // иначе второе быстрое нажатие с удержанием ленту не мотало бы.
      const side = ud.keyFromHit(hit);
      if (side && ud.keyDepth(side) > 0.05) return null;
      return slide(ev);
    },
    part: (hit) => part !== 'date' && inWindow(hit),
    body: (hit) => {
      if (part !== 'date' && inWindow(hit)) onPart('date');
      else if (!part) onPart('keys');
    },
  });

  // Невидимые кнопки — клавиатура, читалки и автотесты; мышью жмут сами клавиши.
  const anchors = useMemo(() => {
    if (!dev) return null;
    return {
      play: anchorAt(dev, 'btn_play'),
      stop: anchorAt(dev, 'btn_stop'),
      rec: anchorAt(dev, 'btn_rec'),
      ff: anchorAt(dev, 'wind_slider', 0.005),
      rew: anchorAt(dev, 'wind_slider', -0.005),
    };
  }, [dev]);
  const body = useRef<Object3D>(null);
  const date = useRef<Object3D>(null);
  const key = (name: string, fn: () => void) => () => {
    dev?.userData.pressKey(name, 160);
    fn();
  };
  const ref = (o: Object3D | undefined) => ({ current: o ?? null });
  useSpot(part ? NONE : body, {
    id: 'cassette-player',
    label: 'Слушать запись',
    testId: 'cassette-player',
    onClick: () => onPart('keys'),
  });
  useSpot(part === 'date' ? NONE : date, {
    id: 'cassette-window',
    label: 'Рассмотреть кассету в окне',
    testId: 'cassette-window',
    onClick: () => onPart('date'),
  });
  useSpot(ref(anchors?.play), {
    id: 'cassette-play',
    label: 'Пуск',
    testId: 'cassette-play',
    onClick: key('btn_play', () => act('btn_play')),
    passive: true,
  });
  useSpot(ref(anchors?.stop), {
    id: 'cassette-stop',
    label: 'Стоп',
    testId: 'cassette-stop',
    onClick: key('btn_stop', () => act('btn_stop')),
    passive: true,
  });
  useSpot(ref(anchors?.rec), {
    id: 'cassette-start',
    label: 'В начало записи',
    testId: 'cassette-start',
    onClick: key('btn_rec', () => act('btn_rec')),
    passive: true,
  });
  useSpot(ref(anchors?.ff), {
    id: 'cassette-ff',
    label: 'Перемотка вперёд',
    testId: 'cassette-ff',
    onClick: key('btn_ff', () => tape().step(WIND_STEP)),
    passive: true,
  });
  useSpot(ref(anchors?.rew), {
    id: 'cassette-rew',
    label: 'Перемотка назад',
    testId: 'cassette-rew',
    onClick: key('btn_rew', () => tape().step(-WIND_STEP)),
    passive: true,
  });

  if (!dev) return null;
  return (
    <>
      <primitive object={dev} {...handlers} />
      <group ref={body} position={[0.012, -0.03, 0.0115]} />
      <group ref={date} position={[-0.011, 0.0265, 0.0115]} />
    </>
  );
}

const NONE = { current: null };

/** Под проигрывателем вплотную: что слышно в этой точке (звука в сборке нет, K8). */
function TapeSheet({ media }: { media: Media | null }) {
  const rows = media?.kind === 'timed' ? media.rows : NO_ROWS;
  // Лист перерисовывается, когда лента перешла на другую строку, а не каждый кадр.
  const n = useTape((s) => {
    const r = rowAt(rows, s.t);
    return r ? rows.indexOf(r) : -1;
  });
  const md = (s: string) => (
    <Markdown remarkPlugins={[remarkGfm]} components={NO_LINKS}>
      {s}
    </Markdown>
  );
  const row = rows[n] ?? null;
  return (
    <div
      className="cm-sheet"
      data-testid="cassette-sheet"
      data-material={CASSETTE_ID}
      onPointerDown={(e) => e.stopPropagation()}
    >
      <div className="cm-sheet-note">
        Звука в сборке пока нет — описание того, что в этой точке.
      </div>
      {media?.intro && <div className="mp-intro">{md(media.intro)}</div>}
      {media?.kind === 'timed' && row ? (
        <dl className="mp-row" data-testid="cassette-caption">
          {media.head.map((h, k) => (
            <div key={h}>
              <dt>{h}</dt>
              <dd>{row.cells[k]}</dd>
            </div>
          ))}
        </dl>
      ) : (
        <p data-testid="cassette-caption">—</p>
      )}
    </div>
  );
}

const NO_ROWS: never[] = [];

export function CassetteHeld() {
  const body = useGame((g) => g.materials.find((m) => m.id === CASSETTE_ID)?.body ?? '');
  const media = useMemo(() => parseMedia(body), [body]);
  const [part, setPart] = useState<Part | null>(null);
  useTapeClock();
  // Новая вещь в руках — запись с начала, остановлена.
  useEffect(() => {
    useTape.setState({
      t: 0,
      playing: false,
      wind: 0,
      toStart: false,
      dur: media?.kind === 'timed' ? media.dur : 0,
    });
    return () => useTape.setState({ playing: false, wind: 0, toStart: false });
  }, [media]);
  // Вплотную: пробел — пуск / стоп, стрелки — перемотка шагом, Home — в начало записи.
  useEffect(() => {
    if (part !== 'keys') return;
    const onKey = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement | null)?.closest?.('button, input, textarea')) return;
      const s = useTape.getState();
      if (e.key === ' ') s.playing ? s.stop() : s.play();
      else if (e.key === 'ArrowLeft') s.step(-WIND_STEP);
      else if (e.key === 'ArrowRight') s.step(WIND_STEP);
      else if (e.key === 'Home') s.rewind();
      else return;
      e.preventDefault();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [part]);
  return (
    <Held3D
      mode="free"
      half={[1.7, 1.2]}
      prop={FRAME}
      label="Проигрыватель микрокассет бюро с кассетой «06.10.08»"
      onClose={() => useGame.getState().hold(null)}
      focus={part === 'keys' ? PLAYER_FOCUS : part === 'date' ? DATE_FOCUS : null}
      onUnfocus={() => {
        if (part === 'keys') {
          useTape.getState().stop();
          useTape.getState().hold(0);
        }
        setPart(null);
      }}
      extra={part === 'keys' ? <TapeSheet media={media} /> : null}
    >
      <Player part={part} onPart={setPart} />
    </Held3D>
  );
}
