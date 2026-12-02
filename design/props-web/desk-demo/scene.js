// scene.js — демо стола следователя, вариант DM-1: формы кодом (02.12.2026).
// Цель автора: «максимальный реализм и красота, как на референсе» (эталон K7, ART-49). Устройство — по образцу «Room at Dawn»:
// у каждой кромки фаска, свет комнаты запечён слоями (отражённый), отражения привязаны к стенам, сверху — плёночный слой.
// Здесь — только формы и имена материалов; поверхности (фото-карты) надевает страница по имени материала (mats.js).
// Единицы — метры. Оси: X — вправо, Y — вверх, +Z — к сидящему. Столешница — y = 0,77; стена с доской — z = −0,5.
// buildScene(THREE) → { group, lights, parts } ; меш с userData.noBake в запекание не идёт (стекло, свечение, цепочка).
// k — рама как на принятом эталоне K7 (автор 03.12): четыре светлые планки 25 мм с выпуклой лицевой стороной, стыки на углах под 45° видны.
// Рамы доски (профиль: [расстояние от проёма наружу, высота над стеной], м). a, b — деревянная рейка 24 мм; c — принятая автором 03.12: тёмный орех, рейка 15 мм («тоньше процентов на 35–40»); d — алюминиевый профиль 16 мм; old — прежний багет (отклонён автором 03.12).
const lath = (w, h) => [[0, 0.008], [0, h - 0.0018], [0.0018, h], [w - 0.003, h], [w - 0.0008, h - 0.0012], [w, h - 0.004], [w, 0]];
export const FRAMES = { k: { prof: [[0, 0.008], [0, 0.0165], [0.0015, 0.0185], [0.005, 0.0198], [0.011, 0.0202], [0.017, 0.0192], [0.0215, 0.0165], [0.0245, 0.012], [0.0255, 0.007], [0.0255, 0]] }, a: { prof: lath(0.024, 0.017) }, b: { prof: lath(0.024, 0.017) }, c: { prof: lath(0.015, 0.0145) }, d: { prof: [[0, 0.008], [0, 0.0125], [0.002, 0.014], [0.006, 0.014], [0.0075, 0.0165], [0.0135, 0.0165], [0.0155, 0.0145], [0.016, 0.011], [0.016, 0]] },
  old: { prof: [[0, 0.008], [0, 0.015], [0.003, 0.018], [0.012, 0.019], [0.016, 0.0225], [0.023, 0.028], [0.034, 0.03], [0.044, 0.029], [0.049, 0.025], [0.05, 0]] } };
export const S = {
  top: 0.77, deskW: 1.9, deskD: 0.94, wallZ: -0.5, half: 2.1, back: 3.0, h: 2.7,
  // board.sheets: пустые листы на булавках формой; иначе доска — картинка по эталону (фон демо)
  // Доска — по рамке автора (03.12): шире, чем в игре, — 1,53 × 0,62 м, низ в 12 см над столом. Лампа и монитор — по обмеру эталона K7.
  board: { w: 1.53, h: 0.62, y: 1.199 }, lamp: { x: -0.44, z: -0.36, ry: 0.6 }, mon: { x: 0.47, z: -0.27, ry: -0.24, k: 0.9 }, dev: { x: 0.04, z: 0.33, ry: 0.5 },
  // Раскладка — по столу игры (room/decor.ts): слева у стены лоток «Входящие», правее лампа; справа у стены монитор на дисководе, ближе и правее — телефон;
  // спереди — ряд папок и листов. Стол в демо уже (1,9 м вместо 2,2 м): при принятой камере иначе вешалка и картотека не попадают в кадр. Вещи повёрнуты к сидящему.
  tray: { x: -0.72, z: -0.24, ry: 0.1 }, phone: { x: 0.62, z: 0.04, ry: -0.38 }, glass: { x: 0.62, z: 0.25 },
  // Камера эталона: глаз в 15 см над столешницей, в 44 см перед краем стола, смотрит чуть вверх. Основной кадр — как на первом экране (ART-100):
  // доска 62 % ширины, стол у нижней границы, переднего края и кресла не видно. k7 — полный кадр эталона K7 (виден край стола и верх кресла).
  // Объектив «со сдвигом», как у эталона: камера смотрит строго горизонтально (доска остаётся прямоугольником), кадр смещён вверх (shift).
  eye: [0, 0.92, 0.86], look: [0, 0.92, -1], fov: 59.8, shift: 0.3565, k7: { fov: 66.4, shift: 0.1957 },
  // Камера вида «Стол» в игре (deskPose): глаз на 50 см выше столешницы и на 45 см позади ближнего края стола, взгляд вниз настолько,
  // чтобы верх доски был у верхнего края кадра (16,9° при 16 : 9), угол обзора 58,7°. h — высота глаза, z — место по глубине, pitch — наклон.
  // Принятая камера (автор 03.12, вариант 12 из панели «Камера»; вариант 1 с углом 60° отклонён — «слишком сильная перспектива»):
  // глаз в 47 см над столом, в 70 см перед краем стола, вниз 11°, угол 45°.
  cam: { h: 1.24, z: 1.17, pitch: -11, fov: 45 }, camGame: { h: 1.27, z: 0.85, pitch: -16.9, fov: 58.7 }, box: { min: [-2.1, 0, -0.5], max: [2.1, 2.7, 3.0], pos: [0, 1.15, 0.4] },
};
// имя материала → цвет (sRGB, средний цвет поверхности — он же даёт цвет отражённому свету), шероховатость, металл
export const MATS = {
  wall: [0x565b51, 0.93, 0], floor: [0x2a2622, 0.8, 0], ceil: [0x6a6a64, 0.95, 0], wood_top: [0x3d2a1c, 0.38, 0], wood_dark: [0x2a1c12, 0.5, 0],
  cork: [0xa87e4f, 0.95, 0], frame: [0x9a7a52, 0.5, 0], frame_joint: [0x24160c, 0.8, 0], paper: [0xe6dfcc, 0.82, 0], note: [0xd9c65a, 0.85, 0], photo: [0x7b7972, 0.5, 0],
  card: [0xc9b384, 0.78, 0], brass: [0xb08d57, 0.26, 1], lamp_brass: [0x9c8450, 0.32, 1], lamp_bead: [0x9c8450, 0.3, 1], shade_glass: [0x12843a, 0.12, 0], shade_rim: [0x1c7a40, 0.15, 0], shade_in: [0xf2efe6, 0.55, 0],
  plastic: [0x161718, 0.55, 0], plastic_btn: [0x232425, 0.45, 0], screen: [0x050607, 0.3, 0], steel: [0x6d7072, 0.5, 0.6], cab: [0x9c8f86, 0.55, 0], tray: [0x7d8386, 0.3, 0], whisky: [0x8a5a20, 0.15, 0], binder: [0x8b8a84, 0.7, 0],
  binder2: [0x7a5a3a, 0.7, 0], pc_front: [0x1c1c1d, 0.55, 0], pc_steel: [0x1a1a1a, 0.5, 0], pc_btn: [0x1a1a1c, 0.45, 0], pc_tag: [0xb4b4b0, 0.4, 0], pc_dark: [0x060606, 0.85, 0], blind: [0x34342f, 0.6, 0], coat: [0x8a7a5c, 0.9, 0], chair: [0x151312, 0.6, 0], pin: [0xd8d2c0, 0.35, 0],
};

export function buildScene(THREE, opts = {}) {
  const g = new THREE.Group(); g.name = 'desk_demo';
  const M = {}; for (const k in MATS) { M[k] = new THREE.MeshStandardMaterial({ color: MATS[k][0], roughness: MATS[k][1], metalness: MATS[k][2] }); M[k].name = k; }
  let n = 0, seed = 2009;
  const rnd = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const rr = (a, b) => a + (b - a) * rnd();
  const add = (geo, m, name, x = 0, y = 0, z = 0, o = {}) => { const e = new THREE.Mesh(geo, m); e.name = name + '_' + (n++); e.position.set(x, y, z); if (o.rot) e.rotation.set(...o.rot); e.castShadow = o.cast !== false; e.receiveShadow = true; if (o.noBake) e.userData.noBake = true; (o.parent || g).add(e); return e; };

  // ---------- помощники формы
  const rrect = (w, h, r) => { const s = new THREE.Shape(), x = -w / 2, y = -h / 2; r = Math.min(r, w / 2 - 1e-5, h / 2 - 1e-5);
    s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0, false); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2, false);
    s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI, false); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5, false); return s; };
  // UV в метрах по главной оси нормали — для плиток поверхности (доля плитки задаёт материал)
  const uvMeters = (geo) => { geo.computeVertexNormals(); const p = geo.attributes.position, nn = geo.attributes.normal, uv = new THREE.BufferAttribute(new Float32Array(p.count * 2), 2);
    for (let i = 0; i < p.count; i++) { const ax = Math.abs(nn.getX(i)), ay = Math.abs(nn.getY(i)), az = Math.abs(nn.getZ(i));
      if (ay >= ax && ay >= az) uv.setXY(i, p.getX(i), -p.getZ(i)); else if (ax >= az) uv.setXY(i, p.getZ(i), p.getY(i)); else uv.setXY(i, p.getX(i), p.getY(i)); }
    geo.setAttribute('uv', uv); return geo; };
  // ящик w × h × d со скруглёнными рёбрами (фаска b по всем кромкам; r — радиус углов в плане, по умолчанию = b)
  const rbox = (w, h, d, b = 0.003, r = b, seg = 3) => { b = Math.min(b, w / 2.2, h / 2.2, d / 2.2);
    const geo = new THREE.ExtrudeGeometry(rrect(w - 2 * b, d - 2 * b, Math.max(r - b, 0.0005)), { depth: h - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: seg, curveSegments: 6 });
    geo.rotateX(-Math.PI / 2); geo.translate(0, -h / 2 + b, 0); return uvMeters(geo); };           // плоскость выдавливания — XZ, высота — по Y
  const merge = (list) => { let nv = 0, ni = 0; for (const q of list) { nv += q.attributes.position.count; ni += q.index.count; } const pos = new Float32Array(nv * 3), idx = new Uint32Array(ni); let v = 0, k = 0;
    for (const q of list) { pos.set(q.attributes.position.array, v * 3); for (let i = 0; i < q.index.count; i++) idx[k++] = q.index.array[i] + v; v += q.attributes.position.count; }
    const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.BufferAttribute(pos, 3)); ge.setIndex(new THREE.BufferAttribute(idx, 1)); return ge; };
  const lathe = (pts, seg = 48) => uvMeters(new THREE.LatheGeometry(pts.map((p) => new THREE.Vector2(p[0], p[1])), seg));
  const T = S.top, WZ = S.wallZ, H = S.h;

  // ---------- комната (фон и отражённый свет): пол, потолок, стены, окно справа, дверь слева
  add(uvMeters(new THREE.BoxGeometry(2 * S.half, 0.1, S.back - WZ)), M.floor, 'floor', 0, -0.05, (S.back + WZ) / 2);
  add(uvMeters(new THREE.BoxGeometry(2 * S.half, 0.1, S.back - WZ)), M.ceil, 'ceiling', 0, H + 0.05, (S.back + WZ) / 2);
  add(uvMeters(new THREE.BoxGeometry(2 * S.half + 0.2, H, 0.1)), M.wall, 'wall_board', 0, H / 2, WZ - 0.05);
  add(uvMeters(new THREE.BoxGeometry(2 * S.half + 0.2, H, 0.1)), M.wall, 'wall_door', 0, H / 2, S.back + 0.05);
  add(uvMeters(new THREE.BoxGeometry(0.1, H, S.back - WZ)), M.wall, 'wall_left', -S.half - 0.05, H / 2, (S.back + WZ) / 2);
  { const zc = 0.9, ww = 1.2, y0 = 0.95, y1 = 2.25, len = S.back - WZ, x = S.half + 0.05, wb = (w, h, d) => uvMeters(new THREE.BoxGeometry(w, h, d));
    add(wb(0.1, y0, len), M.wall, 'wall_right_low', x, y0 / 2, (S.back + WZ) / 2); add(wb(0.1, H - y1, len), M.wall, 'wall_right_top', x, (H + y1) / 2, (S.back + WZ) / 2);
    add(wb(0.1, y1 - y0, zc - ww / 2 - WZ), M.wall, 'wall_right_a', x, (y0 + y1) / 2, (WZ + zc - ww / 2) / 2); add(wb(0.1, y1 - y0, S.back - zc - ww / 2), M.wall, 'wall_right_b', x, (y0 + y1) / 2, (S.back + zc + ww / 2) / 2); }
  add(rbox(0.05, 2.05, 0.9, 0.004), M.wood_dark, 'door', -S.half + 0.03, 1.025, 2.2);
  // жалюзи в окне справа: от них ночной свет ложится полосами (ART-100); само окно в кадр стола не попадает
  { const zc = 0.9, ww = 1.2, y0 = 0.95, y1 = 2.25, pitch = 0.09, bl = []; for (let y = y0 + 0.03; y < y1; y += pitch) bl.push(new THREE.BoxGeometry(0.075, 0.0018, ww).rotateZ(-0.2).translate(S.half - 0.035, y, zc));
    add(uvMeters(merge(bl)), M.blind, 'blinds', 0, 0, 0); }

  // ---------- доска: пробка с листами (одна картинка — фон демо; в игре на их месте карточки игры), рама с профилем и срезанными под 45° углами
  { const B = S.board;
    add(new THREE.PlaneGeometry(B.w + 0.004, B.h + 0.004), M.cork, 'board_cork', 0, B.y, WZ + 0.008);
    // рама: профиль [расстояние от проёма наружу, высота над стеной], обводится по четырём сторонам; у каждой стороны волокно идёт вдоль неё
    // Рама — как на принятых эталонах (K7, ART-100): узкая плоская рейка со скруглённой кромкой, без багетного профиля. Варианты — FRAMES.
    const prof = (FRAMES[opts.frame] || FRAMES.k).prof;
    const pos = [], uv = [], idx = [], corner = (i, d) => { const W2 = B.w / 2 + d, H2 = B.h / 2 + d; return [[-W2, -H2], [W2, -H2], [W2, H2], [-W2, H2]][i % 4]; };
    let plen = [0]; for (let k = 1; k < prof.length; k++) plen.push(plen[k - 1] + Math.hypot(prof[k][0] - prof[k - 1][0], prof[k][1] - prof[k - 1][1]));
    for (let i = 0; i < 4; i++) { const v0 = pos.length / 3, horiz = i % 2 === 0;
      for (let k = 0; k < prof.length; k++) for (const e of [0, 1]) { const c = corner(i + e, prof[k][0]); pos.push(c[0], c[1], prof[k][1]); uv.push((horiz ? c[0] : c[1]) / 0.8 + i * 0.37, 0.08 + 0.84 * plen[k] / plen[plen.length - 1]); }      // вдоль планки — волокно, поперёк — вся ширина доски-рейки
      for (let k = 0; k < prof.length - 1; k++) { const a = v0 + k * 2, b = a + 1, d = a + 2, c = a + 3; idx.push(a, c, b, a, d, c); } }
    const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); fg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); fg.setIndex(idx); fg.computeVertexNormals();
    add(fg, M.frame, 'board_frame', 0, B.y, WZ);
    // стыки планок на углах: тонкая тёмная щель по диагонали, повторяет профиль
    { const jp = [], ji = []; for (let i = 0; i < 4; i++) { const sx = i === 0 || i === 3 ? -1 : 1, sy = i < 2 ? -1 : 1, dx = -sy * 0.00045, dy = sx * 0.00045, v0 = jp.length / 3;
        for (let k = 1; k < prof.length - 1; k++) { const c = corner(i, prof[k][0]); jp.push(c[0] - dx, c[1] - dy, prof[k][1] + 0.00012, c[0] + dx, c[1] + dy, prof[k][1] + 0.00012); }
        for (let k = 0; k < prof.length - 3; k++) { const a = v0 + k * 2; ji.push(a, a + 1, a + 3, a, a + 3, a + 2, a, a + 3, a + 1, a, a + 2, a + 3); } }
      const jg = new THREE.BufferGeometry(); jg.setAttribute('position', new THREE.Float32BufferAttribute(jp, 3)); jg.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(jp.length / 3 * 2), 2)); jg.setIndex(ji); jg.computeVertexNormals();
      for (let k = 0; k < jg.attributes.normal.count; k++) jg.attributes.normal.setXYZ(k, 0, 0, 1); add(jg, M.frame_joint, 'board_joint', 0, B.y, WZ); }
  }

  // ---------- стол: столешница со скруглённой кромкой, тумбы, царга
  { const top = new THREE.ExtrudeGeometry(rrect(S.deskW - 0.02, S.deskD - 0.02, 0.012), { depth: 0.022, bevelEnabled: true, bevelThickness: 0.009, bevelSize: 0.009, bevelSegments: 5, curveSegments: 8 });
    top.rotateX(-Math.PI / 2); top.translate(0, -0.031, 0); top.computeVertexNormals();
    const p = top.attributes.position, nn = top.attributes.normal, uv = top.attributes.uv;                // фото столешницы — видом сверху; кромка берёт его край
    for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / S.deskW + 0.5 + nn.getX(i) * 0.004, 0.5 - p.getZ(i) / S.deskD + nn.getZ(i) * 0.008 + (nn.getY(i) < 0.5 ? p.getY(i) * 0.15 : 0));
    add(top, M.wood_top, 'desk_top', 0, T, 0);
    for (const sx of [-1, 1]) add(rbox(0.5, T - 0.06, S.deskD - 0.1, 0.004), M.wood_dark, 'desk_ped', sx * (S.deskW / 2 - 0.27), (T - 0.06) / 2 + 0.012, 0);
    add(rbox(S.deskW - 1.0, 0.45, 0.02, 0.003), M.wood_dark, 'desk_panel', 0, T - 0.3, -S.deskD / 2 + 0.06);
    add(rbox(0.56, 0.5, 0.09, 0.03, 0.05), M.chair, 'chair_back', 0, 0.56, 0.9, { rot: [-0.12, 0, 0] }); add(rbox(0.5, 0.08, 0.48, 0.03, 0.05), M.chair, 'chair_seat', 0, 0.47, 0.62); }

  // ---------- лампа-«банкир» (третья версия, по фото R15 и снимкам автора): ступенчатое основание с колонной, прямая стойка входит
  // в колпак снизу, колпак — вытянутый купол зелёного стекла с белым нутром, по торцам ручки-шарики, колба выглядывает из-под кромки
  const LS = 0.95, lamp = new THREE.Group(); lamp.name = 'lamp'; lamp.position.set(S.lamp.x, T, S.lamp.z); lamp.rotation.y = S.lamp.ry; lamp.scale.setScalar(LS); g.add(lamp);
  const SH = { A: 0.130, B: 0.086, C: 0.066, rim: 0.300, yp: 0.036, z: 0.030, tilt: -0.09, th: 0.0036, e1: 0.60, e2: 0.76 };
  const BULB = [0, SH.rim + 0.014, SH.z + 0.015];                                // центр колбы в осях лампы
  const atlas = { h: 1024, rows: new Float32Array(1024).fill(1), next: 8 };     // «карта патины»: строка = высота на профиле детали
  { const L = { parent: lamp }, mm = 0.001;
    // тело вращения с развёрткой «угол — высота по профилю» и своей полосой в карте патины: темнее во впадинах, светлее на рёбрах
    const turned = (prof, seg = 72) => { const n = prof.length, k = new Float32Array(n), band = Math.max(8, Math.min(420, Math.round(n * 7))), v0 = atlas.next; atlas.next += band + 6;
      for (let i = 1; i < n - 1; i++) { const ax = prof[i][0] - prof[i - 1][0], ay = prof[i][1] - prof[i - 1][1], bx = prof[i + 1][0] - prof[i][0], by = prof[i + 1][1] - prof[i][1];
        const la = Math.hypot(ax, ay) || 1, lb = Math.hypot(bx, by) || 1; k[i] = Math.max(-1, Math.min(1, (ax * by - ay * bx) / (la * lb))); }
      const sm = k.map((_, i) => 0.5 * k[i] + 0.25 * (k[i - 1] || 0) + 0.25 * (k[i + 1] || 0)), val = sm.map((c) => (c < 0 ? 1 + 0.75 * c : 1 + 0.16 * c));      // впадина — отрицательный поворот профиля
      for (let r = 0; r < band; r++) { const f = r / (band - 1) * (n - 1), i = Math.min(n - 2, Math.floor(f)), t = f - i; atlas.rows[v0 + r] = val[i] * (1 - t) + val[i + 1] * t; }
      const ge = new THREE.LatheGeometry(prof.map((p) => new THREE.Vector2(p[0], p[1])), seg), uv = ge.attributes.uv;
      for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i), (v0 + 0.5 + uv.getY(i) * (band - 1)) / atlas.h); ge.computeVertexNormals(); ge.rotateY(Math.PI); return ge; };     // шов развёртки — к стене
    const plain = (ge) => { const uv = ge.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i), (2 + uv.getY(i) * 3) / atlas.h); return ge; };       // без патины: строки 2…5 карты (чистый металл)
    const arc = (cx, cy, r, a0, a1, n) => Array.from({ length: n + 1 }, (_, i) => { const a = (a0 + (a1 - a0) * i / n) * Math.PI / 180; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; });
    // основание, колонна, шар-шарнир — одним профилем (мм): радиус, высота
    // стойка LM-A (автор 03.12, gen72/LM1 слева): ступенчатое круглое основание, точёная «ваза» с поясками, тонкая прямая колонка до колпака
    const prof = [[0, 0], [68, 0], [72, 1.2], [74, 4.5], [74, 16], [73, 19.5], [70, 22.5], [65, 24.5], [60, 25.6], [57, 26.4], [55.4, 28], [55, 30.5], [54, 33], [51.5, 35.2], [47.5, 36.6], [43.5, 37.4], [38, 38.6], [31, 41.2], [24.5, 45.4], [19.5, 51],
      [16.3, 57.5], [14.6, 63], [14.2, 66], [15, 67.2], [17.2, 68], [17.8, 69.6], [17.2, 71.2], [15, 72], [12.6, 73.4], [11.4, 77], [11, 83], [11.8, 90], [14.2, 99], [17.6, 109], [20.2, 119], [21, 127], [20.4, 135], [18.4, 142.5], [15.6, 149], [13, 154],
      [11.9, 158], [12.4, 160], [15.6, 161.2], [16.6, 162.8], [16.6, 164.4], [15.6, 166], [12.4, 167], [10, 168.4], [9.4, 171], [8, 172.6], [7, 173.2]].map((q) => [q[0] * mm, q[1] * mm]);
    add(turned(prof, 96), M.lamp_brass, 'lamp_base', 0, 0, 0, L);
    const hy = BULB[1], hz0 = SH.z - 0.046, hz1 = SH.z - 0.012;                 // патрон: латунный стакан, ось — к сидящему
    add(plain(new THREE.CylinderGeometry(0.007, 0.007, hy - 0.0165 - 0.172, 28, 1, true)), M.lamp_brass, 'lamp_stem', 0, (hy - 0.0165 + 0.172) / 2, 0, L);
    add(turned([[0, -0.019], [0.0145, -0.019], [0.0168, -0.0172], [0.0175, -0.015], [0.0175, 0.0135], [0.0162, 0.0152], [0.0162, 0.0168], [0.0135, 0.0185], [0.0128, 0.021], [0, 0.021]], 40).rotateX(Math.PI / 2), M.lamp_brass, 'lamp_socket', 0, hy, (hz0 + hz1) / 2, L);
    add(turned([[0.007, -0.004], [0.0102, -0.003], [0.0114, 0], [0.0102, 0.003], [0.007, 0.004]], 28), M.lamp_brass, 'lamp_collar', 0, hy - 0.019, 0, L);
    // планка внутри колпака: держит стекло за торцевые ручки
    add(plain(new THREE.BoxGeometry(2 * SH.A - 0.012, 0.0028, 0.012)), M.lamp_brass, 'lamp_bar', 0, SH.rim + SH.yp + 0.0016, SH.z, L);
    const hood = new THREE.Group(); hood.name = 'lamp_hood'; hood.position.set(0, SH.rim + SH.yp, SH.z); hood.rotation.x = SH.tilt; lamp.add(hood);
    // колпак: половина «суперэллипсоида» — в плане скруглённый прямоугольник, сверху почти плоский, торцы круто закруглены; низ — в одной плоскости
    const NU = 96, NV = 56, sp = (A, B, C, i, j) => { const a = Math.PI * i / NU, f = (j / NV - 0.5) * Math.PI, ca = Math.cos(a), k = Math.pow(Math.max(Math.sin(a), 0), SH.e1), cf = Math.max(Math.cos(f), 0), sf = Math.sin(f);
      return [-Math.sign(ca) * A * Math.pow(Math.abs(ca), SH.e1), B * k * Math.pow(cf, SH.e2) - SH.yp, C * k * Math.sign(sf) * Math.pow(Math.abs(sf), SH.e2)]; };
    const grid = (pt, nu, nv, flip) => { const pos = [], uv = [], idx = []; for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) { pos.push(...pt(i, j)); uv.push(i / nu, j / nv); }
      for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const p0 = i * (nv + 1) + j, p1 = p0 + nv + 1; flip ? idx.push(p0, p0 + 1, p1, p1, p0 + 1, p1 + 1) : idx.push(p0, p1, p0 + 1, p1, p1 + 1, p0 + 1); }
      const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); ge.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); ge.setIndex(idx); ge.computeVertexNormals(); return ge; };
    const O = [SH.A, SH.B, SH.C], I = [SH.A - SH.th, SH.B - SH.th, SH.C - SH.th];
    add(grid((i, j) => sp(...O, i, j), NU, NV, true), M.shade_glass, 'lamp_shade_out', 0, 0, 0, { parent: hood });
    add(grid((i, j) => sp(...I, i, j), NU, NV, false), M.shade_in, 'lamp_shade_in', 0, 0, 0, { parent: hood });
    for (const e of [0, NV]) { const rim = add(grid((i, j) => sp(...(j ? I : O), i, e), NU, 1, e === 0), M.shade_rim, 'lamp_shade_rim', 0, 0, 0, { parent: hood }); rim.material.side = THREE.DoubleSide; }
    // торцевые ручки: кольца и шарик
    const knob = [[0, -0.004], [0.0112, -0.004], [0.0126, -0.002], [0.0126, 0.0014], [0.0106, 0.0028], [0.0106, 0.0042], [0.0121, 0.0052], [0.0121, 0.0072], [0.0106, 0.0082], [0.0106, 0.0096], [0.0121, 0.0106], [0.0121, 0.0126], [0.0088, 0.0142], [0.0064, 0.0158],
      ...arc(0, 0.0232, 0.0089, -52, 90, 12)];
    for (const s of [-1, 1]) add(turned(knob, 36).rotateZ(-s * Math.PI / 2), M.lamp_brass, 'lamp_knob', s * SH.A * 0.984, 0, 0, { parent: hood });
    // колба: матовый шар 45 мм, смотрит к сидящему и на сантиметр выглядывает из-под кромки (как на фото R15-07)
    const bp = [[0.0125, 0], [0.0128, 0.006], [0.015, 0.011], [0.0195, 0.016], [0.0222, 0.022], [0.0225, 0.027], [0.0214, 0.035], [0.0172, 0.0425], [0.0098, 0.0482], [0, 0.0498]];
    const bulb = add(new THREE.LatheGeometry(bp.map((p) => new THREE.Vector2(p[0], p[1])), 32).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0xd9d4c8, roughness: 0.6, emissive: new THREE.Color(1.0, 0.84, 0.58), emissiveIntensity: 0 }), 'lamp_bulb', 0, hy, hz1, { parent: lamp, noBake: true, cast: false });
    bulb.material.name = 'bulb'; bulb.userData.bulb = true;
    // цепочка выключателя: шарики и колокольчик на конце — одной сеткой (она неподвижна и идёт в запекание: от неё есть тень)
    const beads = 40, cx = 0.086, cy0 = SH.rim + 0.02, cg = []; for (let i = 0; i < beads; i++) cg.push(new THREE.SphereGeometry(0.0016, 10, 8).translate(cx, cy0 - i * 0.0046, SH.z));
    cg.push(new THREE.LatheGeometry([[0.0008, 0.002], [0.0024, 0.001], [0.0034, -0.003], [0.0052, -0.0072], [0.0064, -0.0092], [0.0058, -0.0098], [0, -0.0094]].map((p) => new THREE.Vector2(p[0], p[1])), 20).translate(cx, cy0 - beads * 0.0046, SH.z));
    const chain = merge(cg); chain.computeVertexNormals(); chain.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(chain.attributes.position.count * 2).fill(3.5 / atlas.h), 2));
    add(chain, M.lamp_bead, 'lamp_chain', 0, 0, 0, L); }
  const lc = Math.cos(S.lamp.ry), ls = Math.sin(S.lamp.ry), LW = (p) => [S.lamp.x + (p[0] * lc + p[2] * ls) * LS, T + p[1] * LS, S.lamp.z + (-p[0] * ls + p[2] * lc) * LS];   // точка лампы → мир

  // ---------- компьютер бюро под монитором (автор 03.12, вид PC4-N): плоский блок 34 × 9,3 × 30 см — стальной кожух и пластиковая
  // передняя панель. Панель — фото анфас (GEN73 PF1) одной картинкой: все детали стоят по его разметке (доли кадра u, vt — сверху),
  // у крупного рельефа своя геометрия: утопленное поле, дверца лотка, синяя кнопка лотка, прорези насквозь, гнёзда USB.
  // Кнопка питания — маленькая, 9 мм в синем кольце (автор: «в разы меньше»); рядом зелёный огонёк. Белых сколов нет.
  const PCD = { w: 0.34, h: 0.093, d: 0.30, foot: 0.004 };
  { const pc = new THREE.Group(); pc.name = 'pc'; pc.position.set(S.mon.x, T + PCD.foot + PCD.h / 2, S.mon.z); pc.rotation.y = S.mon.ry; g.add(pc);
    const P = { parent: pc }, W = PCD.w, Hb = PCD.h, D = PCD.d, zf = D / 2, bz = 0.012, rec = 0.0025, b = 0.0005;
    const X = (u) => (u - 0.5) * W, Y = (vt) => (0.5 - vt) * Hb;
    const proj = (geo) => { const q = geo.attributes.position, uv = new THREE.BufferAttribute(new Float32Array(q.count * 2), 2); for (let i = 0; i < q.count; i++) uv.setXY(i, q.getX(i) / W + 0.5, q.getY(i) / Hb + 0.5); geo.setAttribute('uv', uv); geo.computeVertexNormals(); return geo; };
    const hole = (u0, vt0, u1, vt1, r) => new THREE.Path(rrect((u1 - u0) * W, (vt1 - vt0) * Hb, r).getPoints(6).map((v) => new THREE.Vector2(v.x + X((u0 + u1) / 2), v.y + Y((vt0 + vt1) / 2))));
    // накладка: скруглённая плитка по рамке фото, от z0 до z1
    const slab = (u0, vt0, u1, vt1, z0, z1, r = 0.0008) => { const ge = new THREE.ExtrudeGeometry(rrect((u1 - u0) * W - 2 * b, (vt1 - vt0) * Hb - 2 * b, r), { depth: z1 - z0 - b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 2, curveSegments: 5 });
      ge.translate(X((u0 + u1) / 2), Y((vt0 + vt1) / 2), z0); return proj(ge); };
    const REC = [0.037, 0.089, 0.961, 0.687], VENT = { u0: 0.521, du: 0.01877, n: 14, w: 0.0027, vt0: 0.742, vt1: 0.946 }, USB = [[0.811, 0.800, 0.862, 0.891], [0.879, 0.800, 0.9305, 0.891]];
    // кожух: крашеная сталь (плитка 30 см); между кожухом и панелью — щель полмиллиметра
    add(rbox(W, Hb, D - bz - 0.0006, 0.0012), M.pc_steel, 'pc_case', 0, 0, -(bz + 0.0006) / 2, P);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(new THREE.CylinderGeometry(0.009, 0.0095, PCD.foot, 18), M.plastic_btn, 'pc_foot', sx * (W / 2 - 0.03), -Hb / 2 - PCD.foot / 2, sz * (D / 2 - 0.035), P);
    // передняя панель: рамка с вырезами (поле, прорези, гнёзда)
    const fr = rrect(W - 2 * b, Hb - 2 * b, 0.0022); fr.holes.push(hole(...REC, 0.0035));
    for (let i = 0; i < VENT.n; i++) { const u = VENT.u0 + i * VENT.du, hw = VENT.w / W / 2; fr.holes.push(hole(u - hw, VENT.vt0, u + hw, VENT.vt1, VENT.w / 2 - 0.0001)); }
    for (const q of USB) fr.holes.push(hole(...q, 0.0005));
    const bezel = new THREE.ExtrudeGeometry(fr, { depth: bz - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 2, curveSegments: 6 }); bezel.translate(0, 0, zf - bz + b); add(proj(bezel), M.pc_front, 'pc_bezel', 0, 0, 0, P);
    // дно поля и гнёзд — то же фото на 2,5 мм глубже; за прорезями — тёмная пустота корпуса
    const back = rrect(W - 0.004, Hb - 0.004, 0.001), vu0 = VENT.u0 - 0.008, vu1 = VENT.u0 + (VENT.n - 1) * VENT.du + 0.008; back.holes.push(hole(vu0, VENT.vt0 - 0.02, vu1, VENT.vt1 + 0.02, 0.0005));
    add(proj(new THREE.ShapeGeometry(back, 6).translate(0, 0, zf - rec)), M.pc_front, 'pc_panel', 0, 0, 0, P);
    add(new THREE.PlaneGeometry((vu1 - vu0) * W + 0.004, (VENT.vt1 - VENT.vt0 + 0.04) * Hb + 0.004), M.pc_dark, 'pc_vent_dark', X((vu0 + vu1) / 2), Y((VENT.vt0 + VENT.vt1) / 2), zf - 0.009, P);
    // дисковод: лицевая вставка, дверца лотка, синяя кнопка лотка (огонёк диска — на фото)
    add(slab(0.518, 0.142, 0.949, 0.651, zf - rec - b, zf - rec + 0.0005, 0.0012), M.pc_front, 'pc_drive', 0, 0, 0, P);
    add(slab(0.541, 0.187, 0.925, 0.428, zf - rec, zf - rec + 0.0014, 0.001), M.pc_front, 'pc_tray_door', 0, 0, 0, P);
    add(slab(0.871, 0.510, 0.917, 0.574, zf - rec, zf - rec + 0.0019, 0.001), M.pc_front, 'pc_eject', 0, 0, 0, P);
    // кнопка питания: тело вращения 12 мм (кольцо-оправа, синее кольцо, клавиша 9 мм), на нём вырезка кнопки с того же фото
    const bx = X(0.1268), by = (0.6169 - 0.5) * Hb, R = 0.006, mm = 0.001;
    // профиль: [радиус детали, высота, радиус того же места на фото кнопки] (мм) — синее кольцо на детали шире, чем на фото (1 мм), чтобы читалось с места сидящего
    const bq = [[6.3, 0, 6.25], [6.2, 0.5, 6.1], [5.8, 1.0, 5.47], [4.75, 1.0, 4.88], [4.65, 0.2, 4.82], [4.45, 0.2, 4.73], [4.2, 0.6, 4.5], [2.5, 0.85, 2.65], [0, 0.9, 0]], bp = bq.map((q) => new THREE.Vector2(q[0] * mm, q[1] * mm));
    const bg = new THREE.LatheGeometry(bp, 48).rotateX(Math.PI / 2); bg.computeVertexNormals(); { const q = bg.attributes.position, uv = bg.attributes.uv, nr = bq.length;
      for (let i = 0; i < q.count; i++) { const r = Math.hypot(q.getX(i), q.getY(i)), k = r > 1e-7 ? bq[i % nr][2] * mm / r : 0; uv.setXY(i, 0.5 + q.getX(i) * k / (2 * R * 1.08), 0.5 + q.getY(i) * k / (2 * R * 1.08)); } }
    add(bg, M.pc_btn, 'pc_power', bx, by, zf - rec, P);
    const led = add(new THREE.SphereGeometry(0.0013, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x3be06a }), 'pc_led', bx + 0.0125, by, zf - rec - 0.0004, { parent: pc, noBake: true, cast: false }); led.userData.led = true; }

  // ---------- монитор: плоский ЖК 19 дюймов 5 : 4 (ART-92), рамка с утопленным экраном, подставка-пластина; стоит на блоке компьютера.
  // На рамке — только огонёк и наклейка учёта (автор 03.12: кнопки лишние); шея короче прежней: верх монитора почти там же, где на принятой цели
  const mon = new THREE.Group(); mon.name = 'monitor'; mon.position.set(S.mon.x, T + PCD.foot + PCD.h, S.mon.z); mon.rotation.y = S.mon.ry; mon.scale.setScalar(S.mon.k); g.add(mon);
  { const P = { parent: mon }, sw = 0.376, sh = 0.301, bz = 0.019, bb = 0.03, W = sw + 2 * bz, Hh = sh + bz + bb, cy = 0.05 + Hh / 2, tilt = -0.07;
    const head = new THREE.Group(); head.position.set(0, cy, 0); head.rotation.x = tilt; mon.add(head); const HP = { parent: head };
    const fr = rrect(W, Hh, 0.007), hole = new THREE.Path(rrect(sw, sh, 0.002).getPoints(8).map((v) => new THREE.Vector2(v.x, v.y + (bb - bz) / 2))); fr.holes.push(hole);
    const bezel = new THREE.ExtrudeGeometry(fr, { depth: 0.006, bevelEnabled: true, bevelThickness: 0.0016, bevelSize: 0.0016, bevelSegments: 3, curveSegments: 6 }); add(uvMeters(bezel), M.plastic, 'mon_bezel', 0, 0, 0.012, HP);
    const body = new THREE.ExtrudeGeometry(rrect(W, Hh, 0.007), { depth: 0.022, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.0005, bevelSegments: 3, curveSegments: 6 }); add(uvMeters(body), M.plastic, 'mon_body', 0, 0, -0.014, HP);
    const back = new THREE.ExtrudeGeometry(rrect(W * 0.72, Hh * 0.7, 0.03), { depth: 0.026, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 4, curveSegments: 8 }); add(uvMeters(back), M.plastic, 'mon_back', 0, 0, -0.05, HP);
    const scr = add(new THREE.PlaneGeometry(sw + 0.004, sh + 0.004), M.screen, 'mon_screen', 0, (bb - bz) / 2, 0.0125, Object.assign({ cast: false, noBake: true }, HP)); scr.userData.screen = true;
    add(new THREE.PlaneGeometry(0.0415 / S.mon.k, 0.0132 / S.mon.k), M.pc_tag, 'mon_tag', -W / 2 + 0.014 + 0.0208 / S.mon.k, -Hh / 2 + bb / 2 - 0.001, 0.0199, HP);      // наклейка учёта со штрихкодом
    const led = add(new THREE.CircleGeometry(0.0016, 12), new THREE.MeshBasicMaterial({ color: 0x3be06a }), 'mon_led', W / 2 - 0.014, -Hh / 2 + bb / 2 - 0.002, 0.0199, Object.assign({ noBake: true, cast: false }, HP)); led.userData.led = true;
    add(rbox(0.07, 0.07, 0.03, 0.006, 0.012), M.plastic, 'mon_neck', 0, 0.047, -0.045, P);
    add(rbox(0.25, 0.014, 0.19, 0.005, 0.03), M.plastic, 'mon_foot', 0, 0.007, -0.02, P); }

  // ---------- папки на столе: картон с вырезом-язычком, листы внутри; стопка слева и раскрытая работа в центре
  const sheetGeo = (w, d, t, curl, sx = 10, sz = 8) => { const ge = new THREE.BoxGeometry(w, t, d, sx, 1, sz), p = ge.attributes.position, c = rr(0, 6.28);
    for (let i = 0; i < p.count; i++) { const u = p.getX(i) / w, v = p.getZ(i) / d; p.setY(i, p.getY(i) + curl * (u * u * 1.1 + v * v * 0.8) + curl * 0.35 * Math.sin(u * 5 + c) * Math.cos(v * 4 + c)); }
    ge.computeVertexNormals(); const uv = ge.attributes.uv, nn = ge.attributes.normal; for (let i = 0; i < p.count; i++) if (Math.abs(nn.getY(i)) > 0.5) uv.setXY(i, p.getX(i) / w + 0.5, 0.5 - p.getZ(i) / d); else uv.setXY(i, 0.02, 0.02); return ge; };
  // папка: нижняя корка, блок листов одним телом (у его боков есть высота — свет на них ложится честно), верхняя корка, язычок
  const folder = (x, y, z, ry, papers) => { const f = new THREE.Group(); f.position.set(x, y, z); f.rotation.y = ry; g.add(f);
    const P = { parent: f }, w = 0.31, d = 0.235, t = 0.0012, hp = papers * 0.0011, c1 = rr(0.0015, 0.003);
    add(sheetGeo(w, d, t, c1), M.card, 'folder_bottom', 0, t / 2, 0, P);
    add(sheetGeo(0.279, 0.216, hp, c1 * 0.8), M.paper, 'folder_paper', rr(-0.004, 0.008), t + hp / 2, rr(-0.003, 0.005), { parent: f, rot: [0, rr(-0.02, 0.02), 0] });
    add(sheetGeo(w, d, t, c1 * 1.3), M.card, 'folder_top', rr(-0.002, 0.002), t + hp + t / 2 + 0.0003, rr(-0.002, 0.002), { parent: f, rot: [0, rr(-0.012, 0.012), 0] });
    add(sheetGeo(0.095, 0.014, t, 0.0003, 3, 1), M.card, 'folder_tab', 0.085, t + hp + t / 2 + 0.0003, -d / 2 - 0.006, P); return 2 * t + hp + 0.0012; };
  { let y = T + 0.0006; for (let i = 0; i < 4; i++) y += folder(-0.42 + rr(-0.012, 0.012), y - T + T, 0.22 + rr(-0.01, 0.01), 0.16 + rr(-0.07, 0.07), 6 + Math.floor(rr(0, 8))) - 0.0006;
    folder(-0.1, T + 0.0006, 0.1, -0.05, 9); const y2 = folder(0.22, T + 0.0006, 0.22, 0.2, 4);
    for (let i = 0; i < 5; i++) add(sheetGeo(0.216, 0.279, 0.0004, 0.0018), M.paper, 'sheet', 0.22 + rr(-0.02, 0.03), T + y2 + i * 0.0006, 0.21 + rr(-0.012, 0.012), { rot: [0, 0.2 + rr(-0.2, 0.16), 0] }); }

  // ---------- вещи, которых не хватало (пока простые формы — места и размеры по игре; каждая будет прорабатываться отдельно)
  { const tr = new THREE.Group(); tr.position.set(S.tray.x, T, S.tray.z); tr.rotation.y = S.tray.ry; g.add(tr); const P = { parent: tr }, w = 0.33, d = 0.25, hgt = 0.05;      // лоток «Входящие»
    add(rbox(w, 0.004, d, 0.001), M.tray, 'tray_base', 0, 0.002, 0, P); add(rbox(w, hgt, 0.004, 0.001), M.tray, 'tray_back', 0, hgt / 2, -d / 2, P);
    for (const sx of [-1, 1]) add(rbox(0.004, hgt, d, 0.001), M.tray, 'tray_side', sx * w / 2, hgt / 2, 0, P); add(rbox(w, 0.018, 0.004, 0.001), M.tray, 'tray_front', 0, 0.009, d / 2, P);
    for (let i = 0; i < 4; i++) add(sheetGeo(0.297, 0.21, 0.0006, 0.001), M.paper, 'tray_letter', rr(-0.006, 0.006), 0.006 + i * 0.002, rr(-0.008, 0.008), { parent: tr, rot: [0, rr(-0.04, 0.04), 0] }); }
  { const ph = new THREE.Group(); ph.position.set(S.phone.x, T, S.phone.z); ph.rotation.y = S.phone.ry; g.add(ph); const P = { parent: ph };      // телефон: корпус клином, трубка слева, кнопки
    add(rbox(0.22, 0.04, 0.16, 0.008), M.plastic, 'phone_body', 0, 0.02, 0, P); add(rbox(0.21, 0.02, 0.07, 0.006), M.plastic, 'phone_top', 0, 0.05, -0.04, { parent: ph, rot: [0.25, 0, 0] });
    add(rbox(0.05, 0.035, 0.2, 0.014), M.plastic, 'phone_handset', -0.075, 0.062, 0, P); for (let i = 0; i < 12; i++) add(rbox(0.014, 0.004, 0.011, 0.002), M.plastic_btn, 'phone_key', 0.0 + (i % 3) * 0.022, 0.042, -0.01 + Math.floor(i / 3) * 0.018, P); }
  add(new THREE.CylinderGeometry(0.038, 0.034, 0.085, 28), M.whisky, 'glass_whisky', S.glass.x, T + 0.0425, S.glass.z);      // стакан — «для атмосферы» (автор 03.12), роли в деле нет

  // ---------- полутень по бокам (ART-49): вешалка с плащом, картотека, полка с папками — пока простые формы
  { const x = -1.3, z = -0.45; add(uvMeters(new THREE.CylinderGeometry(0.018, 0.022, 1.85, 16)), M.wood_dark, 'rack_pole', x, 0.925, z); add(uvMeters(new THREE.CylinderGeometry(0.2, 0.26, 0.03, 24)), M.wood_dark, 'rack_foot', x, 0.015, z);
    const cp = [[0.0, 1.72], [0.11, 1.70], [0.17, 1.6], [0.16, 1.3], [0.19, 0.95], [0.22, 0.6], [0.2, 0.45], [0.0, 0.45]]; const coat = lathe(cp, 28); coat.scale(1.25, 1, 0.62); add(coat, M.coat, 'coat', x + 0.1, 0, z + 0.1); }
  { const x = 1.24, z = -0.26, w = 0.47, d = 0.46, h = 1.05; add(rbox(w, h, d, 0.004), M.cab, 'cabinet', x, h / 2, z);
    for (let i = 0; i < 4; i++) { add(rbox(w - 0.03, h / 4 - 0.02, 0.012, 0.003), M.cab, 'cab_drawer', x, h / 8 + i * h / 4, z + d / 2 + 0.006); add(rbox(0.11, 0.018, 0.02, 0.004), M.brass, 'cab_pull', x, h / 8 + i * h / 4 + 0.07, z + d / 2 + 0.022); }
    // полка по принятой цели TG10: тонкая доска 18 мм на стальном уголке, папки меньше настоящих (22,5 см) — автор 03.12: «папки меньше, полку тоньше»
    add(rbox(0.75, 0.018, 0.22, 0.003), M.wood_dark, 'shelf', 1.33, 1.30, WZ + 0.11);
    add(rbox(0.022, 0.13, 0.004, 0.001), M.steel, 'shelf_bracket', 1.0, 1.226, WZ + 0.003); add(rbox(0.022, 0.004, 0.17, 0.001), M.steel, 'shelf_bracket', 1.0, 1.289, WZ + 0.086);
    for (let i = 0; i < 6; i++) add(rbox(0.06, 0.225, 0.2, 0.004), i % 3 === 2 ? M.binder2 : M.binder, 'binder', 1.02 + i * 0.066, 1.4215, WZ + 0.11, { rot: [0, 0, i === 5 ? -0.09 : 0] }); }

  // ---------- свет (ART-49, ART-100): скрытые лампы над доской, настольная лампа, ночной свет окна справа
  const lampPos = LW(BULB);                                                      // источник — в центре колбы
  // Настольная лампа: спад света смягчён (decay 1) — настоящая точка в 30 см от стола даёт пересвеченное пятно и черноту вокруг,
  // а длинная колба с отражателем светит ровнее. Для запекания отражённого света — своя, физическая сила (bake).
  const lights = [
    // лампы над доской: четыре в ряд, скрыты выше кадра; свет ровный по всей ширине — листы и снимки должны хорошо читаться (автор 03.12)
    ...[-0.57, -0.19, 0.19, 0.57].map((x, i) => ({ name: 'board_' + (i + 1), layer: 'board', type: 'spot', pos: [x, S.board.y + 0.7, -0.24], target: [x, S.board.y - 0.08, WZ], intensity: 2.3, color: [1.0, 0.8, 0.58], angle: 0.6, penumbra: 0.75 })),
    { name: 'desk_lamp', layer: 'lamp', type: 'spot', pos: lampPos, target: [lampPos[0], T, lampPos[2] + 0.05], intensity: 2.1, decay: 2, bake: 2.1, radius: 0.0225 * LS, color: [1.0, 0.80, 0.52], angle: 1.25, penumbra: 0.45 },
    { name: 'window', layer: 'window', type: 'spot', pos: [3.6, 3.4, 3.1], target: [1.0, 0.9, -0.2], intensity: 110, color: [0.62, 0.70, 0.86], angle: 0.42, penumbra: 0.4, radius: 0.02 },
  ];
  return { group: g, lights, materials: M, shade: SH, lamp: { bulb: lampPos, r: 0.0225 * LS, scale: LS, atlas } };
}
