// evbox_dummy.js — болванка короба вещдоков «Изъятое при осмотре места» (этап B): коробка 42 × 32 × 20 см с крышкой,
// грани — плоские картинки tools/box_dummy.py (v = 1 | 2 | 3). Не чистовая модель: только для выбора вида автором.
// o.inside — у короба есть нутро (стенки и дно изнутри), чтобы крышку можно было снять: крышка — отдельная группа g.userData.lid.
export function buildEvBoxDummy(THREE, o = {}) {
  const v = o.v || 1, vn = parseInt(v, 10) || 1,      /* v: 1 | 2 | 3 — вид короба; '3a'…'3d' — печати белого короба */
     base = new URL('./tex/', import.meta.url).href, L = new THREE.TextureLoader(), g = new THREE.Group(), lid = new THREE.Group(); let left = 0, done; const ready = new Promise((r) => { done = r; });
  const tex = (n) => { left += 1; const t = L.load((o.pack && o.pack['v' + v + '_' + n]) || base + 'v' + v + '_' + n + '.jpg', () => { left -= 1; if (o.onChange) o.onChange(); if (!left) done(); }); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = o.anisotropy || 16; return t; };
  // сдвиг уровня мип-карты: под острым углом крышка размывалась (анизотропная фильтрация на этом слое не действует — проверено: 16 и 1 дают один кадр); сдвиг −1 возвращает резкость без ряби
  const sharp = (m) => { m.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', '#ifdef USE_MAP\n\tdiffuseColor *= texture2D( map, vMapUv, -1.0 );\n#endif'); }; m.customProgramCacheKey = () => 'evbox-lod-1'; return m; };
  const mat = (n) => sharp(new THREE.MeshStandardMaterial({ map: tex(n), roughness: 0.9, metalness: 0 }));
  const W = 0.42, D = 0.32, H = 0.2, LH = [0.03, 0.075, 0.075][vn - 1], LO = 0.004, LW = W + 2 * LO, LD = D + 2 * LO;
  const wall = (to, w, h, m, x, y, z, ry) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); p.position.set(x, y, z); p.rotation.y = ry; to.add(p); return p; };
  const mS = mat('side'), mLS = mat('lid_side');
  wall(g, W, H, mat('front'), 0, H / 2, D / 2, 0); wall(g, W, H, mat('back'), 0, H / 2, -D / 2, Math.PI); wall(g, D, H, mS, W / 2, H / 2, 0, Math.PI / 2); wall(g, D, H, mS, -W / 2, H / 2, 0, -Math.PI / 2);
  // крышка — своя группа, начало в середине её верха
  const yl = -LH / 2; lid.position.set(0, H + 0.002, 0); g.add(lid);
  wall(lid, LW, LH, mat('lid_front'), 0, yl, LD / 2, 0); wall(lid, LW, LH, mat('lid_back'), 0, yl, -LD / 2, Math.PI); wall(lid, LD, LH, mLS, LW / 2, yl, 0, Math.PI / 2); wall(lid, LD, LH, mLS, -LW / 2, yl, 0, -Math.PI / 2);
  const top = new THREE.Mesh(new THREE.PlaneGeometry(LW, LD).rotateX(-Math.PI / 2), mat('top')); lid.add(top);
  if (o.inside) {      /* нутро: картон изнутри — стенки, дно, испод и борта крышки */
    const ci = vn === 3 ? 0xd9d5cc : 0xa98a62, mI = new THREE.MeshStandardMaterial({ color: ci, roughness: 0.95, metalness: 0, side: THREE.DoubleSide }), e = 0.003;
    wall(g, W - 2 * e, H - e, mI, 0, H / 2, D / 2 - e, Math.PI); wall(g, W - 2 * e, H - e, mI, 0, H / 2, -D / 2 + e, 0); wall(g, D - 2 * e, H - e, mI, W / 2 - e, H / 2, 0, -Math.PI / 2); wall(g, D - 2 * e, H - e, mI, -W / 2 + e, H / 2, 0, Math.PI / 2);
    const bot = new THREE.Mesh(new THREE.PlaneGeometry(W - 2 * e, D - 2 * e).rotateX(-Math.PI / 2), mI); bot.position.y = e; g.add(bot);
    for (const [w, d, x, z] of [[W, e, 0, D / 2 - e / 2], [W, e, 0, -D / 2 + e / 2], [e, D, W / 2 - e / 2, 0], [e, D, -W / 2 + e / 2, 0]]) { const r = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), mI); r.position.set(x, H, z); g.add(r); }      /* торец стенок */
    const ins = new THREE.Mesh(new THREE.PlaneGeometry(LW - 2 * e, LD - 2 * e).rotateX(Math.PI / 2), mI); ins.position.y = -e; lid.add(ins);
    wall(lid, LW - 2 * e, LH, mI, 0, yl, LD / 2 - e, Math.PI); wall(lid, LW - 2 * e, LH, mI, 0, yl, -LD / 2 + e, 0); wall(lid, LD - 2 * e, LH, mI, LW / 2 - e, yl, 0, -Math.PI / 2); wall(lid, LD - 2 * e, LH, mI, -LW / 2 + e, yl, 0, Math.PI / 2);
  } else { const under = new THREE.Mesh(new THREE.PlaneGeometry(LW, LD).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x1c1612, roughness: 1 })); under.position.y = -LH; lid.add(under); }      /* тёмный зазор под кромкой крышки */
  Object.assign(g.userData, { ready, lid, lidH: LH, loadMapSet: () => ready, mapSet: 'low', dims: { w: W, d: D, h: H }, dispose: () => g.traverse((q) => { if (q.isMesh) { q.geometry.dispose(); if (q.material.map) q.material.map.dispose(); q.material.dispose(); } }) });
  return g;
}
