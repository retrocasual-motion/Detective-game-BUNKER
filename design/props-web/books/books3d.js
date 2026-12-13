// Две книги в мягкой обложке: роман Кейт (46, п. 2) и детектив Мики (41, п. 2). Форма — кодом, поверхность — фото экземпляров (tools/tex_books.py).
// Единицы — мм. Книга — THREE.Group вокруг своего центра: +Z — лицо, +Y — верх, корешок слева (как things3d.js личных вещей).
// group.userData.set(k): 0 — закрыта, 1 — обложка откинута, видна первая страница. Жесты — у того, кто держит вещь.
import * as THREE from 'three';
export { THREE };
const PI = Math.PI, mix = (a, b, k) => a + (b - a) * k, cl = (v, a, b) => Math.max(a, Math.min(b, v)), sm = (k) => k * k * (3 - 2 * k);
export const BOOKS = {
  kate: { t: 'k', w: 107, h: 175.5, d: 28.5, lift: 3.4, lift2: 1.2, lean: 1.6, dent: 1.1, mark: true, top: 17 },   // читана много раз: корешок промят и чуть скошен
  mika: { t: 'm', w: 107, h: 173.3, d: 17.8, lift: 2.2, lift2: 0.8, lean: 0.5, dent: -0.5, mark: false, top: 0 },
};
export const TEX = ['f', 'f_n', 'f_r', 'b', 'b_n', 'b_r', 's', 's_n', 's_r', 'e', 'i', 'i_n', 'p', 'p_n'];
const NX = 44, NY = 40, CT = 0.32;                      // сетка крышки, толщина картона
// строки по высоте (доли): у скруглённых углов — через доли миллиметра, посередине — ровно
const grid = (h) => { const c = [0, 0.12, 0.35, 0.7, 1.15, 1.7, 2.3, 3], n = NY - 2 * (c.length - 1), a = c.map((v) => v / h), m = 3 / h; for (let i = 1; i < n; i++) a.push(m + (1 - 2 * m) * i / n); return a.concat(c.map((v) => 1 - v / h).reverse()); };
const round = (y, h, r) => { const e = Math.min(y, h - y); return e >= r ? 0 : r - Math.sqrt(Math.max(0, r * r - (r - e) * (r - e))); };   // насколько край отступает у угла

export function book(id, T) {
  const B = BOOKS[id], { w, h, d, t } = B, rows = grid(h), tx = (n) => T[t + '_' + n], root = new THREE.Group(), o = new THREE.Group(); root.add(o); o.position.set(-w / 2, -h / 2, -d / 2);
  const cover = (n) => new THREE.MeshPhysicalMaterial({ map: tx(n), normalMap: tx(n + '_n'), normalScale: new THREE.Vector2(0.8, 0.8), roughnessMap: tx(n + '_r'), roughness: 1, metalness: 0, specularIntensity: 0.7 });
  const paper = (n) => new THREE.MeshStandardMaterial({ map: tx(n), normalMap: tx(n + '_n'), normalScale: new THREE.Vector2(0.55, 0.55), roughness: 0.94 });
  const edge = (c = 0xffffff) => new THREE.MeshStandardMaterial({ map: tx('e'), color: c, roughness: 0.96 });
  const card = new THREE.MeshStandardMaterial({ color: 0xd9cfb9, roughness: 0.9 });
  const add = (g, m, p = o) => { const q = new THREE.Mesh(g, m); q.castShadow = q.receiveShadow = true; p.add(q); return q; };
  const lean = (z) => B.lean * (z / d - 0.5);            // корешок скошен: верх книги чуть сдвинут
  // ---- крышка: полоса вдоль x, наружная и внутренняя стороны и кромка. prof(s, v) -> [x, z, нормаль x, z]
  const sheet = (n, inner, front) => {
    const nV = (NX + 1) * (NY + 1), pos = new Float32Array(nV * 3), uv = new Float32Array(nV * 2), pi = new Float32Array(nV * 3), uvi = new Float32Array(nV * 2), io = [], ii = [], at = (i, j) => j * (NX + 1) + i;
    for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) { const a = at(i, j), b = a + 1, c = a + NX + 1, e = c + 1; front ? (io.push(a, b, e, a, e, c), ii.push(a, e, b, a, c, e)) : (io.push(a, e, b, a, c, e), ii.push(a, b, e, a, e, c)); }
    const S = []; for (let j = 0; j <= NY; j++) { const y = rows[j] * h, W = w - round(y, h, 2.6); for (let i = 0; i <= NX; i++) { const k = i / NX, s = W * (0.35 * k + 0.65 * k * k), q = at(i, j); S.push([s, y]); const u = front ? s / w : 1 - s / w; uv[q * 2] = u; uv[q * 2 + 1] = y / h; uvi[q * 2] = front ? 1 - s / w : s / w; uvi[q * 2 + 1] = y / h; } }
    const go = new THREE.BufferGeometry(), gi = new THREE.BufferGeometry(); go.setAttribute('position', new THREE.BufferAttribute(pos, 3)); go.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); go.setIndex(io); gi.setAttribute('position', new THREE.BufferAttribute(pi, 3)); gi.setAttribute('uv', new THREE.BufferAttribute(uvi, 2)); gi.setIndex(ii);
    // кромка: по трём свободным сторонам
    const rim = []; for (let i = 0; i <= NX; i++) rim.push(at(i, 0)); for (let j = 1; j <= NY; j++) rim.push(at(NX, j)); for (let i = NX - 1; i >= 0; i--) rim.push(at(i, NY));
    const pr = new Float32Array(rim.length * 6), ir = []; for (let i = 0; i < rim.length - 1; i++) { const a = i * 2; ir.push(a, a + 1, a + 3, a, a + 3, a + 2); } const gr = new THREE.BufferGeometry(); gr.setAttribute('position', new THREE.BufferAttribute(pr, 3)); gr.setIndex(ir); const cm = card.clone(); cm.side = THREE.DoubleSide;
    add(go, cover(n)); add(gi, inner); add(gr, cm).castShadow = false;
    return (prof) => { for (let q = 0; q < nV; q++) { const [s, y] = S[q], [x, z, nx, nz] = prof(s, y); pos.set([x + nx * CT, y, z + nz * CT], q * 3); pi.set([x, y, z], q * 3); } rim.forEach((q, i) => { pr.set([pos[q * 3], pos[q * 3 + 1], pos[q * 3 + 2], pi[q * 3], pi[q * 3 + 1], pi[q * 3 + 2]], i * 6); });
      for (const g of [go, gi, gr]) { g.attributes.position.needsUpdate = true; g.computeVertexNormals(); g.computeBoundingSphere(); } };
  };
  const setF = sheet('f', paper('i'), true), setB = sheet('b', new THREE.MeshStandardMaterial({ color: 0xd8d0c0, roughness: 0.92 }), false);
  setB((s, y) => { const k = s / w, c = Math.max(0, Math.abs(y / h * 2 - 1) - 0.35); return [s + lean(0), -B.lift2 * (k * k * k * 0.7 + c * c * k * k * 1.2), 0, -1]; });
  // ---- корешок: дуга между крышками; dent > 0 — промят внутрь посередине, края при этом круглые
  { const N = 22, pos = [], uv = [], idx = []; for (const r0 of rows) for (let i = 0; i <= N; i++) { const y = r0 * h, k = i / N, a = 2 * k - 1, r = 1 - Math.pow(Math.abs(a), 3.2), bow = -0.85 * r + B.dent * Math.exp(-a * a * 5) * (0.75 + 0.25 * Math.sin(y / h * 5 + 1)), z = mix(-CT, d + CT, k); pos.push(lean(z) + bow, y, z); uv.push(k, y / h); }
    for (let j = 0; j < rows.length - 1; j++) for (let i = 0; i < N; i++) { const a = j * (N + 1) + i, c = a + N + 1; idx.push(a, a + 1, c + 1, a, c + 1, c); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); const m = cover('s'); m.side = THREE.DoubleSide; add(g, m); }
  // ---- блок страниц: передний обрез чуть вогнут и лесенкой следует за корешком; у корешка сверху ложбинка, она открывается вместе с обложкой
  const I = 0.9, w1 = w - 1.2, zt = d - 0.25, zb = 0.25, fx = (z) => w1 + lean(z) - 0.9 * (1 - Math.pow(2 * (z / d) - 1, 2)) + (B.dent > 0 ? B.dent * 0.5 * Math.exp(-Math.pow(2 * (z / d) - 1, 2) * 3) : 0);
  { const N = 14, pos = [], uv = [], idx = [], ring = (y, yv, flip) => { const b = pos.length / 3; for (let i = 0; i <= N; i++) { const z = mix(zb, zt, i / N); pos.push(lean(z) + 0.2, y, z, fx(z) - round(yv, h, 2.2), y, z); uv.push(i / N, yv < h / 2 ? 0.12 : 0.62, i / N, (yv < h / 2 ? 0.12 : 0.62) + w / h); } for (let i = 0; i < N; i++) { const a = b + i * 2; flip ? idx.push(a, a + 1, a + 3, a, a + 3, a + 2) : idx.push(a, a + 3, a + 1, a, a + 2, a + 3); } };
    ring(I, I, false); ring(h - I, h - I, true); const b = pos.length / 3, R = rows.map((r) => I + r * (h - 2 * I));
    for (const y of R) for (let i = 0; i <= N; i++) { const z = mix(zb, zt, i / N); pos.push(fx(z) - round(y - I, h - 2 * I, 1.8), y, z); uv.push(i / N, y / h); } for (let j = 0; j < R.length - 1; j++) for (let i = 0; i < N; i++) { const a = b + j * (N + 1) + i, c = a + N + 1; idx.push(a, c, c + 1, a, c + 1, a + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); const q = g.toNonIndexed(); q.computeVertexNormals(); const e = edge(B.mark ? 0xfff0dc : 0xfff8f0); e.side = THREE.DoubleSide; add(q, e); }
  const pgN = 40, pgP = new Float32Array((pgN + 1) * (NY + 1) * 3), pg = new THREE.BufferGeometry(), PS = []; { const uv = [], idx = []; for (let j = 0; j <= NY; j++) { const y = I + rows[j] * (h - 2 * I), W = fx(zt) - round(y - I, h - 2 * I, 2) + 0.15 - lean(zt); for (let i = 0; i <= pgN; i++) { const k = i / pgN, s = W * (0.3 * k + 0.7 * k * k); PS.push([s, y]); uv.push(s / w1, y / h); } } for (let j = 0; j < NY; j++) for (let i = 0; i < pgN; i++) { const a = j * (pgN + 1) + i, c = a + pgN + 1; idx.push(a, a + 1, c + 1, a, c + 1, c); }
    pg.setAttribute('position', new THREE.BufferAttribute(pgP, 3)); pg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); pg.setIndex(idx); add(pg, paper('p')); }
  if (B.mark) { const s = new THREE.Shape(), a = 32, b = 96, r = 1.6; s.moveTo(r, 0); s.lineTo(a - r, 0); s.quadraticCurveTo(a, 0, a, r); s.lineTo(a, b - r); s.quadraticCurveTo(a, b, a - r, b); s.lineTo(r, b); s.quadraticCurveTo(0, b, 0, b - r); s.lineTo(0, r); s.quadraticCurveTo(0, 0, r, 0);
    const g = new THREE.ExtrudeGeometry(s, { depth: 0.45, bevelEnabled: false, curveSegments: 5 }), p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) { uv.setXY(i, p.getX(i) / a, p.getY(i) / b); const y = p.getY(i); if (y > b - 18) p.setZ(i, p.getZ(i) + Math.pow((y - b + 18) / 18, 2) * 0.9); } g.computeVertexNormals();
    const m = add(g, new THREE.MeshStandardMaterial({ map: T.k_m, roughness: 0.93 })); m.position.set(w * 0.56, h - b + 17, d * 0.6); m.rotation.z = -0.035; }
  // ---- раскрытие: крышка гнётся у корешка по дуге ~12 мм, дальше почти прямая, свободный край держит свой прогиб
  const LF = (s, y) => { const k = s / w, c = Math.max(0, (s / w + y / h) - 1.4); return B.lift * (k * k * k * 0.62) + B.lift * c * c * 1.5; };
  const set = (k) => { const A = k * 2.86, J = 13, n = 140, X = [0], Z = [0], TH = [0]; let x = 0, z = 0; for (let i = 1; i <= n; i++) { const s = (i - 0.5) / n * w, th = A * sm(cl(s / J, 0, 1)) + k * 0.12 * Math.sin(Math.min(1, s / w) * PI); x += Math.cos(th) * w / n; z += Math.sin(th) * w / n; X.push(x); Z.push(z); TH.push(th); }
    setF((s, y) => { const f = cl(s / w * n, 0, n), i = Math.min(n - 1, Math.floor(f)), q = f - i, th = mix(TH[i], TH[i + 1], q), nx = -Math.sin(th), nz = Math.cos(th), L = LF(s, y) * mix(1, 0.8, k); return [mix(X[i], X[i + 1], q) + lean(d) + nx * L, d + mix(Z[i], Z[i + 1], q) + nz * L, nx, nz]; });
    PS.forEach(([s, y], i) => { const g = Math.exp(-s / 7) * 2.3 * k, c = Math.max(0, s / w + y / h - 1.55); pgP.set([s + lean(zt), y, zt + 0.06 - g + k * (Math.sin(Math.min(1, s / w) * PI) * 0.9 + c * c * 5)], i * 3); }); pg.attributes.position.needsUpdate = true; pg.computeVertexNormals(); pg.computeBoundingSphere();
    root.userData.k = k; };
  set(0); root.userData.set = set; root.userData.size = B; return root;
}
