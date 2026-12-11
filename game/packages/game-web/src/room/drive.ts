import { useEffect, useState } from 'react';
import { postAction } from '../api.ts';
import { reducedMotion } from '../motion.ts';
import { useGame } from '../store.ts';

/**
 * Дисковод под монитором (A-272, AC-2; автор 19.11: «чисто дисковод под монитором, блок под
 * столом»): диск дотащили до него на столе (DD-A) — движок (ОСМОТР 52 — вставить диск в
 * дисковод), затем на столе: лоток выезжает, диск ложится, лоток уезжает, огонёк мигает,
 * раскрутка; потом — компьютер со значком программы.
 */

/**
 * Вид дисковода на столе: насколько выехал лоток (0…1), лежит ли на нём диск, горит ли огонёк;
 * `land` — насколько диск уже лёг на лоток (0…1; нет — лежит).
 */
export interface DriveLook {
  out: number;
  disc: boolean;
  led: boolean;
  land?: number;
}
export const DRIVE_IDLE: DriveLook = { out: 0, disc: false, led: false };

/** Цель действия — как в сквозном проходе пакета. */
const TARGET = '52__конверт_прил_7_сервер.md';

/** Вставить диск (движок); не вышло (нет связи) — false, диск остаётся на столе. */
export async function insertServerDisc(): Promise<boolean> {
  const r = await postAction('ОСМОТР', TARGET, 'вставить диск в дисковод').catch(() => null);
  // Нет связи или движок отказал (форма заключения открыта, F10) — диск остаётся на столе.
  if (!r || (r.quiet && !r.released.length)) return false;
  const g = useGame.getState();
  g.insertDisc();
  if (r.released.length) g.addFound(r.released, 'pc', []);
  return true;
}

/**
 * Шаги вставки, мс (времена — из демо, решение автора 08.12: как у настоящего привода): огонёк
 * загорается сразу, привод опускает шпиндель, лоток выезжает; диск ложится, пауза; толчок — лоток
 * заезжает, привод ищет диск — огонёк мерцает.
 */
export const DRIVE_T = {
  /** Пауза до выезда и до заезда. */
  waitOut: 350,
  waitIn: 150,
  /** Ход лотка в одну сторону. */
  travel: 1250,
  /** Огонёк горит ещё столько после выезда. */
  ledAfter: 200,
  /** Диск ложится на лоток; пауза до толчка. */
  land: 320,
  pause: 320,
  /** Привод читает диск. */
  read: 1900,
} as const;
const OPEN = DRIVE_T.waitOut + DRIVE_T.travel;
const PUSH = OPEN + DRIVE_T.land + DRIVE_T.pause;
const IN = PUSH + DRIVE_T.waitIn;
const CLOSED = IN + DRIVE_T.travel;
/** Вся вставка, мс. */
export const DRIVE_MS = CLOSED + DRIVE_T.read;

/** Ход лотка 0…1: разгон, ровный ход, мягкая остановка (мотор с ремнём). */
export function trayEase(u: number): number {
  const a = 0.14;
  const d = 0.1;
  const v = 1 / (1 - a / 2 - d / 2);
  if (u <= 0) return 0;
  if (u >= 1) return 1;
  return u < a
    ? (v * u * u) / (2 * a)
    : u < 1 - d
      ? v * (u - a / 2)
      : 1 - (v * (1 - u) * (1 - u)) / (2 * d);
}

/** Огонёк при чтении: первые 260 мс горит, потом мерцает неровно (головка ищет дорожку). */
const flicker = (r: number) =>
  r < 260 || (((Math.sin(Math.floor(r / 70) * 12.9898) * 43758.5453) % 1) + 1) % 1 < 0.62;

/** Дисковод через `t` мс после начала вставки. */
export function driveAt(t: number): DriveLook {
  if (t < 0 || t >= DRIVE_MS) return DRIVE_IDLE;
  const out =
    t < DRIVE_T.waitOut
      ? 0
      : t < OPEN
        ? trayEase((t - DRIVE_T.waitOut) / DRIVE_T.travel)
        : t < IN
          ? 1
          : t < CLOSED
            ? 1 - trayEase((t - IN) / DRIVE_T.travel)
            : 0;
  const land = Math.min(1, Math.max(0, (t - OPEN) / DRIVE_T.land));
  const led =
    t < OPEN + DRIVE_T.ledAfter ||
    (t >= PUSH && t < CLOSED) ||
    (t >= CLOSED && flicker(t - CLOSED));
  return { out, disc: land > 0, led, land };
}

/** Кадры вставки для стола; пока вставки нет — дисковод в покое. */
export function useDriveAnimation(): DriveLook {
  const inserting = useGame((g) => g.discInserting);
  const [look, setLook] = useState<DriveLook>(DRIVE_IDLE);
  useEffect(() => {
    if (!inserting) {
      setLook(DRIVE_IDLE);
      return;
    }
    // «Уменьшить движение» — лоток не ездит: сразу диск внутри, огонёк и раскрутка (UX-16, AC-4).
    if (reducedMotion()) {
      spinUpSound(500);
      setLook({ out: 0, disc: false, led: true });
      const t = setTimeout(() => {
        setLook(DRIVE_IDLE);
        useGame.getState().discInserted();
      }, 500);
      return () => clearTimeout(t);
    }
    const start = performance.now();
    let raf = 0;
    let sound = false;
    const frame = (now: number) => {
      const t = now - start;
      if (t >= CLOSED && !sound) {
        sound = true;
        spinUpSound(DRIVE_T.read);
      }
      if (t >= DRIVE_MS) {
        setLook(DRIVE_IDLE);
        useGame.getState().discInserted();
        return;
      }
      setLook(driveAt(t));
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, [inserting]);
  return look;
}

/** Раскрутка диска: шум и тон, нарастают и стихают (Web Audio, без файлов). */
export function spinUpSound(ms = 1500) {
  const Ctx =
    window.AudioContext ??
    (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!Ctx) return;
  let ctx: AudioContext;
  try {
    ctx = new Ctx();
  } catch {
    return;
  }
  const t = ctx.currentTime;
  const end = t + ms / 1000;
  const gain = ctx.createGain();
  gain.gain.setValueAtTime(0.0001, t);
  gain.gain.exponentialRampToValueAtTime(0.06, t + 0.25);
  gain.gain.exponentialRampToValueAtTime(0.0001, end);
  gain.connect(ctx.destination);
  // Мотор: тон растёт.
  const osc = ctx.createOscillator();
  osc.type = 'sawtooth';
  osc.frequency.setValueAtTime(60, t);
  osc.frequency.exponentialRampToValueAtTime(320, end);
  const low = ctx.createBiquadFilter();
  low.type = 'lowpass';
  low.frequency.value = 900;
  osc.connect(low).connect(gain);
  // Шорох диска.
  const buf = ctx.createBuffer(1, Math.ceil(ctx.sampleRate * (ms / 1000)), ctx.sampleRate);
  const data = buf.getChannelData(0);
  for (let i = 0; i < data.length; i++) data[i] = (Math.random() * 2 - 1) * 0.35;
  const noise = ctx.createBufferSource();
  noise.buffer = buf;
  const band = ctx.createBiquadFilter();
  band.type = 'bandpass';
  band.frequency.value = 2400;
  noise.connect(band).connect(gain);
  osc.start(t);
  noise.start(t);
  osc.stop(end);
  noise.stop(end);
  setTimeout(() => void ctx.close().catch(() => undefined), ms + 300);
}
