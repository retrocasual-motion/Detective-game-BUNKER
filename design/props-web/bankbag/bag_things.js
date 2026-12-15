// bag_things.js — БОЛВАНКИ двух вещей из пакета банка (ячейка № 845): сложенный пополам лист и футляр микрокассеты.
// Только чтобы показать, как вещи выходят из пакета (ход D1, выбор автора 16.12) и где ложатся. Чистовых вещей нет:
// лист L461 ещё не свёрстан, вид футляра не выбран. Размеры: лист Letter 216 × 279 мм, сложен пополам — 216 × 140; футляр 55 × 39 × 12 мм.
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
export function buildCaseDummy(THREE) {
  const g = new THREE.Group(), W = 0.055, D = 0.039, H = 0.012;
  const body = new THREE.Mesh(new THREE.BoxGeometry(W, H, D), new THREE.MeshStandardMaterial({ color: 0x3b3e44, roughness: 0.38, metalness: 0 })); body.position.y = H / 2;
  const card = new THREE.Mesh(new THREE.BoxGeometry(W * 0.84, 0.0004, D * 0.74), new THREE.MeshStandardMaterial({ color: 0xe6dfcc, roughness: 0.9, metalness: 0 })); card.position.y = H + 0.0002;
  g.add(body, card); return fin(THREE, g, { w: W, d: D, h: H });
}
