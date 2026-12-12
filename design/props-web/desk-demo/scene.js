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
  // 04.12 (автор, итерация 24): доска выше при той же ширине — в мире 1,92 × 0,92 м с рамой (было 1,92 × 0,81). Верх на прежнем месте, низ рамы — на 0,70 м:
  // со стола между рамой и столом видна полоска стены («не впритык к столу, а воздух снизу и сверху»). Числа здесь — до увеличения доски страницей (×1,22).
  board: { w: 1.53, h: 0.703, y: 1.1392 }, lamp: { x: -0.44, z: -0.36, ry: 0.6 }, mon: { x: 0.52, z: -0.27, ry: -0.24, k: 0.9 }, dev: { x: 0.04, z: 0.33, ry: 0.5 },
  // 04.12 (автор): компьютер сдвинут на 10 см вправо, в свободное место перед телефоном, — чтобы у доски между лампой и монитором было шире
  // 04.12, вторая правка автора: 10 см — много, лотку дисковода мешал телефон; возвращён на 5 см (x 0,52) — лоток выходит свободно, справа от него около 2 см
  // Раскладка — по столу игры (room/decor.ts): слева у стены лоток «Входящие», правее лампа; справа у стены монитор на дисководе, ближе и правее — телефон;
  // спереди — ряд папок и листов. Стол в демо уже (1,9 м вместо 2,2 м): при принятой камере иначе вешалка и картотека не попадают в кадр. Вещи повёрнуты к сидящему.
  tray: { x: -0.72, z: -0.24, ry: 0.1 }, phone: { x: 0.7, z: 0.07, ry: -0.38 }, glass: { x: 0.545, z: 0.385 },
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
  cork: [0xa87e4f, 0.95, 0], frame: [0x9a7a52, 0.5, 0], frame_joint: [0x24160c, 0.8, 0], paper: [0xe6dfcc, 0.82, 0], tray_paper: [0xcfc9ba, 0.84, 0], note: [0xd9c65a, 0.85, 0], photo: [0x7b7972, 0.5, 0],
  card: [0xc9b384, 0.78, 0], brass: [0xb08d57, 0.26, 1], lamp_brass: [0x9c8450, 0.32, 1], lamp_bead: [0x9c8450, 0.3, 1], shade_glass: [0x12843a, 0.12, 0], shade_rim: [0x1c7a40, 0.15, 0], shade_in: [0xf2efe6, 0.55, 0],
  plastic: [0x161718, 0.55, 0], plastic_btn: [0x232425, 0.45, 0], screen: [0x050607, 0.3, 0], steel: [0x6d7072, 0.5, 0.6], cab: [0x9c8f86, 0.55, 0], tray: [0x7d8386, 0.3, 0], whisky: [0x8a5a20, 0.15, 0], binder: [0x8b8a84, 0.7, 0],
  binder2: [0x7a5a3a, 0.7, 0], pc_front: [0x1c1c1d, 0.55, 0], pc_steel: [0x1a1a1a, 0.5, 0], tray_rod: [0x1a1a1a, 0.5, 0], mon_front: [0x161617, 0.55, 0], mon_foot: [0x161617, 0.55, 0], mon_plastic: [0x161617, 0.55, 0], whisky_core: [0x6a3208, 0.2, 0], whisky_top: [0x8a4610, 0.08, 0], ice: [0xd8c4a0, 0.12, 0], pc_btn: [0x1a1a1c, 0.45, 0], pc_tag: [0xb4b4b0, 0.4, 0], pc_dark: [0x060606, 0.85, 0], ph_top: [0x1c1c1d, 0.5, 0], ph_lcd: [0x8a9488, 0.2, 0], ph_lamp: [0x4a0f10, 0.3, 0], ph_hand: [0x1c1c1d, 0.45, 0], ph_plastic: [0x191919, 0.5, 0], glass_cut: [0xdfe6e8, 0.05, 0], glass_thin: [0xdfe6e8, 0.05, 0], tray_mesh: [0x161616, 0.5, 0], blind: [0x34342f, 0.6, 0], coat: [0x8a7a5c, 0.9, 0], chair: [0x151312, 0.6, 0], pin: [0xd8d2c0, 0.35, 0],
};

export function buildScene(THREE, opts = {}) {
  const g = new THREE.Group(); g.name = 'desk_demo';
  const M = {}; for (const k in MATS) { M[k] = new THREE.MeshStandardMaterial({ color: MATS[k][0], roughness: MATS[k][1], metalness: MATS[k][2] }); M[k].name = k; }
  let n = 0, seed = 2009;
  const rnd = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const rr = (a, b) => a + (b - a) * rnd();
  const FX = {};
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
  const rbox = (w, h, d, b = 0.003, r = b, seg = 3, cs = 6) => { b = Math.min(b, w / 2.2, h / 2.2, d / 2.2);
    const geo = new THREE.ExtrudeGeometry(rrect(w - 2 * b, d - 2 * b, Math.max(r - b, 0.0005)), { depth: h - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: seg, curveSegments: cs });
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
      for (let k = 0; k < prof.length; k++) for (const e of [0, 1]) { const c = corner(i + e, prof[k][0]); pos.push(c[0], c[1], prof[k][1]); const pt = plen[plen.length - 1]; uv.push(horiz ? (c[0] + B.w / 2 + 0.05) / 1.65 : (c[1] + B.h / 2 + 0.05) / 1.65 + (i === 1 ? 0.04 : 0.52), (3 - i + 0.5) / 4 + (plen[k] / pt - 0.5) * Math.min(0.9, pt / 0.06) / 4); }      // вдоль планки — волокно, поперёк — вся ширина доски-рейки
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
    // стойка LS-B (автор 03.12: «ножка слишком тонкая, ближе к референсу» — цель TG10/TG11): широкое основание-барабан, купол-колокол,
    // толстая прямая колонна с поясками, шар, выше — прямой стержень до патрона
    const profB = [[0, 0], [88, 0], [92, 1.2], [94, 4.5], [94, 33], [93.2, 37], [90.5, 40.5], [86, 43], [82, 44], [80, 45.2], [79.2, 47],
      [76, 49.5], [68, 54], [59, 59.5], [50.5, 66], [43.5, 74], [38, 83], [34.2, 92], [32, 100], [32, 101.5], [33.4, 102.8], [33.4, 105.2], [31, 106.6], [27, 107.6], [24.5, 109.4],
      [24.5, 172], [25.6, 173], [25.6, 175.5], [24, 177], [19, 179], [13, 180.6], [10, 181.8], ...arc(0, 193.5, 14, -52, 54, 9), [8, 206.2]].map((q) => [q[0] * mm, q[1] * mm]);
    const STB = opts.stem !== 'a', stR = STB ? 0.008 : 0.007, stY = STB ? 0.2055 : 0.172;
    add(turned(STB ? profB : prof, 96), M.lamp_brass, 'lamp_base', 0, 0, 0, L);
    const hy = BULB[1], hz0 = SH.z - 0.046, hz1 = SH.z - 0.012;                 // патрон: латунный стакан, ось — к сидящему
    add(plain(new THREE.CylinderGeometry(stR, stR, hy - 0.0165 - stY, 28, 1, true)), M.lamp_brass, 'lamp_stem', 0, (hy - 0.0165 + stY) / 2, 0, L);
    add(turned([[0, -0.019], [0.0145, -0.019], [0.0168, -0.0172], [0.0175, -0.015], [0.0175, 0.0135], [0.0162, 0.0152], [0.0162, 0.0168], [0.0135, 0.0185], [0.0128, 0.021], [0, 0.021]], 40).rotateX(Math.PI / 2), M.lamp_brass, 'lamp_socket', 0, hy, (hz0 + hz1) / 2, L);
    add(turned([[0.007, -0.004], [0.0102, -0.003], [0.0114, 0], [0.0102, 0.003], [0.007, 0.004]].map((q) => [q[0] * stR / 0.007, q[1]]), 28), M.lamp_brass, 'lamp_collar', 0, hy - 0.019, 0, L);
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
    // фото лицевой панели кладётся проекцией спереди; на стенках (верх рамки, бока лотка) оно шло растянутыми полосами — там фото «отгибается» от кромки внутрь на глубину стенки, в масштабе
    const proj = (geo) => { geo.computeVertexNormals(); geo.computeBoundingBox(); const q = geo.attributes.position, nn = geo.attributes.normal, zm = geo.boundingBox.max.z, uv = new THREE.BufferAttribute(new Float32Array(q.count * 2), 2);
      for (let i = 0; i < q.count; i++) { let x = q.getX(i), y = q.getY(i); const nx = nn.getX(i), ny = nn.getY(i), nl = Math.hypot(nx, ny); if (nl > 0.8) { const dz = zm - q.getZ(i); x -= nx / nl * dz; y -= ny / nl * dz; } uv.setXY(i, x / W + 0.5, y / Hb + 0.5); }
      geo.setAttribute('uv', uv); return geo; };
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
  { const P = { parent: mon }, sw = 0.4816, sh = 0.301, bz = 0.019, bb = 0.03, W = sw + 2 * bz, Hh = sh + bz + bb, cy = 0.05 + Hh / 2, tilt = -0.07;
    const head = new THREE.Group(); head.position.set(0, cy, 0); head.rotation.x = tilt; mon.add(head); const HP = { parent: head };
    const fr = rrect(W, Hh, 0.007), hole = new THREE.Path(rrect(sw, sh, 0.002).getPoints(8).map((v) => new THREE.Vector2(v.x, v.y + (bb - bz) / 2))); fr.holes.push(hole);
    const bezel = new THREE.ExtrudeGeometry(fr, { depth: 0.006, bevelEnabled: true, bevelThickness: 0.0016, bevelSize: 0.0016, bevelSegments: 4, curveSegments: 14 }); { const UL = 0.0571, UR = 0.9439, VB = 0.0796, VT = 0.9319, sy = (bb - bz) / 2, seg3 = (t, a0, a1, a2, a3, b1, b2) => t < a1 ? b1 * Math.max(0, (t - a0) / (a1 - a0)) : t < a2 ? b1 + (b2 - b1) * (t - a1) / (a2 - a1) : b2 + (1 - b2) * Math.min(1, (t - a2) / (a3 - a2));
      bezel.computeVertexNormals(); const q = bezel.attributes.position, uv = bezel.attributes.uv; for (let i = 0; i < q.count; i++) uv.setXY(i, seg3(q.getX(i), -W / 2, -sw / 2, sw / 2, W / 2, UL, UR), seg3(q.getY(i), -Hh / 2, sy - sh / 2, sy + sh / 2, Hh / 2, VB, VT)); }      // автор 02.12: «как дисковод» — одна картинка на всю рамку, разметка экрана — по фото
    add(bezel, M.mon_front, 'mon_bezel', 0, 0, 0.012, HP);
    const body = new THREE.ExtrudeGeometry(rrect(W, Hh, 0.007), { depth: 0.022, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.0005, bevelSegments: 4, curveSegments: 14 }); add(uvMeters(body), M.mon_plastic, 'mon_body', 0, 0, -0.014, HP);
    const back = new THREE.ExtrudeGeometry(rrect(W * 0.72, Hh * 0.7, 0.03), { depth: 0.026, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 4, curveSegments: 8 }); add(uvMeters(back), M.mon_plastic, 'mon_back', 0, 0, -0.05, HP);
    const scr = add(new THREE.PlaneGeometry(sw + 0.004, sh + 0.004), M.screen, 'mon_screen', 0, (bb - bz) / 2, 0.0125, Object.assign({ cast: false, noBake: true }, HP)); scr.userData.screen = true;
    add(new THREE.PlaneGeometry(0.0415 / S.mon.k, 0.0132 / S.mon.k), M.pc_tag, 'mon_tag', -W / 2 + 0.014 + 0.0208 / S.mon.k, -Hh / 2 + bb / 2 - 0.001, 0.0199, HP);      // наклейка учёта со штрихкодом
    const led = add(new THREE.CircleGeometry(0.0016, 12), new THREE.MeshBasicMaterial({ color: 0x3be06a }), 'mon_led', W / 2 - 0.014, -Hh / 2 + bb / 2 - 0.002, 0.0199, Object.assign({ noBake: true, cast: false }, HP)); led.userData.led = true;
    add(rbox(0.07, 0.07, 0.03, 0.006, 0.012, 5, 14), M.mon_plastic, 'mon_neck', 0, 0.047, -0.045, P);
    const foot = rbox(0.25, 0.014, 0.19, 0.005, 0.03, 6, 24); { const q = foot.attributes.position, uv = foot.attributes.uv, fb = 0.005, fh = 0.014, hw = 0.125 - fb, hd = 0.095 - fb, rc = 0.03 - fb, cl = (v, m) => Math.max(-m, Math.min(m, v));
      for (let i = 0; i < q.count; i++) { let x = q.getX(i), z = q.getZ(i); const y = q.getY(i), cx = cl(x, hw - rc), cz = cl(z, hd - rc), vx = x - cx, vz = z - cz, vl = Math.hypot(vx, vz);
        if (vl > rc + 1e-5) { const yt = fh / 2 - fb, yb = -fh / 2 + fb, sLen = y >= yt ? fb * Math.acos(Math.max(-1, Math.min(1, (y - yt) / fb))) : y >= yb ? fb * Math.PI / 2 + (yt - y) : fb * Math.PI / 2 + (yt - yb) + fb * Math.asin(Math.max(-1, Math.min(1, (yb - y) / fb)));
          x = cx + vx / vl * (rc - sLen); z = cz + vz / vl * (rc - sLen); }
        uv.setXY(i, Math.min(0.985, Math.max(0.015, x / 0.25 + 0.5)), Math.min(0.985, Math.max(0.015, 0.5 - z / 0.19))); } }
    add(foot, M.mon_foot, 'mon_foot', 0, 0.007, -0.02, P); }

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
  { const nPap = g.children.length; let y = T + 0.0006; for (let i = 0; i < 4; i++) y += folder(-0.42 + rr(-0.012, 0.012), y - T + T, 0.22 + rr(-0.01, 0.01), 0.16 + rr(-0.07, 0.07), 6 + Math.floor(rr(0, 8))) - 0.0006;
    folder(-0.1, T + 0.0006, 0.1, -0.05, 9); const y2 = folder(0.22, T + 0.0006, 0.22, 0.2, 4);
    // нижние листы почти плоские, верхний — с волной и приподнят на её размах: раньше волна нижнего листа протыкала верхний, и в запечённом свете на листе оставался рваный след
    for (let i = 0; i < 5; i++) add(sheetGeo(0.216, 0.279, 0.0004, i < 4 ? 0.0003 : 0.001), M.paper, 'sheet', 0.22 + rr(-0.02, 0.03), T + y2 + Math.min(i, 3) * 0.0006 + (i < 4 ? 0 : 0.0018), 0.21 + rr(-0.012, 0.012), { rot: [0, 0.2 + rr(-0.2, 0.16), 0] });
    // итерация 47 (автор 10.12, D-B): папки и листы на столе кладёт игра — в демо их нет (opts.papers вернёт); формы строятся как раньше, чтобы случайные сдвиги остальных вещей не поменялись
    if (!opts.papers) for (const o of g.children.splice(nPap)) { o.parent = null; o.traverse((e) => { if (e.geometry) e.geometry.dispose(); }); } }

  // ---------- вещи, которых не хватало (пока простые формы — места и размеры по игре; каждая будет прорабатываться отдельно)
  const IBX = [];
  // лоток «Входящие» TR-C (автор 03.12): чёрная стальная сетка на прутке — задняя стенка и бока высокие, к переднему краю бока скошены вниз, ножки-шарики.
  // Пруток — геометрия (крашеная сталь), сетка — плоскости с вырезом ромбами (в запекание не идут: сквозь них виден стол)
  { const tr = new THREE.Group(); tr.name = 'tray'; tr.position.set(S.tray.x, T, S.tray.z); tr.rotation.y = S.tray.ry; g.add(tr); const P = { parent: tr }, w = 0.34, d = 0.26, hb = 0.072, hf = 0.028, zm = d / 2 - 0.09, y0 = 0.009, V = (x, y, z) => new THREE.Vector3(x, y, z);
    let rn = 0; const cuv = (ge, ku, kv) => { const uv = ge.attributes.uv, ou = (++rn * 0.137) % 1, ov = (rn * 0.291) % 1; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * ku + ou, uv.getY(i) * kv + ov); return ge; };      // развёртка прутка: вокруг и вдоль, в метрах, у каждого отрезка свой сдвиг — фактура ложится ровно
    const rods = [], rod = (p, q, r = 0.0022) => { const dir = q.clone().sub(p), len = dir.length(), ge = new THREE.CylinderGeometry(r, r, len, 14, 1, true); cuv(ge, 2 * Math.PI * r, len); ge.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), dir.normalize())); const m = p.clone().add(q).multiplyScalar(0.5); ge.translate(m.x, m.y, m.z); rods.push(ge); rods.push(cuv(new THREE.SphereGeometry(r, 14, 8), 2 * Math.PI * r, Math.PI * r).translate(p.x, p.y, p.z)); rods.push(cuv(new THREE.SphereGeometry(r, 14, 8), 2 * Math.PI * r, Math.PI * r).translate(q.x, q.y, q.z)); };
    const A = V(-w / 2, hb, -d / 2), B = V(w / 2, hb, -d / 2), MA = V(-w / 2, hb, zm), MB = V(w / 2, hb, zm), C = V(w / 2, hf, d / 2), Dd = V(-w / 2, hf, d / 2), a = V(-w / 2, y0, -d / 2), bb = V(w / 2, y0, -d / 2), c = V(w / 2, y0, d / 2), dd = V(-w / 2, y0, d / 2);
    for (const [p, q] of [[A, B], [A, MA], [MA, Dd], [B, MB], [MB, C], [Dd, C]]) rod(p, q, 0.003);      // верхний обод толще
    rod(a, bb); rod(bb, c); rod(c, dd); rod(dd, a); rod(a, A); rod(bb, B); rod(c, C); rod(dd, Dd);
    for (const q of [a, bb, c, dd]) rods.push(cuv(new THREE.SphereGeometry(0.0048, 16, 10), 2 * Math.PI * 0.0048, Math.PI * 0.0048).translate(q.x * 0.94, 0.0048, q.z * 0.92));
    const rg = merge(rods), ruv = new Float32Array(rg.attributes.position.count * 2); { let o = 0; for (const q of rods) { ruv.set(q.attributes.uv.array, o); o += q.attributes.uv.array.length; } } rg.setAttribute('uv', new THREE.BufferAttribute(ruv, 2)); rg.computeVertexNormals(); add(rg, M.tray_rod, 'tray_rods', 0, 0, 0, P);
    const poly = (pts, nm) => { const ge = new THREE.BufferGeometry(), p0 = pts[0], ex = pts[1].clone().sub(p0).normalize(), n = ex.clone().cross(pts[pts.length - 1].clone().sub(p0)).normalize(), ey = n.clone().cross(ex), ix = [];
      ge.setAttribute('position', new THREE.Float32BufferAttribute(pts.flatMap((v) => [v.x, v.y, v.z]), 3)); ge.setAttribute('uv', new THREE.Float32BufferAttribute(pts.flatMap((v) => { const q = v.clone().sub(p0); return [q.dot(ex), q.dot(ey)]; }), 2));
      for (let i = 1; i < pts.length - 1; i++) ix.push(0, i, i + 1); ge.setIndex(ix); ge.computeVertexNormals(); add(ge, M.tray_mesh, 'tray_mesh_' + nm, 0, 0, 0, { parent: tr, noBake: true, cast: false }); };
    poly([dd, c, bb, a], 'floor'); poly([a, bb, B, A], 'back'); poly([dd, a, A, MA, Dd], 'left'); poly([bb, c, C, MB, B], 'right'); poly([c, dd, Dd, C], 'front');
    // письма лотка — состояния 0…6 (в игре INBOX_SHOWN = 6): лист r — по порядку прихода, 0 — самый старый, лежит ниже и дальше; каждый следующий — выше и на 8 мм ближе к игроку,
    // у прежних видна полоска у задней стенки (в игре шаг 16 мм — лоток демо мельче: 26 см против 31). Листы живые (в запекание не идут): страница показывает первые n. Один лист — бежевый вкладыш.
    [[0.004, 0.1, -0.004], [-0.005, -0.12, 0.002], [0.008, 0.05, -0.01], [-0.003, -0.14, 0], [0.006, 0.08, 0.006]].forEach((q, r) => IBX.push(add(sheetGeo(0.297, 0.21, 0.0006, 0.0012), M.tray_paper, 'tray_letter', q[0], y0 + 0.002 + r * 0.0017, q[2], {      /* небрежная стопка: сдвиг x, поворот, сдвиг z — так, чтобы углы оставались внутри лотка */ parent: tr, rot: [0, q[1], 0], noBake: true })));
    IBX.push(add(IBX[1].geometry.clone().rotateY(Math.PI), M.tray_paper, 'tray_letter', -0.002, y0 + 0.002 + 5 * 0.0017, 0.008, { parent: tr, rot: [0, -0.05, 0], noBake: true })); }      /* шестой — та же форма, развёрнутая: ряд случайных чисел сцены не сдвигается */
  // ---------- телефон бюро (автор 03.12, вид PH7-B без наклейки; формы — референс автора R21-01): клиновидный корпус 19 × 23,2 см,
  // слева гнёзда трубки и решётка, справа панель — экранчик, красная лампа входящего, 3 служебные кнопки (стереть знак, сброс, повтор), 12 цифровых.
  // Верх корпуса — фото строго сверху (GEN74 PT1) одной картинкой, детали стоят по его разметке (доли кадра u, vt — сверху);
  // у каждой кнопки своя деталь (в игре нажимается каждая), гнёзда и решётка — настоящие вырезы. Трубка — угловатая, со снятыми фасками.
  let PHI = null;      // места частей телефона в осях его верхней панели — для нажатий, трубки и экранчика на странице
  { const ph = new THREE.Group(); ph.name = 'phone'; ph.position.set(S.phone.x, T, S.phone.z); ph.rotation.y = S.phone.ry; g.add(ph);
    const P = { parent: ph }, W = 0.19, L = 0.2324, Hb = 0.074, Hf = 0.03, a = Math.atan((Hb - Hf) / L), Ls = L / Math.cos(a), b = 0.0006, hTop = (z) => (Hb + Hf) / 2 - z * Math.tan(a);
    // стенки: кольцо по плану, верх срезан по наклону; внутри темно (видно сквозь решётку)
    const ws = rrect(W - 0.001, L - 0.001, 0.0115); ws.holes.push(new THREE.Path(rrect(W - 0.007, L - 0.007, 0.0085).getPoints(8)));
    const wall = new THREE.ExtrudeGeometry(ws, { depth: Hb, bevelEnabled: false, curveSegments: 8 }).rotateX(-Math.PI / 2); { const q = wall.attributes.position; for (let i = 0; i < q.count; i++) if (q.getY(i) > Hb / 2) q.setY(i, hTop(q.getZ(i)) - 0.004); }
    add(uvMeters(wall), M.ph_plastic, 'phone_wall', 0, 0, 0, P); add(new THREE.PlaneGeometry(W - 0.008, L - 0.008).rotateX(-Math.PI / 2), M.pc_dark, 'phone_inside', 0, 0.003, 0, P);
    // глухой тёмный блок внутри корпуса: через щель под верхней панелью свет лампы проходил насквозь и ложился на стол светлым штрихом
    { const ib = new THREE.BoxGeometry(W - 0.009, 1, L - 0.009), q = ib.attributes.position; for (let i = 0; i < q.count; i++) q.setY(i, q.getY(i) > 0 ? hTop(q.getZ(i)) - 0.012 : 0.0035); ib.computeVertexNormals(); add(ib, M.pc_dark, 'phone_block', 0, 0, 0, P); }
    // верх: всё, что лежит на наклонной плоскости, — в своих осях (x — вправо, y — вверх по склону к стене, z — наружу)
    const top = new THREE.Group(); top.name = 'phone_top'; top.position.set(0, (Hb + Hf) / 2, 0); top.rotation.x = -(Math.PI / 2 - a); ph.add(top); const TP = { parent: top };
    const X = (u) => (u - 0.5) * W, Y = (vt) => (0.5 - vt) * Ls;
    const proj = (geo, w = W, l = Ls, ox = 0, oy = 0) => { const q = geo.attributes.position, uv = new THREE.BufferAttribute(new Float32Array(q.count * 2), 2); for (let i = 0; i < q.count; i++) uv.setXY(i, (q.getX(i) - ox) / w + 0.5, (q.getY(i) - oy) / l + 0.5); geo.setAttribute('uv', uv); geo.computeVertexNormals(); return geo; };
    const box = (u0, vt0, u1, vt1) => [(u1 - u0) * W, (vt1 - vt0) * Ls, X((u0 + u1) / 2), Y((vt0 + vt1) / 2)];
    const hole = (q, r) => { const [w, h, cx, cy] = box(...q); return new THREE.Path(rrect(w, h, r).getPoints(6).map((v) => new THREE.Vector2(v.x + cx, v.y + cy))); };
    const slab = (q, z0, z1, r, bv = b) => { const [w, h, cx, cy] = box(...q), ge = new THREE.ExtrudeGeometry(rrect(w - 2 * bv, h - 2 * bv, r), { depth: z1 - z0 - 2 * bv, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelSegments: 2, curveSegments: 5 }); ge.translate(cx, cy, z0 + bv); return proj(ge); };
    const REC1 = [0.05, 0.026, 0.368, 0.297], REC2 = [0.059, 0.695, 0.364, 0.959], LCD = [0.438, 0.080, 0.793, 0.177], GR = { u0: 0.065, u1: 0.353, v0: 0.4067, dv: 0.02845, n: 9, hv: 0.0062 };
    const pl = rrect(W - 2 * b, Ls - 2 * b, 0.011); pl.holes.push(hole(REC1, 0.014), hole(REC2, 0.014), hole(LCD, 0.001)); for (let i = 0; i < GR.n; i++) { const v = GR.v0 + i * GR.dv; pl.holes.push(hole([GR.u0, v - GR.hv, GR.u1, v + GR.hv], 0.0012)); }
    add(proj(new THREE.ExtrudeGeometry(pl, { depth: 0.0048, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 2, curveSegments: 8 }).translate(0, 0, -0.0054)), M.ph_top, 'phone_plate', 0, 0, 0, TP);
    // гнёзда трубки: стенка и дно (то же фото), в верхнем — рычаг
    for (const [q, dep, nm] of [[REC1, 0.014, 'ear'], [REC2, 0.016, 'mouth']]) { const [w, h, cx, cy] = box(...q), ring = rrect(w + 0.002, h + 0.002, 0.015); ring.holes.push(new THREE.Path(rrect(w, h, 0.014).getPoints(6)));
      add(proj(new THREE.ExtrudeGeometry(ring, { depth: dep - 0.004, bevelEnabled: false, curveSegments: 6 }).translate(cx, cy, -dep)), M.ph_top, 'phone_cup_' + nm, 0, 0, 0, TP);
      add(proj(new THREE.ShapeGeometry(rrect(w + 0.002, h + 0.002, 0.015), 6).translate(cx, cy, -dep)), M.ph_top, 'phone_cup_floor_' + nm, 0, 0, 0, TP); }
    add(slab([0.177, 0.097, 0.245, 0.219], -0.014, -0.0045, 0.003), M.ph_top, 'phone_hook', 0, 0, 0, TP);
    { const [w, h, cx, cy] = box(GR.u0 - 0.01, GR.v0 - 0.02, GR.u1 + 0.01, GR.v0 + (GR.n - 1) * GR.dv + 0.02); add(new THREE.PlaneGeometry(w, h), M.pc_dark, 'phone_grille_dark', cx, cy, -0.014, TP); }
    // экранчик и лампа — на приподнятом клине: задний край выше, стекло смотрит на сидящего (как у настоящих аппаратов)
    { const q = [0.405, 0.045, 0.962, 0.208], [w, h, cx, cy] = box(...q), y0 = cy - h / 2, dsp = new THREE.Group(); dsp.name = 'phone_display'; dsp.position.set(0, y0, 0.0004); dsp.rotation.x = 0.2; top.add(dsp); const DP = { parent: dsp }, low = (ge) => ge.translate(0, -y0, 0);
      const fr = rrect(w - 0.002, h - 0.002, 0.004); fr.holes.push(new THREE.Path(hole(LCD, 0.001).getPoints().map((v) => new THREE.Vector2(v.x - cx, v.y - cy))));
      add(low(proj(new THREE.ExtrudeGeometry(fr, { depth: 0.011, bevelEnabled: true, bevelThickness: 0.001, bevelSize: 0.001, bevelSegments: 1, curveSegments: 6 }).translate(cx, cy, -0.009))), M.ph_top, 'phone_display_bar', 0, 0, 0, DP);
      { const [lw, lh, lx, ly] = box(LCD[0] - 0.01, LCD[1] - 0.008, LCD[2] + 0.01, LCD[3] + 0.008); add(low(proj(new THREE.PlaneGeometry(lw, lh).translate(lx, ly, 0.0012))), M.ph_lcd, 'phone_lcd', 0, 0, 0, DP); }
      add(low(slab([0.845, 0.099, 0.944, 0.158], 0.002, 0.0048, 0.0022)), M.ph_lamp, 'phone_lamp', 0, 0, 0, DP); }      // красная лампа входящего: не кнопка
    // клавиши: три служебные (стереть знак, сброс, повтор — каждая над своим столбцом цифр; автор 08.12: все, кроме громкой связи) и 12 цифровых
    const FU = [[0.4675, 0.5755], [0.626, 0.731], [0.7825, 0.8885]], KU = [[0.459, 0.584], [0.616, 0.741], [0.773, 0.898]], KV = [[0.355, 0.446], [0.471, 0.561], [0.586, 0.677], [0.701, 0.790]];
    FU.forEach((u, i) => add(slab([u[0], 0.248, u[1], 0.300], -0.0006, 0.0018, 0.0022), M.ph_top, 'phone_fkey' + i, 0, 0, 0, TP));
    KV.forEach((v, r) => KU.forEach((u, c) => add(slab([u[0], v[0], u[1], v[1]], -0.0006, 0.0026, 0.003, 0.0008), M.ph_top, 'phone_key' + (r * 3 + c), 0, 0, 0, TP)));
    PHI = { pos: [S.phone.x, T, S.phone.z], ry: S.phone.ry, topY: (Hb + Hf) / 2, rx: -(Math.PI / 2 - a), keys: KV.flatMap((v) => KU.map((u) => box(u[0], v[0], u[1], v[1]))), fkeys: FU.map((u) => box(u[0], 0.248, u[1], 0.300)), hook: box(0.177, 0.097, 0.245, 0.219), lcd: box(...LCD),
      dsp: { y0: (() => { const [, h, , cy] = box(0.405, 0.045, 0.962, 0.208); return cy - h / 2; })(), rx: 0.2, z: 0.0004 }, hs: { x: X(0.21), y: 0.001, hw: 0.0305, hl: 0.1085, lift: [-0.012, -0.012, 0.03], yaw: -8 * Math.PI / 180 } };
    // трубка (по PH7-B): тело по сечениям вдоль длины. Сечение — стенки и выпуклая спинка со скруглёнными плечами; концы — тяжёлые блоки,
    // уходящие в гнёзда, под рукоятью просвет (видна решётка), рукоять чуть уже концов, торцы скруглены. Спинка — фото сверху (GEN74 PH1), низ и торцы — пластик
    { const hx = X(0.21), hy = 0.001, E = 0.029, Wg = 0.0235, Lh = 0.1075, K = 16, NY = 96, R = K + 3, sm = (e0, e1, x) => { const t = Math.max(0, Math.min(1, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
      const ring = (ys) => { const ay = Math.abs(ys), d = Lh - ay, re = 0.014, rc = 0.009, e = d < re ? Math.sqrt(Math.max(0, 1 - (1 - d / re) ** 2)) : 1, c = d < rc ? Math.sqrt(Math.max(0, 1 - (1 - d / rc) ** 2)) : 1,
          w = Wg + (E - Wg) * sm(0.04, 0.058, ay) - rc * (1 - c), zb = 0.021 - 0.033 * sm(0.042, 0.055, ay), zt0 = 0.035 + 0.006 * (1 - (ys / Lh) ** 2), zt = zb + (zt0 - zb) * (0.5 + 0.5 * e), h = Math.min(0.012, (zt - zb) * 0.6), pts = [[-w, zb]];
        for (let k = 0; k <= K; k++) { const th = Math.PI * (1 - k / K), cs = Math.cos(th), sn = Math.sin(th); pts.push([w * Math.sign(cs) * Math.sqrt(Math.abs(cs)), zt - h + h * Math.sqrt(Math.max(0, sn))]); }
        pts.push([w, zb]); return pts; };
      const pos = [], idx = [], bidx = [];
      for (let i = 0; i <= NY; i++) { const ys = Lh * Math.sin(Math.PI / 2 * (-1 + 2 * i / NY)); for (const [x, z] of ring(ys)) pos.push(hx + x, hy + ys, z); }
      for (let i = 0; i < NY; i++) for (let j = 0; j < R - 1; j++) { const p00 = i * R + j, p01 = p00 + 1, p10 = p00 + R, p11 = p10 + 1; idx.push(p00, p01, p10, p01, p11, p10); }
      const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); sg.setIndex(idx);
      add(proj(sg, 0.06, 0.218, hx, hy), M.ph_hand, 'phone_handset', 0, 0, 0, TP);
      const bp = pos.slice(), c0 = bp.length / 3; for (const i of [0, NY]) { let sx = 0, sz = 0; for (let j = 0; j < R; j++) { sx += pos[(i * R + j) * 3]; sz += pos[(i * R + j) * 3 + 2]; } bp.push(sx / R, pos[i * R * 3 + 1], sz / R); }
      for (let i = 0; i < NY; i++) { const L0 = i * R, R0 = L0 + R - 1, L1 = L0 + R, R1 = R0 + R; bidx.push(L0, L1, R0, R0, L1, R1); }
      for (let j = 0; j < R; j++) { const j1 = (j + 1) % R; bidx.push(c0, j1, j, c0 + 1, NY * R + j, NY * R + j1); }
      let bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute(bp, 3)); bg.setIndex(bidx); bg = bg.toNonIndexed(); bg.computeVertexNormals();
      add(uvMeters(bg), M.ph_plastic, 'phone_handset_under', 0, 0, 0, TP); }
    // витой шнур: от нижнего конца трубки по столу влево и назад, к гнезду в левой стенке (в запекание не идёт — слишком мелкая сетка).
    // Автор 04.12: «провод прыгает» — два готовых шнура заменены одним, который страница пересчитывает каждый кадр по месту трубки (userData.coil).
    // Счёт идёт от гнезда: неподвижная часть на столе не шевелится и витки на ней не ползут; растяжение расходится по подвижной части.
    { const P0 = [[-0.055, 0.04, 0.112], [-0.058, 0.02, 0.135], [-0.075, 0.0072, 0.15], [-0.12, 0.0072, 0.12], [-0.145, 0.0072, 0.04], [-0.13, 0.0072, -0.04], [-0.105, 0.011, -0.074], [-0.094, 0.014, -0.08]];
      const N = 2100, R = 8, TURNS = 96, RC = 0.0052, RT = 0.0016, MS = 280, nv = (N + 1) * (R + 1), pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), idx = [];
      for (let i = 0; i <= N; i++) for (let j = 0; j <= R; j++) { uv[(i * (R + 1) + j) * 2] = i / N; uv[(i * (R + 1) + j) * 2 + 1] = j / R; }
      for (let i = 1; i <= N; i++) for (let j = 1; j <= R; j++) { const a = (R + 1) * (i - 1) + (j - 1), b = (R + 1) * i + (j - 1), c = (R + 1) * i + j, d = (R + 1) * (i - 1) + j; idx.push(a, b, d, b, c, d); }
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(idx);
      const sp = new Float32Array((MS + 1) * 3), sl = new Float32Array(MS + 1), cp = new Float32Array((N + 1) * 3), q = new THREE.Vector3(); let L0 = 0, sFix = 0;
      const coil = (pts) => { const base = new THREE.CatmullRomCurve3(pts.slice().reverse().map((v) => new THREE.Vector3(...v)));      // от гнезда к трубке
        for (let i = 0; i <= MS; i++) { base.getPoint(i / MS, q); sp[i * 3] = q.x; sp[i * 3 + 1] = q.y; sp[i * 3 + 2] = q.z; sl[i] = i ? sl[i - 1] + Math.hypot(q.x - sp[i * 3 - 3], q.y - sp[i * 3 - 2], q.z - sp[i * 3 - 1]) : 0; }
        const Lc = sl[MS]; if (!L0) { L0 = Lc; sFix = sl[Math.round(MS * 2 / (pts.length - 1))]; }      // до третьей точки от гнезда кривая не зависит от трубки
        for (let i = 0, k = 0; i <= N; i++) { const s = Lc * i / N; while (k < MS - 1 && sl[k + 1] < s) k++; const f = (s - sl[k]) / Math.max(1e-9, sl[k + 1] - sl[k]); for (let c = 0; c < 3; c++) cp[i * 3 + c] = sp[k * 3 + c] + (sp[k * 3 + 3 + c] - sp[k * 3 + c]) * f; }
        // витков всегда TURNS: на неподвижной части шаг прежний, лишняя (или недостающая) длина — на подвижной, с плавным переходом
        const ds = Lc / N, w = (s) => { const t = Math.min(1, Math.max(0, (s - sFix) / 0.05)); return t * t * (3 - 2 * t); }; let Wsum = 0; for (let i = 0; i < N; i++) Wsum += w((i + 0.5) * ds) * ds; const kk = Math.max(-1.5, Math.min(0.85, (Lc - L0) / Math.max(1e-6, Wsum))), rate = 2 * Math.PI * TURNS / L0;
        let n1x = 0, n1y = 1, n1z = 0, fi = 0;
        for (let i = 0; i <= N; i++) { const a = Math.max(0, i - 1) * 3, b = Math.min(N, i + 1) * 3; let tx = cp[b] - cp[a], ty = cp[b + 1] - cp[a + 1], tz = cp[b + 2] - cp[a + 2]; const tl = 1 / Math.hypot(tx, ty, tz); tx *= tl; ty *= tl; tz *= tl;
          let d = n1x * tx + n1y * ty + n1z * tz; n1x -= d * tx; n1y -= d * ty; n1z -= d * tz; let nl = Math.hypot(n1x, n1y, n1z); if (nl < 1e-4) { n1x = 1 - tx * tx; n1y = -tx * ty; n1z = -tx * tz; nl = Math.hypot(n1x, n1y, n1z); } n1x /= nl; n1y /= nl; n1z /= nl;      // переносим нормаль вдоль шнура без кручения
          const n2x = ty * n1z - tz * n1y, n2y = tz * n1x - tx * n1z, n2z = tx * n1y - ty * n1x, s = i * ds, dph = rate * (1 - kk * w(s)), k = Math.min(1, s / 0.012, (Lc - s) / 0.012) * RC, co = Math.cos(fi), si = Math.sin(fi);
          let ex = n1x * co + n2x * si, ey = n1y * co + n2y * si, ez = n1z * co + n2z * si; const hx = cp[i * 3] + ex * k, hy = cp[i * 3 + 1] + ey * k, hz = cp[i * 3 + 2] + ez * k;
          let Tx = tx + (-n1x * si + n2x * co) * k * dph, Ty = ty + (-n1y * si + n2y * co) * k * dph, Tz = tz + (-n1z * si + n2z * co) * k * dph; const Tl = 1 / Math.hypot(Tx, Ty, Tz); Tx *= Tl; Ty *= Tl; Tz *= Tl;
          let bx = Ty * ez - Tz * ey, by = Tz * ex - Tx * ez, bz = Tx * ey - Ty * ex; const bl = 1 / Math.hypot(bx, by, bz); bx *= bl; by *= bl; bz *= bl; ex = by * Tz - bz * Ty; ey = bz * Tx - bx * Tz; ez = bx * Ty - by * Tx;
          for (let j = 0; j <= R; j++) { const an = j / R * Math.PI * 2, c2 = -Math.cos(an), s2 = Math.sin(an), o = (i * (R + 1) + j) * 3, nx = ex * c2 + bx * s2, ny = ey * c2 + by * s2, nz = ez * c2 + bz * s2; nor[o] = nx; nor[o + 1] = ny; nor[o + 2] = nz; pos[o] = hx + nx * RT; pos[o + 1] = hy + ny * RT; pos[o + 2] = hz + nz * RT; }
          fi += dph * ds; }
        geo.attributes.position.needsUpdate = true; geo.attributes.normal.needsUpdate = true; };
      coil(P0); geo.computeBoundingSphere(); geo.boundingSphere.radius += 0.2;      // запас: шнур тянется за трубкой
      const e = add(geo, M.plastic, 'phone_cord', 0, 0, 0, { parent: ph, noBake: true }); e.frustumCulled = false; e.userData.cord = { P: P0, coil }; } }
  // стакан GL2 (автор 03.12: рифлёный, тонкое дно, низкий, без льда; «для атмосферы», роли в деле нет): снаружи вертикальные грани до гладкого пояска у кромки
  { const gl = new THREE.Group(); gl.name = 'glass'; gl.position.set(S.glass.x, T, S.glass.z); g.add(gl); const GP = { parent: gl, noBake: true, cast: false }, R0 = 0.036, R1 = 0.038, Hg = 0.084, nF = 64, seg = nF * 6, rows = 20, pos = [], uv = [], idx = [];
    const sm = (e0, e1, x) => { const t = Math.max(0, Math.min(1, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
    for (let j = 0; j <= rows; j++) for (let i = 0; i <= seg; i++) { const t = j / rows, th = i / seg * Math.PI * 2, m = sm(0, 0.03, t) * (1 - sm(0.9, 0.95, t)), r = (R0 + (R1 - R0) * t) * (1 - 0.028 * m * (1 - Math.abs(Math.sin(nF * th / 2)))); pos.push(Math.cos(th) * r, t * Hg, Math.sin(th) * r); uv.push(i / seg, t); }
    for (let j = 0; j < rows; j++) for (let i = 0; i < seg; i++) { const p0 = j * (seg + 1) + i, p1 = p0 + seg + 1; idx.push(p0, p1, p0 + 1, p1, p1 + 1, p0 + 1); }
    const og = new THREE.BufferGeometry(); og.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); og.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); og.setIndex(idx); og.computeVertexNormals();
    add(og, M.glass_cut, 'glass_out', 0, 0, 0, GP);
    add(new THREE.LatheGeometry([[0, 0.0045], [R0 - 0.0035, 0.0045], [R0 - 0.003, 0.007], [R1 - 0.003, Hg - 0.001], [R1 - 0.0015, Hg], [R1, Hg - 0.0006]].map((q) => new THREE.Vector2(q[0], q[1])), 72), M.glass_thin, 'glass_in', 0, 0, 0, GP);
    add(new THREE.CircleGeometry(R0, 48).rotateX(Math.PI / 2), M.glass_thin, 'glass_bottom', 0, 0.0004, 0, GP);
    // автор 02.12: «зафейковать» — жидкость неоднородная, со льдом, каустика. Сердцевина (запекается, даёт тень стакана) спрятана в оболочке с фото жидкости (GEN76 GS1),
    // развёрнутым вокруг; сверху — зеркало жидкости и два кубика льда; на столе — накладка светом (каустика, GEN76 GC1), вытянута от лампы
    const wy0 = 0.005, wy1 = 0.034, wr0 = R0 - 0.0036, wr1 = R0 + (R1 - R0) * 0.4 - 0.0034;
    add(new THREE.LatheGeometry([[0, wy0 + 0.001], [wr0 - 0.002, wy0 + 0.001], [wr1 - 0.002, wy1 - 0.001], [0, wy1 - 0.001]].map((q) => new THREE.Vector2(q[0], q[1])), 48), M.whisky_core, 'glass_whisky', 0, 0, 0, { parent: gl });
    add(new THREE.CylinderGeometry(wr1, wr0, wy1 - wy0, 96, 1, true).rotateY(Math.PI / 2).translate(0, (wy0 + wy1) / 2, 0), M.whisky, 'glass_whisky_side', 0, 0, 0, GP);
    add(new THREE.CircleGeometry(wr1, 64).rotateX(-Math.PI / 2), M.whisky_top, 'glass_whisky_top', 0, wy1, 0, GP);
    add(rbox(0.024, 0.022, 0.023, 0.003, 0.004, 4, 8), M.ice, 'glass_ice', -0.008, 0.036, 0.005, Object.assign({ rot: [0.32, 0.5, 0.2] }, GP));
    add(rbox(0.022, 0.021, 0.024, 0.003, 0.004, 4, 8), M.ice, 'glass_ice', 0.011, 0.032, -0.007, Object.assign({ rot: [-0.25, 1.15, 0.35] }, GP));
    const hm = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }); hm.name = 'fx_glass_hl'; FX.glassHl = hm;      // блики граней, кромки и лёд над жидкостью — фото стакана на чёрном (GEN76 GS1), сложением цвета
    const hs = add(new THREE.CylinderGeometry(R1 + 0.0005, R0 + (R1 - R0) * wy1 / Hg + 0.0005, Hg - wy1, 96, 1, true).rotateY(Math.PI / 2).translate(0, (Hg + wy1) / 2, 0), hm, 'glass_hl', 0, 0, 0, GP); hs.receiveShadow = false; hs.renderOrder = 4;
    const gsm = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0, depthWrite: false }); gsm.name = 'fx_glass_shadow'; FX.glassShadow = gsm;      // автор 03.12: тень остаётся тёмной, каустика — поверх неё
    const gs = add(new THREE.PlaneGeometry(0.24, 0.13).rotateX(-Math.PI / 2).translate(0.09, 0, 0), gsm, 'glass_shadow', S.glass.x, T + 0.0004, S.glass.z, { noBake: true, cast: false }); gs.receiveShadow = false; gs.renderOrder = 2; gs.rotation.y = -Math.atan2(S.glass.z - S.lamp.z, S.glass.x - S.lamp.x);
    const cm = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: true }); cm.name = 'fx_caustic'; FX.caustic = cm;
    const cl = add(new THREE.PlaneGeometry(0.22, 0.114).rotateX(-Math.PI / 2).translate(0.097, 0, 0), cm, 'glass_caustic', S.glass.x, T + 0.0006, S.glass.z, { noBake: true, cast: false }); cl.receiveShadow = false; cl.renderOrder = 3;
    cl.rotation.y = -Math.atan2(S.glass.z - S.lamp.z, S.glass.x - S.lamp.x); }      // виски запекается: от него на столе тень стакана

  // ---------- полутень по бокам (ART-49): вешалка с плащом, картотека, полка с папками — пока простые формы
  { const km = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false }); km.name = 'fx_coat'; FX.coat = km;      // вешалка с пальто — картинка на плоскости (GEN77), размер и поворот задаёт страница
    const cm2 = add(new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0), km, 'coat_pic', -1.3, 0, -0.44, { noBake: true, cast: false }); cm2.receiveShadow = false; cm2.visible = false; FX.coatMesh = cm2; }
  // шкаф по цели TG10: в кадре боковая стенка, угол и край ящиков — шкаф мелкий и выше глаз
  { const x = 1.23, z = WZ + 0.105, w = 0.47, d = 0.21, h = 1.17; add(rbox(w, h, d, 0.005, 0.005, 4, 6), M.cab, 'cabinet', x, h / 2, z);
    for (let i = 0; i < 4; i++) { add(rbox(w - 0.052, h / 4 - 0.024, 0.014, 0.0045, 0.0045, 4, 6), M.cab, 'cab_drawer', x, h / 8 + i * h / 4, z + d / 2 + 0.007); add(rbox(0.11, 0.018, 0.02, 0.004), M.brass, 'cab_pull', x, h / 8 + i * h / 4 + 0.07, z + d / 2 + 0.024); }
    // полка по принятой цели TG10: тонкая доска 18 мм на стальном уголке, папки меньше настоящих (22,5 см) — автор 03.12: «папки меньше, полку тоньше»
    add(rbox(0.48, 0.018, 0.18, 0.003), M.wood_dark, 'shelf', 1.08, 1.30, WZ + 0.09);
    add(rbox(0.022, 0.13, 0.004, 0.001), M.steel, 'shelf_bracket', 0.87, 1.226, WZ + 0.003); add(rbox(0.022, 0.004, 0.15, 0.001), M.steel, 'shelf_bracket', 0.87, 1.289, WZ + 0.076);
    for (let i = 0; i < 7; i++) { const bx = 0.96 + i * 0.045; add(rbox(0.042, 0.2, 0.16, 0.004), i % 3 === 0 ? M.binder : M.binder2, 'binder', bx, 1.409, WZ + 0.09, { rot: [0, 0, i === 6 ? -0.09 : 0] });
      if (i < 6) { add(new THREE.PlaneGeometry(0.026, 0.066), M.paper, 'binder_label', bx, 1.409 + 0.045, WZ + 0.1708); add(new THREE.CircleGeometry(0.008, 24), M.pc_dark, 'binder_hole', bx, 1.409 - 0.062, WZ + 0.1708); } } }

  // ---------- свет (ART-49, ART-100): скрытые лампы над доской, настольная лампа, ночной свет окна справа
  const lampPos = LW(BULB);                                                      // источник — в центре колбы
  // Настольная лампа: спад света смягчён (decay 1) — настоящая точка в 30 см от стола даёт пересвеченное пятно и черноту вокруг,
  // а длинная колба с отражателем светит ровнее. Для запекания отражённого света — своя, физическая сила (bake).
  const lights = [
    // лампы над доской: четыре в ряд, скрыты выше кадра; свет ровный по всей ширине — листы и снимки должны хорошо читаться (автор 03.12)
    ...[-0.57, -0.19, 0.19, 0.57].map((x, i) => ({ name: 'board_' + (i + 1), layer: 'board', type: 'spot', pos: [x, S.board.y + S.board.h / 2 + 0.39, -0.24], target: [x, S.board.y - 0.08, WZ], intensity: 2.3, color: [1.0, 0.8, 0.58], angle: 0.6, penumbra: 0.75 })),
    { name: 'desk_lamp', layer: 'lamp', type: 'spot', pos: lampPos, target: [lampPos[0], T, lampPos[2] + 0.05], intensity: 2.1, decay: 2, bake: 2.1, radius: 0.0225 * LS, color: [1.0, 0.80, 0.52], angle: 1.25, penumbra: 0.45 },
    { name: 'window', layer: 'window', type: 'spot', pos: [3.6, 3.4, 3.1], target: [1.0, 0.9, -0.2], intensity: 110, color: [0.62, 0.70, 0.86], angle: 0.42, penumbra: 0.4, radius: 0.02 },
  ];
  return { group: g, lights, materials: M, fx: FX, shade: SH, phone: PHI, inbox: IBX, pc: { x: S.mon.x, y: T + PCD.foot + PCD.h / 2, z: S.mon.z, ry: S.mon.ry, w: PCD.w, h: PCD.h, d: PCD.d, rec: 0.0025, foot: PCD.foot }, lamp: { bulb: lampPos, r: 0.0225 * LS, scale: LS, atlas } };
}
