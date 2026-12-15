import type { ContainerId } from '@bunker/shared';
import { useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef, useState } from 'react';
import type { Group, Material, Mesh, MeshStandardMaterial } from 'three';
import {
  buildFolder,
  FOLDER_SIZE,
  folderMedia,
  folderMidX,
  folderSection,
  folderThick,
} from './casefolder/folderLook.ts';
import type { PropFrame } from './props/frame.ts';
import { handCap } from './props/handCap.ts';
import { usePull } from './pull.tsx';

/**
 * Папка дела в руках — модель `design/props-web/casefolder` (прогон, этап 7; T-39; вид принят автором
 * 11.12): плотный картон, синяя тканевая лента корешка, наклейка бюро с разделом, закладка сбоку;
 * перечень листов раздела — на изнанке обложки (в карте). Её вертят со всех сторон. Механика прежняя
 * (FM-B, OG-B, RV-1): обложку тянут за правый край или щёлкают по ней — папка раскрывается «книгой»,
 * и открывается первый лист. Ход обложки — у модели (`animateOpen`); середина вещи при раскрытии
 * уходит влево вместе с обложкой — папка остаётся в середине кадра.
 */

/** Охват закрытой папки в руках, м: высота и ширина с закладкой (демо, `hv`); свет рук — втрое дальше. */
export const FOLDER_FRAME: PropFrame = {
  size: [FOLDER_SIZE.h, FOLDER_SIZE.w + FOLDER_SIZE.tab],
  ls: 3,
};

/** Есть ли карты папки: undefined — ещё узнаём. */
export function useFolderMedia(): boolean | undefined {
  const [ok, setOk] = useState<boolean | undefined>(undefined);
  useEffect(() => {
    let live = true;
    void folderMedia().then((v) => {
      if (live) setOk(v);
    });
    return () => {
      live = false;
    };
  }, []);
  return ok;
}

const noHit = () => {};

/** За сколько от правого края обложки её берут, м. */
const GRIP = 0.056;

export function CaseFolderModel({ id, onOpen }: { id: ContainerId; onOpen: () => void }) {
  const section = folderSection(id) ?? 1;
  const gl = useThree((s) => s.gl);
  const invalidate = useThree((s) => s.invalidate);
  const shift = useRef<Group>(null);
  const live = useRef(true);
  const place = useRef<() => void>(() => {});
  const dev = useMemo(() => {
    const d = buildFolder(section, Math.min(16, gl.capabilities.getMaxAnisotropy()), () => {
      place.current();
      if (live.current) invalidate();
    });
    // Свет рук без пересвета — как у остальных вещей-моделей.
    d.traverse((o) => {
      const m = o as Mesh;
      if (!m.isMesh) return;
      for (const mat of [m.material].flat() as Material[])
        if ((mat as MeshStandardMaterial).isMeshStandardMaterial) handCap(mat);
    });
    // Обложка и лента корешка лучом мыши не ловятся: приподнятая обложка иначе заслоняла бы зону, за
    // которую её тянут (у вещи в руках луч идёт по всем её частям).
    for (const part of [d.userData.parts.front, d.userData.parts.spine])
      part.traverse((o) => {
        o.raycast = noHit;
      });
    return d;
  }, [section, gl, invalidate]);
  place.current = () => {
    if (shift.current) shift.current.position.x = -folderMidX(section, dev.userData.openT());
  };
  useEffect(() => {
    live.current = true;
    const ud = dev.userData;
    const mark = (set: string) => {
      gl.domElement.dataset.prop = `casefolder:${set}`;
    };
    place.current();
    // Сначала лёгкий набор карт (вещь видна сразу), затем чистовой — как у остальных вещей в руках.
    void ud.ready
      .then(() => {
        if (!live.current) return;
        mark('low');
        invalidate();
        return ud.loadMapSet('full');
      })
      .then((full) => {
        if (!live.current || !full) return;
        mark('full');
        invalidate();
      })
      .catch(() => {});
    return () => {
      live.current = false;
      ud.dispose();
      delete gl.domElement.dataset.prop;
      delete gl.domElement.dataset.folder;
    };
  }, [dev, gl, invalidate]);

  const pull = usePull({
    id: 'cover',
    label: 'Открыть папку',
    testId: 'envelope-open',
    onOpen: () => {
      gl.domElement.dataset.folder = 'open';
      onOpen();
    },
    apply: (t) => dev.userData.setOpen(t),
    // Доводит обложку сама модель: её ход (разгон и остановка, 1,3 с на полный) принят автором.
    run: () => {
      gl.domElement.dataset.folder = 'opening';
      return dev.userData.animateOpen(1);
    },
  });

  const t = folderThick(section);
  const { w, h } = FOLDER_SIZE;
  return (
    // Модель лежит обложкой вверх — в руках она лицом к игроку, верх папки сверху.
    <group rotation={[Math.PI / 2, 0, 0]}>
      <group ref={shift} position={[-folderMidX(section, 0), -t / 2, 0]}>
        <primitive object={dev} />
        {/* Щелчок по обложке — открыть (RV-1, UN-A); протяжка по ней крутит папку: щелчок отличается
            от протяжки сдвигом меньше 5 px. С оборота плоскость не ловится. */}
        {/* biome-ignore lint/a11y/noStaticElementInteractions: mesh three.js, не элемент DOM */}
        <mesh
          position={[0, t + 0.0006, 0]}
          rotation={[-Math.PI / 2, 0, 0]}
          onClick={(e) => {
            if (e.delta < 5) pull.open();
          }}
        >
          <planeGeometry args={[w, h]} />
          <meshBasicMaterial transparent opacity={0} depthWrite={false} />
        </mesh>
        {/* Зона захвата — правый край обложки (за него тянут), неподвижна, как у клапана конверта. */}
        <mesh
          position={[w / 2 - GRIP / 2, t + 0.0009, 0]}
          rotation={[-Math.PI / 2, 0, 0]}
          {...pull.handlers}
        >
          <planeGeometry args={[GRIP, h]} />
          <meshBasicMaterial transparent opacity={0} depthWrite={false} />
        </mesh>
        {/* Невидимая кнопка (клавиатура, тесты) — на лице обложки: с оборота её нет. */}
        <group
          ref={pull.anchor}
          position={[w / 2 - GRIP / 2, t + 0.001, 0]}
          rotation={[-Math.PI / 2, 0, 0]}
        />
      </group>
    </group>
  );
}
