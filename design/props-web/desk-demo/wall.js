// wall.js — листы, булавки и нити на доске: общая часть полной (index.html) и лёгкой (lite.html) страниц демо.
// Правила — из игры (game/packages/game-web/src/wall/, только чтение): лист висит на одной булавке сверху посередине, чуть косо
// (у каждого свой наклон до 2,5°, всегда одинаковый); куда отпустили — там и висит, поверх остальных; нить идёт от булавки к булавке;
// вторая такая же нить не появляется. Жесты: потянуть лист — перенести; потянуть от булавки к другому листу — нить (пока тянут,
// нить висит от булавки к указателю); двойной щелчок по нити — снять.
// Вид (итерация 27, автор 04.12: «качественные и реалистичные красные нити… материал прям такой тонкой верёвки, нитки. И реалистичные
// булавки тоже»; доска пустая, для пробы — два настоящих листа): всё в настоящем размере и с фото-фактурами из папки wall/
// (tools/wall_assets.py). Лист — 115 мм в ширину: чуть меньше прежних листов-заглушек в 130 мм (автор 05.12: в настоящем А4 «улики очень огромные»; 07.12: «бумаги я бы сделал ещё меньше… чуть ещё меньше»; пропорции листа — А4); нить — кручёная пряжа 2 мм: лента с картинкой нити и ворса, три разных отрезка,
// у каждой нити свой отрезок и свой сдвиг по длине. Булавка — канцелярская, с головкой-«бочонком» (автор 04.12: «хочу эти варианты
// попробовать, а не круглая… длинная игла не должна быть видна, ведь её втащили в доску; может быть только совсем маленький кусочек»):
// красная прозрачная или алюминиевая, воткнута наклонно сверху, под головкой виден миллиметр иглы. У булавки с нитью поверх ложится
// второй слой — простая петля вокруг шейки с ворсинками, под булавкой ничего не торчит (автор 05.12: «торчащая нитка внизу у булавки бесит»); прежде — петля и узел под головкой, без свисающего конца (автор 05.12: «маленькие нити мне нравились… верни их», «не нравится кусок верёвки торчащий»); он того же материала, что и нить. Свет на доске сверху: верхний бок
// нити светлее нижнего, тени нити и булавки лежат ниже них, тень листа у верха узкая, к нижним углам (лист отходит от доски) шире и мягче.
// Край доски (итерация 35, автор 08.12: «хочу чтобы можно было булавку прям до края поставить доски а документ немного начал выезжать за границы
// ну как в реальности, как на рефах»): в пробке держится булавка, а не лист — головка доходит до рейки рамы, лист свешивается на раму и стену.
// Рейка выше пробки на 15 мм и закрыла бы лист; лист остаётся ровным и на своём месте, а по глубине сравнивается так, будто он ближе к камере (over).
const CW = 160, PIN_Y = 10, MM = 0.001, TH = 2 * MM;      // PIN_Y — булавка на 10 от верха листа, как в игре: у листа 130 мм это 8 мм, шапку документа она не закрывает
const DOCS = [{ id: 'act11', file: 'doc_act11.webp', px: [1588, 2246], pin: 'pushred' }, { id: 'p32', file: 'doc_p32.webp', px: [1588, 2246], holes: true, pin: 'pushred' }];      // pin — какая булавка у листа: автор 07.12 выбрал красную («красный выглядит хорошо»); алюминиевая — ?pin=pushalu
// булавки (tools/wall_assets.py → wall/meta.json): w, h — картинка, точек; r — половина поперечника валика головки, точек; mm — тот же поперечник, мм;
// head — верх головки, knot — где нить обходит головку, entry — где игла входит в доску; k — яркость под светом доски (у красной меньше: иначе выгорает в розовый)
const PINS = { pushalu: { w: 807, h: 1039, r: 168.1, mm: 8.5, k: 0.45, head: [404.3, 91.7], knot: [404.3, 500.5], entry: [412.0, 588.7] },
  pushred: { w: 831, h: 1057, r: 173.1, mm: 8.5, k: 0.35, head: [415.7, 94.0], knot: [415.7, 509.6], entry: [418.5, 593.4] } };
const YARN = { file: 'thread_yarn.webp', rows: 3, core: 0.2287, len: 57.42 };      // core — доля высоты строки под самой нитью; len — длина картинки в толщинах нити
const noise = (k, axis) => { let t = (k * 2654435761 + axis * 40503 + 0x9e3779b9) >>> 0; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const hash = (id) => [...id].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);
export const hangTilt = (id) => Math.round((noise(hash(id), 5) * 2 - 1) * 25) / 10;
const sm = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
function cv(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; }
// тень листа: лист прижат булавкой у верха и отходит от доски к низу, сильнее у нижних углов — тень там ниже и мягче. w, h — лист, м; mg — поле вокруг, м
const SH_MM = 2, sheetShadowCv = (w, h, mg) => cv(Math.round((w + 2 * mg) / MM / SH_MM), Math.round((h + 2 * mg) / MM / SH_MM), (g, cw, ch) => { const d = g.createImageData(cw, ch);
  for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) { const X = (i + 0.5) * SH_MM * MM - mg, Y = (j + 0.5) * SH_MM * MM - mg; let hh = 0.3, qx = X, qy = Y;
    for (let k = 0; k < 3; k++) { const u = Math.max(0, Math.min(1, qx / w)), v = Math.max(0, Math.min(1, qy / h)); hh = 0.3 + 5.5 * Math.pow(v, 1.6) * (0.45 + 0.55 * (2 * u - 1) * (2 * u - 1)); qx = X - 0.15 * hh * MM; qy = Y - 1.1 * hh * MM; }
    const sd = Math.max(Math.abs(qx - w / 2) - w / 2, Math.abs(qy - h / 2) - h / 2), b = (0.6 + 0.9 * hh) * MM; d.data[(j * cw + i) * 4 + 3] = 255 * (1 - sm(-b, b, sd)); }
  g.putImageData(d, 0, 0); });
const softCv = () => cv(4, 32, (g) => { const d = g.createImageData(4, 32); for (let j = 0; j < 32; j++) { const t = (j + 0.5) / 32 * 2 - 1, a = Math.exp(-t * t * 4.5); for (let i = 0; i < 4; i++) d.data[(j * 4 + i) * 4 + 3] = 255 * a; } g.putImageData(d, 0, 0); });

// o: { board: { x0, x1, y0, y1, z } — вся пробка в мире, м (без отступа от края); lip — на сколько рейка рамы заходит на пробку, м (0,0024 — рама демо);
//      over — на сколько всё висящее на доске «ближе» к камере при сравнении глубины, м (0,0165: рейка — 15 мм над пробкой); mat(kind, texture) — материал страницы со светом доски: лист ('card'), булавка ('pin'), нить ('thread');
//      redraw() — перерисовать кадр; cardW — ширина листа, м (0,115; настоящий А4 — 0,21); onMesh(mesh) — у детали сменилось место; shadowK — сила теней (1 — как в полной
//      странице; в лёгкой тень ложится на готовый кадр и берётся слабее); pin — одна булавка на все листы: pushalu или pushred (без неё — у каждого листа своя);
//      pinK — яркость булавок (1), threadK — яркость нити под светом доски (0,3); sheetShadow — плотность теней листа и нити (0,85); base — откуда брать картинки }
export function buildWall(THREE, o) {
  const B = o.board, K = (o.cardW || 0.115) / CW, SK = o.shadowK || 1, group = new THREE.Group(), items = [], threads = [], base = o.base || new URL('wall/', import.meta.url).href, TL = new THREE.TextureLoader();
  const load = (f, rep) => { const t = TL.load(base + f, () => o.redraw(), undefined, () => console.warn('[wall] нет картинки ' + f)); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) t.wrapS = THREE.RepeatWrapping; return t; };
  const ctex = (c) => { const t = new THREE.CanvasTexture(c); t.anisotropy = 4; return t; };
  const lit = (kind, t, k, cut) => { const m = o.mat(kind, t); m.color.multiplyScalar(k); if (cut) m.alphaTest = cut; else { m.transparent = true; m.depthWrite = false; m.alphaTest = 0.004; } m.needsUpdate = true; return m; };      // cut — лист: дырки от дырокола настоящие, край резкий
  const SHK = o.sheetShadow || 0.85;      // плотность теней листа и нити: под сильным светом доски половинное затемнение после проявки кадра почти не видно
  const dark = (t, k) => new THREE.MeshBasicMaterial({ color: 0x000000, map: t, transparent: true, opacity: k * SK, depthWrite: false });
  const quad = (PIN, ps, u0, u1) => { const x0 = -PIN.entry[0] * ps, x1 = (PIN.w - PIN.entry[0]) * ps, y1 = PIN.entry[1] * ps, y0 = -(PIN.h - PIN.entry[1]) * ps, g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([x0, y0, 0, x1, y0, 0, x0, y1, 0, x1, y1, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([u0, 0, u1, 0, u0, 1, u1, 1], 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3)); g.setIndex([0, 1, 2, 2, 1, 3]); return g; };      /* без нормалей свет страницы даёт в точке «не число», и оно расползается по всему кадру */
  // вид булавки: картинка «булавка | её тень» и картинка «нить на булавке | её тень»; точка входа иглы — место листа
  const kinds = {}, kind = (name) => { name = PINS[o.pin] ? o.pin : PINS[name] ? name : 'pushalu'; if (kinds[name]) return kinds[name]; const P = PINS[name], ps = P.mm * MM / 2 / P.r, t = load('pin_' + name + '.webp'), kt = load('pin_' + name + '_knot.webp');
    return (kinds[name] = { P, ps, R: P.mm * MM / 2, g: quad(P, ps, 0, 0.5), sg: quad(P, ps, 0.5, 1), m: lit('pin', t, P.k * (o.pinK || 1)), s: dark(t, 1), km: lit('thread', kt, TK), ks: dark(kt, 1),
      kOff: [(P.knot[0] - P.entry[0]) * ps, (P.entry[1] - P.knot[1]) * ps], hOff: [(P.head[0] - P.entry[0]) * ps, (P.entry[1] - P.head[1]) * ps] }); };
  const TK = o.threadK || 0.3, yarnT = load(YARN.file, true), yarnM = lit('thread', yarnT, TK), softM = dark(ctex(softCv()), SHK * 0.85);
  yarnM.vertexColors = true;
  const Z0 = 0.0008, DZ = 0.0003, pg = new THREE.Group(), tg = new THREE.Group();
  // поверх рейки: сдвиг глубины считается под камеру кадра (глубина в кадре нелинейна) по дальнему углу пробки и ставится на время рисования детали —
  // любому материалу, которым её рисуют (свой или общий материал прохода страницы), потом возвращается. Место детали в кадре от этого не меняется
  const LIP = o.lip != null ? o.lip : 0.0024, OVER = o.over != null ? o.over : 0.0165, v4 = new THREE.Vector3(), po = { f: -1, cam: null, u: 0, keep: [false, 0, 0] };
  const units = (r, cam) => { const f = r.info.render.frame; if (po.f === f && po.cam === cam) return po.u; let zm = 0; for (const x of [B.x0, B.x1]) for (const y of [B.y0, B.y1]) zm = Math.max(zm, -v4.set(x, y, B.z).applyMatrix4(cam.matrixWorldInverse).z);
    const e = cam.projectionMatrix.elements; po.f = f; po.cam = cam; po.u = e[11] === -1 && zm > 0 ? -OVER * (-e[14] / 2) / (zm * zm) * 16777216 : 0; return po.u; };
  const before = (r, s, cam, g, m) => { po.keep = [m.polygonOffset, m.polygonOffsetFactor, m.polygonOffsetUnits]; m.polygonOffset = true; m.polygonOffsetFactor = 0; m.polygonOffsetUnits = units(r, cam); };
  const after = (r, s, cam, g, m) => { m.polygonOffset = po.keep[0]; m.polygonOffsetFactor = po.keep[1]; m.polygonOffsetUnits = po.keep[2]; };
  // свет доски кончается у её края: часть листа, свесившаяся на раму и стену, плавно темнеет — на FADE к 20 см от пробки (иначе лист на тёмной стене светится, как на доске)
  const FADE = o.fade != null ? o.fade : 0.5, fade = (it) => { const p = it.card.geometry.attributes.position, c = it.card.geometry.attributes.color, s = it.g.scale.x, r = it.g.rotation.z, cs = Math.cos(r) * s, sn = Math.sin(r) * s;
    for (let i = 0; i < p.count; i++) { const lx = p.getX(i), ly = p.getY(i), x = it.x + lx * cs - ly * sn, y = it.y + lx * sn + ly * cs, k = 1 - FADE * sm(0, 0.2, Math.hypot(Math.max(B.x0 - x, 0, x - B.x1), Math.max(B.y0 - y, 0, y - B.y1))); c.setXYZ(i, k, k, k); } c.needsUpdate = true; };
  const fwd = (...ms) => { for (const m of ms) { m.onBeforeRender = before; m.onAfterRender = after; } };
  function add(d, x, y) { const cw = CW * (d.wk || 1), hu = cw * d.px[1] / d.px[0], it = { id: d.id, kind: 'doc', w: cw, h: hu, x, y, rot: hangTilt(d.id), order: items.length + 1 }, w = cw * K, h = hu * K, mg = 0.024, g = new THREE.Group();
    const cg = new THREE.PlaneGeometry(w, h, 8, 12).translate(0, PIN_Y * K - h / 2, 0); cg.setAttribute('color', new THREE.BufferAttribute(new Float32Array(cg.attributes.position.count * 3).fill(1), 3));      /* клетки листа — для затухания света за краем пробки (fade) */
    const card = new THREE.Mesh(cg, lit('card', load(d.file), 1, d.holes ? 0.5 : 0.01)); card.material.vertexColors = true; card.position.z = 0.0001;
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(w + 2 * mg, h + 2 * mg).translate(0, PIN_Y * K - h / 2, 0), dark(d.shadow ? load(d.shadow) : ctex(sheetShadowCv(w, h, mg)), SHK));
    const k = kind(d.pin), pin = new THREE.Mesh(k.g, k.m), pinSh = new THREE.Mesh(k.sg, k.s), kn = new THREE.Mesh(k.g, k.km), knSh = new THREE.Mesh(k.sg, k.ks);
    fwd(sh, card, pin, pinSh, kn, knSh); g.add(sh, card); group.add(g); pg.add(pinSh, knSh, pin, kn); Object.assign(it, { g, card, sh, pin, pinSh, kn, knSh, k }); items.push(it); return it; }
  group.add(tg, pg);
  const cx = (B.x0 + B.x1) / 2, top = B.y1 - 0.132;
  const docs = o.docs || DOCS; docs.forEach((d, i) => add(d, cx + (i - (docs.length - 1) / 2) * 0.4, top - (i % 2) * 0.07));      // o.docs — свой набор листов (лёгкая страница: листы дела из sheets.js); wk — ширина в долях целого листа, shadow — тень по форме рваного листа
  if (docs.length > 1) threads.push({ a: docs[0].id, b: docs[1].id });
  const byId = (id) => items.find((i) => i.id === id), topOrder = () => Math.max(0, ...items.map((i) => i.order)), knot = (it) => [it.x + it.k.kOff[0], it.y + it.k.kOff[1]];
  let drag = null, pull = null;
  // лента вдоль линии a → b с провисом sag, м: rows — места рядов поперёк (0…1), vmap — куда ряд ложится на картинке, shade — светлее сверху, темнее снизу
  function ribbon(a, b, sag, width, rows, u0, ulen, vmap, shade) { const N = sag > 0.0002 ? 14 : 1, L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1e-5, P = [], Nn = [], U = [], C = [], I = [], R = rows.length; let s = 0, px = a[0], py = a[1];
    for (let i = 0; i <= N; i++) { const t = i / N, x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t - 4 * sag * t * (1 - t); let tx = (b[0] - a[0]), ty = (b[1] - a[1]) - 4 * sag * (1 - 2 * t); const tl = Math.hypot(tx, ty) || 1; tx /= tl; ty /= tl; s += Math.hypot(x - px, y - py); px = x; py = y;
      for (let j = 0; j < R; j++) { const v = rows[j], e = (v - 0.5) * width; P.push(x - ty * e, y + tx * e, 0); Nn.push(0, 0, 1); U.push(u0 + s / ulen, vmap(v)); const k = shade ? 1 + shade * tx * Math.sign(v - 0.5) * Math.min(1, Math.abs(v - 0.5) * 2 / YARN.core) : 1; C.push(k, k, k); }
      if (i < N) for (let j = 0; j < R - 1; j++) { const q = i * R + j; I.push(q, q + R, q + 1, q + 1, q + R, q + R + 1); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(Nn, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g; }
  const c0 = 0.5 - YARN.core / 2, c1 = 0.5 + YARN.core / 2, RW = TH / YARN.core, ROWS = [0, c0, 0.5, c1, 1];
  function place() { const zt = B.z + Z0 + (topOrder() + 2) * DZ + 0.0008, tied = new Set(); for (const t of threads) { tied.add(t.a); tied.add(t.b); } if (pull) tied.add(pull.from.id);
    for (const it of items) { const lift = drag && drag.it === it; it.g.position.set(it.x, it.y, B.z + Z0 + it.order * DZ); it.g.rotation.z = it.rot * Math.PI / 180; it.g.scale.setScalar(lift ? 1.03 : 1); fade(it); it.sh.position.set(lift ? 0.003 : 0, lift ? -0.009 : 0, 0); it.sh.material.opacity = (lift ? 0.6 : 1) * SHK * SK; it.sh.renderOrder = 20 + it.order * 3; it.card.renderOrder = 21 + it.order * 3;
      const zp = zt + 0.0005 + it.order * 0.00002; it.kn.visible = it.knSh.visible = tied.has(it.id); it.pinSh.position.set(it.x, it.y, zt + 0.0004); it.knSh.position.set(it.x, it.y, zt + 0.00042); it.pin.position.set(it.x, it.y, zp); it.kn.position.set(it.x, it.y, zp + 0.00001);
      it.pinSh.renderOrder = 902; it.knSh.renderOrder = 903; it.pin.renderOrder = 904; it.kn.renderOrder = 905; }
    while (tg.children.length) { tg.children[0].geometry.dispose(); tg.remove(tg.children[0]); }
    const line = (a, b, key, loose) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), cs = Math.abs(b[0] - a[0]) / (L || 1), sag = loose ? 0.07 * L * (0.35 + 0.65 * cs) : 0.008 * L * cs, h = hash(key), row = h % YARN.rows;
      const s0 = new THREE.Mesh(ribbon([a[0] + 0.0004, a[1] - 0.0028], [b[0] + 0.0004, b[1] - 0.0028], sag, TH * 3.2, [0, 1], 0, 1, (v) => v, 0), softM); s0.position.z = zt; s0.renderOrder = 900;
      const s1 = new THREE.Mesh(ribbon(a, b, sag, RW, ROWS, noise(h, 3), YARN.len * TH, (v) => (row + v) / YARN.rows, 0.2), yarnM); s1.position.z = zt + 0.0002; s1.renderOrder = 901; fwd(s0, s1); tg.add(s0, s1); };
    for (const t of threads) { const a = byId(t.a), b = byId(t.b); if (a && b) line(knot(a), knot(b), t.a < t.b ? t.a + t.b : t.b + t.a, false); }
    if (pull && pull.to) line(knot(pull.from), pull.to, pull.from.id, true);
    if (o.onMesh) { group.updateMatrixWorld(true); for (const it of items) { o.onMesh(it.card); o.onMesh(it.pin); o.onMesh(it.kn); } for (const m of tg.children) if (m.renderOrder === 901) o.onMesh(m); }      /* странице: у листа, булавки и нити сменилось место (полной странице нужно для карты света) */
    o.redraw(); }
  const local = (it, bx, by) => { const r = -it.rot * Math.PI / 180, dx = bx - it.x, dy = by - it.y; return [dx * Math.cos(r) - dy * Math.sin(r), dx * Math.sin(r) + dy * Math.cos(r)]; };
  const seg = (px, py, a, b) => { const vx = b[0] - a[0], vy = b[1] - a[1], l2 = vx * vx + vy * vy || 1e-9, k = Math.max(0, Math.min(1, ((px - a[0]) * vx + (py - a[1]) * vy) / l2)); return Math.hypot(px - a[0] - vx * k, py - a[1] - vy * k); };
  function hit(bx, by, skip) { const list = items.slice().sort((a, b) => b.order - a.order);
    for (const it of list) if (it !== skip && seg(bx, by, [it.x, it.y], [it.x + it.k.hOff[0], it.y + it.k.hOff[1]]) < it.k.R * 1.15) return { t: 'pin', it };      // булавка — поверх всех листов: от иглы до верха головки
    for (const it of list) { if (it === skip) continue; const [lx, ly] = local(it, bx, by); if (Math.abs(lx) <= it.w * K / 2 && ly <= PIN_Y * K && ly >= PIN_Y * K - it.h * K) return { t: 'card', it }; }
    for (const th of threads) { const a = byId(th.a), b = byId(th.b); if (seg(bx, by, knot(a), knot(b)) < 0.005) return { t: 'thread', th }; }
    return null; }
  // в пробке держится булавка: головка доходит до рейки с боков и сверху (зазор полмиллиметра), снизу до рейки доходит игла; лист при этом свешивается на раму и стену
  const clamp = (it) => { const sx = LIP + it.k.R + 0.0005; it.x = Math.max(B.x0 + sx, Math.min(B.x1 - sx, it.x)); it.y = Math.max(B.y0 + LIP + 0.0015, Math.min(B.y1 - LIP - it.k.hOff[1] - 0.0015, it.y)); };
  const api = { group, items, threads,
    busy: () => !!(drag || pull),
    down(bx, by) { const h = hit(bx, by); if (!h || h.t === 'thread') return false; if (h.t === 'pin') pull = { from: h.it, to: null }; else { drag = { it: h.it, ox: bx - h.it.x, oy: by - h.it.y }; h.it.order = topOrder() + 1; } place(); return true; },
    move(bx, by) { if (drag) { drag.it.x = bx - drag.ox; drag.it.y = by - drag.oy; clamp(drag.it); } else if (pull) pull.to = [bx, by]; else return; place(); },
    up(bx, by) { if (pull) { const h = bx != null && hit(bx, by, pull.from); if (h && h.it && !threads.some((t) => (t.a === pull.from.id && t.b === h.it.id) || (t.b === pull.from.id && t.a === h.it.id))) threads.push({ a: pull.from.id, b: h.it.id }); } drag = pull = null; place(); },
    dbl(bx, by) { const h = hit(bx, by); if (h && h.t === 'thread') { threads.splice(threads.indexOf(h.th), 1); place(); return true; } return !!h; },
    cursor(bx, by) { const h = hit(bx, by); return !h ? '' : h.t === 'pin' ? 'crosshair' : h.t === 'card' ? 'grab' : 'pointer'; },
    state: () => ({ items: items.map((i) => ({ id: i.id, x: +i.x.toFixed(4), y: +i.y.toFixed(4), order: i.order })), threads: threads.map((t) => t.a + '-' + t.b), drag: drag ? drag.it.id : null, pull: pull ? pull.from.id : null }),
    at: (id, part) => { const i = byId(id); return !i ? null : part === 'pin' ? [i.x + i.k.hOff[0] / 2, i.y + i.k.hOff[1] / 2, B.z + Z0] : part === 'knot' ? [...knot(i), B.z + Z0] : [i.x, i.y, B.z + Z0]; }, K, place };
  place(); return api; }
