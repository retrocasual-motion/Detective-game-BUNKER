import { useEffect, useState } from 'react';
import { reducedMotion } from '../motion.ts';
import { useCall } from './call.ts';
import { nextChange, RING_SHAKE, ringLevel, ringShake } from './ringBeat.ts';

export interface RingLight {
  /** Сила света лампы вызова, 0…1. */
  level: number;
  /** Дрожь трубки, 0…1. */
  shake: number;
}
const DARK: RingLight = { level: 0, shake: 0 };

/**
 * Свет входящего звонка сейчас. Пока не звонят — ноль; сняли трубку или звонок стих — ноль в тот же
 * кадр. `withShake` — вести ещё и дрожь трубки (каждый кадр, пока звенит); при «Уменьшить движение»
 * дрожи нет, а свет мигает так же: это свет, не движение.
 */
export function useRingLight(withShake = false): RingLight {
  const from = useCall((c) => (c.phase === 'incoming' ? c.ringFrom : 0));
  const [now, setNow] = useState<RingLight>(DARK);
  useEffect(() => {
    if (!from) {
      setNow(DARK);
      return;
    }
    const shake = withShake && RING_SHAKE && !reducedMotion();
    let raf = 0;
    let timer = 0;
    const tick = () => {
      const ms = performance.now() - from;
      setNow({ level: ringLevel(ms), shake: shake ? ringShake(ms) : 0 });
      const wait = nextChange(ms, shake);
      if (wait > 0) timer = window.setTimeout(tick, wait);
      else raf = requestAnimationFrame(tick);
    };
    tick();
    return () => {
      cancelAnimationFrame(raf);
      window.clearTimeout(timer);
    };
  }, [from, withShake]);
  return from ? now : DARK;
}
