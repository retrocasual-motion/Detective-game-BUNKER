// bag_things.js — БОЛВАНКА листа из пакета банка (ячейка № 845): лист сложен пополам. Кассета стоит в диктофоне (K2, выбор автора 16.12) — футляра нет.
// Только чтобы показать, как вещи выходят из пакета (ход D1, выбор автора 16.12) и где ложатся. Чистовой вещи нет:
// лист L461 ещё не свёрстан. Размер: лист Letter 216 × 279 мм, сложен пополам — 216 × 140.
// Вещь лежит на столе: ширина по X, верх — к −Z, толщина по Y (низ на y = 0).
const fin = (THREE, g, dims) => { g.traverse((q) => { if (q.isMesh) q.castShadow = q.receiveShadow = true; });
  Object.assign(g.userData, { ready: Promise.resolve(), dims, dispose: () => g.traverse((q) => { if (q.isMesh) { q.geometry.dispose(); q.material.dispose(); } }) }); return g; };
export function buildSheetDummy(THREE) {
  const g = new THREE.Group(), W = 0.216, D = 0.14, T = 0.0004, paper = () => new THREE.MeshStandardMaterial({ color: 0xe9e4d6, roughness: 0.92, metalness: 0 });
  const low = new THREE.Mesh(new THREE.BoxGeometry(W, T, D), paper()); low.position.y = T / 2;
  const hinge = new THREE.Group(); hinge.position.set(0, T, -D / 2); hinge.rotation.x = 0.03;                       // верхняя половина: сгиб у дальнего края, свободный край чуть приподнят
  const top = new THREE.Mesh(new THREE.BoxGeometry(W - 0.001, T, D - 0.0015), paper()); top.position.set(0, T / 2, D / 2); top.material.color.multiplyScalar(1.03); hinge.add(top);
  g.add(low, hinge); return fin(THREE, g, { w: W, d: D, h: 0.005 });
}
