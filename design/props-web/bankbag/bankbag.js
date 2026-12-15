// bankbag.js — пакет банка «Aspen Bank · содержимое сейфовой ячейки» (вид BB-1, выбор автора 15.12.2026): белый непрозрачный
// сейф-пакет с бордовой полосой вскрытия. Внутри — всё, что лежало в ячейке (решение автора 15.12): лист (сложен пополам),
// диктофон Адама и микрокассета в футляре.
// Вещь лежит лицом вверх: X — ширина, Z — высота пакета (верх с полосой у −Z), Y — вверх, оборот на y = 0.
//
// Карты — tools/make_maps.py из фотографий NB3 (лицо, оборот, записи рукой): bankbag.json одним файлом.
// Форма — «подушка»: сварные края плоские, под полосой плёнка склеена, ниже — карман с воздухом и листом, в нём два бугра: диктофон и футляр кассеты.
// Силуэт — геометрией по контуру пакета с фото (bankbag_outline.js, пишет make_maps.py): прозрачности нет, край сглаживает сам экран,
// и вещь в руках ложится на кадр комнаты без каймы. Охват вещи известен сразу, до загрузки карт.
// opts: pack — уже загруженный bankbag.json; url — его адрес (иначе файл рядом с модулем); anisotropy; onChange;
//       tint (1) — множитель цвета плёнки: под настольной лампой белый пакет ставят чуть темнее; relief (0.45) — сила рельефа складок;
//       open — пакет собирается для вскрытия (пробы 15.12, вид вскрытия автором ещё не выбран):
//         'top'  — верх отрывается по пунктиру от насечки к насечке (корешок уходит лентой), 'tape' — срывается бордовая лента, под ней след «ВСКРЫТО».
// userData: ready (Promise), dims { w, h, t } — ширина, высота, толщина, м; parts; dispose. Набор карт один (loadMapSet нет — страница комнаты не ищет «подробные» карты).
//   open (если задан opts.open): { variant, set({ tear, free, mouth, empty }) } — все числа 0…1:
//     tear — отрыв прошёл слева направо на эту долю; free — оторванная лента распрямляется и ложится справа от пакета;
//     mouth — горловина раскрыта (край лицевой плёнки приподнят); empty — содержимое вынуто, пакет опал.
import { OUTLINE as O } from './bankbag_outline.js';
export function buildBankBag(THREE, o = {}) {
  const g = new THREE.Group(); let done; const ready = new Promise((r) => { done = r; });
  const IW = O.img_w, IH = O.img_h, STRIP = O.strip_bottom;                  // прямоугольник карты, м; низ полосы вскрытия от верха пакета
  const SEAM = 0.009, FLAT = 0.0003, GLUE = 0.0008, AIR = 0.0135;             // боковой шов; толщина плёнок, склейки под полосой, кармана
  const PERF = 0.0318, TS0 = 0.0394, TS1 = 0.0808;                            // от верха пакета, м: пунктир с насечками; верх и низ бордовой ленты (замер по карте лица)
  const IN = [{ u: 0.4, zt: 0.2, hw: 0.04, hd: 0.016, h: 0.0095, soft: 0.085, p: 1.15 },      // диктофон 110 × 60 × 22,5 мм, лежит поперёк посередине; пакет толстый весь (правка автора 15.12: «не такой облегающей… вся форма толще») — плёнка идёт от вещи к швам одним пологим скатом, вещь только угадывается: место — доля ширины и метры от верха
    { u: 0.8, zt: 0.215, hw: 0.02, hd: 0.012, h: 0.003, soft: 0.05, p: 1.2 }];              // футляр микрокассеты 55 × 39 × 12 мм
  const sm = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
  const at = (a, t) => { const f = Math.max(0, Math.min(1, t)) * (a.length - 1), i = Math.min(a.length - 2, Math.floor(f)); return a[i] + (a[i + 1] - a[i]) * (f - i); };
  const variant = o.open === 'top' || o.open === 'tape' ? o.open : '', CUT = variant === 'top' ? PERF : TS0, S = { tear: 0, free: 0, mouth: 0, empty: 0 };
  // точка пакета: u — поперёк (0 — левый край), v — вдоль (0 — верх). Края — по контуру с фото; высота лица — по расстоянию до краёв
  const pt = (u, v) => {
    const xl = at(O.l, v), xr = at(O.r, v), zt = at(O.t, u), zb = at(O.b, u), w = xr - xl, h = zb - zt, x = xl + u * w, z = zt + v * h;
    const ex = Math.min(u, 1 - u) * w, top = v * h, eb = (1 - v) * h;
    const side = sm((ex - SEAM) / 0.062), low = sm((eb - 0.007) / 0.066), up = sm((top - STRIP + 0.012) / 0.07), glue = sm((top - 0.04) / 0.008) * sm((ex - SEAM * 0.5) / 0.01);
    let bump = 0; for (const c of IN) { const dx = Math.max(0, Math.abs((u - c.u) * w) - c.hw), dz = Math.max(0, Math.abs(top - c.zt) - c.hd); bump = Math.max(bump, c.h * Math.pow(sm(1 - Math.hypot(dx, dz) / c.soft), c.p)); }      /* плёнка натянута на вещь шатром: углы скруглены, склон пологий */
    bump *= side * low * up * (1 - S.empty);
    let y = FLAT + (GLUE - FLAT) * glue + AIR * (1 - 0.8 * S.empty) * Math.pow(side * low * up, 0.8) + bump;
    if (variant && S.mouth > 0 && top >= CUT - 1e-6) y += S.mouth * (1 - 0.45 * S.empty) * 0.02 * Math.pow(Math.sin(Math.PI * u), 0.6) * Math.exp(-(top - CUT) / 0.05);      /* край плёнки у горловины приподнят аркой, к швам сходит на нет */
    return [x, y, z];
  };
  const NX = 96, NZ = 128, H0 = O.h;
  // лицо и оборот — полосами между линиями отрыва: у каждой полосы свои вершины (край горловины и оторванная лента двигаются отдельно)
  const cuts = variant === 'top' ? [PERF / H0] : variant === 'tape' ? [TS0 / H0, TS1 / H0] : [], bounds = [0, ...cuts, 1];
  const grid = (va, vb, face, dy = 0) => {
    const nz = Math.max(2, Math.round(NZ * (vb - va))), n = (NX + 1) * (nz + 1), pos = new Float32Array(n * 3), uv = new Float32Array(n * 2), idx = [];
    for (let j = 0; j < nz; j += 1) for (let i = 0; i < NX; i += 1) { const a = j * (NX + 1) + i, b = a + 1, c = a + NX + 1, d = c + 1; if (face) idx.push(a, c, b, b, c, d); else idx.push(a, b, c, b, d, c); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(idx);
    const fill = () => { let k = 0, q = 0, top = 0;
      for (let j = 0; j <= nz; j += 1) for (let i = 0; i <= NX; i += 1) { const [x, y, z] = pt(i / NX, va + (vb - va) * j / nz), s = x / IW + 0.5, t = 0.5 - z / IH; pos[k++] = x; pos[k++] = face ? y + dy : 0; pos[k++] = z; uv[q++] = face ? s : 1 - s; uv[q++] = t; top = Math.max(top, y); }
      geo.attributes.position.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere(); return top; };
    return { geo, fill, pos, nz, va, vb };
  };
  const tint = new THREE.Color().setScalar(o.tint == null ? 1 : o.tint), mf = new THREE.MeshStandardMaterial({ color: tint, roughness: 0.5, metalness: 0 }), mb = new THREE.MeshStandardMaterial({ color: tint, roughness: 0.52, metalness: 0, side: variant ? THREE.DoubleSide : THREE.FrontSide });
  const mr = variant ? mf.clone() : null; if (mr) { mr.side = THREE.DoubleSide; if (variant === 'tape') { mr.polygonOffset = true; mr.polygonOffsetFactor = -2; mr.polygonOffsetUnits = -2; } }      // лента: видна с обеих сторон
  const mesh = (G, m, nm, cast = true) => { const q = new THREE.Mesh(G.geo, m); q.castShadow = cast; q.receiveShadow = true; q.name = nm; g.add(q); return q; };
  const F = [], B = []; let tMax = 0, ribbon = null, rib0 = null, mVoid = null;
  for (let k = 0; k + 1 < bounds.length; k += 1) {
    const G = grid(bounds[k], bounds[k + 1], true); tMax = Math.max(tMax, G.fill()); let m = mf;
    if (variant === 'tape' && k === 1) {                                                         // плёнка под лентой: после срыва на ней остаётся след клея со словом «ВСКРЫТО»
      const c = document.createElement('canvas'); c.width = 2048; c.height = 340; const x = c.getContext('2d'); x.fillStyle = '#e6e6e2'; x.fillRect(0, 0, 2048, 340); x.fillStyle = 'rgba(122,38,56,0.16)'; x.fillRect(0, 0, 2048, 340);
      x.font = 'bold 58px Arial, sans-serif'; x.textBaseline = 'middle'; x.fillStyle = 'rgba(122,38,56,0.62)'; for (let r = 0; r < 4; r += 1) for (let i = -1; i < 8; i += 1) x.fillText('ВСКРЫТО', i * 330 + (r % 2) * 165, 44 + r * 84);
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = o.anisotropy || 16; mVoid = new THREE.MeshStandardMaterial({ color: tint, map: t, roughness: 0.62, metalness: 0 }); m = mVoid;
      const uv = G.geo.attributes.uv; for (let j = 0, q = 0; j <= G.nz; j += 1) for (let i = 0; i <= NX; i += 1) { uv.array[q++] = i / NX; uv.array[q++] = 1 - j / G.nz; } uv.needsUpdate = true; G.fill = ((f0) => () => { const a = uv.array.slice(); const r = f0(); uv.array.set(a); uv.needsUpdate = true; return r; })(G.fill);
    }
    F.push({ G, mesh: mesh(G, variant === 'top' && k === 0 ? mr : m, 'bankbag-front' + (k || '')) });
    const Gb = grid(bounds[k], bounds[k + 1], false); Gb.fill(); B.push({ G: Gb, mesh: mesh(Gb, mb, 'bankbag-back' + (k || '')) });
  }
  if (variant === 'top') ribbon = F[0];
  if (variant === 'tape') { const G = grid(bounds[1], bounds[2], true, 0.00016); G.fill(); ribbon = { G, mesh: mesh(G, mr, 'bankbag-tape') }; }
  if (ribbon) rib0 = ribbon.G.pos.slice();
  // лента (корешок или бордовая полоса) отходит слева направо: оторванная часть загибается вверх и тянется за рукой вправо; затем ложится справа от пакета
  const RR = variant === 'top' ? 0.02 : 0.013, AA = variant === 'top' ? 2.15 : 2.5, ez = (t) => t * t * (3 - 2 * t);
  const peel = () => {
    const p = ribbon.G.pos, n = p.length / 3; let xa = 1e9, xb = -1e9, zc = 0; for (let i = 0; i < n; i += 1) { xa = Math.min(xa, rib0[i * 3]); xb = Math.max(xb, rib0[i * 3]); zc += rib0[i * 3 + 2] / n; }
    // оторванная лента не возвращается на пакет: она продолжает ход руки — переваливается через правый край лицом вниз (у ленты клеем вверх) и доворачивается вдоль пакета
    const e = ez(S.free), k = ez(Math.min(1, S.free * 1.7)), A = AA + (Math.PI - AA) * k, R = RR * (1 - k) + 0.0004, xf = xa - 0.002 + S.tear * (xb - xa + 0.004), cA = Math.cos(A), sA = Math.sin(A);
    const yaw = ez(Math.max(0, (S.free - 0.25) / 0.75)) * Math.PI / 2, cy = Math.cos(yaw), sy = Math.sin(yaw), px = xb + 0.002, tx = e * 0.036;
    for (let i = 0; i < n; i += 1) { let x = rib0[i * 3], y = rib0[i * 3 + 1]; const z = rib0[i * 3 + 2], s = xf - x;
      if (s > 0) { const a = Math.min(s / R, A), rest = s - R * a; x = xf - R * Math.sin(a) - rest * cA; y += R * (1 - Math.cos(a)) + rest * sA; }
      const dx = x - px, dz = z - zc; p[i * 3] = px + dx * cy - dz * sy + tx; p[i * 3 + 1] = y; p[i * 3 + 2] = zc + dx * sy + dz * cy + e * 0.012; }
    ribbon.G.geo.attributes.position.needsUpdate = true; ribbon.G.geo.computeVertexNormals(); ribbon.G.geo.computeBoundingSphere();
  };
  const refill = () => { for (let k = 0; k < F.length; k += 1) if (F[k] !== ribbon) F[k].G.fill(); };
  const front = F[F.length - 1].mesh, back = B[B.length - 1].mesh;
  Object.assign(g.userData, { ready, dims: { w: O.w, h: O.h, t: tMax }, parts: { front, back, ribbon: ribbon ? ribbon.mesh : null },
    dispose: () => g.traverse((q) => { if (q.isMesh) { q.geometry.dispose(); for (const k of ['map', 'normalMap', 'roughnessMap']) if (q.material[k]) q.material[k].dispose(); q.material.dispose(); } }) });
  if (variant) g.userData.open = { variant, state: S, cutZ: at(O.t, 0.5) + CUT, set: (s) => { const b = S.mouth, c = S.empty; Object.assign(S, s); for (const k of Object.keys(S)) S[k] = Math.max(0, Math.min(1, +S[k] || 0));
    if (S.mouth !== b || S.empty !== c) refill(); peel(); if (variant === 'top') B[0].mesh.visible = S.tear <= 0 && S.free <= 0; if (o.onChange) o.onChange(); } };
  const init = (P) => {
    const M = P.meta || {}; if (M.img_w_m && (Math.abs(M.img_w_m - IW) > 0.0002 || Math.abs(M.img_h_m - IH) > 0.0002)) console.warn('пакет банка: карты и контур собраны в разное время', M.img_w_m, M.img_h_m);
    const rl = o.relief == null ? 0.45 : o.relief; const L = new THREE.TextureLoader(); let left = 1; const fin = () => { left -= 1; if (o.onChange) o.onChange(); if (!left) done(); };
    const tex = (n, srgb) => { left += 1; const t = L.load(P[n], fin, undefined, fin); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = o.anisotropy || 16; return t; };
    const fa = tex('front_a', true), fn = tex('front_n'), fr = tex('front_r');
    for (const m of [mf, mr]) if (m) { m.map = fa; m.normalMap = fn; m.normalScale = new THREE.Vector2(rl, rl); m.roughnessMap = fr; m.roughness = 1; m.needsUpdate = true; }
    mb.map = tex('back_a', true); mb.normalMap = tex('back_n'); mb.normalScale = new THREE.Vector2(rl, rl); mb.needsUpdate = true;
    fin();
  };
  if (o.pack) init(o.pack); else fetch(o.url || new URL('./bankbag.json', import.meta.url).href).then((r) => r.json()).then(init).catch((e) => { console.warn('пакет банка: карты не загрузились', e); done(); });
  return g;
}
