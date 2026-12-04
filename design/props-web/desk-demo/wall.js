// wall.js — карточки-заглушки и нити на доске: общая часть полной (index.html) и лёгкой (lite.html) страниц демо.
// Размеры и правила — из игры (game/packages/shared/src/layout.ts, game-web/src/wall/, только чтение): лист 160 × 220,
// кнопка сверху посередине (на 10 от верха, размер 14), нить шириной 3 — от кнопки к кнопке, цвет #b03030; лист висит чуть
// косо (у каждого свой наклон до 2,5°, всегда одинаковый); куда отпустили — там и висит, поверх остальных; вторая такая же
// нить не появляется. Жесты: потянуть лист — перенести; потянуть от кнопки к другому листу — нить; двойной щелчок по нити — снять.
// Содержимое листов — заглушки: в деле их нет, это только форма (документ, фото, записка).
const CW = 160, CH = 220, PIN_Y = 10, PIN = 14, TH = 3, THREAD = '#b03030', PIN_EDGE = '#6e1a1a';
const noise = (k, axis) => { let t = (k * 2654435761 + axis * 40503 + 0x9e3779b9) >>> 0; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const hash = (id) => [...id].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);
export const hangTilt = (id) => Math.round((noise(hash(id), 5) * 2 - 1) * 25) / 10;

function cv(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; }
// бумага: ровный тон с лёгким зерном (зерно — случайные точки, одинаковые при каждом запуске)
function paper(g, w, h, col, seed) { g.fillStyle = col; g.fillRect(0, 0, w, h); for (let i = 0; i < w * h / 26; i++) { const x = noise(seed + i, 1) * w, y = noise(seed + i, 2) * h; g.fillStyle = noise(seed + i, 3) > 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(60,40,20,0.035)'; g.fillRect(x, y, 2, 2); } }
const DRAW = {
  doc(g, w, h, it) { const s = w / CW; paper(g, w, h, '#efe9db', hash(it.id)); g.fillStyle = '#1C346E'; g.fillRect(14 * s, 30 * s, w - 28 * s, 1.6 * s);
    g.fillStyle = '#2b2a27'; g.font = '600 ' + 11 * s + 'px system-ui, "Segoe UI", sans-serif'; g.textBaseline = 'alphabetic'; g.fillText(it.title, 14 * s, 26 * s);
    g.fillStyle = 'rgba(40,38,34,0.42)'; for (let i = 0, y = 42; y < 196; i++, y += 9) { if (i % 6 === 5) continue; g.fillRect(14 * s, y * s, (w / s - 28) * (i % 6 === 4 ? 0.35 + 0.4 * noise(hash(it.id), i) : 0.86 + 0.14 * noise(hash(it.id), i)) * s, 2.6 * s); }
    g.fillStyle = 'rgba(40,38,34,0.5)'; g.font = 7 * s + 'px system-ui, "Segoe UI", sans-serif'; g.fillText('заглушка', 14 * s, 210 * s); },
  photo(g, w, h, it) { const s = w / CW, b = 8 * s, t = 20 * s; paper(g, w, h, '#f1eee6', hash(it.id)); const q = g.createLinearGradient(0, t, 0, h - 26 * s); q.addColorStop(0, '#9b988f'); q.addColorStop(1, '#55534e'); g.fillStyle = q; g.fillRect(b, t, w - 2 * b, h - t - 26 * s);
    g.fillStyle = 'rgba(30,30,28,0.45)'; g.beginPath(); g.moveTo(b, h - 26 * s); g.lineTo(b + 44 * s, t + 30 * s); g.lineTo(b + 78 * s, h - 46 * s); g.lineTo(b + 104 * s, t + 44 * s); g.lineTo(w - b, h - 40 * s); g.lineTo(w - b, h - 26 * s); g.closePath(); g.fill();
    g.fillStyle = 'rgba(40,38,34,0.6)'; g.font = 8 * s + 'px system-ui, "Segoe UI", sans-serif'; g.fillText(it.title + ' · заглушка', b, h - 10 * s); },
  note(g, w, h, it) { const s = w / it.w; paper(g, w, h, '#e3d174', hash(it.id)); g.strokeStyle = 'rgba(50,44,30,0.6)'; g.lineWidth = 1.3 * s; g.lineCap = 'round';
    for (let k = 0; k < 3; k++) { g.beginPath(); const y = (40 + k * 18) * s; g.moveTo(14 * s, y); for (let x = 14; x < it.w - (k === 2 ? 46 : 14); x += 6) g.lineTo(x * s, y + (noise(hash(it.id) + k, x) - 0.5) * 5 * s); g.stroke(); } } };
const pinCv = () => cv(64, 64, (g) => { const q = g.createRadialGradient(26, 24, 2, 32, 32, 30); q.addColorStop(0, '#d86a5c'); q.addColorStop(0.45, THREAD); q.addColorStop(1, PIN_EDGE); g.fillStyle = q; g.beginPath(); g.arc(32, 32, 29, 0, 7); g.fill(); g.strokeStyle = PIN_EDGE; g.lineWidth = 4; g.stroke(); });
const shadowCv = () => cv(64, 64, (g) => { const d = g.createImageData(64, 64); for (let j = 0; j < 64; j++) for (let i = 0; i < 64; i++) { const e = Math.min(i, 63 - i, j, 63 - j) / 14, a = Math.min(1, e); d.data[(j * 64 + i) * 4 + 3] = 255 * a * a * (3 - 2 * a); } g.putImageData(d, 0, 0); });
const flatCv = (col) => cv(4, 4, (g) => { g.fillStyle = col; g.fillRect(0, 0, 4, 4); });
const dashCv = () => cv(8, 2, (g) => { g.fillStyle = THREAD; g.fillRect(0, 0, 4, 2); });

// o: { board: { x0, x1, y0, y1, z } — пробка в мире, м; mat(kind, texture) — материал страницы для листа ('card'), кнопки ('pin'),
//      нити ('thread') и пунктира ('dash'); redraw() — перерисовать кадр; cardW — ширина листа, м; onMesh(mesh) — у детали сменилось место;
//      shadowK — сила теней листов и нитей (1 — как в полной странице; в лёгкой тень ложится на готовый кадр и берётся слабее) }
export function buildWall(THREE, o) {
  const B = o.board, K = (o.cardW || 0.11) / CW, SK = o.shadowK || 1, group = new THREE.Group(), items = [], threads = [], tex = (c, rep) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = THREE.RepeatWrapping; t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; } return t; };
  const shadowT = new THREE.CanvasTexture(shadowCv()), shadowM = () => new THREE.MeshBasicMaterial({ color: 0x000000, map: shadowT, transparent: true, opacity: 0.5 * SK, depthWrite: false });
  const pinM = o.mat('pin', tex(pinCv())), threadM = o.mat('thread', tex(flatCv(THREAD))), dashT = tex(dashCv(), true), dashM = o.mat('dash', dashT), unit = new THREE.PlaneGeometry(1, 1);
  const thSh = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.42 * SK, depthWrite: false });
  const Z0 = 0.0008, DZ = 0.0003, pinR = PIN / 2 * K;
  function add(id, kind, title, x, y, wu, hu) { const it = { id, kind, title, w: wu || CW, h: hu || CH, x, y, rot: kind === 'label' ? 0 : hangTilt(id), order: items.length + 1 }, w = it.w * K, h = it.h * K, g = new THREE.Group();
    const card = new THREE.Mesh(new THREE.PlaneGeometry(w, h).translate(0, PIN_Y * K - h / 2, 0), o.mat('card', tex(cv(it.w * 3, it.h * 3, (q, cw, ch) => DRAW[kind](q, cw, ch, it))))); card.position.z = 0.0001;
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.16, h * 1.12).translate(0, PIN_Y * K - h / 2, 0), shadowM()), pin = new THREE.Mesh(new THREE.CircleGeometry(pinR, 24), pinM); pin.position.z = 0.0002;
    g.add(sh, card, pin); group.add(g); Object.assign(it, { g, card, sh, pin }); items.push(it); return it; }
  const tg = new THREE.Group(); group.add(tg);
  const cx = (B.x0 + B.x1) / 2, top = B.y1 - 0.045;
  add('doc1', 'doc', 'ДОКУМЕНТ 1', cx - 0.50, top); add('ph1', 'photo', 'ФОТО 1', cx - 0.31, top - 0.02, 160, 124); add('doc2', 'doc', 'ДОКУМЕНТ 2', cx - 0.10, top - 0.01); add('ph2', 'photo', 'ФОТО 2', cx + 0.09, top - 0.03, 160, 124); add('note1', 'note', '', cx + 0.26, top - 0.05, 110, 110); add('doc3', 'doc', 'ДОКУМЕНТ 3', cx + 0.44, top);
  threads.push({ a: 'doc1', b: 'ph1' });
  const byId = (id) => items.find((i) => i.id === id), topOrder = () => Math.max(0, ...items.map((i) => i.order));
  let drag = null, pull = null;
  const strip = (m, a, b, wdt, z) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), s = new THREE.Mesh(unit.clone(), m); s.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z); s.rotation.z = Math.atan2(b[1] - a[1], b[0] - a[0]); s.scale.set(Math.max(d, 1e-5), wdt, 1); return s; };
  function place() { const zt = B.z + Z0 + (topOrder() + 2) * DZ + 0.0008;
    for (const it of items) { const lift = drag && drag.it === it; it.g.position.set(it.x, it.y, B.z + Z0 + it.order * DZ); it.g.rotation.z = it.rot * Math.PI / 180; it.g.scale.setScalar(lift ? 1.03 : 1); it.sh.position.set(lift ? 0.004 : 0.0012, lift ? -0.008 : -0.0026, 0); it.sh.material.opacity = (lift ? 0.34 : 0.5) * SK; for (const m of [it.sh, it.card, it.pin]) m.renderOrder = 20 + it.order * 3 + (m === it.sh ? 0 : m === it.card ? 1 : 2); }
    while (tg.children.length) { tg.children[0].geometry.dispose(); tg.remove(tg.children[0]); }
    const line = (a, b, m, dash) => { const s0 = strip(thSh, [a[0] + 0.0006, a[1] - 0.0016], [b[0] + 0.0006, b[1] - 0.0016], TH * K * 1.5, zt); s0.renderOrder = 900; const s1 = strip(m, a, b, TH * K, zt + 0.0002); s1.renderOrder = 901; if (dash) dashT.repeat.set(Math.hypot(b[0] - a[0], b[1] - a[1]) / (12 * K), 1); tg.add(s0, s1); };
    for (const t of threads) { const a = byId(t.a), b = byId(t.b); if (a && b) line([a.x, a.y], [b.x, b.y], threadM, false); }
    if (pull && pull.to) line([pull.from.x, pull.from.y], pull.to, dashM, true);
    if (o.onMesh) { group.updateMatrixWorld(true); for (const it of items) { o.onMesh(it.card); o.onMesh(it.pin); } for (const m of tg.children) if (m.renderOrder === 901) o.onMesh(m); }      /* странице: у листа, кнопки и нити сменилось место (полной странице нужно для карты света) */
    o.redraw(); }
  const local = (it, bx, by) => { const r = -it.rot * Math.PI / 180, dx = bx - it.x, dy = by - it.y; return [dx * Math.cos(r) - dy * Math.sin(r), dx * Math.sin(r) + dy * Math.cos(r)]; };
  function hit(bx, by, skip) { const list = items.slice().sort((a, b) => b.order - a.order);
    for (const it of list) { if (it === skip) continue; const [lx, ly] = local(it, bx, by); if (Math.hypot(lx, ly) < pinR * 1.7) return { t: 'pin', it }; if (Math.abs(lx) <= it.w * K / 2 && ly <= PIN_Y * K && ly >= PIN_Y * K - it.h * K) return { t: 'card', it }; }
    for (const th of threads) { const a = byId(th.a), b = byId(th.b), vx = b.x - a.x, vy = b.y - a.y, l2 = vx * vx + vy * vy, k = Math.max(0, Math.min(1, ((bx - a.x) * vx + (by - a.y) * vy) / l2)); if (Math.hypot(bx - a.x - vx * k, by - a.y - vy * k) < 0.004) return { t: 'thread', th }; }
    return null; }
  const clamp = (it) => { const w = it.w * K, h = it.h * K; it.x = Math.max(B.x0 + w / 2, Math.min(B.x1 - w / 2, it.x)); it.y = Math.max(B.y0 + h - PIN_Y * K, Math.min(B.y1 - PIN_Y * K, it.y)); };
  const api = { group, items, threads,
    busy: () => !!(drag || pull),
    down(bx, by) { const h = hit(bx, by); if (!h || h.t === 'thread') return false; if (h.t === 'pin') pull = { from: h.it, to: null }; else { drag = { it: h.it, ox: bx - h.it.x, oy: by - h.it.y }; h.it.order = topOrder() + 1; } place(); return true; },
    move(bx, by) { if (drag) { drag.it.x = bx - drag.ox; drag.it.y = by - drag.oy; clamp(drag.it); } else if (pull) pull.to = [bx, by]; else return; place(); },
    up(bx, by) { if (pull) { const h = bx != null && hit(bx, by, pull.from); if (h && h.it && !threads.some((t) => (t.a === pull.from.id && t.b === h.it.id) || (t.b === pull.from.id && t.a === h.it.id))) threads.push({ a: pull.from.id, b: h.it.id }); } drag = pull = null; place(); },
    dbl(bx, by) { const h = hit(bx, by); if (h && h.t === 'thread') { threads.splice(threads.indexOf(h.th), 1); place(); return true; } return !!h; },
    cursor(bx, by) { const h = hit(bx, by); return !h ? '' : h.t === 'pin' ? 'crosshair' : h.t === 'card' ? 'grab' : 'pointer'; },
    state: () => ({ items: items.map((i) => ({ id: i.id, x: +i.x.toFixed(4), y: +i.y.toFixed(4), order: i.order })), threads: threads.map((t) => t.a + '-' + t.b), drag: drag ? drag.it.id : null, pull: pull ? pull.from.id : null }),
    at: (id) => { const i = byId(id); return i ? [i.x, i.y, B.z + Z0] : null; }, K, place };
  place(); return api; }
