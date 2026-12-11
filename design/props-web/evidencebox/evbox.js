// evbox.js — чистовой короб вещдоков «Изъятое при осмотре места» (вид W3: белый короб бюро, годы в архиве; выбор автора 11.12).
// 42 × 32 × 20 см, крышка 7,5 см со свесом 4 мм. Фактура каждой грани — фото NB3 строго в лоб (prompts/EB_faces.md), карты — tools/make_maps.py,
// одним файлом evbox.json. Геометрия: картон с толщиной и скруглёнными сгибами, нутро из крафта, прорези-ручки насквозь,
// лента отдельной деталью (на крышке, мостики через стык, концы на стенках), ярлык — наклейка с отошедшим углом.
// o.pack — уже загруженный evbox.json; иначе берётся o.url или файл рядом с модулем.
// userData: ready, lid (крышка — своя группа, начало в середине её верха), lidH, dims, seals (мостики ленты через стык), setSealed(v).
export function buildEvBox(THREE, o = {}) {
  const g = new THREE.Group(), lid = new THREE.Group(); let done; const ready = new Promise((r) => { done = r; });
  const W = 0.42, D = 0.32, H = 0.2, LH = 0.075, LO = 0.004, R = 0.0045, T = 0.005, UP = 0.002, LW = W + 2 * LO, LD = D + 2 * LO, YT = H + UP, E = 0.0006;
  const seals = []; lid.position.set(0, YT, 0); g.add(lid);
  Object.assign(g.userData, { ready, lid, lidH: LH, seals, mapSet: 'full', loadMapSet: () => ready, dims: { w: W, d: D, h: H }, setSealed: (v) => { for (const m of seals) m.visible = !!v; for (const m of g.userData.dark || []) m.color.setScalar(v ? 0.16 : 1); if (o.onChange) o.onChange(); },      /* под крышкой в коробе темно: нутро в прорезях-ручках не светится */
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
    const mF = mat('wall_front_a', 'wall_n', 'wall_r'), mBk = mat('wall_back_a', 'wall_n', 'wall_r'), mS = mat('side_a', 'side_n', 'side_r', { alphaTest: 0.5 });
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
    const mRF = mat('rim_front_a', 'rim_long_n', 'rim_long_r'), mRB = mat('rim_back_a', 'rim_long_n', 'rim_long_r'), mRS = mat('rim_side_a', 'rim_short_n', 'rim_short_r');
    [mRF, mRS, mRB, mRS].forEach((m, i) => add(lid, face(i, LW, LD, R, profL), m));
    add(lid, flat(LW - 2 * R, LD - 2 * R, 0, true, LW, LD), mat('top_a', 'top_n', 'top_r'));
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
    add(g, strip(wallP), tM, false); add(g, strip(mir(wallP)), tM, false); seals.push(add(g, strip(brP), tM, false), add(g, strip(mir(brP)), tM, false));
    // --- ярлык бюро: наклейка на крышке, ближний правый угол отошёл
    const [lx, lz, lw, ld] = P.meta.label_cm.map((v) => v * 0.01), LG = new THREE.PlaneGeometry(lw, ld, 34, 18).rotateX(-Math.PI / 2), lp = LG.attributes.position;
    for (let i = 0; i < lp.count; i += 1) { const dx = lw / 2 - lp.getX(i), dz = ld / 2 - lp.getZ(i), dd = (dx + dz) / 0.03; if (dd < 1) lp.setY(i, (1 - dd) * (1 - dd) * 0.0032); }
    LG.computeVertexNormals(); LG.translate(lx + lw / 2, E * 0.7, lz + ld / 2); add(lid, LG, mat('label_a', 'label_n', null, { roughness: 0.6, alphaTest: 0.5, side: THREE.DoubleSide, normalScale: new THREE.Vector2(0.3, 0.3) }), false);
    fin();
  };
  if (o.pack) init(o.pack); else fetch(o.url || new URL('./evbox.json', import.meta.url).href).then((r) => r.json()).then(init).catch((e) => { console.warn('короб вещдоков: карты не загрузились', e); done(); });
  return g;
}
