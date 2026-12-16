// Вещи Харта: зажигалка, два жетона на шариковой цепочке, обгоревшая половина листа (сама и в жёсткой прозрачной плёнке). Единицы — мм, +Z — лицо, +Y — верх.
// Стороны — съёмка (tools/tex_nick.py), форма — кодом.
import * as THREE from 'three';
const PI = Math.PI, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ST = (t, c = {}) => new THREE.MeshPhysicalMaterial({ map: t || null, metalness: 0.62, roughness: 0.4, ...c });
const geo = (p, uv, x) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(x); g.computeVertexNormals(); return g; };
// коробочка со скруглением в плане: сечения по высоте, у каждой стороны своя карта
function shell(o, T, { W, D, y0, y1, H0, H, r = 3.2, e = 1.5, top, bottom, bulge = 0 }) {
  const ring = (q) => { const w = W / 2 - q, d = D / 2 - q, R = Math.max(0.3, r - q), P = []; for (const [sx, sz, a0] of [[1, 1, 0], [-1, 1, PI / 2], [-1, -1, PI], [1, -1, PI * 1.5]]) for (let i = 0; i <= 8; i++) { const a = a0 + i / 8 * PI / 2; P.push([sx * (w - R) + Math.cos(a) * R, sz * (d - R) + Math.sin(a) * R, a]); } P.push([...P[0].slice(0, 2), 2 * PI]); return P; };
  const L = []; if (bottom) for (let i = 0; i <= 5; i++) { const a = (i / 5) * PI / 2; L.push([y0 + e * (1 - Math.sin(a)), e * (1 - Math.cos(a)), i]); } else L.push([y0, 0, 9]); if (bottom) L.reverse(), L.reverse();
  const B = bottom ? L.map((v) => v).reverse().map(([y, q]) => [y, q]).sort((a, b) => a[0] - b[0]) : [[y0, 0]], U = top ? [...Array(6).keys()].map((i) => { const a = i / 5 * PI / 2; return [y1 - e * (1 - Math.sin(a)), e * (1 - Math.cos(a))]; }) : [[y1, 0]], S = [...B, ...U], Y = (x, y) => y + bulge * (1 - Math.pow(2 * x / W, 2)) * cl((y - y0) / (y1 - y0));
  const face = { f: [0, 1], b: [0, -1], s: [1, 0], h: [-1, 0] };
  for (const [k, [nx, nz]] of Object.entries(face)) { const p = [], uv = [], x = [], m = new Map(), at = (j, i) => { const key = j * 999 + i; if (!m.has(key)) { const [X, Z] = ring(S[j][1])[i], y = Y(X, S[j][0]); m.set(key, p.length / 3); p.push(X, y, Z); uv.push(k === 'f' ? X / W + 0.5 : k === 'b' ? 0.5 - X / W : k === 's' ? 0.5 - Z / D : Z / D + 0.5, (y - H0) / H); } return m.get(key); };
    const R0 = ring(0); for (let j = 0; j < S.length - 1; j++) for (let i = 0; i < R0.length - 1; i++) { const a = (R0[i][2] + R0[i + 1][2]) / 2, c = Math.cos(a) * nx + Math.sin(a) * nz; if (c < 0.7072) continue; const q = at(j, i), w = at(j, i + 1), u = at(j + 1, i), v = at(j + 1, i + 1); x.push(q, u, w, w, u, v); }
    o.add(new THREE.Mesh(geo(p, uv, x), ST(T['td_lt_' + k]))); }
  for (const [on, j, s, t] of [[top, S.length - 1, 1, 'lt_t'], [bottom, 0, -1, 'lt_u']]) if (on) { const p = [0, Y(0, S[j][0]), 0], uv = [0.5, 0.5], x = [], R = ring(S[j][1]); for (const f of [0.35, 0.7, 1]) R.forEach(([X, Z]) => { p.push(X * f, Y(X * f, S[j][0]), Z * f); uv.push(X * f / W + 0.5, 0.5 - s * Z * f / D); }); const n = R.length;
    for (let i = 0; i < n - 1; i++) { const q = 1 + i; s > 0 ? x.push(0, q + 1, q) : x.push(0, q, q + 1); for (let k = 0; k < 2; k++) { const a = 1 + k * n + i, b = a + 1, c = a + n, d = c + 1; s > 0 ? x.push(a, b, c, b, d, c) : x.push(a, c, b, b, c, d); } } o.add(new THREE.Mesh(geo(p, uv, x), ST(T['td_' + t]))); }
  const N = {}, key = (p, i) => [p.getX(i), p.getY(i), p.getZ(i)].map((v) => Math.round(v * 50)).join(), each = (f) => { for (const m of o.children) if (m.isMesh) { const p = m.geometry.attributes.position, n = m.geometry.attributes.normal; for (let i = 0; i < p.count; i++) f(key(p, i), n, i); } };   // грани сходятся плавно: общая нормаль на стыке карт
  each((k, n, i) => { (N[k] ||= new THREE.Vector3()).add(new THREE.Vector3().fromBufferAttribute(n, i)); }); for (const v of Object.values(N)) v.normalize(); each((k, n, i) => n.setXYZ(i, N[k].x, N[k].y, N[k].z));
}
export function lighter(T) {
  const o = new THREE.Group(), W = 38, D = 13, H = 58.6, S = 7.35; shell(o, T, { W, D, y0: -28.5, y1: S - 0.09, H0: -28.5, H, bottom: true }); const lid = new THREE.Group(); o.add(lid); shell(lid, T, { W, D, y0: S + 0.09, y1: 29, H0: -28.5, H, top: true, bulge: 1.1 });
  const gap = new THREE.Mesh(new THREE.BoxGeometry(W - 3, 0.5, D - 3), new THREE.MeshBasicMaterial({ color: 0x0a0908 })); gap.position.y = S; o.add(gap);
  for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 1.05, 1.82, 18), ST(null, { color: 0x8f8c88, roughness: 0.36, metalness: 0.9 })); m.rotation.x = PI / 2; m.position.set(-W / 2 - 0.75, S, (i - 2) * 1.92); o.add(m); } o.userData.lid = lid; return o;
}
// жетон: стальной круг 35,8 × 1,4 мм с отверстием; c — центр, a — куда смотрит отверстие
const HO = 14.1, RD = 17.9;
function disc(T, n) {
  const s = new THREE.Shape(); s.absarc(0, 0, RD - 0.2, 0, 2 * PI); const h = new THREE.Path(); h.absarc(0, HO, 2.5, 0, 2 * PI, true); s.holes.push(h); const g = new THREE.ExtrudeGeometry(s, { depth: 1, bevelEnabled: true, bevelSize: 0.2, bevelThickness: 0.2, bevelSegments: 3, curveSegments: 64 }); g.translate(0, 0, -0.5); const p = g.attributes.position, u = g.attributes.uv, nn = g.attributes.normal, K = 746 / 740 * RD * 2, A = [], B = [], C = [];
  for (let i = 0; i < p.count; i++) u.setXY(i, 0.5 + p.getX(i) / K * Math.sign(nn.getZ(i) || 1), 0.5 + p.getY(i) / K); for (let i = 0; i < p.count; i += 3) { const z = (nn.getZ(i) + nn.getZ(i + 1) + nn.getZ(i + 2)) / 3; (z > 0.5 ? A : z < -0.5 ? B : C).push(i, i + 1, i + 2); }
  const o = new THREE.Group(); for (const [I, m] of [[A, ST(T['td_' + n + 'f'], { metalness: 0.5 })], [B, ST(T['td_' + n + 'b'], { metalness: 0.5 })], [C, ST(null, { color: 0x9b9a98, roughness: 0.34, metalness: 0.85 })]]) { const k = g.clone(); k.setIndex(I); o.add(new THREE.Mesh(k, m)); } return o;
}
// раскладки цепочки: жетоны [x, y, z, поворот, наклон], ход — точки замкнутой линии; отверстие проходит сверху вниз
const LAY = {
  side: { d: [[-19, -24, 2.1, 0.25, 0.12], [21, -29, 2.1, -0.22, 0.12]], p: [[-34, 12, 1.3], [-25, 1, 3.6], ['h', 0], [-9, 3, 1.3], [2, 8, 1.4], [12, 1, 3.8], ['h', 1], [34, 0, 1.3], [47, 18, 1.3], [45, 44, 1.3], [22, 62, 1.3], [-8, 58, 1.3], [-24, 40, 1.3], [-12, 22, 1.3], [14, 24, 1.3], [34, 40, 1.5], [52, 52, 3.4], [46, 74, 1.3], [14, 82, 1.3], [-22, 78, 1.3], [-46, 60, 1.3], [-50, 34, 1.3]] },
  stack: { d: [[-10, -20, 4.7, 0.3, 0.1], [6, -27, 2.1, -0.5, 0.1]], p: [[-40, 8, 1.3], [-30, 2, 4.2], ['h', 0], [0, 2, 3.4], [6, 2, 4.2], ['h', 1], [26, -4, 1.3], [42, 10, 1.3], [46, 36, 1.3], [26, 54, 1.3], [0, 46, 1.3], [-8, 26, 1.3], [12, 14, 1.5], [32, 24, 1.4], [40, 48, 3.5], [24, 70, 1.3], [-10, 74, 1.3], [-40, 58, 1.3], [-52, 32, 1.3]] },
  bag: { d: [[-13, -16, 1.2, 0.5, 0.06], [18, -18, -1.2, -0.35, 0.06]], p: [[-36, 4, 0], [-28, 6, 2.6], ['h', 0], [-10, 6, -1.6], [4, 9, -1.4], [14, 4, 1.4], ['h', 1], [34, 0, -2], [42, -12, -1], [38, -28, -2], [12, -33, -3], [-18, -33, -2.4], [-42, -24, -1], [-40, -2, -2.6], [-22, 16, -2.6], [6, 22, -2.4], [32, 14, 0.4], [44, -4, 1.6], [36, -24, 2], [14, -14, 3.6], [-2, 2, 3.8], [4, 24, 1.6], [24, 30, 0], [38, 18, -1], [22, 6, 2.8], [-4, 14, 3.2], [-24, 24, 1], [-40, 18, 0]] },
};
export function tags(T, n = 'side') {
  const o = new THREE.Group(), { d, p } = LAY[n], D = d.map(([x, y, z, r, t], i) => { const g = new THREE.Group(); g.add(disc(T, 'd' + (i + 1))); g.position.set(x, y, z); g.rotation.set(t, 0, r, 'ZYX'); o.add(g); g.updateMatrix(); return g; });
  const V = []; for (const q of p) V.push(q[0] === 'h' ? new THREE.Vector3(0, HO + 0.5, 0).applyMatrix4(D[q[1]].matrix) : new THREE.Vector3(...q)); const c = new THREE.CatmullRomCurve3(V, true, 'centripetal'), L = c.getLength(), N = Math.round(L / 2.62); c.arcLengthDivisions = 1200; c.updateArcLengths();
  const b = new THREE.InstancedMesh(new THREE.SphereGeometry(1.18, 12, 9), ST(null, { color: 0xa5a3a0, roughness: 0.28, metalness: 0.95 }), N), w = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.32, 0.32, 2.7, 5), b.material, N), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), U = new THREE.Vector3(0, 1, 0), I = new THREE.Vector3(1, 1, 1);
  const pt = [...Array(N).keys()].map((i) => c.getPointAt(i / N)); for (let i = 0; i < N; i++) { const a = pt[i], e = pt[(i + 1) % N]; b.setMatrixAt(i, M.makeTranslation(a.x, a.y, a.z)); Q.setFromUnitVectors(U, e.clone().sub(a).normalize()); w.setMatrixAt(i, M.compose(a.clone().add(e).multiplyScalar(0.5), Q, I)); } o.add(b, w);
  const j = N - 3, cp = new THREE.Mesh(new THREE.CapsuleGeometry(1.55, 4.6, 6, 14), ST(null, { color: 0x9c9a96, roughness: 0.34, metalness: 0.9 })); cp.position.copy(pt[j]); cp.quaternion.setFromUnitVectors(U, pt[j + 1].clone().sub(pt[j - 1]).normalize()); o.add(cp); o.userData.L = L; return o;
}
// обгоревшая половина: полоса сверху и правый край листа; curl — насколько пошла волной
export function burnt(T, curl = 1) {
  const W = 105.8, H = 167.7, o = new THREE.Group(), mk = (t, s) => { const g = new THREE.PlaneGeometry(W, H, 44, 66), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) / W + 0.5, y = p.getY(i) / H + 0.5; p.setZ(i, curl * (1.6 * Math.sin(y * 9 + x * 2.4) + 1.1 * Math.sin(x * 8 - y * 3.1) + 2.6 * Math.pow(1 - y, 2) + 1.4 * (1 - x) * y) + s * 0.04); } g.computeVertexNormals(); const u = g.attributes.uv; if (s < 0) for (let i = 0; i < u.count; i++) u.setX(i, 1 - u.getX(i));
    const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: t, color: 0xc9c5bf, alphaTest: 0.45, roughness: 0.92, side: s > 0 ? THREE.FrontSide : THREE.BackSide, shadowSide: THREE.DoubleSide })); m.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: t, alphaTest: 0.45 }); return m; };
  o.add(mk(T.td_burn_f, 1), mk(T.td_burn_b, -1)); return o;
}
// тот же лист в жёсткой прозрачной плёнке 128 × 192 с запаянным краем
export function pouch(T) {
  const o = burnt(T, 0.12), W = 128, H = 192; o.children.forEach((m) => { m.position.x = 1; });
  const sh = (w, h) => { const s = new THREE.Shape(), r = 3; s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r); s.lineTo(w / 2, h / 2 - r); s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2); s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r); s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2); return s; };
  const film = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.1, roughness: 0.16, metalness: 0, depthWrite: false, side: THREE.DoubleSide, specularIntensity: 1 }), a = new THREE.Mesh(new THREE.ShapeGeometry(sh(W, H)), film), rim = sh(W, H); rim.holes.push(new THREE.Path(sh(W - 9, H - 9).getPoints(8)));
  const b = new THREE.Mesh(new THREE.ShapeGeometry(rim), new THREE.MeshPhysicalMaterial({ color: 0xf2f2ee, transparent: true, opacity: 0.2, roughness: 0.3, depthWrite: false, side: THREE.DoubleSide })), ed = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(sh(W, H).getPoints(10)), new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.4 }));
  a.position.z = 0.7; b.position.z = 0.74; ed.position.z = 0.74; a.userData.ns = b.userData.ns = true; o.add(a, b, ed); return o;
}
// жестянка 102 × 76 × 25: +Z — крышка, петли сверху (+Y). v — вид крышки ('g' зелёная, 'b' синяя, 'o' крашеная); userData.lid — угол крышки (0 закрыта)
const TW = 102, TH = 76, TR = 15, RN = 14, ZS = 5;
const rr = (q) => { const w = TW / 2 - q, h = TH / 2 - q, R = Math.max(1, TR - q), P = []; for (const [sx, sy, a0] of [[1, 1, 0], [-1, 1, PI / 2], [-1, -1, PI], [1, -1, PI * 1.5]]) for (let i = 0; i <= RN; i++) { const a = a0 + i / RN * PI / 2; P.push([sx * (w - R) + Math.cos(a) * R, sy * (h - R) + Math.sin(a) * R, a]); } P.push([P[0][0], P[0][1], 2 * PI]); return P; };
// поверхность по сечениям [отступ от края, высота]; flip — лицом вниз; карта — вид сверху (mir — перевернуть по X и Y для крышки изнутри)
function dish(o, S, mat, { flip = false, mx = 1, my = 1 } = {}) {
  const p = [], u = [], x = [], R = S.map(([q, z]) => rr(q).map(([X, Y]) => [X, Y, z])), n = R[0].length; for (const r of R) for (const [X, Y, Z] of r) { p.push(X, Y, Z); u.push(0.5 + mx * X / TW, 0.5 + my * Y / TH); } const z = S[S.length - 1][1], c = p.length / 3; p.push(0, 0, z); u.push(0.5, 0.5);
  const T3 = (a, b, d) => flip ? x.push(a, d, b) : x.push(a, b, d); for (let j = 0; j < R.length - 1; j++) for (let i = 0; i < n - 1; i++) { const a = j * n + i, b = a + 1, d = a + n, e = d + 1; T3(a, b, d); T3(b, e, d); } const l = (R.length - 1) * n; for (let i = 0; i < n - 1; i++) T3(l + i, l + i + 1, c);
  const m = new THREE.Mesh(geo(p, u, x), mat); o.add(m); return m;
}
// бок: [высота, отступ]; передняя/задняя карта и боковая — по направлению стены
function band(o, S, mf, ms) {
  for (const [nx, ny, m] of [[0, -1, mf], [0, 1, mf], [1, 0, ms], [-1, 0, ms]]) { const p = [], u = [], N = [], x = [], R = S.map(([z, q]) => rr(q).map((v) => [...v, z])), n = R[0].length, id = {};
    const at = (j, i) => id[j * 999 + i] ??= (() => { const [X, Y, a, z] = R[j][i]; p.push(X, Y, z); u.push(ny ? 0.5 - ny * X / TW : 0.5 + nx * Y / TH, (z + 12.5) / 25); const s0 = S[Math.max(0, j - 1)], s1 = S[Math.min(S.length - 1, j + 1)], dz = s1[0] - s0[0], dq = s1[1] - s0[1], l = Math.hypot(dz, dq) || 1; N.push(Math.cos(a) * dz / l, Math.sin(a) * dz / l, dq / l); return p.length / 3 - 1; })();
    for (let j = 0; j < R.length - 1; j++) for (let i = 0; i < n - 1; i++) { const a = (R[0][i][2] + R[0][i + 1][2]) / 2; if (Math.cos(a) * nx + Math.sin(a) * ny < 0.7072) continue; const q = at(j, i), w = at(j, i + 1), e = at(j + 1, i), v = at(j + 1, i + 1); x.push(q, w, e, w, v, e); }
    const g = geo(p, u, x); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); o.add(new THREE.Mesh(g, m)); }
}
export function tin(T, v = 'g', lidA = 0) {
  const o = new THREE.Group(), pm = (t) => new THREE.MeshPhysicalMaterial({ map: t, metalness: 0.28, roughness: 0.42 }), im = (t) => new THREE.MeshPhysicalMaterial({ map: t, metalness: 0.5, roughness: 0.46 }), mf = pm(T[`td_tn_${v}f`]), ms = pm(T[`td_tn_${v}s`]), bead = [[ZS - 1.1, 0], [ZS - 0.75, -0.7], [ZS, -1], [ZS + 0.75, -0.7], [ZS + 1.1, 0]], seam = new THREE.MeshPhysicalMaterial({ color: 0x55534e, metalness: 0.8, roughness: 0.4 });
  // дно и стенки
  band(o, [[-12.5, 1.4], [-12.1, 0.5], [-11.2, 0], [ZS - 1.1, 0]], mf, ms); const bt = pm(null); bt.color.set(v === 'g' ? 0x1c4a33 : v === 'b' ? 0x17305c : 0x5f5f40); dish(o, [[1.4, -12.5], [4, -12.5], [5.5, -12]], bt, { flip: true });
  band(o, [[ZS - 1.1, 0], [ZS - 0.6, -0.8], [ZS - 0.1, -0.9], [ZS - 0.1, 1.2]], seam, seam); dish(o, [[1.2, ZS - 0.1], [1.4, 3], [1.9, -9.5], [3.4, -11.6], [6, -11.9]], im(T.td_tn_bi));
  // крышка на петле
  const hg = new THREE.Group(), L = new THREE.Group(); hg.position.set(0, TH / 2 + 0.6, ZS); L.position.set(0, -TH / 2 - 0.6, -ZS); hg.add(L); o.add(hg); hg.rotation.x = lidA; o.userData.lid = hg;
  band(L, [[ZS + 0.05, 1.2], [ZS + 0.05, -0.9], [ZS + 0.6, -0.8], [ZS + 1.1, 0]], seam, seam); band(L, [[ZS + 1.1, 0], [10.6, 0], [11.7, 0.4], [12.3, 1.1]], mf, ms);
  dish(L, [[1.1, 12.3], [1.9, 12.5], [3.6, 12.5], [4.8, 12.1], [5.9, 11.3], [7, 11.1]], pm(T[`td_tn_${v}t`])); dish(L, [[1.2, ZS + 0.05], [1.4, 8], [1.9, 11], [3.6, 12], [5.4, 11.1], [7, 10.6]], im(T.td_tn_li), { flip: true, my: -1 });
  for (const s of [-1, 1]) { const h = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 10, 14), seam); h.rotation.z = PI / 2; h.position.set(s * 22.5, TH / 2 + 0.9, ZS); o.add(h); } return o;
}
// снимок 130 × 90, сложен пополам изображением наружу; f — насколько сложен (1 — пополам, 0 — развёрнут, с остаточным изгибом по сгибу)
export function snap(T, f = 1) {
  const o = new THREE.Group(), W = 65, H = 90, R = 2, back = new THREE.MeshStandardMaterial({ color: 0xd9d3c4, roughness: 0.8 }), H0 = [];
  const ax = [...Array(13).keys()].map((i) => i / 12 * (W - R)).concat([W - 1.4, W - 0.8, W - 0.35, W]), up = [...Array(9).keys()].map((i) => i / 8 * (H / 2 - R)).concat([H / 2 - 1.4, H / 2 - 0.8, H / 2 - 0.35, H / 2]), ay = [...up.slice(1).reverse().map((v) => -v), ...up], N = ax.length, M = ay.length;
  for (const s of [1, -1]) { const g = new THREE.Group(), p = [], u = [], x = [], cx = W - R, cy = H / 2 - R;
    for (const y of ay) for (const x0 of ax) { let X = x0, Y = y; const dx = X - cx, dy = Math.abs(Y) - cy; if (dx > 0 && dy > 0) { const k = Math.max(dx, dy) / Math.hypot(dx, dy); X = cx + dx * k; Y = Math.sign(Y) * (cy + dy * k); } p.push(s * X, Y, 0.5 * Math.sin(X / W * PI) + 0.4 * (X / W) * (1 - Math.cos(Y / H * PI))); u.push(0.5 + s * X / (2 * W), Y / H + 0.5); }
    for (let j = 0; j < M - 1; j++) for (let i = 0; i < N - 1; i++) { const a = j * N + i, b = a + 1, c = a + N, d = c + 1; s > 0 ? x.push(a, b, c, b, d, c) : x.push(a, c, b, b, c, d); }
    const q = geo(p, u, x), fr = new THREE.Mesh(q, new THREE.MeshPhysicalMaterial({ map: T.td_ph_f, roughness: 0.34, metalness: 0, clearcoat: 0.12, clearcoatRoughness: 0.4 })), bk = new THREE.Mesh(q, back.clone()); bk.material.side = THREE.BackSide; bk.material.shadowSide = THREE.DoubleSide; bk.position.z = -0.03; g.add(fr, bk); o.add(g); H0.push(g); }
  o.userData.fold = (k) => { const a = 0.1 + (PI - 0.1 - 0.035) * k; H0[0].rotation.y = -0.05 * (1 - k); H0[1].rotation.y = k > 0 ? -a : 0.09; }; o.userData.fold(f); return o;
}
export function tinOpen(T, v = 'g') { const o = tin(T, v, -1.95), s = snap(T, 1); s.rotation.z = PI / 2; s.position.set(0, -32.5, -8.6); o.add(s); return o; }
