import { useFrame, useThree } from '@react-three/fiber';
import { useEffect, useMemo, useState } from 'react';
import * as THREE from 'three';
import type { CaseFolderGroup } from '../hold/casefolder/casefolder.js';
import {
  buildFolder,
  FOLDER_SIZE,
  folderMedia,
  folderSection,
  folderThick,
} from '../hold/casefolder/folderLook.ts';
import { type PileLook, setPileLook } from '../hold/casefolder/pileLook.ts';
import { ROOM_M, type Room } from '../room/camera.ts';
import type { DeskObject } from '../room/decor.ts';
import { roomShownOnce } from '../room/shown.ts';
import { warmUp } from './DeviceModel.tsx';
import {
  blobShadow,
  deskLampK,
  deskLight,
  deskPatch,
  type ThingLight,
  thingLight,
} from './deskLight.ts';
import { lampShadow, SHADOW_K } from './deskMap.ts';
import { softDesk } from './soft.ts';
import { css3 } from './space.ts';

/**
 * Папка дела на столе — модель `design/props-web/casefolder` (прогон, этап 7; T-39): лёгкий набор карт,
 * свет — с карты света стола, как у остальных вещей (T-38). Закрытые папки лежат стопкой там же, где
 * их рисовала игра (`room/decor.ts`): место, щелчок и бирка — прежние, здесь только вид. Раскрытая
 * «книгой» — вещь стола (`Paper`). Нет карт или нет видеокарты — папки рисуются по-старому.
 */

/** Тень папки на столе — числа папок 601–603 лёгкой страницы демо: радиус угла, мягкий край, сила. */
export const FOLDER_BLOB = { cr: 0.006, soft: 0.007, touch: 0.42 } as const;

export interface DeskFolderModel {
  g: THREE.Group;
  /** Для какого состава источников сцены собраны программы материалов. */
  rev: number;
}

/**
 * Построить папку раздела для стола: undefined — ещё строится (карты, программы), null — модели не
 * будет (нет карт, нет видеокарты). `open` — раскрыта «книгой», без пачки: листы в игре — отдельные
 * вещи и лежат на задней обложке сами.
 */
export function useDeskFolder(
  section: 1 | 2 | 3 | null,
  light: ThingLight,
  open: boolean,
): DeskFolderModel | null | undefined {
  const invalidate = useThree((s) => s.invalidate);
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  const camera = useThree((s) => s.camera);
  const [car, setCar] = useState<DeskFolderModel | null | undefined>(section ? undefined : null);
  // biome-ignore lint/correctness/useExhaustiveDependencies: вещь строится один раз на раздел
  useEffect(() => {
    if (!section) return;
    if (softDesk(gl)) {
      setCar(null);
      return;
    }
    let live = true;
    let made: CaseFolderGroup | null = null;
    // Карты — после первого кадра комнаты: вперёд него в очереди загрузки они не встают.
    void roomShownOnce()
      .then(folderMedia)
      .then((ok) => {
        if (!live) return;
        if (!ok) {
          setCar(null);
          return;
        }
        const dev = buildFolder(section, Math.min(16, gl.capabilities.getMaxAnisotropy()), () => {
          if (live) invalidate();
        });
        made = dev;
        if (open) {
          dev.userData.setOpen(1);
          dev.userData.parts.paper.visible = false;
        }
        dev.traverse((o) => {
          const m = o as THREE.Mesh;
          if (!m.isMesh) return;
          for (const mat of [m.material].flat() as THREE.Material[])
            if ((mat as THREE.MeshStandardMaterial).isMeshStandardMaterial) deskPatch(mat, light);
        });
        const g = new THREE.Group();
        g.add(dev);
        void dev.userData.ready
          .catch(() => {})
          .then(() => (live ? warmUp(gl, scene, camera, g, () => live) : 0))
          .then((rev) => {
            if (!live) return;
            setCar({ g, rev });
            invalidate();
          });
      });
    return () => {
      live = false;
      made?.userData.dispose();
    };
  }, [section, open]);
  return car;
}

type Box = DeskObject['boxes'][number];

function ClosedFolder({
  id,
  section,
  room,
  box,
  lift,
  report,
}: {
  id: string;
  section: 1 | 2 | 3;
  room: Room;
  /** Где папку рисовала игра: её середина — середина модели. */
  box: Box;
  /** Высота низа над столом, м: папки под ней. */
  lift: number;
  report: (id: string, look: PileLook | null) => void;
}) {
  const light = useMemo(thingLight, []);
  const blob = useMemo(blobShadow, []);
  useEffect(() => () => blob.mat.dispose(), [blob]);
  const fold = useDeskFolder(section, light, false);
  useEffect(() => {
    report(id, fold === undefined ? 'wait' : fold ? 'model' : 'code');
  }, [id, fold, report]);
  useEffect(() => () => report(id, null), [id, report]);
  const p = room.p;
  const cx = (box.min[0] + box.max[0]) / 2;
  const cz = (box.min[2] + box.max[2]) / 2;
  const x = cx / p;
  const z = cz / p + ROOM_M.deskFarZ;
  const thick = folderThick(section);
  const hw = FOLDER_SIZE.w / 2;
  const hd = FOLDER_SIZE.h / 2;
  // Тень: пятно касания по контуру и полоса от лампы — она гаснет вместе с лампой.
  useFrame(() => {
    const map = deskLight.map;
    const lamp = deskLight.lamp;
    const cast = map && lamp ? lampShadow(map, lamp, x, z, thick) : { lx: 0, lz: 0, k: 0 };
    blob.u.uBC.value.set(x, z, 1, 0);
    blob.u.uBH.value.set(hw, hd, FOLDER_BLOB.cr, FOLDER_BLOB.soft);
    blob.u.uBL.value.set(
      cast.lx,
      cast.lz,
      cast.k * SHADOW_K * deskLampK(),
      FOLDER_BLOB.touch * SHADOW_K,
    );
  });
  if (!fold) return null;
  const at = css3(cx, room.deskY, cz);
  const reach = (Math.hypot(hw, hd) + 0.08) * 2 * p;
  return (
    <>
      <mesh
        position={[at.x, at.y + lift * p + 0.05, at.z]}
        rotation={[-Math.PI / 2, 0, 0]}
        scale={[reach, reach, 1]}
        renderOrder={-1}
      >
        <planeGeometry args={[1, 1]} />
        <primitive object={blob.mat} attach="material" />
      </mesh>
      <primitive object={fold.g} position={[at.x, at.y + lift * p, at.z]} scale={p} />
    </>
  );
}

const KEY = 'envelope-';

/** Закрытые папки дела стопкой — модели на местах, где их рисовала игра. */
export function DeskFolders({ room, objects }: { room: Room; objects: DeskObject[] }) {
  const gl = useThree((s) => s.gl);
  const invalidate = useThree((s) => s.invalidate);
  // Снизу вверх — в том порядке, в каком игра кладёт папки стопкой.
  const pile = objects.flatMap((o) => {
    const id = o.key.startsWith(KEY) ? o.key.slice(KEY.length) : '';
    const section = folderSection(id);
    const box = o.boxes[0];
    return section && box ? [{ id, section, box }] : [];
  });
  const [looks, setLooks] = useState<Record<string, PileLook>>({});
  const report = useMemo(
    () => (id: string, look: PileLook | null) =>
      setLooks((cur) => {
        if ((cur[id] ?? null) === look) return cur;
        const next = { ...cur };
        if (look) next[id] = look;
        else delete next[id];
        return next;
      }),
    [],
  );
  // Что видит кадр комнаты: модели готовы все — папки не рисует; моделей не будет — рисует сам.
  const ids = pile.map((f) => f.id).join(',');
  useEffect(() => {
    const now = ids ? ids.split(',').map((id) => looks[id] ?? 'wait') : [];
    const look: PileLook = now.includes('code') ? 'code' : now.includes('wait') ? 'wait' : 'model';
    setPileLook(look);
    gl.domElement.dataset.folders = look;
    invalidate();
  }, [ids, looks, gl, invalidate]);
  useEffect(
    () => () => {
      delete gl.domElement.dataset.folders;
    },
    [gl],
  );
  let lift = 0;
  return (
    <>
      {pile.map((f) => {
        const at = lift;
        lift += folderThick(f.section);
        return (
          <ClosedFolder
            key={f.id}
            id={f.id}
            section={f.section}
            room={room}
            box={f.box}
            lift={at}
            report={report}
          />
        );
      })}
    </>
  );
}
