// under.js — набор «под столом» (11.12.2026, вторая сборка — по референсам EB-2 / EB-5): то, что видно, когда следователь нагнулся и смотрит под свой стол.
// Комната демо — запечённый свет, под столом в ней чернота; здесь свой набор с живым светом (свет режиссёрский, правило автора).
// Низ стола собран как у настоящего письменного стола: столешница со скруглённой кромкой, под ней калёвка и царга, слева — ножки с боковой стенкой,
// справа — тумба с тремя ящиками на цоколе, сзади — стенка из досок с нижней перекладиной. Ниша между ножкой и тумбой — 1,36 м: короба стоят в ряд.
// Верх столешницы не рисуется: его показывает кадр комнаты (заслон slab пишет только глубину).
// Оси и размеры — как в scene.js: X вправо, Y вверх, +Z к сидящему; столешница 1,9 × 0,94 м, верх на 0,77 м.
// buildUnder(THREE, o) → { group, boxes, setLamp(on), ready, slab, solids }.  o.base — папка с картинками (tex/), o.boxes — описание коробов, o.L — поправки света.
export function buildUnder(THREE, o = {}) {
  const g = new THREE.Group(); g.name = 'under_desk';
  const T = 0.77, TT = 0.045, DW = 1.9, DD = 0.94, ZF = DD / 2, WZ = -0.5, L = new THREE.TextureLoader(), Q = o.L || {}; let left = 0, done; const ready = new Promise((r) => { done = r; });
  const tex = (f, srgb, wrap) => { left += 1; const t = L.load(o.base + f, () => { left -= 1; if (!left) done(); }); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = wrap || THREE.MirroredRepeatWrapping; t.anisotropy = 16; return t; };
  const solids = [], put = (e, x, y, z, cast) => { e.position.set(x, y, z); e.castShadow = cast !== false; e.receiveShadow = true; g.add(e); return e; };
  // ---- дерево стола: та же принятая фактура, что у столешницы (desk_w8, волокно вдоль U; картинка — 1,9 × 0,81 м)
  const wmap = tex('desk_w8.webp', true), TU = 1.9, TV = 0.81, wk = Q.wood || 1.55;
  const mW = (k, r) => new THREE.MeshStandardMaterial({ map: wmap, color: new THREE.Color(0.8 * k * wk, 0.8 * k * wk, 0.78 * k * wk), roughness: r || 0.52, metalness: 0 });
  const mTop = mW(1.0, 0.42), mRail = mW(0.95), mLeg = mW(0.9), mPan = mW(0.78, 0.6), mBack = [mW(0.74, 0.62), mW(0.8, 0.62), mW(0.7, 0.62)], mDr = mW(0.98, 0.46), mIn = new THREE.MeshStandardMaterial({ color: 0x0b0806, roughness: 1 });
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  // брусок с волокном вдоль оси grain ('x' | 'y' | 'z'); плотность фактуры одна у всех деталей, у каждой свой сдвиг — детали не повторяют друг друга
  const AX = [['z', 'y'], ['z', 'y'], ['x', 'z'], ['x', 'z'], ['x', 'y'], ['x', 'y']];
  const wbox = (w, h, d, grain, m, x, y, z, q = {}) => { const geo = new THREE.BoxGeometry(w, h, d), uv = geo.attributes.uv, ou = rnd(), ov = rnd(), dim = { x: w, y: h, z: d };
    for (let f = 0; f < 6; f++) { const [au, av] = AX[f], sw = grain === av || (grain !== au && dim[av] > dim[au]);
      for (let i = 0; i < 4; i++) { const k = f * 4 + i, u = uv.getX(k) * dim[au], v = uv.getY(k) * dim[av]; uv.setXY(k, ou + (sw ? v : u) / TU, ov + (sw ? u : v) / TV); } }
    const e = put(new THREE.Mesh(geo, m), x, y, z, q.cast); if (q.solid) solids.push(new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(x, y, z), new THREE.Vector3(w, h, d))); return e; };
  const wrod = (r, len, m, x, y, z) => { const geo = new THREE.CylinderGeometry(r, r, len, 14, 1, true), uv = geo.attributes.uv, ou = rnd(), ov = rnd(); for (let i = 0; i < uv.count; i++) uv.setXY(i, ou + uv.getY(i) * len / TU, ov + uv.getX(i) * 2 * Math.PI * r / TV); geo.rotateZ(Math.PI / 2); return put(new THREE.Mesh(geo, m), x, y, z); };
  // ---- пол: старые широкие доски идут от стола к сидящему (фактура NB3 UF-2, 2 × 2 м), рельеф щелей и матовость — из неё же
  const mFloor = new THREE.MeshStandardMaterial({ map: tex('floor_p_a.jpg', true), normalMap: tex('floor_p_n.png'), normalScale: new THREE.Vector2(0.9, 0.9), roughnessMap: tex('floor_p_r.jpg'), roughness: 1, metalness: 0, color: new THREE.Color(0.96, 0.9 * (Q.fg || 1.6), 0.84 * (Q.fb || 2.6)).multiplyScalar(Q.floor || 2.3) });      /* доски пола: менее насыщенные (замечание автора 11.12) — зелёный и синий подняты, общий множитель ниже; насыщенность ближнего пола 0,74 → 0,63, как в EB-2 */
  { const geo = new THREE.PlaneGeometry(6, 4.4).rotateX(-Math.PI / 2), uv = geo.attributes.uv, p = geo.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, (p.getX(i) + 1.08) / 2, (1.62 - (p.getZ(i) + 0.9)) / 2); put(new THREE.Mesh(geo, mFloor), 0, 0, 0.9, false); }
  // ---- стена за столом и плинтус (видны в просвете под задней стенкой и сбоку от стола)
  put(new THREE.Mesh(new THREE.PlaneGeometry(6, 0.72), new THREE.MeshStandardMaterial({ color: 0x4d5249, roughness: 0.93 })), 0, 0.36, WZ, false);
  wbox(6, 0.09, 0.014, 'x', mW(0.6), 0, 0.045, WZ + 0.007, { cast: false });
  // ---- столешница: тело, скруглённая передняя кромка; верх — заслон
  wbox(DW, TT - 0.0015, DD - 0.012, 'x', mTop, 0, T - TT / 2 - 0.00075, -0.006, { solid: true });
  wbox(DW, TT - 0.024, 0.012, 'x', mTop, 0, T - TT / 2, ZF - 0.006); wrod(0.012, DW, mTop, 0, T - 0.012, ZF - 0.012); wrod(0.012, DW, mTop, 0, T - TT + 0.012, ZF - 0.012);
  const slab = put(new THREE.Mesh(new THREE.PlaneGeometry(DW, DD - (o.slabCut || 0.01)).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ colorWrite: false })), 0, T + 0.0004, -(o.slabCut || 0.01) / 2, false);      /* o.slabCut — сколько столешницы у ближней кромки рисует сам набор (кадр стола лёгкой страницы кончается в сантиметре от кромки) */ slab.renderOrder = -1;
  // ---- левая опора: передняя и задняя ножки, между ними боковая стенка и нижняя проножка
  const XL = -0.76, LW = 0.07, LD = 0.06, ZL = 0.4, ZB = -0.41, HB = T - TT;
  for (const z of [ZL, ZB]) { wbox(LW, HB - 0.03, LD, 'y', mLeg, XL, 0.03 + (HB - 0.03) / 2, z, { solid: z > 0 }); wbox(LW - 0.012, 0.03, LD - 0.012, 'x', mW(0.5), XL, 0.015, z); }      /* подпятник ножки — уже самой ножки, в тени */
  wbox(0.02, HB - 0.2, ZL - ZB - LD, 'z', mPan, XL - 0.012, 0.2 + (HB - 0.2) / 2, (ZL + ZB) / 2);
  wbox(0.032, 0.05, ZL - ZB - LD, 'z', mRail, XL - 0.006, 0.175, (ZL + ZB) / 2);
  // ---- правая тумба: стенки, цоколь, три ящика с латунными ручками
  const X0 = 0.62, X1 = 0.93, PZ = 0.43, PB = -0.44, PY = 0.075, PW = X1 - X0, PD = PZ - PB;
  wbox(0.02, HB - 0.03, PD, 'y', mLeg, X0 + 0.01, 0.03 + (HB - 0.03) / 2, (PZ + PB) / 2, { solid: true }); wbox(0.02, HB - 0.03, PD, 'y', mLeg, X1 - 0.01, 0.03 + (HB - 0.03) / 2, (PZ + PB) / 2);
  wbox(PW - 0.03, 0.07, PD - 0.05, 'x', mW(0.6), (X0 + X1) / 2, 0.035, (PZ + PB) / 2 - 0.02); wbox(PW - 0.04, 0.018, PD - 0.02, 'x', mPan, (X0 + X1) / 2, PY, (PZ + PB) / 2);
  put(new THREE.Mesh(new THREE.BoxGeometry(PW - 0.04, HB - PY - 0.01, PD - 0.06), mIn), (X0 + X1) / 2, (HB + PY) / 2, (PZ + PB) / 2 - 0.02);      /* тёмное нутро: в щелях между ящиками — темнота */
  wbox(PW - 0.04, 0.02, 0.02, 'x', mRail, (X0 + X1) / 2, HB - 0.01, PZ - 0.01);
  { const brass = new THREE.MeshStandardMaterial({ map: tex('brass_a.jpg', true, THREE.RepeatWrapping), normalMap: tex('brass_n.png', false, THREE.RepeatWrapping), roughness: 0.42, metalness: 0.9, color: 0xb89a62 });
    const hs = [0.13, 0.19, 0.265], gap = 0.008, dw = PW - 0.04 - 2 * gap; let y = HB - 0.02 - gap;
    for (const h of hs) { const yc = y - h / 2, xc = (X0 + X1) / 2; wbox(dw, h, 0.018, 'x', mDr, xc, yc, PZ - 0.006); wbox(dw - 0.05, h - 0.05, 0.004, 'x', mW(1.05, 0.44), xc, yc, PZ + 0.004);      /* филёнки нет: накладная плоскость с отступом даёт фаску-тень */
      const bar = new THREE.CylinderGeometry(0.0048, 0.0048, 0.1, 12).rotateZ(Math.PI / 2); put(new THREE.Mesh(bar, brass), xc, yc + 0.008, PZ + 0.03);
      for (const s of [-1, 1]) put(new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.005, 0.024, 10).rotateX(Math.PI / 2), brass), xc + s * 0.04, yc + 0.008, PZ + 0.018);
      y -= h + gap; } }
  // ---- царга под столешницей: калёвка, доска, валик по низу
  const AZ = 0.4, AX0 = XL + LW / 2, AX1 = X0, AW = AX1 - AX0, AC = (AX0 + AX1) / 2;
  wbox(DW - 0.06, 0.014, 0.016, 'x', mRail, 0, HB - 0.007, AZ + 0.008, { solid: true });      /* калёвка — в тени свеса */
  wbox(AW, 0.085, 0.022, 'x', mRail, AC, HB - 0.0425, AZ - 0.011, { solid: true }); wrod(0.006, AW, mRail, AC, HB - 0.085, AZ - 0.004);
  wbox(XL - LW / 2 + DW / 2 - 0.03, 0.09, 0.022, 'x', mRail, (XL - LW / 2 - DW / 2 + 0.03) / 2, HB - 0.0425, AZ - 0.011);      /* царга за левой ножкой, под свесом */
  // ---- задняя стенка: пять досок с тонкими щелями, нижняя перекладина; просвет до пола 12 см
  { const bx0 = XL + LW / 2, bx1 = X0, n = 5, bw = (bx1 - bx0) / n; for (let i = 0; i < n; i++) wbox(bw - 0.003, HB - 0.1, 0.016, 'y', mBack[i % 3], bx0 + bw * (i + 0.5), 0.1 + (HB - 0.1) / 2, ZB + 0.012);
    wbox(bx1 - bx0, 0.05, 0.03, 'x', mRail, (bx0 + bx1) / 2, 0.105, ZB + 0.014); }
  // ---- короба
  const boxes = {};
  for (const b of o.boxes || []) { const q = b.build(); q.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); if (b.k) q.scale.setScalar(b.k); q.position.set(...b.at); q.rotation.y = b.ry || 0; g.add(q); boxes[b.id] = q; left += 1; q.userData.ready.then(() => { left -= 1; if (!left) done(); }); }
  // ---- свет. Главный — свет комнаты, входящий под стол спереди-сверху: тень кромки стола ложится на крышки коробов, глубина ниши темнее.
  // Заполняющий «под столом» — очень мягкий, без теней: чтобы задняя стенка и бока читались, как на референсе. Лампа погашена — тот же рисунок, холодный и тёмный.
  const key = new THREE.SpotLight(0xffffff, 1, 0, 0.5, 1, 1.3), fill = new THREE.HemisphereLight(0xffffff, 0x000000, 0.1), soft = new THREE.PointLight(0xffffff, 0, 2.2, 1.3), rim = new THREE.PointLight(0xffffff, 0, 2.6, 1.5), bnc = new THREE.HemisphereLight(0x000000, 0xffffff, 0);      /* bnc — отсвет от пола: светит снизу, на стенки и передние грани, а крышки коробов не трогает */
  key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0006; key.shadow.normalBias = 0.012; key.shadow.camera.near = 0.3; key.shadow.camera.far = 5; key.shadow.radius = Q.sr || 7; key.shadow.blurSamples = 16;      /* мягкий край тени кромки — при VSMShadowMap у страницы */
  soft.position.set(-0.1, 0.52, 0.2); rim.position.set(0.1, 0.8, 1.25); g.add(key, key.target, fill, soft, rim, bnc);
  const setLamp = (on) => { const t = on === true ? 1 : on === false ? 0 : Math.min(1, Math.max(0, +on || 0)), mx = (a, b) => b + (a - b) * t, c = [mx(1.0, 0.62), mx(0.86, 0.74), mx(0.7, 1.0)], k = mx(1, Q.offK || 0.95), kr = mx(1, Q.offR || 1.0);      /* on — да/нет или доля 0…1 (лампа разгорается) */
    key.color.setRGB(...c); key.intensity = (Q.key || 2.7) * k; key.position.set(Q.kx != null ? Q.kx : -0.2, Q.ky || 2.0, Q.kz || 1.12); key.target.position.set(0.02, 0.1, 0.12); key.target.updateMatrixWorld();
    fill.color.setRGB(...c); fill.groundColor.setRGB(c[0] * 0.2, c[1] * 0.18, c[2] * 0.16); fill.intensity = (Q.fill || 0.05) * mx(1, Q.offF || 1.0);
    soft.color.setRGB(...c); soft.intensity = (Q.soft != null ? Q.soft : 0.05) * k; rim.color.setRGB(...c); rim.intensity = (Q.rim || 0.3) * kr; bnc.groundColor.setRGB(...c); bnc.intensity = (Q.bnc != null ? Q.bnc : 0.6) * k; };
  setLamp(true);
  return { group: g, boxes, key, fill, soft, setLamp, ready, slab, solids };
}
