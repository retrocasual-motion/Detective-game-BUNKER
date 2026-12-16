import type { ThreeEvent } from '@react-three/fiber';
import { useEffect, useMemo } from 'react';
import type { Material } from 'three';
import { paintTexture } from '../hold/texture.ts';
import type { Piece } from './world.ts';

/**
 * Изъятое устройство простой формой (T-38; вид — как до моделей): корпус-коробка и верх, нарисованный
 * кодом. Так устройства лежат там, где нет видеокарты (`softDesk`): модели там слишком дороги. Свет —
 * тот же, с карты стола; в руках вещь — модель.
 */

/** Цвет корпуса и верха. */
const LOOK: Record<string, { body: string; top: string }> = {
  mobile: { body: '#26282b', top: '#2c2f33' },
  pen: { body: '#7d8186', top: '#8c9095' },
  camera: { body: '#33363a', top: '#3a3d41' },
  laptop: { body: '#3c3f44', top: '#45484d' },
  radio: { body: '#4a4d45', top: '#55584f' },
};
const PX = 5; // м → единицы paintTexture (680 px на единицу)

function paintTop(piece: Piece) {
  return paintTexture(
    piece.w * PX,
    piece.d * PX,
    LOOK[piece.kind]?.top ?? '#2c2f33',
    ({ ctx, w, h }) => {
      if (piece.kind === 'mobile') {
        // Экран — тёмное стекло с рамкой.
        ctx.fillStyle = '#101214';
        ctx.fillRect(w * 0.08, h * 0.1, w * 0.84, h * 0.78);
      }
      if (piece.kind === 'laptop') {
        // Закрытая крышка: шов у петель и полоска защёлки спереди.
        ctx.fillStyle = '#34373b';
        ctx.fillRect(0, h * 0.05, w, h * 0.025);
        ctx.fillRect(w * 0.42, h * 0.92, w * 0.16, h * 0.03);
      }
      if (piece.kind === 'radio') {
        // Крышка стойки: шов и ручка для переноски.
        ctx.fillStyle = '#2f312c';
        ctx.fillRect(w * 0.04, h * 0.08, w * 0.92, h * 0.03);
        ctx.fillRect(w * 0.36, h * 0.46, w * 0.28, h * 0.08);
      }
      if (piece.kind === 'camera') {
        // Объектив сверху.
        ctx.fillStyle = '#16181a';
        ctx.beginPath();
        ctx.arc(w * 0.62, h * 0.5, h * 0.32, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#3a4a5a';
        ctx.beginPath();
        ctx.arc(w * 0.62, h * 0.5, h * 0.18, 0, Math.PI * 2);
        ctx.fill();
      }
    },
  );
}

export function DeviceBox({
  piece,
  size,
  lit,
  handlers,
}: {
  piece: Piece;
  /** Ширина, толщина и глубина вещи, px сцены. */
  size: readonly [number, number, number];
  /** Свет стола — на материал. */
  lit: (m: Material | null) => void;
  handlers: {
    onPointerDown: (e: ThreeEvent<PointerEvent>) => void;
    onPointerOver: (e: ThreeEvent<PointerEvent>) => void;
    onPointerOut: () => void;
  };
}) {
  const [W, T, D] = size;
  // biome-ignore lint/correctness/useExhaustiveDependencies: зависит только от вида и размера
  const top = useMemo(() => paintTop(piece), [piece.id, piece.kind]);
  useEffect(() => () => top.dispose(), [top]);
  return (
    <>
      <mesh {...handlers}>
        <boxGeometry args={[W, T, D]} />
        <meshStandardMaterial
          ref={lit}
          color={LOOK[piece.kind]?.body ?? '#26282b'}
          roughness={0.5}
        />
      </mesh>
      <mesh position={[0, T / 2 + 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]} {...handlers}>
        <planeGeometry args={[W, D]} />
        <meshStandardMaterial ref={lit} map={top} roughness={0.92} />
      </mesh>
    </>
  );
}
