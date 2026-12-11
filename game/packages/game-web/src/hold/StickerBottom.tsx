import { useFrame, useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef } from 'react';
import { type Mesh, type MeshStandardMaterial, Quaternion, Vector3 } from 'three';
import { postAction } from '../api.ts';
import { useFreeArea } from '../device/deviceView.tsx';
import { useGame } from '../store.ts';
import { useSpot } from './Held3D.tsx';
import type { Laptop47 } from './laptop47/laptop47.js';
import { STICKER_TARGET, stickerSeen } from './sticker.ts';

const corner = new Vector3();
const normal = new Vector3();
const toCam = new Vector3();
const q = new Quaternion();

/**
 * Наклейка на дне ноутбука (A-283): часть модели — узел `sticker_hexon_47` (плоскость лицом вниз,
 * 80 % настоящей, у переднего угла дна; грязь по краю полупрозрачна — сквозь неё виден пластик).
 * Здесь — только механика: рассмотрели (лицом к камере и крупно, `stickerSeen` — по месту и нормали
 * узла) — один раз ОСМОТР «увеличить»: крупный план L947 — в деле. С клавиатуры (KEY-A: клавиатура —
 * ускоритель) — невидимая кнопка у наклейки, только когда она лицом к камере.
 */
export function StickerBottom({ dev }: { dev: Laptop47 | null }) {
  const node = useMemo(
    () => (dev?.getObjectByName('sticker_hexon_47') as Mesh | undefined) ?? null,
    [dev],
  );
  const { camera, size, invalidate } = useThree();
  const free = useFreeArea();
  const freeWidth = useRef(free.width);
  freeWidth.current = free.width;
  const done = useRef(false);

  // Нет файла наклейки (CI, чужая машина) — модуль её не показывает: светлая плоскость того же
  // размера, механика та же.
  useEffect(() => {
    if (!dev || !node) return;
    let live = true;
    void dev.userData.ready.then(() => {
      if (!live || node.visible) return;
      const m = node.material as MeshStandardMaterial;
      m.color.set('#e6e1d4');
      m.roughness = 0.9;
      m.transparent = false;
      m.depthWrite = true;
      m.needsUpdate = true;
      node.visible = true;
      invalidate();
    });
    return () => {
      live = false;
    };
  }, [dev, node, invalidate]);

  const reveal = () => {
    if (done.current) return;
    done.current = true;
    if (useGame.getState().materials.some((m) => m.id === 'L947')) return;
    void postAction('ОСМОТР', STICKER_TARGET, 'увеличить')
      .then((r) => {
        if (r.released.length) useGame.getState().addFound(r.released, '47', []);
      })
      .catch(() => {
        // Сервер не ответил — попробовать снова при следующем взгляде.
        done.current = false;
      });
  };

  useSpot(
    { current: node },
    {
      id: 'sticker-47',
      label: 'Наклейка на дне ноутбука',
      testId: 'laptop-sticker',
      onClick: reveal,
      passive: true,
    },
  );

  useFrame(() => {
    if (!node || !dev || done.current) return;
    // Лицо плоскости — её +z; на дне она смотрит вниз от корпуса.
    node.getWorldQuaternion(q);
    normal.set(0, 0, 1).applyQuaternion(q);
    node.getWorldPosition(toCam);
    toCam.subVectors(camera.position, toCam).normalize();
    const facing = normal.dot(toCam);
    const { w, h } = dev.userData.sticker;
    const pts = [
      [-w / 2, -h / 2],
      [w / 2, -h / 2],
      [w / 2, h / 2],
      [-w / 2, h / 2],
    ].map(([x = 0, y = 0]) => {
      corner.set(x, y, 0);
      node.localToWorld(corner).project(camera);
      return { x: ((corner.x + 1) / 2) * size.width, y: ((1 - corner.y) / 2) * size.height };
    });
    if (stickerSeen(pts, facing, freeWidth.current, w)) reveal();
  });

  return null;
}
