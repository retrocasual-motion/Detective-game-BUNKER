// bankbag.js — пакет банка «Aspen Bank · содержимое сейфовой ячейки» (вид BB-1, выбор автора 15.12.2026): белый непрозрачный
// сейф-пакет с бордовой лентой-пломбой. Внутри — всё, что лежало в ячейке (решение автора 15.12): лист (сложен пополам),
// диктофон Адама, в нём микрокассета (K2, выбор автора 16.12: кассета стоит в диктофоне, отдельного футляра нет).
// Вещь лежит лицом вверх: X — ширина, Z — высота пакета (верх с лентой у −Z), Y — вверх, оборот на y = 0.
//
// Карты — tools/make_maps.py из фотографий NB3 (лицо, оборот, записи рукой, след под лентой): bankbag.json одним файлом.
// Форма — «подушка»: сварные края плоские, под лентой плёнка склеена, ниже — карман с воздухом и листом, в нём один бугор — диктофон.
// Силуэт — геометрией по контуру пакета с фото (bankbag_outline.js, пишет make_maps.py): прозрачности нет, край сглаживает сам экран,
// и вещь в руках ложится на кадр комнаты без каймы. Охват вещи известен сразу, до загрузки карт.
// opts: pack — уже загруженный bankbag.json; url — его адрес (иначе файл рядом с модулем); anisotropy; onChange;
//       tint (1) — множитель цвета плёнки: под настольной лампой белый пакет ставят чуть темнее; relief (0.45) — сила рельефа складок;
//       open — пакет собирается для вскрытия (A2, выбор автора 15.12): лицо режется по краям ленты, лента — отдельной сеткой, под ней плёнка со следом «ВСКРЫТО».
// userData: ready (Promise), dims { w, h, t } — ширина, высота, толщина, м; parts; dispose. Набор карт один (loadMapSet нет — страница комнаты не ищет «подробные» карты).
//   С opts.open — вскрытие (вид хода здесь, время и жест — у страницы и у игры):
//     setOpen(k), k = 0…1 — весь ход одним числом: лента отходит слева направо (0…0,42), переваливается через правый край клеем вверх и уходит
//       на оборот пакета, где прилипает (0,42…0,74), горловина приоткрывается (0,68…0,86), пакет опадает — вещи вынуты (0,82…1);
//     openK() — текущее k; thickness() — толщина пакета сейчас, м (у вскрытого пустого — около 5 мм);
//     open.set({ tear, free, mouth, empty }) — те же части хода по отдельности (числа 0…1), для проб.
import { OUTLINE as O } from './bankbag_outline.js';
export function buildBankBag(THREE, o = {}) {
  const g = new THREE.Group(); let done; const ready = new Promise((r) => { done = r; });
  const IW = O.img_w, IH = O.img_h, STRIP = O.strip_bottom;                  // прямоугольник карты, м; низ ленты от верха пакета
  const SEAM = 0.009, FLAT = 0.0003, GLUE = 0.0008, AIR = 0.0135;             // боковой шов; толщина плёнок, склейки под лентой, кармана
  const [TS0, TS1] = O.tape || [0.042, 0.0829];                                // верх и низ ленты от верха пакета, м (пишет make_maps.py)
  const IN = [{ u: 0.4, zt: 0.2, hw: 0.04, hd: 0.016, h: 0.0095, soft: 0.085, p: 1.15 },      // диктофон 110 × 60 × 22,5 мм, лежит поперёк посередине; пакет толстый весь (правка автора 15.12: «не такой облегающей… вся форма толще») — плёнка идёт от вещи к швам одним пологим скатом, вещь только угадывается: место — доля ширины и метры от верха
  ];
  const sm = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
  const at = (a, t) => { const f = Math.max(0, Math.min(1, t)) * (a.length - 1), i = Math.min(a.length - 2, Math.floor(f)); return a[i] + (a[i + 1] - a[i]) * (f - i); };
  const OPEN = !!o.open, S = { tear: 0, free: 0, mouth: 0, empty: 0 };
  // точка пакета: u — поперёк (0 — левый край), v — вдоль (0 — верх). Края — по контуру с фото; высота лица — по расстоянию до краёв
  const pt = (u, v) => {
    const xl = at(O.l, v), xr = at(O.r, v), zt = at(O.t, u), zb = at(O.b, u), w = xr - xl, h = zb - zt, x = xl + u * w, z = zt + v * h;
    const ex = Math.min(u, 1 - u) * w, top = v * h, eb = (1 - v) * h;
    const side = sm((ex - SEAM) / 0.062), low = sm((eb - 0.007) / 0.066), up = sm((top - STRIP + 0.012) / 0.07), glue = sm((top - 0.04) / 0.008) * sm((ex - SEAM * 0.5) / 0.01);
    let bump = 0; for (const c of IN) { const dx = Math.max(0, Math.abs((u - c.u) * w) - c.hw), dz = Math.max(0, Math.abs(top - c.zt) - c.hd); bump = Math.max(bump, c.h * Math.pow(sm(1 - Math.hypot(dx, dz) / c.soft), c.p)); }      /* плёнка натянута на вещь шатром: углы скруглены, склон пологий */
    bump *= side * low * up * (1 - S.empty);
    let y = FLAT + (GLUE - FLAT) * glue + AIR * (1 - 0.8 * S.empty) * Math.pow(side * low * up, 0.8) + bump;
    if (S.mouth > 0 && top >= TS0 - 1e-6) y += S.mouth * (1 - 0.55 * S.empty) * 0.02 * Math.pow(Math.sin(Math.PI * u), 0.6) * Math.exp(-(top - TS0) / 0.05);      /* край плёнки у горловины приподнят аркой, к швам сходит на нет */
    return [x, y, z];
  };
  const NX = 96, NZ = 128, H0 = O.h;
  // лицо и оборот: без вскрытия — одной сеткой; со вскрытием лицо — тремя полосами (над лентой, под лентой, ниже), у каждой свои вершины
  const bounds = OPEN ? [0, TS0 / H0, TS1 / H0, 1] : [0, 1];
  const grid = (va, vb, face, dy = 0) => {
    const nz = Math.max(2, Math.round(NZ * (vb - va))), n = (NX + 1) * (nz + 1), pos = new Float32Array(n * 3), uv = new Float32Array(n * 2), idx = [];
    for (let j = 0; j < nz; j += 1) for (let i = 0; i < NX; i += 1) { const a = j * (NX + 1) + i, b = a + 1, c = a + NX + 1, d = c + 1; if (face) idx.push(a, c, b, b, c, d); else idx.push(a, b, c, b, d, c); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(idx);
    // оборот: смотрит вниз. Снимок оборота сделан с пакета, перевёрнутого через боковой край: левый край снимка — правый край лица (u зеркален)
    const G = { geo, pos, alt: null }; G.fill = () => { let k = 0, q = 0, top = 0;
      for (let j = 0; j <= nz; j += 1) for (let i = 0; i <= NX; i += 1) { const [x, y, z] = pt(i / NX, va + (vb - va) * j / nz), s = x / IW + 0.5, t = 0.5 - z / IH; pos[k++] = x; pos[k++] = face ? y + dy : 0; pos[k++] = z; uv[q++] = face ? s : 1 - s; uv[q++] = t; top = Math.max(top, y); }
      geo.attributes.position.needsUpdate = true; geo.attributes.uv.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere(); if (G.alt) { G.alt.computeVertexNormals(); G.alt.computeBoundingSphere(); } return top; };
    return G;
  };
  // изнанка — второй сеткой на тех же вершинах с обратным обходом, а не двусторонним материалом: страница комнаты рисует силуэт вещи в руках
  // одним материалом с лицевой стороны, и двусторонняя лента в нём пропадала (сквозь неё был виден стол)
  const rev = (G) => { const q = new THREE.BufferGeometry(), ix = G.geo.index.array, r = new Array(ix.length); for (let i = 0; i < ix.length; i += 3) { r[i] = ix[i]; r[i + 1] = ix[i + 2]; r[i + 2] = ix[i + 1]; }
    q.setAttribute('position', G.geo.attributes.position); q.setAttribute('uv', G.geo.attributes.uv); q.setIndex(r); q.computeVertexNormals(); q.computeBoundingSphere(); G.alt = q; return { geo: q }; };
  const tint = new THREE.Color().setScalar(o.tint == null ? 1 : o.tint), mf = new THREE.MeshStandardMaterial({ color: tint, roughness: 0.5, metalness: 0 }), mb = new THREE.MeshStandardMaterial({ color: tint, roughness: 0.52, metalness: 0 });
  const mv = OPEN ? mf.clone() : null;                                                                       // плёнка под лентой: след клея со словом «ВСКРЫТО»
  const mt = OPEN ? mf.clone() : null, mtb = OPEN ? new THREE.MeshStandardMaterial({ color: tint.clone().multiplyScalar(0.78), roughness: 0.6, metalness: 0 }) : null;      // лента: лицо и клеевая сторона
  const mesh = (G, m, nm) => { const q = new THREE.Mesh(G.geo, m); q.castShadow = q.receiveShadow = true; q.name = nm; g.add(q); return q; };
  const F = []; let tMax = 0, tape = null, rib0 = null, front = null;
  for (let k = 0; k + 1 < bounds.length; k += 1) { const G = grid(bounds[k], bounds[k + 1], true); tMax = Math.max(tMax, G.fill()); F.push(G); front = mesh(G, OPEN && k === 1 ? mv : mf, 'bankbag-front' + (k || '')); }
  const Gb = grid(0, 1, false); Gb.fill(); const back = mesh(Gb, mb, 'bankbag-back');
  if (OPEN) { tape = grid(bounds[1], bounds[2], true, 0.00025); tape.fill(); tape.m = [mesh(tape, mt, 'bankbag-tape'), mesh(rev(tape), mtb, 'bankbag-tape-glue')]; mesh(rev(Gb), mb, 'bankbag-back-in');      /* в горловину видна изнанка оборота */ rib0 = tape.pos.slice(); }
  // лента отходит слева направо: оторванная часть загибается назад и тянется за рукой вправо; затем вся лента переваливается через правый край
  // (лицом вниз, клеем вверх), уходит под пакет и прилипает к обороту — лицом наружу. Отдельной вещи на столе не остаётся.
  const RR = 0.013, AA = 2.5;
  const peel = () => {
    const p = tape.pos, n = p.length / 3, row = (NX + 1) * 3; let xa = 1e9, xb = -1e9; for (let i = 0; i < n; i += 1) { xa = Math.min(xa, rib0[i * 3]); xb = Math.max(xb, rib0[i * 3]); }
    const k1 = sm(S.free / 0.45), k2 = sm((S.free - 0.45) / 0.55), dn = sm((S.free - 0.27) / 0.18), A = AA + (Math.PI - AA) * k1, R = RR * (1 - k1) + 0.0004, xf = xa - 0.002 + S.tear * (xb - xa + 0.004), cA = Math.cos(A), sA = Math.sin(A), sl = k2 * (xb - xa + 0.004), fit = sm((k2 - 0.8) / 0.2);      /* fit — у оборота концы ленты не выступают за край пакета */
    for (let i = 0; i < n; i += 1) { let x = rib0[i * 3], y = rib0[i * 3 + 1]; const s = xf - x;
      if (s > 0) { const a = Math.min(s / R, A), rest = s - R * a; x = xf - R * Math.sin(a) - rest * cA; y += R * (1 - Math.cos(a)) + rest * sA; }
      x -= sl; if (fit > 0) { const r0 = Math.floor(i * 3 / row) * row, lo = rib0[r0] + 0.0012, hi = rib0[r0 + row - 3] - 0.0012; x += (Math.max(lo, Math.min(hi, x)) - x) * fit; }
      p[i * 3] = x; p[i * 3 + 1] = y - dn * (rib0[i * 3 + 1] + 2 * R + 0.0003); p[i * 3 + 2] = rib0[i * 3 + 2]; }
    tape.geo.attributes.position.needsUpdate = true; for (const q of [tape.geo, tape.alt]) { q.computeVertexNormals(); q.computeBoundingSphere(); }
  };
  // sealAt(raycaster) — указатель на ленте-пломбе (первое, что встречает луч): в игре вскрывают щелчком по самой ленте, не кнопкой; sealPoint — её середина (для проверок)
  Object.assign(g.userData, { ready, dims: { w: O.w, h: O.h, t: tMax }, parts: { front, back, tape: tape ? tape.m[0] : null },
    sealAt: (rc) => { if (!tape) return false; const h = rc.intersectObject(g, true)[0]; return !!h && tape.m.includes(h.object); },
    sealPoint: () => { if (!tape) return null; tape.geo.computeBoundingBox(); return tape.geo.boundingBox.getCenter(new THREE.Vector3()); },
    dispose: () => g.traverse((q) => { if (q.isMesh) { q.geometry.dispose(); for (const k of ['map', 'normalMap', 'roughnessMap']) if (q.material[k]) q.material[k].dispose(); q.material.dispose(); } }) });
  if (OPEN) { let K = 0, tNow = tMax; const seg = (k, a, b) => Math.max(0, Math.min(1, (k - a) / (b - a)));
    const set = (s) => { const b = S.mouth, c = S.empty; Object.assign(S, s); for (const k of Object.keys(S)) S[k] = Math.max(0, Math.min(1, +S[k] || 0));
      if (S.mouth !== b || S.empty !== c) { tNow = 0; for (const G of F) tNow = Math.max(tNow, G.fill()); } peel(); if (o.onChange) o.onChange(); };
    Object.assign(g.userData, { open: { set, state: S }, openK: () => K, thickness: () => tNow,
      setOpen: (k) => { K = Math.max(0, Math.min(1, +k || 0)); set({ tear: sm(seg(K, 0, 0.42)), free: seg(K, 0.42, 0.74), mouth: sm(seg(K, 0.68, 0.86)), empty: sm(seg(K, 0.82, 1)) }); } }); }
  const init = (P) => {
    const M = P.meta || {}; if (M.img_w_m && (Math.abs(M.img_w_m - IW) > 0.0002 || Math.abs(M.img_h_m - IH) > 0.0002)) console.warn('пакет банка: карты и контур собраны в разное время', M.img_w_m, M.img_h_m);
    const rl = o.relief == null ? 0.45 : o.relief; const L = new THREE.TextureLoader(); let left = 1; const fin = () => { left -= 1; if (o.onChange) o.onChange(); if (!left) done(); };
    const tex = (n, srgb) => { left += 1; const t = L.load(P[n], fin, undefined, fin); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = o.anisotropy || 16; return t; };
    const fa = tex('front_a', true), fn = tex('front_n'), fr = tex('front_r');
    for (const m of [mf, mv, mt]) if (m) { m.map = fa; m.normalMap = fn; m.normalScale = new THREE.Vector2(rl, rl); m.roughnessMap = fr; m.roughness = 1; m.needsUpdate = true; }
    if (OPEN) {                                                                                              // карты полосы под лентой лежат на той же развёртке: у текстуры свой сдвиг и масштаб по высоте
      const z0 = at(O.t, 0.5), tT = 0.5 - (z0 + TS0) / IH, tB = 0.5 - (z0 + TS1) / IH, band = (t) => { t.repeat.set(1, 1 / (tT - tB)); t.offset.set(0, -tB / (tT - tB)); return t; };
      if (P.void_a) mv.map = band(tex('void_a', true)); if (P.tape_b) mtb.map = band(tex('tape_b', true)); else mtb.color.setRGB(0.42 * tint.r, 0.16 * tint.g, 0.21 * tint.b); mv.needsUpdate = mtb.needsUpdate = true; }
    mb.map = tex('back_a', true); mb.normalMap = tex('back_n'); mb.normalScale = new THREE.Vector2(rl, rl); mb.needsUpdate = true;
    fin();
  };
  if (o.pack) init(o.pack); else fetch(o.url || new URL('./bankbag.json', import.meta.url).href).then((r) => r.json()).then(init).catch((e) => { console.warn('пакет банка: карты не загрузились', e); done(); });
  return g;
}
