import { useThree } from '@react-three/fiber';
import { useEffect, useMemo } from 'react';
import type { Material, Mesh } from 'three';
import { DISC } from '../hold/disc/disc.js';
import { useDisc, useDiscMaps } from '../hold/disc/useDisc.ts';
import { ROOM_M, type Room } from '../room/camera.ts';
import type { DeskObject } from '../room/decor.ts';
import { blobShadow, deskPatch, thingLight } from './deskLight.ts';
import { SHADOW_K } from './deskMap.ts';
import { css3 } from './space.ts';

/**
 * Диск, вынутый из конверта «Прил. 7», на столе — моделью (T-38): та же вещь, что в руках, свет — с
 * карты света стола, под ним — тонкое пятно касания. Место, щелчок и перенос к дисководу — прежние
 * (`room/decor.ts`, `DeskHotspots`): здесь только вид. Нет карт диска — рисуется по-старому, кругом.
 */

/** Пятно под диском: ширина мягкого края, м, и сила. */
const SOFT = 0.004;
const TOUCH = 0.5;

export function DeskDisc({ room, objects }: { room: Room; objects: DeskObject[] }) {
  const spot = objects.find((o) => o.key === 'server-disc')?.discs?.[0];
  const maps = useDiscMaps(!!spot);
  const disc = useDisc(spot ? maps : null);
  const light = useMemo(thingLight, []);
  const blob = useMemo(blobShadow, []);
  const gl = useThree((s) => s.gl);
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => () => blob.mat.dispose(), [blob]);
  useEffect(() => {
    if (!disc) return;
    disc.group.traverse((o) => {
      const m = o as Mesh;
      if (m.isMesh) deskPatch(m.material as Material, light);
    });
    gl.domElement.dataset.disc = 'model';
    invalidate();
    return () => {
      delete gl.domElement.dataset.disc;
    };
  }, [disc, light, gl, invalidate]);
  if (!spot || !disc) return null;
  const cx = (spot.min[0] + spot.max[0]) / 2;
  const cz = (spot.min[2] + spot.max[2]) / 2;
  const at = css3(cx, room.deskY, cz);
  const p = room.p;
  blob.u.uBC.value.set(cx / p, cz / p + ROOM_M.deskFarZ, 1, 0);
  blob.u.uBH.value.set(DISC.R, DISC.R, DISC.R, SOFT);
  blob.u.uBL.value.set(0, 0, 0, TOUCH * SHADOW_K);
  const reach = (DISC.R + SOFT + 0.01) * 2 * p;
  return (
    <>
      <mesh
        position={[at.x, at.y + 0.05, at.z]}
        rotation={[-Math.PI / 2, 0, 0]}
        scale={[reach, reach, 1]}
        renderOrder={-1}
      >
        <planeGeometry args={[1, 1]} />
        <primitive object={blob.mat} attach="material" />
      </mesh>
      <primitive
        object={disc.group}
        position={[at.x, at.y + (DISC.th / 2 + 0.0003) * p, at.z]}
        scale={p}
      />
    </>
  );
}
