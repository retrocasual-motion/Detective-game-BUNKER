import { Box3, type Group, Object3D, Vector3 } from 'three';

/** Куда смотрит деталь: к игроку (+Z вещи), вверх (+Y) или назад (−Z). */
export type Face = 'front' | 'up' | 'back';

/**
 * Отметка места детали на вещи-модели (для невидимой кнопки `useSpot`): середина детали по имени
 * узла, осью Z — наружу из той грани, где деталь стоит (кнопка у отвёрнутой грани пропадает).
 * `shift` — сдвиг от середины в долях полуразмера детали по осям вещи (стрелки на кольце, половины
 * качельки). Отметка — дочерний узел вещи: идёт за ней и уходит вместе с ней.
 */
export function anchorAt(
  dev: Group,
  name: string,
  face: Face = 'front',
  shift?: readonly [number, number, number],
): Object3D {
  const o = new Object3D();
  const node = dev.getObjectByName(name);
  if (node) {
    dev.updateMatrixWorld(true);
    const box = new Box3().setFromObject(node);
    const lo = dev.worldToLocal(box.min.clone());
    const hi = dev.worldToLocal(box.max.clone());
    const c = lo.clone().add(hi).multiplyScalar(0.5);
    if (shift) {
      const half = new Vector3().subVectors(hi, lo).multiplyScalar(0.5);
      c.x += Math.abs(half.x) * shift[0];
      c.y += Math.abs(half.y) * shift[1];
      c.z += Math.abs(half.z) * shift[2];
    }
    o.position.copy(c);
  }
  if (face === 'up') o.rotation.x = -Math.PI / 2;
  else if (face === 'back') o.rotation.y = Math.PI;
  dev.add(o);
  return o;
}

/**
 * Плоскость экрана вещи по узлу матрицы: отметка в её середине осью наружу, ширина и высота — по
 * габариту узла (оси вещи: ширина — X, высота — Y у экрана на передней или задней грани).
 */
export function screenAt(
  dev: Group,
  name: string,
  face: Face,
): { o: Object3D; w: number; h: number } {
  const o = anchorAt(dev, name, face);
  const node = dev.getObjectByName(name);
  if (!node) return { o, w: 1, h: 1 };
  const box = new Box3().setFromObject(node);
  const lo = dev.worldToLocal(box.min.clone());
  const hi = dev.worldToLocal(box.max.clone());
  return { o, w: Math.abs(hi.x - lo.x), h: Math.abs(hi.y - lo.y) };
}
