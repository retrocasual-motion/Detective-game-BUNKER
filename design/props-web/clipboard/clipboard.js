// clipboard.js — планшет с описью дела (лист 04, OPS-A): доска из синего пластика цвета бюро (выбор автора 11.12, вариант 3),
// зажим со скобой из никелированной стали, на доске лист описи.
// Вещь лежит лицом вверх: X — ширина, Z — высота листа (верх планшета, где зажим, у −Z), Y — вверх, низ доски на y = 0.
//
// Карты — tools/make_maps.py из фотографий NB3 (лицо с зажимом, оборот, чистый лист): textures/full и textures/low.
// Доска — 229 × 318 × 3 мм (9 × 12,5 дюйма), кромка скруглена; зажим — по фото: поддон на двух заклёпках, валик, проволочная скоба,
// ушко для гвоздя. Под скобой два листа А4: опись на двух страницах по 21 строке (выбор автора 11.12), сверху — первая;
// строки — вёрстка из файла игрока (заглушка до листа TECH).
// opts: pbrBase; mapSet 'full' | 'low'; lowPower; anisotropy; metal (0.9) — металличность зажима; onChange.
// userData: ready (Promise), loadMapSet(set), setPage(1 | 2) — какая страница сверху, page() — текущая, pages — их число,
//           setSheet(texture | null, { normalMap }) — свой верхний лист (игра: страница описи с галочками OP-A; null — пустой планшет),
//           dims (w, h, t — доска; top — высота с зажимом; sheet — [x0, z0, ширина, высота] листа на доске, м), parts, dispose.
export const CLIPBOARD = { W: 0.229, H: 0.318, T: 0.003, R: 0.012, SHEET: [0.210, 0.297], SHEET_Z: 0.013,
  TRAY: [64.0, 12.2, 164.8, 34.25], TUBE: [70.0, 3.25, 158.75, 11.6], TAB: [107.3, -9.1, 121.4, 3.8], HOLE: [114.3, -0.5, 3.5],
  WIRE: { xl: 67.5, xr: 160.8, z0: 7.4, zf: 29.25, d: 1.8 } };

export function buildClipboard(THREE, opts = {}) {
  const rel = (p) => { try { return new URL(p, import.meta.url).href; } catch (e) { return p; } };
  const coarse = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches;
  const o = Object.assign({ pbrBase: rel('./textures/'), anisotropy: 8, lowPower: coarse, metal: 0.9 }, opts);
  let mapSet = o.mapSet || (o.lowPower ? 'low' : 'full');
  const C = CLIPBOARD, W = C.W, H = C.H, T = C.T, MM = 0.001, BWm = W / MM, BHm = H / MM;
  const X = (mm) => (mm - BWm / 2) * MM, Z = (mm) => (mm - BHm / 2) * MM;      /* мм от левого верхнего угла доски → м от её середины */
  const root = new THREE.Group(); root.name = 'clipboard'; const loads = [], texReg = [], disposables = [];
  const loader = new THREE.TextureLoader(), url = (f, set) => o.pbrBase + set + '/' + f;
  const loadInto = (t, u) => new Promise((ok) => loader.load(u, (q) => { if (t.image && (t.image.width !== q.image.width || t.image.height !== q.image.height)) t.dispose(); t.image = q.image; t.needsUpdate = true; if (o.onChange) o.onChange(); ok(true); }, undefined, () => ok(false)));
  function tex(file, srgb, wrap) { const t = new THREE.Texture(); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = o.anisotropy; if (wrap) t.wrapS = t.wrapT = THREE.RepeatWrapping;
    disposables.push(t); texReg.push({ t, file }); loads.push(loadInto(t, url(file, mapSet))); return t; }
  const std = (p) => { const m = new THREE.MeshStandardMaterial(Object.assign({ metalness: 0, roughness: 0.9 }, p)); disposables.push(m); return m; };
  const geo = (g) => { disposables.push(g); return g; };
  const mesh = (g, m, name) => { const q = new THREE.Mesh(geo(g), m); q.name = name; root.add(q); return q; };

  // ---- карты и материалы
  const mFront = std({ map: tex('board_front_a.webp', true), normalMap: tex('board_front_n.webp'), roughnessMap: tex('board_front_r.webp'), roughness: 1 });
  const mBack = std({ map: tex('board_back_a.webp', true), normalMap: tex('board_back_n.webp'), roughnessMap: tex('board_back_r.webp'), roughness: 1, metalnessMap: tex('board_back_m.webp'), metalness: o.metal });      /* металл — только заклёпки */
  const part = (n) => std({ map: tex(n + '_a.webp', true), normalMap: tex(n + '_n.webp'), roughnessMap: tex(n + '_r.webp'), roughness: 1, metalness: o.metal });
  const mTray = part('clip_tray'), mTab = part('clip_tab');
  const mTube = std({ map: tex('clip_tube_a.webp', true), normalMap: tex('clip_tube_n.webp'), roughness: 0.36, metalness: o.metal, normalScale: new THREE.Vector2(0.6, 0.6) });      /* валик: фото без своего блика, одним куском — без повтора */
  const mirror = (t) => { t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; return t; };
  const mPlastic = std({ map: mirror(tex('plastic_a.webp', true)), normalMap: mirror(tex('plastic_n.webp')), roughness: 0.5 });      /* кромка доски: тот же пластик зеркальным повтором, без растяжки фото */
  const mMetal = std({ map: mirror(tex('metal_a.webp', true)), normalMap: mirror(tex('metal_n.webp')), roughness: 0.36, metalness: o.metal, normalScale: new THREE.Vector2(0.6, 0.6) });      /* валик и скоба: ровный никель с мелкой фактурой фото */
  const tSheet = [tex('sheet_a.webp', true), tex('sheet2_a.webp', true)], tSheetN = tex('sheet_n.webp');
  const mSheet = std({ map: tSheet[0], normalMap: tSheetN, roughness: 0.93, normalScale: new THREE.Vector2(0.7, 0.7) });
  const mSheet2 = std({ map: tSheet[1], normalMap: tSheetN, roughness: 0.93, normalScale: new THREE.Vector2(0.7, 0.7), polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 });      /* лист под верхним */
  const decal = (file) => std({ color: 0x000000, alphaMap: tex(file), transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const mShSheet = decal('shadow_sheet.webp'), mShClip = decal('shadow_clip.webp');

  // ---- доска: две плоскости по контуру со скруглёнными углами и полукруглая кромка; фото ложится сверху и снизу «в лоб»
  const e = T / 2, hx = W / 2 - e, hz = H / 2 - e, rc = C.R - e, per = [], CS = 12;
  for (const [sx, sz, a0] of [[1, -1, -Math.PI / 2], [1, 1, 0], [-1, 1, Math.PI / 2], [-1, -1, Math.PI]]) for (let i = 0; i <= CS; i++) { const a = a0 + i / CS * Math.PI / 2, nx = Math.cos(a), nz = Math.sin(a); per.push([sx * (hx - rc) + nx * rc, sz * (hz - rc) + nz * rc, nx, nz]); }
  const uvF = (x, z) => [x / W + 0.5, 0.5 - z / H], uvB = (x, z) => [0.5 - x / W, 0.5 - z / H];
  function face(up) { const sh = new THREE.Shape(per.map((p) => new THREE.Vector2(p[0], up ? -p[1] : p[1]))), g = new THREE.ShapeGeometry(sh, 1); g.rotateX(up ? -Math.PI / 2 : Math.PI / 2); g.translate(0, up ? T : 0, 0);
    const ps = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < ps.count; i++) { const q = (up ? uvF : uvB)(ps.getX(i), ps.getZ(i)); uv.setXY(i, q[0], q[1]); } return g; }
  function rim(up) { const RS = 5, n = per.length, pos = [], nor = [], uv = [], idx = []; let run = 0;
    for (let i = 0; i <= n; i++) { const p = per[i % n], p0 = per[(i + n - 1) % n]; if (i) run += Math.hypot(p[0] - p0[0], p[1] - p0[1]); for (let j = 0; j <= RS; j++) { const a = (up ? 0 : Math.PI / 2) + j / RS * Math.PI / 2, s = Math.sin(a), c = Math.cos(a), x = p[0] + p[2] * e * s, z = p[1] + p[3] * e * s;
      pos.push(x, e + e * c, z); nor.push(p[2] * s, c, p[3] * s); uv.push(run / 0.0286, a * e / 0.0286); } }
    for (let i = 0; i < n; i++) for (let j = 0; j < RS; j++) { const a = i * (RS + 1) + j, b = a + RS + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); return g; }
  const board = new THREE.Group(); board.name = 'board'; root.add(board);
  for (const [g, m, n] of [[face(true), mFront, 'front'], [rim(true), mPlastic, 'rimFront'], [face(false), mBack, 'back'], [rim(false), mPlastic, 'rimBack']]) { const q = new THREE.Mesh(geo(g), m); q.name = n; board.add(q); }

  // ---- лист А4: лежит на доске, у зажима поднимается на поддон; правый нижний угол чуть отошёл (как на фото бумаги)
  const SW = C.SHEET[0], SH = C.SHEET[1], sz0 = C.SHEET_Z / MM, sx0 = (BWm - SW / MM) / 2, REST = T + 0.00025, UP = 0.00075;
  const ss = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
  const sheetY = (xmm, zmm) => { const dx = (sx0 + SW / MM - xmm), dz = (sz0 + SH / MM - zmm), c = Math.max(0, 1 - Math.hypot(dx, dz) / 34); return REST + UP * (1 - ss(C.TRAY[3] + 1, C.TRAY[3] + 20, zmm)) + 0.0016 * c * c; };
  function lay(x0, z0, w, h, nx, nz, lift) { const g = new THREE.PlaneGeometry(w * MM, h * MM, nx, nz); g.rotateX(-Math.PI / 2); g.translate(X(x0 + w / 2), 0, Z(z0 + h / 2));
    const ps = g.attributes.position; for (let i = 0; i < ps.count; i++) ps.setY(i, sheetY(ps.getX(i) / MM + BWm / 2, ps.getZ(i) / MM + BHm / 2) + lift); g.computeVertexNormals(); return g; }
  const TOP = 0.0002;      /* верхний лист лежит на нижнем; нижний чуть сдвинут — видна вторая кромка */
  const sheet2 = mesh(lay(sx0, sz0, SW / MM, SH / MM, 20, 32, 0).translate(0.0009, 0, 0.0007), mSheet2, 'sheet2'), sheet = mesh(lay(sx0, sz0, SW / MM, SH / MM, 20, 32, TOP), mSheet, 'sheet');
  const shG = new THREE.PlaneGeometry(SW + 0.009, SH + 0.009).rotateX(-Math.PI / 2).translate(X(sx0) + SW / 2, T + 0.00006, Z(sz0) + SH / 2); { const ps = shG.attributes.position, uv = shG.attributes.uv; for (let i = 0; i < ps.count; i++) uv.setXY(i, ...uvF(ps.getX(i), ps.getZ(i))); }
  const shSheet = mesh(shG, mShSheet, 'shadowSheet');      /* мягкая тень листа на доске; плоскость — лист с полем 4,5 мм, внутри контура доски (в силуэт вещи не добавляет углов) */
  const shClip = mesh(lay(sx0, sz0, SW / MM, 46, 20, 8, TOP + 0.00007), mShClip, 'shadowClip');                                                  /* тень валика и скобы на листе */
  shSheet.renderOrder = 1; shClip.renderOrder = 2;

  // ---- зажим: поддон на заклёпках (фото сверху), валик, скоба, ушко
  const clip = new THREE.Group(); clip.name = 'clip'; root.add(clip);
  const planar = (g, b) => { const ps = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < ps.count; i++) uv.setXY(i, (ps.getX(i) - X(b[0])) / ((b[2] - b[0]) * MM), 1 - (ps.getZ(i) - Z(b[1])) / ((b[3] - b[1]) * MM)); return g; };
  { const b = C.TRAY, g = new THREE.BoxGeometry((b[2] - b[0]) * MM, 0.0008, (b[3] - b[1]) * MM); g.translate(X((b[0] + b[2]) / 2), T + 0.0004, Z((b[1] + b[3]) / 2)); const q = new THREE.Mesh(geo(planar(g, b)), [mMetal, mMetal, mTray, mMetal, mMetal, mMetal]); q.name = 'tray'; clip.add(q); }
  const b2 = C.TUBE, tr = (b2[3] - b2[1]) / 2 * MM, TS = 0.62, ty = T + 0.0008 + tr * TS;
  { const g = new THREE.CylinderGeometry(tr, tr, (b2[2] - b2[0]) * MM, 28, 1, false); g.rotateZ(Math.PI / 2); g.scale(1, TS, 1); g.translate(X((b2[0] + b2[2]) / 2), ty, Z((b2[1] + b2[3]) / 2)); { const ps = g.attributes.position, uv = g.attributes.uv, zc = Z((b2[1] + b2[3]) / 2); for (let i = 0; i < ps.count; i++) { let f = Math.atan2(ps.getZ(i) - zc, (ps.getY(i) - ty) / TS); if (Math.abs(f) > Math.PI / 2) f = Math.sign(f) * (Math.PI - Math.abs(f)); uv.setXY(i, (ps.getX(i) - X(b2[0])) / ((b2[2] - b2[0]) * MM), 0.5 - f / Math.PI); } }      /* фото валика развёрнуто по дуге (не «в лоб»): на боках не тянется */
    const q = new THREE.Mesh(geo(g), [mTube, mMetal, mMetal]); q.name = 'tube'; clip.add(q); }
  { const w = C.WIRE, r = w.d / 2 * MM, hp = (zmm) => sheetY(BWm / 2, zmm) + TOP + r + 0.00005, V = (x, y, z) => new THREE.Vector3(X(x), y, Z(z)), yf = hp(w.zf), P = [];
    const leg = (x, s) => [V(x + s * 4, ty, w.z0), V(x + s * 1.2, ty, w.z0), V(x, ty, w.z0 + 1.2), V(x, ty - 0.0004, w.z0 + 5), V(x, yf + 0.0009, w.zf - 9), V(x, yf, w.zf - 2), V(x + s * 0.5, yf, w.zf - 0.6), V(x + s * 2, yf, w.zf)];
    P.push(...leg(w.xl, 1), V((w.xl + w.xr) / 2, yf, w.zf), ...leg(w.xr, -1).reverse());
    const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P, false, 'catmullrom', 0.12), 160, r, 10, false); g.attributes.uv.array.forEach((v, i, a) => { if (i % 2 === 0) a[i] = v * 14; }); const q = new THREE.Mesh(geo(g), mMetal); q.name = 'wire'; clip.add(q); }
  { const b = C.TAB, hl = C.HOLE, sh = new THREE.Shape(), x0 = X(b[0]), x1 = X(b[2]), y0 = -Z(b[3]), y1 = -Z(b[1]), r = 0.0022;
    sh.moveTo(x0, y0); sh.lineTo(x1, y0); sh.lineTo(x1, y1 - r); sh.quadraticCurveTo(x1, y1, x1 - r, y1); sh.lineTo(x0 + r, y1); sh.quadraticCurveTo(x0, y1, x0, y1 - r); sh.lineTo(x0, y0);
    const hp = new THREE.Path(); hp.absarc(X(hl[0]), -Z(hl[1]), hl[2] * MM, 0, Math.PI * 2, true); sh.holes.push(hp);
    const g = new THREE.ExtrudeGeometry(sh, { depth: 0.0006, bevelEnabled: false, curveSegments: 20 }); g.rotateX(-Math.PI / 2); g.translate(0, T + 0.00002, 0); const q = new THREE.Mesh(geo(planar(g, b)), mTab); q.name = 'tab'; clip.add(q); }

  let pg = 1; function setPage(n) { pg = n === 2 ? 2 : 1; mSheet.map = tSheet[pg - 1]; mSheet2.map = tSheet[2 - pg]; mSheet.normalMap = mSheet2.normalMap = tSheetN; mSheet.needsUpdate = mSheet2.needsUpdate = true; sheet.visible = sheet2.visible = shSheet.visible = shClip.visible = true; if (o.onChange) o.onChange(); return pg; }
  function setSheet(t, q = {}) { const on = t !== null; sheet.visible = sheet2.visible = shSheet.visible = shClip.visible = on; if (t) { mSheet.map = t; if (q.normalMap !== undefined) mSheet.normalMap = q.normalMap; mSheet.needsUpdate = true; }      /* рельеф бумаги остаётся свой, если не дан другой */ if (o.onChange) o.onChange(); }
  const ready = Promise.all(loads).then(() => true);
  function loadMapSet(set) { if (set === mapSet) return Promise.resolve(true); mapSet = set; root.userData.mapSet = set; return Promise.all(texReg.map((q) => loadInto(q.t, url(q.file, set)))).then(() => true); }
  function dispose() { for (const d of disposables) d.dispose(); }
  Object.assign(root.userData, { ready, loadMapSet, mapSet, setSheet, setPage, page: () => pg, pages: 2, dispose, dims: { w: W, h: H, t: T, top: ty + tr * TS, sheet: [X(sx0), Z(sz0), SW, SH] }, parts: { board, sheet, sheet2, clip } });
  return root;
}
