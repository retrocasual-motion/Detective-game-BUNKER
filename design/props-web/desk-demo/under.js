// under.js — набор «под столом» (11.12.2026): то, что видно, когда взгляд опущен под стол следователя.
// Комната демо — запечённый свет, под столом в ней чернота; здесь свой маленький набор с живым светом (свет режиссёрский, правило автора):
// пол, внутренние стороны тумб, царга, низ стены, столешница-заслон (сама не рисуется: её показывает кадр комнаты), короба.
// Оси и размеры — как в scene.js: X вправо, Y вверх, +Z к сидящему; столешница 1,9 × 0,94 м, верх на 0,77 м.
// buildUnder(THREE, o) → { group, boxes, setLamp(on), ready }.  o.base — папка с картинками (tex/), o.boxes — описание коробов.
export function buildUnder(THREE, o = {}) {
  const g = new THREE.Group(); g.name = 'under_desk';
  const T = 0.77, DW = 1.9, DD = 0.94, WZ = -0.5, L = new THREE.TextureLoader(); let left = 0, done; const ready = new Promise((r) => { done = r; });
  const tex = (f, srgb, rep) => { left += 1; const t = L.load(o.base + f, () => { left -= 1; if (!left) done(); }); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; if (rep) t.repeat.set(...rep); t.anisotropy = 16; return t; };
  const add = (geo, m, x, y, z, cast = true) => { const e = new THREE.Mesh(geo, m); e.position.set(x, y, z); e.castShadow = cast; e.receiveShadow = true; g.add(e); return e; };
  // пол: доски вдоль стола
  const mFloor = new THREE.MeshStandardMaterial({ map: tex(o.floor || 'floor_u.jpg', true), roughness: 0.62, metalness: 0, color: new THREE.Color(o.floorK || 0.85, o.floorK || 0.85, o.floorK || 0.85) });
  const fl = add(new THREE.PlaneGeometry(4.2, 2.8).rotateX(-Math.PI / 2), mFloor, 0, 0, 0.9, false);
  { const uv = fl.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 4.2 / 2.1, uv.getY(i) * 2.8 / 1.4); }      /* картинка пола — 2,1 × 1,4 м */
  // тумбы и царга — тёмное дерево стола
  const mWood = new THREE.MeshStandardMaterial({ map: tex('wood_a.jpg', true, [0.45, 1.1]), color: 0x9a9490, normalMap: tex('wood_n.png', false, [0.45, 1.1]), normalScale: new THREE.Vector2(0.4, 0.4), roughness: 0.5, metalness: 0 });
  for (const sx of [-1, 1]) add(new THREE.BoxGeometry(0.5, T - 0.06, DD - 0.1), mWood, sx * (DW / 2 - 0.27), (T - 0.06) / 2 + 0.012, 0);
  add(new THREE.BoxGeometry(DW - 1.0, 0.45, 0.02), mWood, 0, T - 0.3, -DD / 2 + 0.06);
  // низ стены за столом и плинтус
  add(new THREE.PlaneGeometry(4.2, 0.72), new THREE.MeshStandardMaterial({ color: 0x565b51, roughness: 0.93 }), 0, 0.36, WZ, false);
  add(new THREE.BoxGeometry(4.2, 0.07, 0.012), new THREE.MeshStandardMaterial({ color: 0x241a12, roughness: 0.6 }), 0, 0.035, WZ + 0.006, false);
  // столешница: заслон — сама не рисуется (её даёт кадр комнаты), но закрывает набор и отбрасывает тень
  const slab = add(new THREE.BoxGeometry(DW, 0.04, DD), new THREE.MeshBasicMaterial({ colorWrite: false }), 0, T - 0.02, 0); slab.renderOrder = -1;
  // короба
  const boxes = {};
  for (const b of o.boxes || []) { const q = b.build(); q.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); if (b.k) q.scale.setScalar(b.k); q.position.set(...b.at); q.rotation.y = b.ry || 0; g.add(q); boxes[b.id] = q; left += 1; q.userData.ready.then(() => { left -= 1; if (!left) done(); }); }
  // свет: лампа горит — тёплый свет комнаты входит спереди-сверху, под дальнюю кромку не достаёт; погашена — холодный ночной от окна справа
  const key = new THREE.SpotLight(0xffffff, 1, 0, 0.75, 0.85, 1.4), fill = new THREE.HemisphereLight(0xffffff, 0x000000, 0.1), side = new THREE.PointLight(0xffffff, 0, 3, 1.6);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.01; key.shadow.radius = 9; key.shadow.blurSamples = 16; key.shadow.camera.near = 0.3; key.shadow.camera.far = 5;
  g.add(key, key.target, fill, side);
  const setLamp = (on) => {
    if (on) { key.color.setRGB(1.0, 0.84, 0.64); key.intensity = o.keyOn || 9; key.position.set(0.12, 1.55, 2.0); key.target.position.set(0.02, 0.05, -0.05); fill.color.setRGB(1.0, 0.82, 0.62); fill.groundColor.setRGB(0.25, 0.16, 0.1); fill.intensity = o.fillOn || 0.3; side.intensity = 0; }
    else { key.color.setRGB(0.6, 0.7, 0.92); key.intensity = o.keyOff || 6.5; key.position.set(1.05, 1.5, 2.4); key.target.position.set(-0.05, 0.05, 0); fill.color.setRGB(0.55, 0.65, 0.9); fill.groundColor.setRGB(0.05, 0.06, 0.1); fill.intensity = o.fillOff || 0.22; side.intensity = 0; }
    key.target.updateMatrixWorld(); };
  setLamp(true);
  return { group: g, boxes, key, fill, setLamp, ready, slab };
}
