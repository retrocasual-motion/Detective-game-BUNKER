// evbox_dummy.js — болванка короба вещдоков «Изъятое при осмотре места» (этап B): коробка 42 × 32 × 20 см с крышкой,
// грани — плоские картинки tools/box_dummy.py (v = 1 | 2 | 3). Не чистовая модель: только для выбора вида автором.
export function buildEvBoxDummy(THREE, o = {}) {
  const v = o.v || 1, vn = parseInt(v, 10) || 1,      /* v: 1 | 2 | 3 — вид короба; '3a'…'3d' — печати белого короба */
     base = new URL('./tex/', import.meta.url).href, L = new THREE.TextureLoader(), g = new THREE.Group(); let left = 0, done; const ready = new Promise((r) => { done = r; });
  const tex = (n) => { left += 1; const t = L.load(base + 'v' + v + '_' + n + '.jpg', () => { left -= 1; if (o.onChange) o.onChange(); if (!left) done(); }); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = o.anisotropy || 16; return t; };
  const mat = (n) => new THREE.MeshStandardMaterial({ map: tex(n), roughness: 0.9, metalness: 0 });
  const W = 0.42, D = 0.32, H = 0.2, LH = [0.03, 0.075, 0.075][vn - 1], LO = 0.004, LW = W + 2 * LO, LD = D + 2 * LO;
  const wall = (w, h, m, x, y, z, ry) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); p.position.set(x, y, z); p.rotation.y = ry; g.add(p); return p; };
  const mS = mat('side'), mLS = mat('lid_side');
  wall(W, H, mat('front'), 0, H / 2, D / 2, 0); wall(W, H, mat('back'), 0, H / 2, -D / 2, Math.PI); wall(D, H, mS, W / 2, H / 2, 0, Math.PI / 2); wall(D, H, mS, -W / 2, H / 2, 0, -Math.PI / 2);
  const yl = H + 0.002 - LH / 2;
  wall(LW, LH, mat('lid_front'), 0, yl, LD / 2, 0); wall(LW, LH, mat('lid_back'), 0, yl, -LD / 2, Math.PI); wall(LD, LH, mLS, LW / 2, yl, 0, Math.PI / 2); wall(LD, LH, mLS, -LW / 2, yl, 0, -Math.PI / 2);
  const top = new THREE.Mesh(new THREE.PlaneGeometry(LW, LD).rotateX(-Math.PI / 2), mat('top')); top.position.y = H + 0.002; g.add(top);
  const under = new THREE.Mesh(new THREE.PlaneGeometry(LW, LD).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x1c1612, roughness: 1 })); under.position.y = H + 0.002 - LH; g.add(under);      /* тёмный зазор под кромкой крышки */
  Object.assign(g.userData, { ready, loadMapSet: () => ready, mapSet: 'low', dims: { w: W, d: D, h: H }, dispose: () => g.traverse((q) => { if (q.isMesh) { q.geometry.dispose(); if (q.material.map) q.material.map.dispose(); q.material.dispose(); } }) });
  return g;
}
