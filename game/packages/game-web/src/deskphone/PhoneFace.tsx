import { type CSSProperties, useEffect, useRef, useState } from 'react';
import { ddmmyyyy, gameNow, hhmm } from '../clock.ts';
import type { Room } from '../room/camera.ts';
import { useGame } from '../store.ts';
import { useCall } from './call.ts';
import { KEYS, PHONE_TOP, phoneSpots, type Spot } from './model.ts';
import './deskphone.css';

/**
 * Надписи и зоны щелчка телефона на столе (6a-3, DP-A). Сам телефон виден в кадре комнаты (без
 * кадров — брусками, `model.ts` → `decor.ts`); здесь — плоские слои на его наклонном верхе в той же
 * 3D-сцене (`RoomScene`): текст экранчика, места щелчка кнопок и трубки (цифры — только без кадров:
 * в кадре они напечатаны на кнопках). Со стола — просто вещь (щелчок ведёт камеру); камера у
 * телефона — всё нажимается.
 */

const LETTERS: Record<string, string> = {
  '2': 'ABC',
  '3': 'DEF',
  '4': 'GHI',
  '5': 'JKL',
  '6': 'MNO',
  '7': 'PQRS',
  '8': 'TUV',
  '9': 'WXYZ',
  '0': '+',
};
const keyId = (k: string) => (k === '*' ? 'star' : k === '#' ? 'hash' : k);

/** Насколько повести трубку вбок (px экрана), чтобы она снялась. */
const PULL_PX = 24;

/** Логическая ширина слоя (px) — по ней шрифты; в сцене слой сжат до размера зоны. */
const LOGICAL = { lcd: 340, key: 56, soft: 64, handset: 70, body: 260 } as const;

/**
 * Слой на наклонном верхе телефона: начало — середина верха (над столом), поворот корпуса, наклон
 * верха; дальше — место зоны в осях верха (y — вверх по склону) и высота над ним. Экранчик приподнят
 * вокруг своего нижнего края.
 */
function place(room: Room, s: Spot, logicalW: number): CSSProperties {
  const p = room.p;
  const k = (s.w * p) / logicalW;
  const at = s.tilt
    ? `translate3d(0px, ${-s.tilt.y0 * p}px, 0px) rotateX(${-s.tilt.rad}rad) translate3d(${s.x * p}px, ${
        -(s.y - s.tilt.y0) * p
      }px, ${s.lift * p}px)`
    : `translate3d(${s.x * p}px, ${-s.y * p}px, ${s.lift * p}px)`;
  return {
    width: logicalW,
    height: (logicalW * s.d) / s.w,
    transform: `translate3d(${PHONE_TOP.x * p}px, ${room.deskY - PHONE_TOP.h * p}px, ${
      PHONE_TOP.z * p
    }px) rotateY(${PHONE_TOP.yaw}deg) rotateX(${90 - (PHONE_TOP.slope * 180) / Math.PI}deg) ${at} scale(${k}) translate(-50%, -50%)`,
  };
}

export function PhoneFace({ room, active }: { room: Room; active: boolean }) {
  const started = useGame((g) => g.state?.started);
  const [now, setNow] = useState(() => gameNow(started));
  const c = useCall();
  // Трубку можно и стянуть: зажать и повести вбок (T.1, автор 21.11) — как щелчок по ней.
  const pull = useRef<{ x: number; done: boolean } | null>(null);
  useEffect(() => {
    const t = setInterval(() => setNow(gameNow(started)), 1000);
    return () => clearInterval(t);
  }, [started]);

  const spots = phoneSpots({ offHook: c.offHook, pressed: c.pressed });
  const talk = c.phase === 'connected' ? Math.floor((Date.now() - c.talkFrom) / 1000) : 0;
  const mmss = `${Math.floor(talk / 60)}:${String(talk % 60).padStart(2, '0')}`;
  const [state, shown] =
    c.phase === 'incoming'
      ? ['Входящий вызов', c.number]
      : c.phase === 'ringing'
        ? ['Вызов…', c.number]
        : c.phase === 'connected'
          ? [`Соединено ${mmss}`, c.menu && c.keys ? `Ввод: ${c.keys}` : c.number]
          : c.phase === 'dead'
            ? ['Нет соединения', c.number]
            : c.phase === 'dialtone'
              ? ['Гудок', c.dialed || '—']
              : [c.offHook ? 'Набор' : 'Наберите номер', c.dialed || '—'];
  const tab = active ? 0 : -1;
  const cls = (base: string) => `dp-spot ${base}${active ? ' dp-active' : ''}`;

  return (
    <>
      {/* Корпус «немой»: щелчок между кнопками не вешает трубку и не уводит камеру (UX-2, UN-3).
          Первыми — под кнопками. */}
      <div
        className={cls('dp-body')}
        data-testid="dp-body"
        aria-hidden
        style={place(room, spots.body, LOGICAL.body)}
      />
      <div
        className={`${cls('dp-lcd')}${c.phase === 'incoming' ? ' dp-lcd-ring' : ''}`}
        data-testid="dp-lcd"
        aria-live="polite"
        style={place(room, spots.lcd, LOGICAL.lcd)}
      >
        <div className="dp-lcd-top">
          <span>{hhmm(now)}</span>
          <span>{ddmmyyyy(now)}</span>
          <span className={`dp-line${c.offHook ? ' dp-line-on' : ''}`}>Линия 1</span>
        </div>
        <div className="dp-lcd-state">{state}</div>
        <div className="dp-lcd-number" data-testid="dp-number">
          {shown}
        </div>
        {/* Подписи клавиш под экранчиком — на экране, как у офисных телефонов. */}
        <div className="dp-lcd-soft" aria-hidden>
          <span>Стереть</span>
          <span>Сброс</span>
          <span>Повтор</span>
        </div>
      </div>
      <button
        type="button"
        className={cls('dp-soft')}
        data-testid="dp-erase"
        tabIndex={tab}
        aria-label="Стереть"
        style={place(room, spots.soft.erase, LOGICAL.soft)}
        onClick={() => c.erase()}
      />
      <button
        type="button"
        className={cls('dp-soft')}
        data-testid="dp-reset"
        tabIndex={tab}
        aria-label="Сброс"
        style={place(room, spots.soft.reset, LOGICAL.soft)}
        onClick={() => c.reset()}
      />
      <button
        type="button"
        className={cls('dp-soft')}
        data-testid="dp-redial"
        tabIndex={tab}
        aria-label="Повтор"
        style={place(room, spots.soft.redial, LOGICAL.soft)}
        onClick={() => c.redial()}
      />
      {KEYS.map((d) => (
        <button
          key={d}
          type="button"
          className={cls('dp-key')}
          data-testid={`dp-key-${keyId(d)}`}
          tabIndex={tab}
          aria-label={d}
          style={place(room, spots.keys[d], LOGICAL.key)}
          onClick={() => c.press(d)}
        >
          <span className="dp-digit">{d}</span>
          <span className="dp-letters">{LETTERS[d] ?? ''}</span>
        </button>
      ))}
      <button
        type="button"
        className={cls('dp-hs')}
        data-testid="dp-handset"
        tabIndex={tab}
        aria-label={c.offHook ? 'Положить трубку' : 'Снять трубку'}
        aria-pressed={c.offHook}
        style={place(room, spots.handset, LOGICAL.handset)}
        onPointerDown={(e) => {
          if (!active) return;
          pull.current = { x: e.clientX, done: false };
          e.currentTarget.setPointerCapture(e.pointerId);
        }}
        onPointerMove={(e) => {
          const p = pull.current;
          if (!p || p.done || Math.abs(e.clientX - p.x) < PULL_PX) return;
          p.done = true;
          c.handset();
        }}
        onPointerUp={() => {
          // Щелчка после стягивания может и не быть (отпустили мимо) — тогда сброс сам.
          if (pull.current?.done) setTimeout(() => (pull.current = null), 0);
        }}
        onPointerCancel={() => (pull.current = null)}
        onClick={() => {
          // Стянули — трубка уже снята (положена); щелчок после отпускания не считается.
          const pulled = pull.current?.done;
          pull.current = null;
          if (!pulled) c.handset();
        }}
      />
    </>
  );
}
