// evbox.js — чистовой короб вещдоков «Изъятое при осмотре места» (вид W3: белый короб бюро, годы в архиве; выбор автора 11.12).
// 42 × 32 × 20 см, крышка 7,5 см со свесом 4 мм. Фактура каждой грани — фото NB3 строго в лоб (prompts/EB_faces.md), карты — tools/make_maps.py,
// одним файлом evbox.json. Геометрия: картон с толщиной и скруглёнными сгибами, нутро из крафта, прорези-ручки насквозь,
// лента отдельной деталью (на крышке, мостики через стык, концы на стенках), ярлык — наклейка с отошедшим углом.
// o.pack — уже загруженный evbox.json; иначе берётся o.url или файл рядом с модулем.
// Остальные короба бюро — тот же короб с другим ярлыком: o.label = 'label_personal' | 'label_papers' | 'label_bank' (тексты — канон, см. make_maps.py);
// o.swap — передняя и задняя стенки меняются фактурой, чтобы пятна у двух коробов рядом не совпадали. Размер задаёт страница (масштаб группы).
// userData: ready, lid (крышка — своя группа, начало в середине её верха), lidH, dims, setOpen(k), open, OPEN, setSealed(v).
// Вскрытие OPN-B (выбор автора 12.12) — одно движение в три приёма, k = 0…1: лента отходит от стенки снизу вверх до стыка (к зрителю — раньше, сзади — следом),
// крышка поднимается прямо вверх, уходит назад по дуге и встаёт на ребро за коробом. Концы ленты остаются на крышке: сначала вытянуты наружу (за них тянут),
// потом висят, у стоящей крышки завёрнуты под борт. Время хода — у страницы (в лёгкой — 1,3 с), доли приёмов — userData.OPEN.
export function buildEvBox(THREE, o = {}) {
  const g = new THREE.Group(), lid = new THREE.Group(); let done; const ready = new Promise((r) => { done = r; });
  const W = 0.42, D = 0.32, H = 0.2, LH = 0.075, LO = 0.004, R = 0.0045, T = 0.005, UP = 0.002, LW = W + 2 * LO, LD = D + 2 * LO, YT = H + UP, E = 0.0006;
  const OPEN = { peel: [0, 0.36], peelBack: [0.07, 0.42], lift: [0.4, 0.64], away: [0.62, 1], up: 0.105, c1: [0, 0.37, -0.36], c2: [0, 0.3, -0.5], end: [0.012, 0.168, -0.208], rx: Math.PI / 2 + 0.2, rz: 0.05, rp: 2.4 };      /* доли приёмов вскрытия; путь крышки — кубическая кривая: назад почти плашмя, поворот в конце. Проверен: к коробу не ближе 2 см, выше 38 см не поднимается */
  const sm = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }, seg = (k, a) => (k - a[0]) / (a[1] - a[0]), mix = (a, b, t) => a + (b - a) * t; let tails = null;
  const setOpen = (k) => { k = Math.max(0, Math.min(1, k)); g.userData.open = k; const lift = sm(seg(k, OPEN.lift)), e = sm(seg(k, OPEN.away)), u = 1 - e, P1 = [0, YT + OPEN.up, 0], re = Math.pow(e, OPEN.rp);
    if (e > 0) lid.position.set(...P1.map((v, i) => u * u * u * v + 3 * u * u * e * OPEN.c1[i] + 3 * u * e * e * OPEN.c2[i] + e * e * e * OPEN.end[i])); else lid.position.set(0, YT + OPEN.up * lift, 0); lid.rotation.set(OPEN.rx * re, 0, OPEN.rz * re);
    if (tails) tails(k); const d = 0.16 + 0.84 * sm((k - OPEN.lift[0]) / 0.3); for (const m of g.userData.dark || []) m.color.setScalar(d); if (o.onChange) o.onChange(); };      /* под крышкой в коробе темно: нутро в прорезях-ручках не светится */
  lid.position.set(0, YT, 0); g.add(lid);
  Object.assign(g.userData, { ready, lid, lidH: LH, seals: [], open: 0, OPEN, setOpen, mapSet: 'full', loadMapSet: () => ready, dims: { w: W, d: D, h: H }, setSealed: (v) => setOpen(v ? 0 : 1),
    dispose: () => g.traverse((q) => { if (q.isMesh) { q.geometry.dispose(); for (const k of ['map', 'normalMap', 'roughnessMap', 'alphaMap']) if (q.material[k]) q.material[k].dispose(); q.material.dispose(); } }) });

  // --- грань скруглённого короба: стенка k (0 — к зрителю +z, 1 — правая +x, 2 — задняя, 3 — левая) от середины одного сгиба до середины другого.
  // prof — вертикальный профиль: [{ off — отступ внутрь, y, nh, ny — нормаль (вбок, вверх), v }]. inner — изнанка (нормали внутрь).
  const face = (k, w, d, r, prof, inner) => {
    const a = (k % 2 ? d : w) / 2, b = (k % 2 ? w : d) / 2, N = 5, hs = [];
    for (let i = 0; i <= N; i += 1) { const t = (135 - 45 * i / N) * Math.PI / 180; hs.push([-a + r, b - r, Math.cos(t), Math.sin(t)]); }
    for (let i = 0; i <= N; i += 1) { const t = (90 - 45 * i / N) * Math.PI / 180; hs.push([a - r, b - r, Math.cos(t), Math.sin(t)]); }
    const pos = [], nor = [], uv = [], idx = [], c = Math.cos(k * Math.PI / 2), s = Math.sin(k * Math.PI / 2), sg = inner ? -1 : 1;
    for (const p of prof) for (const [cx, cz, nx, nz] of hs) { const x = cx + nx * (r - p.off), z = cz + nz * (r - p.off); pos.push(x * c + z * s, p.y, -x * s + z * c); nor.push(sg * p.nh * (nx * c + nz * s), sg * p.ny, sg * p.nh * (-nx * s + nz * c)); uv.push((x + a) / (2 * a), p.v); }
    const n = hs.length; for (let j = 0; j < prof.length - 1; j += 1) for (let i = 0; i < n - 1; i += 1) { const q = j * n + i; if (inner) idx.push(q, q + n, q + 1, q + 1, q + n, q + n + 1); else idx.push(q, q + 1, q + n, q + 1, q + n + 1, q + n); }
    const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); G.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); G.setIndex(idx); return G;
  };
  const arc = (y0, r, from, to, vOf, n = 5) => Array.from({ length: n + 1 }, (_, i) => { const f = (from + (to - from) * i / n) * Math.PI / 180; return { off: r * (1 - Math.cos(f)), y: y0 + r * Math.sin(f), nh: Math.cos(f), ny: Math.sin(f), v: vOf(y0 + r * Math.sin(f)) }; });
  // плоская грань по проекции сверху: w × d на высоте y, смотрит вверх или вниз; карта — на весь габарит uw × ud
  const flat = (w, d, y, up, uw, ud) => { const G = new THREE.PlaneGeometry(w, d).rotateX(up ? -Math.PI / 2 : Math.PI / 2); G.translate(0, y, 0); const p = G.attributes.position, u = G.attributes.uv; for (let i = 0; i < p.count; i += 1) u.setXY(i, p.getX(i) / uw + 0.5, 0.5 - p.getZ(i) / ud); return G; };
  const add = (to, G, m, cast = true) => { const q = new THREE.Mesh(G, m); q.castShadow = cast; q.receiveShadow = true; to.add(q); return q; };

  const init = (P) => {
    const L = new THREE.TextureLoader(); let left = 1; const fin = () => { left -= 1; if (o.onChange) o.onChange(); if (!left) done(); };
    const tex = (n, srgb) => { left += 1; const t = L.load(P[n], fin, undefined, fin); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = o.anisotropy || 16; return t; };
    // сдвиг уровня мип-карты на −1: под острым углом карта не размывается (как у болванки — замечание автора 11.12)
    const sharp = (m) => { m.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', '#ifdef USE_MAP\n\tdiffuseColor *= texture2D( map, vMapUv, -1.0 );\n#endif'); }; m.customProgramCacheKey = () => 'evbox-lod-1'; return m; };
    const mat = (a, n, r, x = {}) => sharp(new THREE.MeshStandardMaterial(Object.assign({ map: tex(a, true), normalMap: n ? tex(n) : null, roughnessMap: r ? tex(r) : null, roughness: r ? 1 : 0.9, metalness: 0, normalScale: new THREE.Vector2(0.8, 0.8) }, x)));
    const kraft = mat('kraft_a', 'kraft_n', null, { roughness: 0.94 }), hole = tex('side_hole'), kraftH = mat('kraft_a', 'kraft_n', null, { roughness: 0.94, alphaMap: hole, alphaTest: 0.5 });
    const k = P.meta.kraft_rgb, edgeM = new THREE.MeshStandardMaterial({ color: new THREE.Color().setRGB(k[0] / 255 * 0.8, k[1] / 255 * 0.8, k[2] / 255 * 0.8, THREE.SRGBColorSpace), roughness: 0.97, metalness: 0 });      /* срез картона */
    // --- короб: стенки со сгибом у дна и завёрнутой кромкой сверху
    const vB = (y) => y / H, profB = [...arc(R, R, -90, 0, vB), ...arc(H - R, R, 0, 90, vB), { off: T, y: H, nh: 0, ny: 1, v: 1 }];
    const wf = o.swap ? 'wall_back_a' : 'wall_front_a', wb = o.swap ? 'wall_front_a' : 'wall_back_a', mF = mat(wf, 'wall_n', 'wall_r'), mBk = mat(wb, 'wall_n', 'wall_r'), mS = mat('side_a', 'side_n', 'side_r', { alphaTest: 0.5 });
    [mF, mS, mBk, mS].forEach((m, i) => add(g, face(i, W, D, R, profB), m));
    add(g, flat(W - 2 * R, D - 2 * R, 0, false, W, D), mat('bottom_a', 'bottom_n', null, { roughness: 0.92 }));
    const profI = [{ off: T, y: T, nh: 1, ny: 0, v: T / H }, { off: T, y: H, nh: 1, ny: 0, v: 1 }];
    const kB = kraft.clone(), kBH = kraftH.clone(); [kB, kBH, kB, kBH].forEach((m, i) => add(g, face(i, W, D, R, profI, true), sharp(m), false));
    const insM = mat('inside_a', 'inside_n', null, { roughness: 0.94 }), insB = insM.clone(); add(g, flat(W - 2 * T, D - 2 * T, T, true, W, D), sharp(insB), false); g.userData.dark = [kB, kBH, insB]; for (const m of g.userData.dark) m.color.setScalar(0.16);
    // прорези-ручки: срез картона по контуру прорези, насквозь
    const hc = P.meta.hole_cm;
    for (const sx of [1, -1]) { const pos = [], idx = [], n = hc.length; for (const [al, hy] of hc) { const z = -sx * al * 0.01; pos.push(sx * (W / 2 - 0.0004), hy * 0.01, z, sx * (W / 2 - T - 0.0004), hy * 0.01, z); }
      for (let i = 0; i < n; i += 1) { const a = 2 * i, b = 2 * ((i + 1) % n); idx.push(a, b, a + 1, a + 1, b, b + 1); }
      const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setIndex(idx); G.computeVertexNormals(); const m = edgeM.clone(); m.side = THREE.DoubleSide; add(g, G, m, false); }
    // --- крышка: борта, сгиб на верх, верх; изнутри крафт
    const vL = (y) => (y + LH) / LH, profL = [{ off: 0.0034, y: -LH, nh: 0, ny: -1, v: 0 }, { off: 0, y: -LH, nh: 0, ny: -1, v: 0 }, { off: 0, y: -LH, nh: 1, ny: 0, v: 0 }, ...arc(-R, R, 0, 90, vL)];
    const mRF = mat(o.swap ? 'rim_back_a' : 'rim_front_a', 'rim_long_n', 'rim_long_r'), mRB = mat(o.swap ? 'rim_front_a' : 'rim_back_a', 'rim_long_n', 'rim_long_r'), mRS = mat('rim_side_a', 'rim_short_n', 'rim_short_r');
    [mRF, mRS, mRB, mRS].forEach((m, i) => add(lid, face(i, LW, LD, R, profL), m));
    add(lid, flat(LW - 2 * R, LD - 2 * R, 0, true, LW, LD), mat('top_a', 'top_n', 'top_r', { shadowSide: THREE.DoubleSide }));      /* снятая крышка даёт сплошную тень, а не контур бортов */
    const TL = 0.0034, profLI = [{ off: TL, y: -LH, nh: 1, ny: 0, v: 0 }, { off: TL, y: -TL, nh: 1, ny: 0, v: 1 }];      /* картон крышки тоньше свеса: изнанка борта не входит в стенку короба */
    for (let i = 0; i < 4; i += 1) add(lid, face(i, LW, LD, R, profLI, true), kraft, false);
    add(lid, flat(LW - 2 * TL, LD - 2 * TL, -TL, false, LW, LD), insM, false);
    // --- лента: полоса вдоль пути в плоскости x = 0; v карты — доля пути от нижнего конца на передней стенке
    const tp = P.meta.tape, Lc = tp.len_cm, TC = tp.map_w_cm * 0.01, cmS = (v) => v * 0.01, tM = mat('tape_a', 'tape_n', null, { roughness: 0.6, alphaTest: 0.5, side: THREE.DoubleSide, normalScale: new THREE.Vector2(1.3, 1.3) });
    const strip = (pts) => { const pos = [], uv = [], idx = []; pts.forEach(([z, y, s], i) => { pos.push(-TC / 2, y, z, TC / 2, y, z); uv.push(0, s / Lc, 1, s / Lc); if (i) { const q = 2 * (i - 1); idx.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } });
      const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); G.setIndex(idx);
      const nor = []; pts.forEach((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dz = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dz, dy) || 1; nor.push(0, -dz / l, dy / l, 0, -dz / l, dy / l); }); G.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); return G; };      /* нормали — по касательной пути: изгибы ленты плавные */
    const yA = cmS(tp.wall_from_cm), yB = yA + cmS(tp.wall_cm), yC = YT - LH, s1 = tp.wall_cm, s2 = s1 + tp.bridge_cm, s3 = s2 + tp.rim_cm, s4 = s3 + tp.arc_cm, s5 = s4 + tp.top_cm;
    const sub = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => a.map((v, j) => v + (b[j] - v) * i / n));
    // передняя половина пути (в координатах короба), задняя — зеркально по z с путём Lc − s
    const wallP = sub([D / 2 + E, yA, 0], [D / 2 + E, yB, s1], 6), brP = sub([D / 2 + E, yB, s1], [LD / 2 + E, yC, s2], 8).map(([z, y, s], i) => { const t = i / 8, k = t * t * (3 - 2 * t); return [D / 2 + E + (LD - D) / 2 * k, y, s]; });      /* мостик через стык — плавной дугой от стенки к борту крышки */
    const lidP = [...sub([LD / 2 + E, yC, s2], [LD / 2 + E, YT - R, s3], 6), ...Array.from({ length: 6 }, (_, i) => { const f = (i + 1) / 6 * Math.PI / 2; return [LD / 2 - R + (R + E) * Math.cos(f), YT - R + (R + E) * Math.sin(f), s3 + tp.arc_cm * (i + 1) / 6]; })];
    const mir = (pts) => pts.map(([z, y, s]) => [-z, y, Lc - s]).reverse(), loc = (pts) => pts.map(([z, y, s]) => [z, y - YT, s]);
    const topP = sub([LD / 2 - R, YT + E, s4], [-LD / 2 + R, YT + E, s5], 16).slice(1, -1);
    add(lid, strip(loc([...lidP, ...topP, ...mir(lidP)])), tM, false);
    // sealAt(raycaster) — указатель на ленте (первое, что встречает луч): в игре короб вскрывают щелчком по самой ленте, не кнопкой; sealPoint — лента на середине крышки
    g.userData.sealAt = (rc) => { const h = rc.intersectObject(g, true)[0]; return !!h && h.object.material === tM; }; g.userData.sealPoint = () => new THREE.Vector3(0, YT + 0.002, 0);
    // концы ленты (стенка и мостик через стык) — подвижные: живут на крышке, форма — от доли вскрытия. Точка отрыва идёт снизу вверх; оторванная часть — дуга от точки отрыва:
    // поворот th на длине lb, дальше слабый изгиб cu (th > 0 — наружу, th < 0 — внутрь, под борт). Точки чаще у борта: там лента заворачивается.
    const rest = [...wallP, ...brP.slice(1)].map(([z, y, s]) => [z, y - YT, s]), NT = 40, TLc = 0.0034, RF = TLc / 2 + E;
    const at = (s) => { let i = 1; while (i < rest.length - 1 && rest[i][2] < s) i += 1; const a = rest[i - 1], b = rest[i], t = (s - a[2]) / (b[2] - a[2] || 1); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; };
    const sS = Array.from({ length: NT + 1 }, (_, i) => s2 * (1 - Math.pow(1 - i / NT, 1.7)));
    const mkTail = (sg) => { const G = new THREE.BufferGeometry(), pos = new Float32Array((NT + 1) * 6), nor = new Float32Array((NT + 1) * 6), uv = [], idx = []; for (let i = 0; i <= NT; i += 1) { const v = (sg > 0 ? sS[i] : Lc - sS[i]) / Lc; uv.push(0, v, 1, v); if (i) { const q = 2 * (i - 1); if (sg > 0) idx.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); else idx.push(q, q + 2, q + 1, q + 1, q + 2, q + 3); } }
      G.setAttribute('position', new THREE.BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); G.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); G.setIndex(idx); const m = add(lid, G, tM, false); m.frustumCulled = false;
      return (p, th, lb, cu) => { const sp = p * s2, A = at(sp), a1 = sp + 0.05 <= s2 ? at(sp + 0.05) : [A[0], A[1] + 1]; let tz = A[0] - a1[0], ty = A[1] - a1[1];      /* касательная — от ещё приклеенной части; выше стыка это борт крышки, он отвесный */
         const tl = Math.hypot(tz, ty) || 1; tz /= tl; ty /= tl; const P = new Array(NT + 1); let cz = A[0], cy = A[1], ps = sp;
        for (let i = NT; i >= 0; i -= 1) { const s = sS[i]; if (s >= sp) { P[i] = at(s); continue; } const ds = (ps - s) * 0.01, dm = (sp - s) * 0.01 - ds / 2, f = th * Math.min(1, dm / lb) + cu * Math.max(0, dm - lb),      /* путь ленты s — в сантиметрах, как в картах */
           c = Math.cos(f), n = Math.sin(f); cz += (tz * c - ty * n) * ds; cy += (tz * n + ty * c) * ds; ps = s; P[i] = [cz, cy]; }
        for (let i = 0; i <= NT; i += 1) { const a = P[Math.max(0, i - 1)], b = P[Math.min(NT, i + 1)], dz = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dz, dy) || 1, z = sg * P[i][0], y = P[i][1], q = i * 6; pos[q] = -TC / 2; pos[q + 1] = y; pos[q + 2] = z; pos[q + 3] = TC / 2; pos[q + 4] = y; pos[q + 5] = z; nor[q] = 0; nor[q + 1] = -dz / l; nor[q + 2] = sg * dy / l; nor[q + 3] = 0; nor[q + 4] = -dz / l; nor[q + 5] = sg * dy / l; }
        G.attributes.position.needsUpdate = true; G.attributes.normal.needsUpdate = true; }; };
    const tF = mkTail(1), tB = mkTail(-1), PULL = [2.2, 0.012, 9], HANG = [0.6, 0.03, -8], FOLD = [-Math.PI, Math.PI * RF, 0];      /* [поворот у точки отрыва, на какой длине, изгиб дальше (рад/м)]: за конец тянут вверх и наружу → висит → завёрнут под борт */
    const shape = (k, pe) => { const w1 = sm((k - pe[1]) / 0.2), w2 = sm((k - 0.66) / 0.24); return [0, 1, 2].map((i) => mix(mix(PULL[i], HANG[i], w1), FOLD[i], w2)); };
    tails = (k) => { tF(sm(seg(k, OPEN.peel)), ...shape(k, OPEN.peel)); tB(sm(seg(k, OPEN.peelBack)), ...shape(k, OPEN.peelBack)); }; setOpen(g.userData.open);
    // --- ярлык бюро: наклейка на крышке, ближний правый угол отошёл
    const [lx, lz, lw, ld] = P.meta.label_cm.map((v) => v * 0.01), LG = new THREE.PlaneGeometry(lw, ld, 34, 18).rotateX(-Math.PI / 2), lp = LG.attributes.position;
    for (let i = 0; i < lp.count; i += 1) { const dx = lw / 2 - lp.getX(i), dz = ld / 2 - lp.getZ(i), dd = (dx + dz) / 0.03; if (dd < 1) lp.setY(i, (1 - dd) * (1 - dd) * 0.0032); }
    LG.computeVertexNormals(); LG.translate(lx + lw / 2, E * 0.7, lz + ld / 2); add(lid, LG, mat((o.label && P[o.label + '_a'] ? o.label : 'label') + '_a', 'label_n', null, { roughness: 0.6, alphaTest: 0.5, side: THREE.DoubleSide, normalScale: new THREE.Vector2(0.3, 0.3) }), false);
    fin();
  };
  if (o.pack) init(o.pack); else fetch(o.url || new URL('./evbox.json', import.meta.url).href).then((r) => r.json()).then(init).catch((e) => { console.warn('короб вещдоков: карты не загрузились', e); done(); });
  return g;
}
