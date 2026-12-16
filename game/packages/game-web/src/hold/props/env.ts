import type { Mesh, MeshStandardMaterial, Object3D, Texture } from 'three';

/**
 * Своё окружение металлу вещи, у модуля которой нет `setEnv` (телефон 48, камера 24): те же
 * правила, что у ручки и стойки (`useTentEnv`, ART-110) — окружение получают только металлические
 * материалы (хром, шлифованный и крашеный металл), бумага, стекло и экран остаются в свете комнаты.
 * `skip` — имена деталей, чьи материалы окружения не получают. Возвращает `setEnv(texture | null, k)`:
 * null — вернуть окружение сцены.
 */
export function metalEnv(dev: Object3D, onChange: () => void, skip: readonly string[] = []) {
  const mats = new Map<MeshStandardMaterial, number>();
  // Материалы названных деталей (чёрное стекло лицевой панели) остаются в свете комнаты.
  const out = new Set<unknown>();
  for (const name of skip)
    for (const mat of [(dev.getObjectByName(name) as Mesh | undefined)?.material].flat())
      out.add(mat);
  dev.traverse((o) => {
    const m = o as Mesh;
    if (!m.isMesh) return;
    for (const mat of [m.material].flat() as MeshStandardMaterial[])
      if (mat.isMeshStandardMaterial && mat.metalness >= 0.5 && !out.has(mat))
        mats.set(mat, mat.envMapIntensity);
  });
  return (tex: Texture | null, k?: number | null) => {
    for (const [m, base] of mats) {
      m.envMap = tex;
      m.envMapIntensity = tex && k != null ? k * base : base;
      m.needsUpdate = true;
    }
    onChange();
  };
}
