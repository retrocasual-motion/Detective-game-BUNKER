import { useFrame, useThree } from '@react-three/fiber';
import { useEffect, useMemo, useState } from 'react';
import { Group, type Light, PointLight, SpotLight } from 'three';
import { type RoomLight, roomLight } from '../hold/props/roomLight.ts';
import { useRoomEnv } from '../hold/props/stage.tsx';
import { CORK_Y, ROOM_M, type Room } from '../room/camera.ts';
import type { DeskObject } from '../room/decor.ts';
import { useLamp } from '../room/lamp.ts';
import {
  deskLampK,
  deskMapped,
  loadDeskLight,
  onDeskLight,
  sceneRev,
  setDeskFrame,
} from './deskLight.ts';
import { softDesk } from './soft.ts';
import { css3 } from './space.ts';
import type { Rect } from './world.ts';

/**
 * Вещи следователя для 3D-стола (MG-A, автор 24.11): нарисованы игрой (`room/decor.ts`), здесь —
 * только объём без цвета. Он пишет глубину: лист за монитором или под лампой ими закрыт, как на
 * самом деле; и он же — преграда (`footprints`): вещь его обходит.
 */

type Box = DeskObject['boxes'][number];
const PILE_FOLDER = /^envelope-(?:protocols|scene|bunker)$/;

/** Следы вещей следователя на столе (м, с поворотом) — запретная часть зоны улик. */
export function footprints(room: Room, objs: DeskObject[], margin = 0.01): Rect[] {
  const { p } = room;
  // Плоское (открытая папка, VZ-A) — не преграда: на нём лежит стопка.
  return objs.flatMap((o) =>
    (o.flat ? [] : o.boxes).map((b): Rect => {
      const w = (b.max[0] - b.min[0]) / p + margin * 2;
      const d = (b.max[2] - b.min[2]) / p + margin * 2;
      const cx = (b.min[0] + b.max[0]) / 2;
      const cz = (b.min[2] + b.max[2]) / 2;
      // Закрытая папка стопки: под её свес заходит край обложки раскрытой «книги» (T-39c).
      if (PILE_FOLDER.test(o.key)) return { x: cx / p, z: cz / p, w, d, rot: 0, tuck: true };
      if (!b.yaw || !b.pivot) return { x: cx / p, z: cz / p, w, d, rot: 0 };
      const [px, pz] = b.pivot;
      const c = Math.cos(b.yaw);
      const s = Math.sin(b.yaw);
      const x = px + (cx - px) * c + (cz - pz) * s;
      const z = pz - (cx - px) * s + (cz - pz) * c;
      return { x: x / p, z: z / p, w, d, rot: b.yaw };
    }),
  );
}

function DepthBox({ b, ghost = false }: { b: Box; ghost?: boolean }) {
  const w = b.max[0] - b.min[0];
  const h = b.max[1] - b.min[1];
  const d = b.max[2] - b.min[2];
  const c = css3((b.min[0] + b.max[0]) / 2, (b.min[1] + b.max[1]) / 2, (b.min[2] + b.max[2]) / 2);
  const [px, pz] = b.yaw && b.pivot ? b.pivot : [c.x, c.z];
  return (
    <group position={[px, c.y, pz]} rotation={[0, b.yaw ?? 0, 0]}>
      {/* Рисуется первым: глубина готова до листов. */}
      {/* Ближе листа под мышью — нажатие этой вещи: дальше по лучу 3D-стол его не берёт (took.ts). */}
      <mesh
        position={[c.x - px, 0, c.z - pz]}
        renderOrder={-1}
        onPointerDown={(e) => e.stopPropagation()}
        onPointerOver={(e) => e.stopPropagation()}
      >
        <boxGeometry args={[w, h, d]} />
        {/* «Призрак» — вещь показана моделью на этом же холсте (закрытые папки, T-39): глубину пишет
            сама модель, а объём остаётся для мыши. */}
        <meshBasicMaterial colorWrite={false} depthWrite={!ghost} depthTest={!ghost} />
      </mesh>
    </group>
  );
}

/** Метры комнаты демо → мир стола (px, y вверх). */
const fromDemo = ([x, y, z]: readonly [number, number, number], p: number) =>
  [x * p, (y - CORK_Y) * p, (z - ROOM_M.deskFarZ) * p] as const;

/**
 * Источники комнаты (`lite.json`) в мире стола: рассеянный свет вещи берёт с карты, от источников —
 * только блик (лампа, окно, светильники доски, экран). Сила — в канделах на метр; мир стола — в
 * пикселях, поэтому умножается на квадрат числа пикселей в метре.
 */
function RoomLamps({ room, meta }: { room: Room; meta: RoomLight }) {
  const lamps = useMemo(() => ({ on: meta.states.on.lights, off: meta.states.off.lights }), [meta]);
  const rig = useMemo(() => {
    const g = new Group();
    const list: Light[] = [];
    for (const d of lamps.on) {
      const l = d.spot
        ? new SpotLight(0xffffff, 0, 0, d.angle ?? 1, d.penumbra ?? 0, d.decay)
        : new PointLight(0xffffff, 0, d.distance * room.p, d.decay);
      l.color.setRGB(...d.color);
      l.position.set(...fromDemo(d.pos, room.p));
      g.add(l);
      if (l instanceof SpotLight && d.target) {
        l.target.position.set(...fromDemo(d.target, room.p));
        g.add(l.target);
      }
      list.push(l);
    }
    return { g, list };
  }, [lamps, room.p]);
  useEffect(
    () => () => {
      for (const l of rig.list) l.dispose();
    },
    [rig],
  );
  useFrame(() => {
    const k = deskLampK();
    rig.list.forEach((l, i) => {
      const a = lamps.on[i]?.intensity ?? 0;
      const b = lamps.off[i]?.intensity ?? 0;
      l.intensity = (b + (a - b) * k) * room.p * room.p;
    });
  });
  return <primitive object={rig.g} />;
}

/**
 * Свет вещей стола (T-38): с карты света стола (`deskLight.ts`) — лист у лампы светлее листа в тени
 * монитора, как в кадре комнаты. Нет карты (CI, чужая машина) — прежний ровный свет прототипа.
 */
export function Occluders({
  room,
  objects,
  ghost,
}: {
  room: Room;
  objects: DeskObject[];
  /** Вещи, которые 3D-стол показывает моделью сам: их объём глубину не пишет. */
  ghost?: (key: string) => boolean;
}) {
  // Абажур — четвёртая коробка лампы (основание, ступенька, стойка, абажур).
  const lamp = objects.find((o) => o.key === 'lamp')?.boxes[3];
  const lampOn = useLamp((l) => l.on);
  const lampAt = lamp
    ? css3((lamp.min[0] + lamp.max[0]) / 2, lamp.max[1] + 4, (lamp.min[2] + lamp.max[2]) / 2)
    : null;
  const invalidate = useThree((s) => s.invalidate);
  const dpr = useThree((s) => s.viewport.dpr);
  const [meta, setMeta] = useState<RoomLight | null | undefined>(undefined);
  useEffect(() => {
    let live = true;
    roomLight().then((m) => {
      if (live) setMeta(m);
    });
    return () => {
      live = false;
    };
  }, []);
  // Металл, лак и стекло устройств отражают комнату — тот же снимок окружения, что у вещи в руках.
  // Без видеокарты (T-51) окружения у стола нет: устройства там лежат простыми формами (`soft.ts`),
  // отражать нечему, а окружение считалось бы в каждой точке каждого листа — кадр стола при
  // программной отрисовке шёл вчетверо дольше (80 мс вместо 20: протяжка листа, замер этапа 14).
  const gl = useThree((s) => s.gl);
  const soft = useMemo(() => softDesk(gl), [gl]);
  useRoomEnv(soft ? undefined : meta, lampOn ? 'on' : 'off');
  const [mapped, setMapped] = useState(deskMapped());
  useEffect(() => {
    let live = true;
    const off = onDeskLight((what) => {
      if (what === 'map') setMapped(deskMapped());
      invalidate();
    });
    loadDeskLight().then(() => {
      if (live) setMapped(deskMapped());
    });
    return () => {
      live = false;
      off();
    };
  }, [invalidate]);
  useEffect(() => {
    setDeskFrame(room, dpr);
    invalidate();
  }, [room, dpr, invalidate]);
  // Состав источников сменился (карта загрузилась) — вещам собрать программы заново. Лампа без
  // карты состав не меняет: её источник стоит всегда, меняется только сила (T-40e) — иначе на первом
  // щелчке по цепочке программы всех вещей стола собирались заново, и кадр замирал на полсекунды.
  // biome-ignore lint/correctness/useExhaustiveDependencies: счётчик идёт по смене состава
  useEffect(() => {
    sceneRev.n += 1;
    invalidate();
  }, [mapped, meta, invalidate]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: лампа щёлкнула — перерисовать
  useEffect(() => invalidate(), [lampOn, invalidate]);
  return (
    <group>
      {mapped && meta ? (
        <RoomLamps room={room} meta={meta} />
      ) : (
        <>
          <ambientLight intensity={1.1} />
          <hemisphereLight args={['#c8c4bc', '#3a332b', 0.9]} />
          <directionalLight position={[room.p * 0.4, room.p * 2, room.p * 2.2]} intensity={1.4} />
          {lampAt && (
            <pointLight
              position={lampAt.toArray()}
              color="#ffd9a0"
              intensity={lampOn ? 1.6 : 0}
              distance={room.p * 1.6}
              decay={0}
            />
          )}
        </>
      )}
      {objects.flatMap((o) =>
        // Плоское под листами не заслоняет их: рисуется столом, листы — поверх.
        (o.flat ? [] : o.boxes).map((b, k) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: коробки предмета постоянны
          <DepthBox key={`${o.key}-${k}`} b={b} ghost={ghost?.(o.key)} />
        )),
      )}
    </group>
  );
}
