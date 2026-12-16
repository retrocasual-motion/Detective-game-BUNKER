// envelope7.js — конверт «Прил. 7 · Сервер VL-31» (вид E5, выбор автора 16.12.2026): крафт 229 × 155 мм, заклеен; на лице — надпись маркером
// и наклейка бюро Ф. ВД-1 (строки от руки, подпись Коннора); на обороте — клапан под короткой красной лентой бюро (без росчерка: правка автора 16.12).
// Внутри — диск в бумажном кармане: бумага над ним чуть приподнята. Канон — файл игрока 52, 01 §11 п. 16 (A-272).
// Вещь лежит лицом вверх: X — ширина, Z — высота конверта (верх с клапаном у −Z), Y — вверх; оборот смотрит вниз.
//
// Бумага, надпись маркером и лента — с самого наброска E5 (стороны пересняты крупнее, tools/make_maps.py); наклейка — отдельная деталь.
// Карты — envelope7.json одним файлом. Размеры известны сразу, до загрузки карт.
// opts: pack — уже загруженный envelope7.json; url — его адрес (иначе файл рядом с модулем); anisotropy; onChange;
//       tint (1) — множитель цвета бумаги; relief (0.5) — сила рельефа волокон и заломов;
//       bounce (0.2) — сила отражённого света на изнанке клапана, пока он откидывается;
//       flapMax (2.9) — на сколько радиан откидывается клапан; на столе — π: клапан ложится в плоскость оборота и не уходит под столешницу.
// userData: ready (Promise), dims { w, h, t } — ширина, высота, толщина, м; parts; dispose;
//   setOpen(k), k = 0…1 — вскрытие одним числом (жест и время — у страницы и у игры): лента рвётся по краю клапана (её верх уходит с клапаном), клапан откидывается
//     вверх (0…0,72), диск вынут — бумага опадает (0,72…1); openK(); thickness() — толщина сейчас, м;
//   open.set({ flap, empty }) — те же части хода по отдельности (числа 0…1), для проб.
export function buildEnvelope7(THREE, o = {}) {
  const g = new THREE.Group(); let done; const ready = new Promise((r) => { done = r; });
  const W = 0.229, H = 0.155, FD = 0.0401, FMAP = 0.0403, UND = 0.0483;    // конверт; клапан (на фото E5 — 40,3 мм); заплата под клапаном
  const YB = 0.0006, EDGE = 0.0005, AIR = 0.0007, DISC = 0.0012;           // оборот над столом (под ним клапан и лента); кромка; воздух; подъём над диском
  const CU = 0.482, CV = 0.472, DR = 0.056, SOFT = 0.012;                  // центр диска на лице (доли ширины и высоты) и его радиус, м — по кругу на фото E5
  const sm = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
  const S = { flap: 0, empty: 0 };
  // высота лица над оборотом: у кромок бумага сжата, в середине воздух, над диском — пологий подъём
  const top = (u, v) => {
    const ex = Math.min(u, 1 - u) * W, ez = Math.min(v, 1 - v) * H, e = Math.min(ex, ez), r = Math.hypot((u - CU) * W, (v - CV) * H);
    return YB + EDGE + (AIR * sm(e / 0.012) + DISC * sm(1 - Math.max(0, r - DR) / SOFT) * sm(e / 0.006)) * (1 - 0.85 * S.empty);
  };
  const NX = 96, NZ = 64;
  const mkGeo = (n, idx) => { const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); q.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2)); q.setIndex(idx); return q; };
  const quads = (nx, nz, up) => { const ix = []; for (let j = 0; j < nz; j += 1) for (let i = 0; i < nx; i += 1) { const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1; if (up) ix.push(a, c, b, b, c, d); else ix.push(a, b, c, b, d, c); } return ix; };
  // лицо
  const gf = mkGeo((NX + 1) * (NZ + 1), quads(NX, NZ, true));
  const fillFront = () => { const p = gf.attributes.position.array, t = gf.attributes.uv.array; let k = 0, q = 0, m = 0;
    for (let j = 0; j <= NZ; j += 1) for (let i = 0; i <= NX; i += 1) { const u = i / NX, v = j / NZ, y = top(u, v); p[k++] = (u - 0.5) * W; p[k++] = y; p[k++] = (v - 0.5) * H; t[q++] = u; t[q++] = 1 - v; m = Math.max(m, y); }
    gf.attributes.position.needsUpdate = true; gf.attributes.uv.needsUpdate = true; gf.computeVertexNormals(); gf.computeBoundingSphere(); return m; };
  let tNow = fillFront(); const tMax = tNow;
  // оборот: плоский, смотрит вниз; снимок оборота сделан с конверта, перевёрнутого через боковой край (u зеркален)
  const gb = mkGeo(4, [0, 1, 2, 1, 3, 2]); gb.attributes.position.array.set([-W / 2, YB, -H / 2, W / 2, YB, -H / 2, -W / 2, YB, H / 2, W / 2, YB, H / 2]); gb.attributes.uv.array.set([1, 1, 0, 1, 1, 0, 0, 0]); gb.computeVertexNormals();
  // кромка: узкая полоса бумаги по периметру между лицом и оборотом
  const rim = []; for (let i = 0; i <= 24; i += 1) rim.push([i / 24, 0]); for (let i = 1; i <= 16; i += 1) rim.push([1, i / 16]); for (let i = 1; i <= 24; i += 1) rim.push([1 - i / 24, 1]); for (let i = 1; i <= 16; i += 1) rim.push([0, 1 - i / 16]);
  const ge = mkGeo(rim.length * 2, (() => { const ix = []; for (let i = 0; i + 1 < rim.length; i += 1) { const a = i * 2, b = a + 1, c = a + 2, d = a + 3; ix.push(a, c, b, b, c, d); } return ix; })());
  { const p = ge.attributes.position.array, t = ge.attributes.uv.array; rim.forEach(([u, v], i) => { const x = (u - 0.5) * W, z = (v - 0.5) * H; p.set([x, YB + EDGE, z, x, YB, z], i * 6); t.set([u, 1 - v, u, 1 - v], i * 4); }); ge.computeVertexNormals(); }
  const tint = new THREE.Color().setScalar(o.tint == null ? 1 : o.tint);
  const kraft = () => new THREE.MeshStandardMaterial({ color: tint, roughness: 0.93, metalness: 0 });
  const mf = kraft(), mb = kraft(), mfo = kraft(), mfi = kraft(), mu = kraft(), mr = kraft(); mr.side = THREE.DoubleSide;
  const ml = new THREE.MeshStandardMaterial({ color: tint, roughness: 0.62, metalness: 0, alphaTest: 0.5, side: THREE.DoubleSide });       // наклейка: гладкая бумага
  const mesh = (geo, m, nm, par = g) => { const q = new THREE.Mesh(geo, m); q.castShadow = q.receiveShadow = true; q.name = nm; par.add(q); return q; };
  const front = mesh(gf, mf, 'env7-front'), back = mesh(gb, mb, 'env7-back'); mesh(ge, mr, 'env7-rim');
  // клапан: трапеция со скруглёнными нижними углами (форма — по фото оборота), висит на сгибе у верхнего края; снаружи — фото оборота, изнутри — след клея
  const pivot = new THREE.Group(); pivot.position.set(0, YB - 0.00015, -H / 2); pivot.name = 'env7-flap'; g.add(pivot);
  const IN0 = 0.0008, IN1 = 0.0094, RC = 0.0058, NU = 48, ND = 24;             // скос боков и скругление углов — по фото E5
  const hw = (d) => { const s0 = FD - RC; if (d <= s0) return W / 2 - IN0 - (IN1 - IN0) * d / s0; const q = d - s0; return W / 2 - IN1 - RC + Math.sqrt(Math.max(0, RC * RC - q * q)); };
  const dAt = (j) => { const f = j / ND; return FD * (f < 0.6 ? f / 0.6 * 0.8 : 0.8 + 0.2 * Math.sin((f - 0.6) / 0.4 * Math.PI / 2)); };          // у скруглённого края ряды чаще
  const flapGeo = (inner) => { const q = mkGeo((NU + 1) * (ND + 1), quads(NU, ND, inner)), p = q.attributes.position.array, t = q.attributes.uv.array; let k = 0, n = 0;
    for (let j = 0; j <= ND; j += 1) for (let i = 0; i <= NU; i += 1) { const d = dAt(j), x = (i / NU * 2 - 1) * hw(d); p[k++] = x; p[k++] = inner ? 0.00006 : 0; p[k++] = d; t[n++] = 0.5 - x / W; t[n++] = inner ? d / FD : 1 - d / FMAP; }
    q.computeVertexNormals(); q.computeBoundingSphere(); return q; };
  const flapOut = mesh(flapGeo(false), mfo, 'env7-flap-out', pivot); mesh(flapGeo(true), mfi, 'env7-flap-in', pivot);
  // заплата под клапаном: бумага со следом клея (с раскрытого конверта); видна только после вскрытия — пока клапан закрыт, под ним фото E5 как есть
  const gu = mkGeo(4, [0, 1, 2, 1, 3, 2]); gu.attributes.position.array.set([-W / 2, YB - 0.00005, -H / 2, W / 2, YB - 0.00005, -H / 2, -W / 2, YB - 0.00005, -H / 2 + UND, W / 2, YB - 0.00005, -H / 2 + UND]); gu.attributes.uv.array.set([1, 1, 0, 1, 1, 0, 0, 0]); gu.computeVertexNormals();
  const under = mesh(gu, mu, 'env7-under'); under.visible = false; under.castShadow = false;
  // наклейка на лице: гладкая бумага, лежит по бумаге конверта, один угол чуть отошёл
  const NLX = 26, NLZ = 16, gl = mkGeo((NLX + 1) * (NLZ + 1), quads(NLX, NLZ, true)); let LB = [0.1417, 0.0965, 0.076, 0.0485];
  const fillLabel = () => { const p = gl.attributes.position.array, t = gl.attributes.uv.array, [lx, lz, lw, lh] = LB; let k = 0, n = 0;
    for (let j = 0; j <= NLZ; j += 1) for (let i = 0; i <= NLX; i += 1) { const a = i / NLX, b = j / NLZ, u = (lx + a * lw) / W, v = (lz + b * lh) / H, c = Math.hypot(a * lw, (1 - b) * lh);
      p[k++] = (u - 0.5) * W; p[k++] = top(u, v) + 0.00012 + 0.0016 * Math.pow(sm(1 - c / 0.013), 2); p[k++] = (v - 0.5) * H; t[n++] = a; t[n++] = 1 - b; }                 // отошёл левый нижний угол
    gl.attributes.position.needsUpdate = true; gl.attributes.uv.needsUpdate = true; gl.computeVertexNormals(); gl.computeBoundingSphere(); };
  fillLabel(); const label = mesh(gl, ml, 'env7-label');
  // лента бюро — на фото оборота: x 102,7…124,7 мм, y 5,1…113,2 мм от верхнего края (make_maps.py). sealAt(raycaster) — указатель на ленте (луч первым встречает оборот
  // или клапан снаружи, точка — в полосе ленты, запас 2 мм): в игре вскрывают щелчком по самой ленте, не кнопкой; sealPoint — середина ленты на теле
  const SEAL = [-0.0128, 0.0128, -H / 2 + 0.0031, -H / 2 + 0.1152], sV = new THREE.Vector3();
  g.userData.sealAt = (rc) => { const h = rc.intersectObject(g, true)[0]; if (!h || !['env7-back', 'env7-flap-out'].includes(h.object.name)) return false; g.worldToLocal(sV.copy(h.point)); return sV.x > SEAL[0] && sV.x < SEAL[1] && sV.z > SEAL[2] && sV.z < SEAL[3]; };
  g.userData.sealPoint = () => new THREE.Vector3(0, 0, 0.012);
  const FA = o.flapMax == null ? 2.9 : o.flapMax, apply = () => { pivot.rotation.x = S.flap * FA; mfi.emissiveIntensity = (o.bounce == null ? 0.2 : o.bounce) * Math.max(0, Math.sin(S.flap * FA)); under.visible = S.flap > 0.015; tNow = fillFront(); fillLabel(); if (o.onChange) o.onChange(); };
  let K = 0; const seg = (k, a, b) => Math.max(0, Math.min(1, (k - a) / (b - a)));
  const set = (s) => { Object.assign(S, s); for (const k of Object.keys(S)) S[k] = Math.max(0, Math.min(1, +S[k] || 0)); apply(); };
  Object.assign(g.userData, { ready, dims: { w: W, h: H, t: tMax }, parts: { front, back, flap: pivot, flapOut, label, under },
    open: { set, state: S }, openK: () => K, thickness: () => tNow, setOpen: (k) => { K = Math.max(0, Math.min(1, +k || 0)); set({ flap: sm(seg(K, 0, 0.72)), empty: sm(seg(K, 0.72, 1)) }); },
    dispose: () => g.traverse((q) => { if (q.isMesh) { q.geometry.dispose(); for (const k of ['map', 'normalMap', 'roughnessMap']) if (q.material[k]) q.material[k].dispose(); q.material.dispose(); } }) });
  const init = (P) => {
    const M = P.meta || {}; if (M.w_m && (Math.abs(M.w_m - W) > 0.0002 || Math.abs(M.h_m - H) > 0.0002)) console.warn('конверт: карты и модель собраны под разный размер', M.w_m, M.h_m);
    const rl = o.relief == null ? 0.5 : o.relief, L = new THREE.TextureLoader(); let left = 1; const fin = () => { left -= 1; if (o.onChange) o.onChange(); if (!left) done(); };
    const tex = (n, srgb) => { left += 1; const t = L.load(P[n], fin, undefined, fin); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = o.anisotropy || 16; return t; };
    const nrm = (m, t) => { m.normalMap = t; m.normalScale = new THREE.Vector2(rl, rl); };
    mf.map = mr.map = tex('front_a', true); nrm(mf, tex('front_n')); mb.map = tex('back_a', true); nrm(mb, tex('back_n'));
    const top_ = (n) => { const t = tex(n); t.repeat.set(1, FMAP / H); t.offset.set(0, 1 - FMAP / H); return t; };                              // клапан берёт верх карт оборота
    mfo.map = tex('flap_out_a', true); nrm(mfo, top_('back_n'));
    mb.roughnessMap = tex('back_r'); mfo.roughnessMap = top_('back_r'); mb.roughness = mfo.roughness = 1;                                    // лента на фото глаже крафта
    mu.map = tex('under_a', true);
    mfi.map = tex('flap_in_a', true); mfi.emissiveMap = mfi.map; mfi.emissive.copy(mfi.color); ml.map = tex('label_a', true);      // изнанка клапана на ходу смотрит вниз, на тело конверта: её подсвечивает отражённый от бумаги свет (bounce), иначе полоса на полпути чёрная
    for (const m of [mf, mb, mfo, mfi, mu, mr, ml]) m.needsUpdate = true;
    if (M.label_mm) { LB = M.label_mm.map((v) => v * 0.001); fillLabel(); }
    fin();
  };
  if (o.pack) init(o.pack); else fetch(o.url || new URL('./envelope7.json', import.meta.url).href).then((r) => r.json()).then(init).catch((e) => { console.warn('конверт: карты не загрузились', e); done(); });
  return g;
}
