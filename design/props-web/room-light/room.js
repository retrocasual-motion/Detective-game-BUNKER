// room.js — серая сцена кабинета следователя по эталону K7 (ART-49): только формы и простые материалы, без фото-карт.
// Проба света: одна и та же сцена показывается с живым светом (RM-B) и с запечённым отражённым светом (RM-C).
// Единицы — метры. Оси: X — вправо, Y — вверх, +Z — к сидящему. Столешница — y = 0,77; стена с доской — z = −0,5.
// buildRoom(THREE) → { group, lights: [{ name, layer, type, pos, target, intensity, color, angle, penumbra }] }
// Меши с userData.noBake (стекло лотка и стакана) в запекание не идут.
export const ROOM = {
  desk: { w: 2.2, d: 0.9, top: 0.77 }, wallZ: -0.5, half: 2.1, back: 3.0, h: 2.7,
  board: { w: 1.9, h: 1.07, y: 1.62 },
  lamp: { x: -0.62, z: -0.14 }, eye: [0, 1.34, 1.95], look: [0, 1.10, -0.5],
};

export function buildRoom(THREE) {
  const R = ROOM, g = new THREE.Group(); g.name = 'room';
  const mat = (name, color, rough, metal = 0, extra = {}) => { const m = new THREE.MeshStandardMaterial(Object.assign({ color, roughness: rough, metalness: metal }, extra)); m.name = name; return m; };
  const M = {
    wall: mat('wall', 0x55584f, 0.92), floor: mat('floor', 0x2a2622, 0.8), ceil: mat('ceil', 0x6a6a64, 0.95),
    wood: mat('wood', 0x4a3322, 0.42), woodDark: mat('wood_dark', 0x2e2016, 0.5), cork: mat('cork', 0xa87e4f, 0.95),
    frame: mat('frame', 0x5a3d26, 0.5), paper: mat('paper', 0xe6dfcc, 0.85), note: mat('note', 0xd9c65a, 0.85), photo: mat('photo', 0x6f6d68, 0.6),
    brass: mat('brass', 0xb08d57, 0.28, 1), shade: mat('shade', 0x1f7a3a, 0.18, 0), shadeIn: mat('shade_in', 0xf2efe6, 0.6),
    black: mat('black', 0x121213, 0.45), screen: mat('screen', 0x08090a, 0.12), steel: mat('steel', 0x6d7072, 0.5, 0.6),
    binder: mat('binder', 0x8b8a84, 0.7), binder2: mat('binder2', 0x7a5a3a, 0.7), coat: mat('coat', 0x8a7a5c, 0.9), card: mat('card', 0xc9b98f, 0.8),
    glass: new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, metalness: 0, transmission: 1, thickness: 0.004, ior: 1.5, transparent: true, opacity: 1 }),
    whisky: new THREE.MeshPhysicalMaterial({ color: 0xb8661a, roughness: 0.05, transmission: 0.9, thickness: 0.05, ior: 1.36, transparent: true }),
  };
  M.glass.name = 'glass'; M.whisky.name = 'whisky';
  let n = 0;
  const add = (geo, m, name, x = 0, y = 0, z = 0, opt = {}) => { const o = new THREE.Mesh(geo, m); o.name = name + '_' + (n++); o.position.set(x, y, z); o.castShadow = opt.cast !== false; o.receiveShadow = true; if (opt.rot) o.rotation.set(...opt.rot); if (opt.noBake) o.userData.noBake = true; g.add(o); return o; };
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
  const T = R.desk.top, WZ = R.wallZ, H = R.h;

  // ---------- комната: коробка 4,2 × 2,7 × 3,5 м
  add(box(2 * R.half, 0.1, R.back - WZ), M.floor, 'floor', 0, -0.05, (R.back + WZ) / 2);
  add(box(2 * R.half, 0.1, R.back - WZ), M.ceil, 'ceiling', 0, H + 0.05, (R.back + WZ) / 2);
  add(box(2 * R.half + 0.2, H, 0.1), M.wall, 'wall_board', 0, H / 2, WZ - 0.05);
  add(box(2 * R.half + 0.2, H, 0.1), M.wall, 'wall_door', 0, H / 2, R.back + 0.05);
  add(box(0.1, H, R.back - WZ), M.wall, 'wall_left', -R.half - 0.05, H / 2, (R.back + WZ) / 2);
  // правая стена с окном 1,2 × 1,3 м (самого окна в кадре нет — ART-100)
  { const zc = 0.9, ww = 1.2, y0 = 0.95, y1 = 2.25, len = R.back - WZ, x = R.half + 0.05;
    add(box(0.1, y0, len), M.wall, 'wall_right_low', x, y0 / 2, (R.back + WZ) / 2);
    add(box(0.1, H - y1, len), M.wall, 'wall_right_top', x, (H + y1) / 2, (R.back + WZ) / 2);
    add(box(0.1, y1 - y0, zc - ww / 2 - WZ), M.wall, 'wall_right_a', x, (y0 + y1) / 2, (WZ + zc - ww / 2) / 2);
    add(box(0.1, y1 - y0, R.back - zc - ww / 2), M.wall, 'wall_right_b', x, (y0 + y1) / 2, (R.back + zc + ww / 2) / 2); }
  // дверь в левой стене у дальнего угла (в кадре стола её нет; видна в меню)
  add(box(0.05, 2.05, 0.9), M.woodDark, 'door', -R.half + 0.03, 1.025, 2.2);

  // ---------- доска
  add(box(R.board.w + 0.06, R.board.h + 0.06, 0.03), M.frame, 'board_frame', 0, R.board.y, WZ + 0.015);
  add(box(R.board.w, R.board.h, 0.02), M.cork, 'board_cork', 0, R.board.y, WZ + 0.028);
  { const rs = (s) => () => (s = Math.imul(s ^ (s >>> 15), 2246822507) ^ Math.imul(s ^ (s >>> 13), 3266489909), ((s ^= s >>> 16) >>> 0) / 4294967296), r = rs(77);
    for (let i = 0; i < 26; i++) { const k = r(), w = k < 0.3 ? 0.075 : k < 0.75 ? 0.15 : 0.2, h = k < 0.3 ? 0.075 : k < 0.75 ? 0.105 : 0.27, m = k < 0.3 ? M.note : k < 0.75 ? M.photo : M.paper;
      add(box(w, h, 0.002), m, 'pin', (r() - 0.5) * (R.board.w - 0.3), R.board.y + (r() - 0.5) * (R.board.h - 0.3), WZ + 0.04 + i * 0.0002, { rot: [0, 0, (r() - 0.5) * 0.12], cast: false }); } }

  // ---------- стол
  add(box(R.desk.w, 0.04, R.desk.d), M.wood, 'desk_top', 0, T - 0.02, 0);
  for (const sx of [-1, 1]) add(box(0.5, T - 0.06, R.desk.d - 0.1), M.woodDark, 'desk_ped', sx * (R.desk.w / 2 - 0.27), (T - 0.06) / 2 + 0.01, 0);
  add(box(R.desk.w - 1.0, 0.45, 0.02), M.woodDark, 'desk_panel', 0, T - 0.3, -R.desk.d / 2 + 0.06);
  // кресло: спинка на переднем плане
  add(box(0.55, 0.5, 0.08), M.black, 'chair_back', 0, 0.70, 0.86, { rot: [-0.12, 0, 0] });
  add(box(0.5, 0.07, 0.48), M.black, 'chair_seat', 0, 0.47, 0.6);

  // ---------- лампа-«банкир»
  { const L = R.lamp, lg = new THREE.Group(); lg.name = 'lamp'; lg.position.set(L.x, T, L.z); g.add(lg);
    const put = (geo, m, name, x, y, z, rot) => { const o = new THREE.Mesh(geo, m); o.name = name + '_' + (n++); o.position.set(x, y, z); if (rot) o.rotation.set(...rot); o.castShadow = true; o.receiveShadow = true; lg.add(o); return o; };
    const prof = [[0, 0], [0.085, 0], [0.088, 0.008], [0.07, 0.02], [0.04, 0.03], [0.022, 0.045], [0.016, 0.07], [0, 0.07]].map((p) => new THREE.Vector2(p[0], p[1]));
    put(new THREE.LatheGeometry(prof, 40), M.brass, 'lamp_base', 0, 0, 0);
    put(new THREE.CylinderGeometry(0.009, 0.011, 0.24, 16), M.brass, 'lamp_stem', 0, 0.19, 0);
    put(new THREE.TorusGeometry(0.06, 0.007, 10, 24, Math.PI * 0.6), M.brass, 'lamp_arc', 0.0, 0.305, 0.058, [0, Math.PI / 2, Math.PI * 0.2]);
    // абажур: лежачий полуцилиндр, зелёное стекло снаружи, белое нутро; наклонён к сидящему
    const sh = new THREE.Group(); sh.position.set(0, 0.375, 0.07); sh.rotation.x = 0.33; lg.add(sh);
    const half = (r, len) => { const c = new THREE.CylinderGeometry(r, r, len, 32, 1, true, 0, Math.PI); c.rotateZ(Math.PI / 2); return c; };
    const so = new THREE.Mesh(half(0.068, 0.27), M.shade); so.name = 'lamp_shade_out_' + (n++); so.castShadow = true; sh.add(so);
    const si = new THREE.Mesh(half(0.064, 0.262), M.shadeIn); si.name = 'lamp_shade_in_' + (n++); si.material.side = THREE.BackSide; sh.add(si);
    for (const sx of [-1, 1]) { const cap = new THREE.Mesh(new THREE.CircleGeometry(0.068, 24, 0, Math.PI), M.shade); cap.name = 'lamp_shade_cap_' + (n++); cap.material.side = THREE.DoubleSide; cap.position.x = sx * 0.135; cap.rotation.y = sx * Math.PI / 2; cap.castShadow = true; sh.add(cap); }
    const bulb = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.16, 12).rotateZ(Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x1a1a1a, emissive: new THREE.Color(1.0, 0.82, 0.55), emissiveIntensity: 3 })); bulb.name = 'lamp_bulb'; bulb.position.y = 0.02; bulb.userData.noBake = true; bulb.userData.bulb = true; sh.add(bulb);
    M.shade.side = THREE.DoubleSide; }

  // ---------- вещи стола
  // монитор
  add(box(0.44, 0.36, 0.045), M.black, 'monitor', 0.42, T + 0.3, -0.24, { rot: [-0.06, -0.12, 0] });
  add(new THREE.PlaneGeometry(0.39, 0.31), M.screen, 'monitor_screen', 0.4227, T + 0.3, -0.2163, { rot: [-0.06, -0.12, 0], cast: false });
  add(box(0.06, 0.12, 0.04), M.black, 'monitor_neck', 0.42, T + 0.08, -0.27);
  add(box(0.24, 0.015, 0.18), M.black, 'monitor_foot', 0.42, T + 0.0075, -0.25);
  // телефон
  add(box(0.21, 0.05, 0.2), M.black, 'phone_body', 0.74, T + 0.03, 0.16, { rot: [0.16, -0.25, 0] });
  add(box(0.055, 0.035, 0.2), M.black, 'phone_handset', 0.665, T + 0.075, 0.14, { rot: [0.16, -0.25, 0] });
  add(box(0.07, 0.003, 0.03), M.steel, 'phone_lcd', 0.775, T + 0.068, 0.1, { rot: [0.16, -0.25, 0], cast: false });
  // лоток «Входящие» (стекло) и лист в нём
  { const x = 0.92, z = -0.2, w = 0.26, d = 0.34, h = 0.06, t = 0.003;
    add(box(w, t, d), M.glass, 'tray_bottom', x, T + t / 2, z, { noBake: true, cast: false });
    for (const s of [-1, 1]) add(box(t, h, d), M.glass, 'tray_side', x + s * w / 2, T + h / 2, z, { noBake: true, cast: false });
    add(box(w, h, t), M.glass, 'tray_back', x, T + h / 2, z - d / 2, { noBake: true, cast: false });
    add(box(0.21, 0.004, 0.297), M.paper, 'tray_paper', x, T + 0.006, z, { cast: false }); }
  // стакан
  { const x = 1.0, z = 0.24; add(new THREE.CylinderGeometry(0.036, 0.032, 0.09, 28, 1, true), M.glass, 'glass', x, T + 0.045, z, { noBake: true, cast: false });
    add(new THREE.CylinderGeometry(0.0335, 0.0315, 0.03, 28), M.whisky, 'whisky', x, T + 0.017, z, { noBake: true, cast: false });
    add(new THREE.CylinderGeometry(0.032, 0.032, 0.004, 28), M.glass, 'glass_bottom', x, T + 0.002, z, { noBake: true, cast: false }); }
  // папки, бумаги, пакет
  for (let i = 0; i < 4; i++) add(box(0.33, 0.012, 0.24), M.card, 'folder', -0.78 + i * 0.006, T + 0.006 + i * 0.013, 0.22, { rot: [0, 0.18 + i * 0.03, 0] });
  for (let i = 0; i < 3; i++) add(box(0.24, 0.006, 0.17), M.card, 'folder_b', -0.2, T + 0.003 + i * 0.007, -0.02, { rot: [0, -0.08 + i * 0.04, 0] });
  for (let i = 0; i < 5; i++) add(box(0.21, 0.0012, 0.297), M.paper, 'sheet', 0.14 + i * 0.012, T + 0.001 + i * 0.0013, 0.21, { rot: [0, 0.22 - i * 0.07, 0], cast: false });
  add(box(0.085, 0.002, 0.055), M.card, 'card', 0.17, T + 0.009, 0.2, { rot: [0, 0.1, 0], cast: false });
  add(box(0.22, 0.004, 0.16), M.glass, 'bag', -0.27, T + 0.003, 0.26, { rot: [0, 0.3, 0], noBake: true, cast: false });

  // ---------- полутень по бокам (ART-49): вешалка с плащом слева, картотека и полка справа
  { const x = -1.62, z = -0.22;
    add(new THREE.CylinderGeometry(0.018, 0.022, 1.85, 16), M.woodDark, 'rack_pole', x, 0.925, z);
    add(new THREE.CylinderGeometry(0.2, 0.26, 0.03, 20), M.woodDark, 'rack_foot', x, 0.015, z);
    for (let i = 0; i < 4; i++) add(new THREE.TorusGeometry(0.08, 0.008, 8, 16, Math.PI), M.woodDark, 'rack_hook', x + Math.cos(i * 1.57) * 0.08, 1.8, z + Math.sin(i * 1.57) * 0.08, { rot: [0, -i * 1.57, 0] });
    const prof = [[0.0, 1.72], [0.11, 1.70], [0.17, 1.6], [0.16, 1.3], [0.19, 0.95], [0.22, 0.6], [0.2, 0.45], [0.0, 0.45]].map((p) => new THREE.Vector2(p[0], p[1]));
    const coat = new THREE.LatheGeometry(prof, 28); coat.scale(1.25, 1, 0.62); add(coat, M.coat, 'coat', x + 0.1, 0, z + 0.1); }
  { const x = 1.6, z = -0.17, w = 0.47, d = 0.62, h = 1.32;
    add(box(w, h, d), M.steel, 'cabinet', x, h / 2, z);
    for (let i = 0; i < 4; i++) { add(box(w - 0.03, h / 4 - 0.02, 0.012), M.steel, 'cab_drawer', x, h / 8 + i * h / 4, z + d / 2 + 0.006); add(box(0.11, 0.018, 0.02), M.brass, 'cab_pull', x, h / 8 + i * h / 4 + 0.07, z + d / 2 + 0.022); }
    add(box(0.75, 0.03, 0.26), M.wood, 'shelf', 1.6, 1.86, WZ + 0.13);
    for (let i = 0; i < 6; i++) add(box(0.075, 0.31, 0.24), i % 3 === 2 ? M.binder2 : M.binder, 'binder', 1.33 + i * 0.082, 2.03, WZ + 0.13, { rot: [0, 0, i === 5 ? -0.09 : 0] });
    add(box(0.33, 0.06, 0.26), M.binder2, 'binder_flat', 1.72, 1.345, z + 0.05); add(box(0.31, 0.05, 0.25), M.binder, 'binder_flat', 1.71, 1.4, z + 0.04, { rot: [0, 0.08, 0] }); }

  // ---------- свет (ART-49, ART-100): лампы над доской (их не видно), настольная лампа, ночной свет окна справа
  const lampPos = [R.lamp.x, T + 0.375 + 0.018, R.lamp.z + 0.07];
  const lights = [
    { name: 'board_l', layer: 'board', type: 'spot', pos: [-0.55, 2.62, 0.25], target: [-0.5, 1.55, WZ], intensity: 26, color: [1.0, 0.93, 0.80], angle: 0.72, penumbra: 0.7 },
    { name: 'board_r', layer: 'board', type: 'spot', pos: [0.55, 2.62, 0.25], target: [0.5, 1.55, WZ], intensity: 26, color: [1.0, 0.93, 0.80], angle: 0.72, penumbra: 0.7 },
    { name: 'desk_lamp', layer: 'lamp', type: 'spot', pos: lampPos, target: [R.lamp.x, T, R.lamp.z + 0.22], intensity: 14, color: [1.0, 0.80, 0.52], angle: 1.25, penumbra: 0.35 },
    { name: 'window', layer: 'window', type: 'spot', pos: [3.6, 2.2, 3.1], target: [1.3, 1.1, -0.3], intensity: 90, color: [0.62, 0.70, 0.86], angle: 0.42, penumbra: 0.4 },
  ];
  return { group: g, lights, materials: M };
}
