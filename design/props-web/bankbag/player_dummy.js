// player_dummy.js — БОЛВАНКА проигрывателя микрокассет бюро (L462): брусок 11 × 6 × 2,2 см (размер из игры, room/decor.ts) с окошком кассеты
// и бумажной инвентарной биркой. Только чтобы показать место и размер рядом с пакетом банка; вид вещи не выбран — чистовой нет.
export function buildPlayerDummy(THREE) {
  const g = new THREE.Group(), W = 0.06, L = 0.11, H = 0.022;
  const body = new THREE.Mesh(new THREE.BoxGeometry(W, H, L), new THREE.MeshStandardMaterial({ color: 0x24262a, roughness: 0.55, metalness: 0.1 })); body.position.y = H / 2;
  const win = new THREE.Mesh(new THREE.BoxGeometry(W * 0.72, 0.0006, L * 0.36), new THREE.MeshStandardMaterial({ color: 0x0c0d0f, roughness: 0.18, metalness: 0 })); win.position.set(0, H + 0.0003, -L * 0.12);
  const tag = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.0004, 0.012), new THREE.MeshStandardMaterial({ color: 0xe8dfc8, roughness: 0.9, metalness: 0 })); tag.position.set(0.008, H + 0.0003, L * 0.33);
  for (const m of [body, win, tag]) { m.castShadow = m.receiveShadow = true; g.add(m); }
  Object.assign(g.userData, { ready: Promise.resolve(), dims: { w: W, d: L, h: H }, dispose: () => g.traverse((q) => { if (q.isMesh) { q.geometry.dispose(); q.material.dispose(); } }) });
  return g;
}
