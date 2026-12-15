import { create } from 'zustand';
import { phoneCall } from '../api.ts';
import { fastTimers } from '../fastTimers.ts';
import { dtmf, startTone, type ToneKind } from './tones.ts';

/**
 * Звонок с телефона на столе (6a-3, DP-A): что набрано, снята ли трубка, что слышно. Общий для
 * верха телефона в 3D-сцене (`PhoneFace`) и строки «В трубке» внизу экрана (`DeskPhone`).
 *
 * Как у офисных телефонов конца 2000-х: номер набирают, не снимая трубку (он на экранчике), и
 * снимают трубку — звонок; или снимают трубку — гудок — набирают: через паузу номер пошёл сам. В
 * разговоре цифры — линии (меню: 4 цифры, «#» или пауза). Кнопки под экранчиком: «Стереть» (знак),
 * «Сброс» (весь набранный номер; решение автора 10.12, V1-A), «Повтор» (последний номер). Положили
 * трубку — отбой. Линии — сервер (`/api/phone`).
 */

/** `incoming` — звонят на телефон следователя (камера хранения, SD5-A). */
export type Phase = 'idle' | 'dialtone' | 'ringing' | 'connected' | 'dead' | 'incoming';

interface CallState {
  offHook: boolean;
  dialed: string;
  phase: Phase;
  /** Номер текущего (или последнего) звонка. */
  number: string;
  /** Цифры, набранные в меню линии и ещё не ушедшие. */
  keys: string;
  menu: boolean;
  /** Что слышно (реплики линии и «Набрано: …»). */
  heard: string[];
  talkFrom: number;
  /** Кнопка, утопленная прямо сейчас (на столе — ниже на мгновение). */
  pressed: string | null;
  /** Номер нажатия: та же кнопка дважды подряд — два хода кнопки на столе. */
  pressNo: number;
  /** Игрок уже нажимал кнопки или трубку — подсказка «как звонить» больше не нужна (UX-12). */
  used: boolean;
  /**
   * Когда начал звенеть входящий звонок (`performance.now()`; 0 — не звонили): от него считают такт
   * и звук, и свет лампы вызова (`ringBeat.ts`, ART-118).
   */
  ringFrom: number;
  press(k: string): void;
  handset(): void;
  redial(): void;
  erase(): void;
  /** «Сброс»: стереть весь набранный номер (V1-A). */
  reset(): void;
  hangUp(): void;
  /**
   * Звонят на телефон на столе (SD5-A): звонок, на экранчике — «Входящий вызов»; сняли трубку —
   * `text` в трубке. Не взяли — через полминуты стихает. Занят телефон — позвонят, когда положат.
   * `onHeard` — когда фразу дослушали (трубку держали, пока она звучит; автор 27.11).
   */
  incoming(text: string, onHeard?: () => void): void;
}

/** Длина набора на экранчике. */
const MAX = 16;
/** Номер не короче — набор идёт сам через паузу; короче — после долгой паузы (UX-5). */
const MIN = 7;

/**
 * Сроки телефона. «Уменьшить движение» их не меняет (CALL_SIGNAL_TASK, блок D; T-40d): это ожидание,
 * а не движение. Короткие сроки — только у автотестов (`fastTimers`).
 */
const ms = () => {
  const fast = fastTimers();
  return {
    ring: fast ? 250 : 3200,
    autoDial: fast ? 500 : 3000,
    // Недонабранный номер: ждём дольше — вдруг игрок ещё набирает; потом линия отвечает (UX-5).
    shortDial: fast ? 800 : 5000,
    // Цифры во время разговора ждут игрока: за 0,5 с следующую цифру мышью не успеть — номер партии
    // уходил по одной цифре (T-36l). В тестах — тот же срок.
    keysSend: 2500,
    busy: fast ? 300 : 3000,
    // Входящий звонит столько, потом стихает (трубку не взяли).
    unanswered: fast ? 4000 : 30_000,
  };
};

/**
 * Сколько звучит фраза входящего звонка (озвучки пока нет — по длине текста, как её прочитать
 * вслух), мс.
 */
// В автотестах — секунда: «снял и сразу положил» успевает уложиться в неё при любой нагрузке (при
// 0,3 с два щелчка подряд не успевали, и фраза считалась дослушанной), «дослушал» ждёт полторы.
export const speakMs = (text: string) => (fastTimers() ? 1000 : Math.max(4000, text.length * 60));

const digits = (s: string) => s.replace(/\D/g, '').length;
const sleep = (t: number) => new Promise((r) => setTimeout(r, t));

let tone: (() => void) | null = null;
let pressTimer: ReturnType<typeof setTimeout> | null = null;
let timer: ReturnType<typeof setTimeout> | null = null;
/** Номер звонка: ответ сервера на оборванный звонок не применяется. */
let callNo = 0;
/** Последний набранный номер — для «Повтор» (до перезагрузки, PH-2). */
let lastNumber = '';
/** Когда нажали «0» — второй «0» быстро следом в начале номера даёт «+» (U.4, автор 21.11). */
let zeroAt = 0;
/** Что скажут во входящем звонке; звонок, ждущий, пока положат трубку. */
let incomingText = '';
let waitingCall = '';
/** Кому сказать, что входящую фразу дослушали. */
let incomingHeard: (() => void) | undefined;
let waitingHeard: (() => void) | undefined;
/** «0» дважды за это время — «+». */
const PLUS_MS = 450;

function setTone(k: ToneKind | null) {
  tone?.();
  tone = k ? startTone(k) : null;
}
function clearTimer() {
  if (timer) clearTimeout(timer);
  timer = null;
}

export const useCall = create<CallState>((set, get) => {
  const place = async (n: string) => {
    if (!digits(n)) return;
    lastNumber = n;
    const my = ++callNo;
    clearTimer();
    set({ phase: 'ringing', number: n, heard: [], keys: '', menu: false });
    setTone('ring');
    const t = ms();
    const [r] = await Promise.all([phoneCall(n).catch(() => null), sleep(t.ring)]);
    if (my !== callNo) return;
    if (!r) {
      setTone(null);
      set({ phase: 'dead', heard: ['Нет связи с сервером игры — попробуйте ещё раз.'] });
      return;
    }
    if (!r.connected) {
      set({ phase: 'dead', heard: [r.text] });
      setTone('busy');
      timer = setTimeout(() => setTone(null), t.busy);
      return;
    }
    setTone(null);
    set({ phase: 'connected', menu: r.menu, heard: [r.text], talkFrom: Date.now() });
  };

  const sendKeys = async (k: string) => {
    if (!k) return;
    const my = callNo;
    const r = await phoneCall(get().number, k).catch(() => null);
    if (my !== callNo || !r) return;
    set((s) => ({ heard: [...s.heard, `Набрано: ${k}`, r.text], menu: r.menu }));
  };

  /** Кнопка уходит вниз на мгновение — и служебная тоже (на столе её видно). */
  const tap = (k: string) => {
    set((s) => ({ pressed: k, pressNo: s.pressNo + 1, used: true }));
    if (pressTimer) clearTimeout(pressTimer);
    pressTimer = setTimeout(() => set({ pressed: null }), 160);
  };

  return {
    offHook: false,
    dialed: '',
    phase: 'idle',
    number: '',
    keys: '',
    menu: false,
    heard: [],
    talkFrom: 0,
    pressed: null,
    pressNo: 0,
    used: false,
    ringFrom: 0,

    press(k) {
      const s0 = get();
      // «+» — только первым знаком номера и не в меню линии (T.4: с клавиатуры; U.4: «0» дважды).
      if (k === '+' && (s0.phase === 'connected' || s0.dialed !== '')) return;
      const now = Date.now();
      const plus =
        k === '0' && s0.dialed === '0' && s0.phase !== 'connected' && now - zeroAt < PLUS_MS;
      zeroAt = k === '0' && !plus ? now : 0;
      dtmf(k === '+' ? '0' : k);
      tap(k === '+' ? '0' : k);
      const s = get();
      if (s.phase === 'connected') {
        if (!s.menu) return;
        clearTimer();
        if (k === '#') {
          set({ keys: '' });
          void sendKeys(s.keys);
          return;
        }
        const nk = (s.keys + k).slice(0, 8);
        // Номер партии и номер заказа в деле — четыре цифры; можно и «#», и подождать.
        if (digits(nk) >= 4) {
          set({ keys: '' });
          void sendKeys(nk);
        } else {
          set({ keys: nk });
          timer = setTimeout(() => {
            set({ keys: '' });
            void sendKeys(nk);
          }, ms().keysSend);
        }
        return;
      }
      if (s.phase === 'ringing' || s.phase === 'dead' || s.phase === 'incoming') return;
      // «0» дважды быстро в начале — «+» вместо «00», как у мобильных (U.4).
      const nd = plus ? '+' : (s.dialed + k).slice(0, MAX);
      set({ dialed: nd, phase: s.phase === 'dialtone' ? 'idle' : s.phase });
      if (s.offHook) {
        // Трубка снята: гудок стих с первой цифрой; пауза — номер пошёл.
        if (s.phase === 'dialtone') setTone(null);
        clearTimer();
        // Короткий набор — тоже звонок, но после долгой паузы: линия ответит «не обслуживается»,
        // а не тишина без конца (UX-5, VF-1).
        const wait = digits(nd) >= MIN ? ms().autoDial : ms().shortDial;
        if (digits(nd)) timer = setTimeout(() => void place(nd), wait);
      }
    },

    handset() {
      const s = get();
      // Звонят — сняли трубку: в трубке дежурный.
      if (s.phase === 'incoming') {
        clearTimer();
        setTone(null);
        set({
          offHook: true,
          used: true,
          phase: 'connected',
          menu: false,
          heard: [incomingText],
          talkFrom: Date.now(),
        });
        // Дослушали (трубку не положили, пока фраза звучит) — сказать.
        const my = callNo;
        const done = incomingHeard;
        if (done)
          timer = setTimeout(() => {
            if (my === callNo && get().phase === 'connected') done();
          }, speakMs(incomingText));
        return;
      }
      if (s.offHook) {
        get().hangUp();
        return;
      }
      set({ offHook: true, used: true });
      if (digits(s.dialed) >= MIN) void place(s.dialed);
      else {
        set({ phase: 'dialtone' });
        setTone('dial');
        // Набрано меньше номера и трубку сняли — ждём остальные цифры, потом звонок (UX-5).
        const nd = s.dialed;
        clearTimer();
        if (digits(nd)) timer = setTimeout(() => void place(nd), ms().shortDial);
      }
    },

    redial() {
      tap('redial');
      const s = get();
      if (!lastNumber || s.phase === 'ringing' || s.phase === 'connected' || s.phase === 'incoming')
        return;
      clearTimer();
      set({ dialed: lastNumber });
      // Трубка снята — сразу звонок; лежит — номер на экранчике, звонок — снять трубку.
      if (s.offHook) {
        setTone(null);
        void place(lastNumber);
      }
    },

    erase() {
      tap('erase');
      const s = get();
      if (s.phase !== 'idle' && s.phase !== 'dialtone') return;
      clearTimer();
      set({ dialed: s.dialed.slice(0, -1) });
    },

    reset() {
      tap('reset');
      const s = get();
      if (s.phase !== 'idle' && s.phase !== 'dialtone') return;
      clearTimer();
      set({ dialed: '' });
    },

    hangUp() {
      callNo++;
      clearTimer();
      setTone(null);
      set({ phase: 'idle', offHook: false, dialed: '', keys: '', menu: false });
      // Звонили, пока трубка была снята, — звонят снова.
      if (waitingCall) {
        const t = waitingCall;
        const h = waitingHeard;
        waitingCall = '';
        waitingHeard = undefined;
        setTimeout(() => get().incoming(t, h), 1500);
      }
    },

    incoming(text, onHeard) {
      const s = get();
      if (s.offHook || s.phase !== 'idle') {
        waitingCall = text;
        waitingHeard = onHeard;
        return;
      }
      incomingText = text;
      incomingHeard = onHeard;
      clearTimer();
      // Звук и свет лампы вызова начинают такт в один момент.
      set({
        phase: 'incoming',
        number: 'Внутренний',
        heard: [],
        keys: '',
        menu: false,
        ringFrom: performance.now(),
      });
      setTone('bell');
      timer = setTimeout(() => {
        if (get().phase !== 'incoming') return;
        setTone(null);
        set({ phase: 'idle', number: '' });
      }, ms().unanswered);
    },
  };
});
