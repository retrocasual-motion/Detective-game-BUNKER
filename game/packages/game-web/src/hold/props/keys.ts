import type { ThreeEvent } from '@react-three/fiber';
import { useEffect, useMemo, useRef } from 'react';
import type { Intersection } from 'three';
import { dragPx, holdPart, releasePart, setPartCursor } from '../Held3D.tsx';
import type { PropGroup } from './useProp.ts';

/**
 * Клавиши и части вещи-модели под указателем (T-37; образец — обработчики `pointerdown/move/up`
 * на страницах вещей): луч до первой поверхности вещи, имя клавиши — у самого модуля
 * (`keyFromHit`). Пока указатель на клавише — она утоплена; отпустили на месте — действие; повели
 * дальше 7 пикселей — это поворот вещи, клавиша отпускается без действия. Клавиши, которые держат
 * (перемотка), и части, которые ведут (ползунок, ручка), вещь не вращают вовсе.
 */

/** Сдвиг указателя, после которого нажатие на клавишу — уже поворот вещи, px. */
export const KEY_DRAG_PX = 7;
/** Порог «щелчок, а не протяжка» у корпуса, px (как у остальных вещей в руках). */
const CLICK_PX = 5;

export interface Grab {
  move(ev: PointerEvent): void;
  end(): void;
}

export interface KeyUse {
  /** Клавишу держат: действует, пока нажата (перемотка). */
  holds?(name: string): boolean;
  /** Клавишу отпустили на месте. */
  press?(name: string): void;
  /** Клавишу, которую держат, нажали или отпустили. */
  held?(name: string, down: boolean): void;
  /** Клавиша ушла под указателем или вернулась — что показывает сама вещь (пробы, автотесты). */
  shown?(name: string, down: boolean): void;
  /** Взяли часть, которую ведут (ползунок, ручка): что делать с движением — или null. */
  grab?(hit: Intersection, ev: PointerEvent): Grab | null;
  /** Под указателем часть, по которой можно щёлкнуть (курсор-рука), кроме клавиш. */
  part?(hit: Intersection): boolean;
  /** Щелчок по вещи мимо клавиш. */
  body?(hit: Intersection): void;
}

export function useKeys(dev: PropGroup | null, use: KeyUse) {
  const u = useRef(use);
  u.current = use;
  /** Нажатие забрала клавиша или часть: щелчок по корпусу за ним не считается. */
  const used = useRef(false);
  const stop = useRef<(() => void) | null>(null);
  useEffect(
    () => () => {
      stop.current?.();
      setPartCursor('');
    },
    [],
  );
  return useMemo(() => {
    if (!dev) return {};
    const ud = dev.userData;
    const follow = (move: (ev: PointerEvent) => void, end: () => void) => {
      const done = () => {
        off();
        end();
      };
      const off = () => {
        window.removeEventListener('pointermove', move);
        window.removeEventListener('pointerup', done);
        window.removeEventListener('pointercancel', done);
        window.removeEventListener('blur', done);
        stop.current = null;
      };
      window.addEventListener('pointermove', move);
      window.addEventListener('pointerup', done);
      window.addEventListener('pointercancel', done);
      window.addEventListener('blur', done);
      stop.current = done;
    };
    return {
      onPointerDown(e: ThreeEvent<PointerEvent>) {
        // Луч проходит вещь насквозь (клавиша, корпус за ней, спинка), и обработчик зовут на каждое
        // попадание: дальше первого — не нужно (иначе второе «нажатие» отпускало бы первое).
        e.stopPropagation();
        if (e.nativeEvent.button !== 0) return;
        const hit = e.intersections[0];
        used.current = false;
        if (!hit) return;
        stop.current?.();
        const grab = u.current.grab?.(hit, e.nativeEvent);
        if (grab) {
          used.current = true;
          holdPart();
          follow((ev) => grab.move(ev), grab.end);
          return;
        }
        const name = ud.keyFromHit?.(hit) ?? null;
        if (!name) return;
        used.current = true;
        const holds = !!u.current.holds?.(name);
        const [x0, y0] = [e.nativeEvent.clientX, e.nativeEvent.clientY];
        let down = true;
        ud.setKeyPressed?.(name, true);
        u.current.shown?.(name, true);
        holdPart();
        if (holds) u.current.held?.(name, true);
        follow(
          (ev) => {
            if (!down || holds) return;
            if (Math.hypot(ev.clientX - x0, ev.clientY - y0) < KEY_DRAG_PX) return;
            down = false;
            ud.setKeyPressed?.(name, false);
            u.current.shown?.(name, false);
            releasePart();
          },
          () => {
            if (!down) return;
            down = false;
            ud.setKeyPressed?.(name, false);
            u.current.shown?.(name, false);
            if (holds) u.current.held?.(name, false);
            else u.current.press?.(name);
          },
        );
      },
      onPointerMove(e: ThreeEvent<PointerEvent>) {
        e.stopPropagation();
        const hit = e.intersections[0];
        const on = !!hit && (!!ud.keyFromHit?.(hit) || !!u.current.part?.(hit));
        setPartCursor(on ? 'pointer' : '');
      },
      onPointerOut() {
        setPartCursor('');
      },
      onClick(e: ThreeEvent<MouseEvent>) {
        // Щелчок по вещи — её дело: до «мимо вещи» и до общего «отойти» он не доходит.
        e.stopPropagation();
        const hit = e.intersections[0];
        if (used.current || !hit || dragPx() >= CLICK_PX) return;
        u.current.body?.(hit);
      },
    };
  }, [dev]);
}
