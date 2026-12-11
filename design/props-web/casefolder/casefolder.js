// casefolder.js — папка дела бюро (A-285): плотный картон (pressboard), тканевый корешок цвета бюро, наклейка бюро, закладка
// с названием раздела. Выбор автора 11.12: форма 3, цвета 2, корешок синий, портрет 24 × 30,5 см (FO-A).
// Вещь лежит обложкой вверх: X — ширина (корешок у −X, закладка у +X), Z — высота листа (верх папки у −Z), Y — вверх, низ на y = 0.
//
// Карты — tools/make_maps.py из фотографий NB3 (лицо, оборот, торец): textures/full и textures/low.
// opts: section 1 | 2 | 3 (раздел: «Протоколы опроса», «Осмотр места происшествия», «Документация объекта и программы»),
//       paper — толщина пачки листов, м (0.003); pbrBase; mapSet 'full' | 'low'; lowPower; anisotropy; onChange.
// userData: ready (Promise), loadMapSet(set), setOpen(a) — раскрытие «книгой», a = 0 … 1: обложка откидывается влево до конца и ложится
//           изнанкой вверх, корешок-лента идёт вместе с ней (в комнате не используется: раскрытие — механика игры), dims, parts.
export const CASEFOLDER = { W: 0.240, H: 0.305, BOARD: 0.0008, TAB: [0.0125, 0.0304, 0.1097], STRIP: 0.016, R: 0.0085, RS: 0.002,
  PAPER: [0.216, 0.279], SECTIONS: ['Протоколы опроса', 'Осмотр места происшествия', 'Документация объекта и программы'] };

export function buildCaseFolder(THREE, opts = {}) {
  const rel = (p) => { try { return new URL(p, import.meta.url).href; } catch (e) { return p; } };
  const coarse = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches;
  const o = Object.assign({ section: 1, paper: 0.003, pbrBase: rel('./textures/'), anisotropy: 8, lowPower: coarse }, opts);
  let mapSet = o.mapSet || (o.lowPower ? 'low' : 'full');
  const C = CASEFOLDER, W = C.W, H = C.H, tb = C.BOARD, tp = o.paper, T = 2 * tb + tp, SW = W + C.STRIP;
  const root = new THREE.Group(); root.name = 'casefolder'; const loads = [], texReg = [], disposables = [];
  const loader = new THREE.TextureLoader(), url = (f, set) => o.pbrBase + set + '/' + f;
  const loadInto = (t, u) => new Promise((ok) => loader.load(u, (q) => { if (t.image && (t.image.width !== q.image.width || t.image.height !== q.image.height)) t.dispose(); t.image = q.image; t.needsUpdate = true;      /* другой размер набора — карта заводится заново */ if (o.onChange) o.onChange(); ok(true); }, undefined, () => ok(false)));
  function tex(file, srgb, wrap) { const t = new THREE.Texture(); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = o.anisotropy; if (wrap) t.wrapS = t.wrapT = THREE.RepeatWrapping;
    disposables.push(t); texReg.push({ t, file }); loads.push(loadInto(t, url(file, mapSet))); return t; }
  const std = (p) => { const m = new THREE.MeshStandardMaterial(Object.assign({ metalness: 0, roughness: 0.88 }, p)); disposables.push(m); return m; };

  // ---- карты
  const fa = tex('front' + o.section + '_a.webp', true), fn = tex('front' + o.section + '_n.webp'), fr = tex('front' + o.section + '_r.webp');      /* у каждой папки своя фотография обложки: свой износ и свой рельеф */
  const ba = tex('back_a.webp', true), bn = tex('back_n.webp'), br = tex('back_r.webp');
  const sa = tex('spine_a.webp', true), sn = tex('spine_n.webp'), ka = tex('kraft_a.webp', true, true);
  const eb = tex('edge_board_a.webp', true, true), ep = tex('edge_paper_a.webp', true, true);
  const mFront = std({ map: fa, normalMap: fn, roughnessMap: fr, roughness: 1 }), mBack = std({ map: ba, normalMap: bn, roughnessMap: br, roughness: 1 });
  const mKraft = std({ map: ka, roughness: 0.9 }), mEdge = std({ map: eb, roughness: 0.95 }), mPaperEdge = std({ map: ep, roughness: 0.92 }), mPaper = std({ color: 0xe9e6dc, roughness: 0.9 });
  const mSpine = std({ map: sa, normalMap: sn, roughness: 0.93 });
  eb.wrapS = ep.wrapS = THREE.MirroredRepeatWrapping;                     /* торцы: зеркальный повтор — стыка полосы не видно */
  ka.repeat.set(1 / 0.108, 1 / 0.1525);                                    /* участок картона 10,8 × 15,25 см, координаты сетки — в метрах */
  eb.repeat.set(1 / 0.072, 1 / tb);                                         /* торец картона: полоса на всю толщину, 7,2 см на повтор */

  // ---- картон толщиной tb по контуру: прямые углы у корешка, скруглённые у свободного края; tab — с закладкой
  function board(tab) {
    const s = new THREE.Shape(), x0 = -W / 2 + 0.0004, x1 = W / 2 - 0.0006, z0 = -H / 2 + 0.0006, z1 = H / 2 - 0.0006, r = C.R, rs = C.RS, k = 0.5523;
    s.moveTo(x0 + rs, z0); s.lineTo(x1 - r, z0); s.bezierCurveTo(x1 - r + r * k, z0, x1, z0 + r - r * k, x1, z0 + r);
    if (tab) { const a = -H / 2 + C.TAB[1], b = -H / 2 + C.TAB[2], xt = W / 2 + C.TAB[0] - 0.0006, q = 0.004; s.lineTo(x1, a - q); s.quadraticCurveTo(x1, a, x1 + q, a); s.lineTo(xt - q, a); s.quadraticCurveTo(xt, a, xt, a + q); s.lineTo(xt, b - q); s.quadraticCurveTo(xt, b, xt - q, b); s.lineTo(x1 + q, b); s.quadraticCurveTo(x1, b, x1, b + q); }
    s.lineTo(x1, z1 - r); s.bezierCurveTo(x1, z1 - r + r * k, x1 - r + r * k, z1, x1 - r, z1); s.lineTo(x0 + rs, z1); s.quadraticCurveTo(x0, z1, x0, z1 - rs); s.lineTo(x0, z0 + rs); s.quadraticCurveTo(x0, z0, x0 + rs, z0);
    const g = new THREE.ExtrudeGeometry(s, { depth: tb, bevelEnabled: false, curveSegments: 8 }); disposables.push(g);
    /* грани: 0 — верх (форма при z = 0), 2 — низ, 1 — торец. Фото лежит прямо на грани: край вещи — геометрия, а не прозрачность картинки */
    const cap = g.groups.find((q) => q.materialIndex === 0), side = g.groups.find((q) => q.materialIndex === 1), half = cap.count / 2, P = g.attributes.position, U = g.attributes.uv;
    g.clearGroups(); g.addGroup(cap.start, half, 0); g.addGroup(cap.start + half, half, 2); g.addGroup(side.start, side.count, 1);
    const uvTop = tab ? null : (x, z) => [(x + W / 2) / SW, 1 - (z + H / 2) / H], uvBot = tab ? (x, z) => [(W / 2 + C.STRIP - x) / SW, 1 - (z + H / 2) / H] : null;
    for (let i = cap.start; i < cap.start + cap.count; i += 1) { const f = i < cap.start + half ? uvTop : uvBot; if (f) { const q = f(P.getX(i), P.getY(i)); U.setXY(i, q[0], q[1]); } }
    g.rotateX(Math.PI / 2); g.translate(0, tb, 0);      /* форма в плоскости XZ, толщина по Y: 0 … tb */
    return new THREE.Mesh(g, tab ? [mKraft, mEdge, mBack] : [mFront, mEdge, mKraft]);
  }
  // ---- лицо закладки: бумага с названием раздела, с того же фото, что обложка
  function tabFace() {
    const s = new THREE.Shape(), x0 = W / 2 - 0.0012, a = -H / 2 + C.TAB[1] + 0.0004, b = -H / 2 + C.TAB[2] - 0.0004, xt = W / 2 + C.TAB[0] - 0.001, q = 0.0036;
    s.moveTo(x0, -a); s.lineTo(x0, -b); s.lineTo(xt - q, -b); s.quadraticCurveTo(xt, -b, xt, -b + q); s.lineTo(xt, -a - q); s.quadraticCurveTo(xt, -a, xt - q, -a); s.lineTo(x0, -a);      /* форма в плоскости XY с y = −z: после поворота грань смотрит вверх */
    const g = new THREE.ShapeGeometry(s, 6), P = g.attributes.position, U = g.attributes.uv; for (let i = 0; i < P.count; i += 1) U.setXY(i, (P.getX(i) + W / 2) / SW, 1 - (H / 2 - P.getY(i)) / H);
    g.rotateX(-Math.PI / 2); g.translate(0, tb + 0.00012, 0); disposables.push(g); const m = new THREE.Mesh(g, mFront); m.name = 'tab'; return m;
  }
  // ---- пачка листов: три стопки со сдвигом — край не идеально ровный
  function leaves() {
    const grp = new THREE.Group(), [pw, ph] = C.PAPER, n = 3, cx = -W / 2 + 0.011 + pw / 2, cz = -H / 2 + 0.011 + ph / 2, sh = [[0, 0, 0], [0.0007, -0.0005, 0.0016], [-0.0003, 0.0006, -0.0011]];
    for (let i = 0; i < n; i += 1) { const t = tp / n, g = new THREE.BoxGeometry(pw, t, ph), uv = g.attributes.uv, v0 = i / n, v1 = (i + 1) / n;
      for (const [f, len] of [[0, ph], [1, ph], [4, pw], [5, pw]]) for (let q = 0; q < 4; q += 1) { const k = f * 4 + q; uv.setXY(k, uv.getX(k) * len / 0.09 + i * 0.37, v0 + uv.getY(k) * (v1 - v0)); }
      const m = new THREE.Mesh(g, [mPaperEdge, mPaperEdge, mPaper, mPaper, mPaperEdge, mPaperEdge]); m.position.set(cx + sh[i][0], tb + t * (i + 0.5), cz + sh[i][1]); m.rotation.y = sh[i][2]; disposables.push(g); grp.add(m); }
    return grp;
  }

  // ---- сборка
  const back = new THREE.Group(); back.name = 'back'; back.add(board(true));
  back.add(tabFace());      /* оборот — на нижней грани картона: на фото закладка слева, корешок справа */
  const paper = leaves(); paper.name = 'paper';
  const front = new THREE.Group(); front.name = 'front'; front.position.set(-W / 2, tb + tp, 0);                                                     /* ось раскрытия — у корешка */
  { const b = board(false); b.position.x = W / 2; b.name = 'cover'; front.add(b); }
  /* ---- корешок: тканевая лента длиной SL, приклеенная к наружным граням обеих обложек. Закрыта — полукруг вокруг пачки;
     обложка откинута на угол th — дуга постоянной кривизны: от задней обложки лента уходит влево, к передней подходит по касательной.
     Обложка держится за конец ленты: корешок и обложка идут вместе, без подмен деталей. Раскрыта совсем — лента лежит плоско между обложками. */
  const SL = Math.PI * T / 2, SN = 16, SH = H - 0.0008, BX = -W / 2 + 0.0004, nA = (SN + 1) * 2, nC = SN + 2, nV = nA + 2 * nC;
  const sg = new THREE.BufferGeometry(), sP = new Float32Array(nV * 3), sNr = new Float32Array(nV * 3), sU = new Float32Array(nV * 2), sI = [];
  for (let i = 0; i <= SN; i += 1) for (let j = 0; j < 2; j += 1) { const k = i * 2 + j; sU[k * 2] = 1 - i / SN; sU[k * 2 + 1] = j; }      /* развёртка — как у прежнего полуцилиндра */
  for (let i = 0; i < SN; i += 1) { const a = i * 2; sI.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  for (let e = 0; e < 2; e += 1) { const q = nA + e * nC;                 /* торцы: закрывают просвет между лентой и пачкой, у раскрытой папки сходят на нет */
    for (let i = 0; i < nC; i += 1) { sU[(q + i) * 2] = 0.5; sU[(q + i) * 2 + 1] = e ? 0.98 : 0.02; sNr[(q + i) * 3 + 2] = e ? 1 : -1; }
    for (let i = 0; i < SN; i += 1) { if (e) sI.push(q, q + 2 + i, q + 1 + i); else sI.push(q, q + 1 + i, q + 2 + i); } }
  sg.setAttribute('position', new THREE.BufferAttribute(sP, 3)); sg.setAttribute('normal', new THREE.BufferAttribute(sNr, 3)); sg.setAttribute('uv', new THREE.BufferAttribute(sU, 2)); sg.setIndex(sI); disposables.push(sg);
  mSpine.side = THREE.DoubleSide;                                          /* у раскрытой папки лента видна изнутри */
  const spine = new THREE.Mesh(sg, mSpine); spine.name = 'spine';
  sa.repeat.set(0.3, 1); sa.offset.set(0.35, 0); sn.repeat.copy(sa.repeat); sn.offset.copy(sa.offset);
  { const g = new THREE.PlaneGeometry(C.STRIP, SH - 0.0012); disposables.push(g);      /* та же лента изнутри: полоса на изнанке передней обложки и на задней у корешка */
    const a = new THREE.Mesh(g, mSpine); a.name = 'tapeFront'; a.rotation.x = Math.PI / 2; a.position.set(0.0004 + C.STRIP / 2, -0.00012, 0); front.add(a);
    const b = new THREE.Mesh(g, mSpine); b.name = 'tapeBack'; b.rotation.x = -Math.PI / 2; b.position.set(BX + C.STRIP / 2, tb + 0.00012, 0); back.add(b); }
  function pose(th) {                                                      /* th — угол обложки, 0 … π */
    const k = Math.max(1e-4, Math.PI - th) / SL, lift = 0.00025 * th / Math.PI; let ex = BX, ey = 0;      /* lift: плоская лента не лежит в одной плоскости со столом */
    for (let i = 0; i <= SN; i += 1) { const u = k * SL * i / SN, x = BX - Math.sin(u) / k, y = (1 - Math.cos(u)) / k;
      for (let j = 0; j < 2; j += 1) { const q = (i * 2 + j) * 3; sP[q] = x; sP[q + 1] = y + lift; sP[q + 2] = (j - 0.5) * SH; sNr[q] = -Math.sin(u); sNr[q + 1] = -Math.cos(u); sNr[q + 2] = 0; }
      for (let e = 0; e < 2; e += 1) { const q = (nA + e * nC + 1 + i) * 3; sP[q] = x; sP[q + 1] = y + lift; sP[q + 2] = (e - 0.5) * SH; }
      ex = x; ey = y; }
    for (let e = 0; e < 2; e += 1) { const q = (nA + e * nC) * 3; sP[q] = (BX + ex) / 2; sP[q + 1] = ey / 2 + lift; sP[q + 2] = (e - 0.5) * SH; }
    sg.attributes.position.needsUpdate = true; sg.attributes.normal.needsUpdate = true; sg.computeBoundingSphere(); sg.computeBoundingBox();
    const c = Math.cos(th), s = Math.sin(th); front.rotation.z = th; front.position.set(ex - (0.0004 * c - tb * s), ey - (0.0004 * s + tb * c), 0);      /* наружная кромка обложки — на конце ленты */
  }
  pose(0);
  root.add(back, paper, front, spine);
  function setOpen(a) { pose(Math.max(0, Math.min(1, a)) * Math.PI); if (o.onChange) o.onChange(); }

  const ready = Promise.all(loads).then(() => true);
  function loadMapSet(set) { if (set === mapSet) return Promise.resolve(true); mapSet = set; root.userData.mapSet = set; return Promise.all(texReg.map((q) => loadInto(q.t, url(q.file, set)))).then(() => true); }
  function dispose() { for (const d of disposables) d.dispose(); }
  Object.assign(root.userData, { ready, loadMapSet, mapSet, setOpen, dispose, dims: { w: W, h: H, t: T, tab: C.TAB[0] }, section: C.SECTIONS[o.section - 1], parts: { back, paper, front, spine } });
  return root;
}
