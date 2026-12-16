// Интерфейс прототипа карты «следственный эксперимент».
// Механика — вторая версия по замечаниям автора 07.12 (TS-A, AD-A, AR-A); вид и экран — выбор автора 11.12:
//   ST-4 в цвете, фишка v6 (лицо в кольце цвета, жёлтая буква); экран 3×2 как mock/ui2.html; один ярус на экране,
//   ВЕРХ / НИЗ справа; пути одной толщины — выбранный непрозрачный, остальные прозрачнее, пройденное сплошным,
//   впереди штрихом, уход на другой ярус — кружок со стрелкой у лестницы; время выхода — табличка ‹ › у начала пути (C2);
//   шкала — имена слева, риски 1 / 5 / 10 с, сетка через строки (A2), числа у концов полос (B1); полосу тянут целиком (D3).
// Время выхода всегда на целой секунде; приход считается (длина / 3 м/с, A-237) и показывается округлённым до секунды.
// Арифметика — в core.js.
import { buildGraph, planRoute, planTrip, tripAt, positionAt, pointAt, locate, areaAt, fmt, parseTime, SPEED } from "./core.js";

const PEOPLE = [
  { who: "Адам Коул", id: "adam", ab: "А", c: "#c8c8cc" },
  { who: "Эмма Пирс", id: "emma", ab: "Э", c: "#5aa7e0" },
  { who: "Дэн Миллер", id: "dan", ab: "Д", c: "#b65a43" },   // кирпичный (автор 11.12): оранжевый сливался с жёлтым интерфейса
  { who: "Кейт Уолш", id: "kate", ab: "К", c: "#a58be6" },
  { who: "Лея Моро", id: "lea", ab: "Л", c: "#4cc7c2" },
  { who: "Мика Сато", id: "mika", ab: "М", c: "#e58cc0" },
  { who: "Ник Харт", id: "nik", ab: "Н", c: "#a9c25a" },
  { who: "Габриэль Силва", id: "gabriel", ab: "Г", c: "#c99a76" },
];
const P = Object.fromEntries(PEOPLE.map((p) => [p.who, { ...p, face: `tiles/faces/p_${p.id}.jpg`, n: p.who.split(" ")[0].toUpperCase() }]));
const EDIT = "#d6402c", YEL = "#f2c230", DIM = 0.32;
const KEY = "bunker-exp-proto-v2";
const S = 20;
const SVGNS = "http://www.w3.org/2000/svg";
const $ = (id) => document.getElementById(id);
const el = (tag, attrs = {}, parent) => {
  const n = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (parent) parent.appendChild(n);
  return n;
};
const hms = (t) => fmt(t).padStart(8, "0");          // 08:44:43
const ms = (t) => hms(t).slice(3);                    // 44:43
const dur = (s) => `${s.toFixed(1).replace(".", ",")} с`;

const data = await (await fetch("../bunker_graph_v3.json")).json();
const g = buildGraph(data);
const GNODES = g.nodes;
// плитки комнат (sm_proto.py → proto/tiles/, вне git): общий вид яруса сразу, куски полной чёткости — при приближении
const TJ = await fetch("tiles/tiles.json").then((r) => (r.ok ? r.json() : {})).catch(() => ({}));
const TILES = Array.isArray(TJ.levels) ? TJ.levels : [];
let showTiles = TILES.length > 0;
const HI = [];
function updateHi() {
  if (!HI.length) return;
  const r = svg.getBoundingClientRect(), upp = Math.max(vb.w / r.width, vb.h / r.height) / devicePixelRatio;
  for (const h of HI) {
    const gr = h.t.grid, ovPxm = 4096 / Math.max(gr.W, gr.H) * gr.px_per_m;
    const need = showTiles && S / upp > ovPxm * 1.1;   // 12.12: и у призрака — при смене яруса чёткие куски уже на месте
    const su = S / gr.px_per_m;
    if (need) for (let rr = 0; rr < gr.rows; rr++) for (let cc = 0; cc < gr.cols; cc++) {
      const key = rr + "_" + cc, x = h.X + cc * gr.px * su, y = h.Y + rr * gr.px * su, w = gr.px * su;
      const vis = x < vb.x + vb.w && x + w > vb.x && y < vb.y + vb.h && y + w > vb.y;
      if (vis && !h.have.has(key)) {
        const tw = Math.min(gr.px, gr.W - cc * gr.px) * su, th = Math.min(gr.px, gr.H - rr * gr.px) * su;
        h.have.set(key, el("image", { href: `tiles/${gr.dir}/${key}.webp`, x, y, width: tw, height: th,
          preserveAspectRatio: "none", "pointer-events": "none" }, h.g));
      }
    }
    h.g.style.display = need ? "" : "none";
  }
}

// ================================================================ лист: ярусы в одних координатах, как в жизни (12.12, A3 «призрак»):
// активный ярус — ярко сверху, другой — тускло под ним; путь на другом ярусе — пунктиром
const LV = ["up", "low"];
const HEAD = 20, GHOST = 0.3;
const BOX = LV.map((lvl) => {
  const pts = data.spaces.filter((s) => s.lvl === lvl).flatMap((s) => s.polys.flat());
  const b = { mx: Math.min(...pts.map((p) => p[0])) - 2, Mx: Math.max(...pts.map((p) => p[0])) + 2,
              my: Math.min(...pts.map((p) => p[1])) - 2, My: Math.max(...pts.map((p) => p[1])) + 2 };
  return { ...b, w: (b.Mx - b.mx) * S, h: (b.My - b.my) * S };
});
const U = { mx: Math.min(...BOX.map((b) => b.mx)), Mx: Math.max(...BOX.map((b) => b.Mx)), my: Math.min(...BOX.map((b) => b.my)), My: Math.max(...BOX.map((b) => b.My)) };
const T = (li, x, y) => [(x - U.mx) * S, HEAD + (U.My - y) * S];   // li — для читаемости: у обоих ярусов одни координаты
const zTop = g.zTop;
const onLv = (li, z) => (LV[li] === "up" ? z > 0.3 : z < zTop - 0.3);
const ptsAttr = (li, pl) => pl.map((q) => T(li, q[0], q[1]).join(",")).join(" ");
// весь ярус — в свободной части экрана: карта на весь экран (12.12), но слева лица, справа кнопки, сверху заголовок, снизу шкала
function FITL() {   // оба яруса целиком: они лежат друг над другом
  const bx = -20, by = HEAD - 20, bw = (U.Mx - U.mx) * S + 40, bh = (U.My - U.my) * S + 40;
  const R = $("svg").getBoundingClientRect();
  if (!R.width || !R.height) return { x: bx, y: by, w: bw, h: bh };
  const rr = (id) => $(id).getBoundingClientRect();
  const l = Math.max(0, rr("roster").right - R.left), r = Math.max(0, R.right - rr("side").left);
  const t = Math.max(0, rr("head").bottom - R.top), b = Math.max(0, R.bottom - rr("tlbox").top);
  const W = Math.max(50, R.width - l - r), H = Math.max(50, R.height - t - b), s = Math.min(W / bw, H / bh);
  return { x: bx - (l + (W - bw * s) / 2) / s, y: by - (t + (H - bh * s) / 2) / s, w: R.width / s, h: R.height / s };
}

const svg = $("svg");
const defs = el("defs", {}, svg);
defs.innerHTML = `<filter id="dim" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values=".92"/><feComponentTransfer><feFuncR type="linear" slope=".86"/><feFuncG type="linear" slope=".86"/><feFuncB type="linear" slope=".88"/></feComponentTransfer></filter>
  <clipPath id="faceClip" clipPathUnits="objectBoundingBox"><circle cx=".5" cy=".5" r=".5"/></clipPath>`;
// красный путь и его табличка — поверх фишек, чтобы лицо не закрывало метры и время
const gBase = el("g", {}, svg), gTokG = el("g", { "pointer-events": "none" }, gBase), gLbl = el("g", { "pointer-events": "none" }, svg), gRoutes = el("g", {}, svg), gTok = el("g", {}, svg), gEdit = el("g", { "pointer-events": "none" }, svg);

const LABEL = {
  "Восточный служебный коридор": "служебный коридор", "Поворот": "", "Коридор жилого блока": "жилой блок", "Тоннель к порталу (BP1)": "тоннель к порталу",
  "Узел переходов": "Узел\nпереходов", "Кабинет руководителя": "Руководитель", "Комната анкет": "Анкеты",
  "Хоз. помещение": "Хоз. помещение", "Кабинет координатора": "Координатор", "Машинный зал (агрегаты)": "Машинный зал",
  "Холодный склад": "Холодный\nсклад", "Аварийный выход": "Аварийный\nвыход", "Общая лестница (верх)": "", "Проём общей лестницы": "лестница",
  "Общая лестница (низ)": "лестница", "Площадка": "площадка", "Шахта (подножие)": "подножие", "стык лестницы и F": "",
  "ниша С": "", "ниша Ю": "", "Медкабинет": "Медкабинет", "Склад мед.": "Склад мед.", "Склад": "Склад\nпродуктов",
  "Снаряжение": "Снаряжение", "Душевая": "Душевая", "Санузлы": "Санузел", "Верхний коридор": "верхний коридор", "Нижний коридор": "нижний коридор", "Западная галерея": "западная галерея",
};
const WALK = (s) => ["corr", "hall", "fill"].includes(s.kind) || s.name.startsWith("ниша");
const LAY = [], LSPEC = [];
const LMODE = new URLSearchParams(location.search).get("lbl") || "3";   // принято 11.12: A3 «краской на полу»

function drawBase() {
  LV.forEach((lvl, li) => {
    const lay = el("g", {}, gBase);
    LAY.push(lay);
    const sp = data.spaces.filter((s) => s.lvl === lvl);
    // запасной план — если плиток нет (или выключены клавишей T)
    const gF = el("g", { class: "flat" }, lay);
    const fillOf = (s) => (WALK(s) ? "#34373a" : s.zone === "stair" ? "#2e3033" : "#26282b");
    for (const s of sp) for (const pl of s.polys) el("polygon", { points: ptsAttr(li, pl), fill: fillOf(s) }, gF);
    for (const d of data.doors.filter((d) => d.lvl === lvl)) el("polygon", { points: ptsAttr(li, d.rect), fill: "#34373a" }, gF);
    const gT = el("g", TJ.dim ? { class: "tiles" } : { class: "tiles", filter: "url(#dim)" }, lay);   // 12.12: затемнение запечено (sm_proto.py)
    for (const t of TILES.filter((t) => t.lvl === lvl)) {
      const [X, Y] = T(li, t.x0, t.y1);
      el("image", { href: `tiles/${t.file}`, x: X, y: Y, width: t.w_m * S, height: t.h_m * S, preserveAspectRatio: "none", "pointer-events": "none" }, gT);
      if (t.grid) HI.push({ t, li, X, Y, g: el("g", {}, gT), have: new Map() });
    }
    // тонкие контуры помещений поверх фото (схема бюро)
    for (const s of sp) for (const pl of s.polys)
      el("polygon", { points: ptsAttr(li, pl), fill: "none", stroke: "rgba(255,255,255,.38)", "stroke-width": 1, "vector-effect": "non-scaling-stroke" }, lay);
    // подписи — данные; рисует drawLabels() при каждом приближении (вид — ?lbl=0…4, варианты 11.12)
    for (const s of sp) {
      let name = LABEL[s.name] ?? s.name;
      if (s.name.startsWith("Жилая")) name = s.name.split("|")[0].split(" ").pop();
      if (!name) continue;
      const pl = s.polys.reduce((a, b) => (b.length > a.length ? b : a));
      const doors = data.doors.filter((d) => d.lvl === lvl && d.name.split("|").includes(s.name)).map((d) => centroid(d.rect));
      LSPEC.push({ li, lines: name.toUpperCase().split("\n"), c: boxCenter(pl), pl, stair: s.zone === "stair", kind: s.kind, doors, arc: arcOf(pl) });
    }
  });
  applyLayers();
}
function centroid(pl) {
  let a = 0, cx = 0, cy = 0;
  for (let i = 0; i < pl.length; i++) {
    const [x0, y0] = pl[i], [x1, y1] = pl[(i + 1) % pl.length];
    const c = x0 * y1 - x1 * y0;
    a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c;
  }
  return Math.abs(a) < 1e-9 ? pl[0] : [cx / (3 * a), cy / (3 * a)];
}
// изогнутое помещение кольца (лестница, площадка, коридоры): дуга вокруг центра кольца, вдоль неё в 2,4+ раза длиннее, чем поперёк
function arcOf(pl) {
  const r = pl.map(([x, y]) => Math.hypot(x, y)), a = pl.map(([x, y]) => Math.atan2(y, x));
  const ac = Math.atan2(a.reduce((s, t) => s + Math.sin(t), 0), a.reduce((s, t) => s + Math.cos(t), 0));
  const da = a.map((t) => ((t - ac + 3 * Math.PI) % (2 * Math.PI)) - Math.PI);
  const a0 = Math.min(...da), a1 = Math.max(...da), r0 = Math.min(...r), r1 = Math.max(...r), rm = (r0 + r1) / 2;
  return (a1 - a0) * rm > 2.4 * (r1 - r0) && a1 - a0 > 0.3 ? { ac, a0, a1, r0, r1, rm } : null;
}
function applyLayers() {
  LAY.forEach((n, li) => { n.style.display = ""; n.style.transition = "opacity .12s linear"; n.style.opacity = li === cur ? 1 : GHOST; n.classList.toggle("ghost", li !== cur); });
  gBase.appendChild(gTokG);                     // лица на другом ярусе — между призраком и активным
  if (LAY[cur]) gBase.appendChild(LAY[cur]);   // активный — сверху, другой виден только там, где активного нет
  gLbl.style.display = showLbl ? "" : "none";
  svg.querySelectorAll("g.tiles").forEach((n) => (n.style.display = showTiles ? "" : "none"));
  svg.querySelectorAll("g.flat").forEach((n) => (n.style.display = showTiles ? "none" : ""));
  document.querySelectorAll("#lv .tile").forEach((b) => b.classList.toggle("on", +b.dataset.lv === cur));
}

// ================================================================ подписи помещений: пять видов на выбор (?lbl=)
// 0 — как было: обводка; 1 — мягкая тень вместо обводки; 2 — маленькая плашка бюро; 3 — «краской на полу»
// (растёт с приближением, в вытянутых помещениях — вдоль). Вынос наружу с линиями пробовал: на верхнем ярусе путаница линий.
const FONT = "Bahnschrift, Arial Narrow, Arial";
// центр помещения — середина его основного прямоугольника по главной оси: ниши, проходы и выступы
// (полосы, где пол уже 60 % самой широкой) центр не тянут
function boxCenter(pl) {
  const c = centroid(pl), A = axis(pl, c), ux = Math.cos(A.th), uy = Math.sin(A.th), st = 0.1;
  const pts = [];
  for (let p = -A.len; p <= A.len; p += st) for (let q = -A.wid; q <= A.wid; q += st)
    if (inside(pl, c[0] + p * ux - q * uy, c[1] + p * uy + q * ux, 0)) pts.push([p, q]);
  if (!pts.length) return c;
  const core = (vals) => {   // диапазон «полных» полос
    const h = new Map(); for (const v of vals) { const k = Math.round(v / st); h.set(k, (h.get(k) || 0) + 1); }
    const mx = Math.max(...h.values()), ks = [...h].filter(([, n]) => n >= 0.6 * mx).map(([k]) => k);
    return [Math.min(...ks) * st, Math.max(...ks) * st];
  };
  const [p0, p1] = core(pts.map((v) => v[0]));
  const [q0, q1] = core(pts.filter((v) => v[0] >= p0 - st && v[0] <= p1 + st).map((v) => v[1]));
  const pm = (p0 + p1) / 2, qm = (q0 + q1) / 2;
  return [c[0] + pm * ux - qm * uy, c[1] + pm * uy + qm * ux];
}
function axis(pl, c) {   // главная ось помещения: угол (мир) и размеры вдоль / поперёк
  let xx = 0, yy = 0, xy = 0;
  for (const [x, y] of pl) { const a = x - c[0], b = y - c[1]; xx += a * a; yy += b * b; xy += a * b; }
  const th = 0.5 * Math.atan2(2 * xy, xx - yy), ux = Math.cos(th), uy = Math.sin(th);
  let l0 = 1e9, l1 = -1e9, w0 = 1e9, w1 = -1e9;
  for (const [x, y] of pl) { const a = x - c[0], b = y - c[1], p = a * ux + b * uy, q = -a * uy + b * ux; l0 = Math.min(l0, p); l1 = Math.max(l1, p); w0 = Math.min(w0, q); w1 = Math.max(w1, q); }
  return { th, len: l1 - l0, wid: w1 - w0, pm: (l0 + l1) / 2, qm: (w0 + w1) / 2 };
}
function setShadow(u) {
  let f = defs.querySelector("#lsh");
  if (!f) { f = el("filter", { id: "lsh", x: "-30%", y: "-80%", width: "160%", height: "260%" }, defs);
    el("feDropShadow", { dx: 0, dy: 0, "flood-color": "#000", "flood-opacity": 0.95 }, f); el("feDropShadow", { dx: 0, dy: 0, "flood-color": "#000", "flood-opacity": 0.6 }, f); }
  const [a, b] = f.querySelectorAll("feDropShadow"); a.setAttribute("stdDeviation", 1.1 * u); b.setAttribute("stdDeviation", 3.2 * u);
}
// ---- подбор надписи на полу: центр, поворот, разбивка на строки и кегль, при которых текст не заходит на стены
const LH = 1.05, LS = 0.14, LMIN = +(new URLSearchParams(location.search).get("lmin") || 10);
const LFB = new URLSearchParams(location.search).get("lfb") || "3";   // принято 11.12: B1 — короткое имя   // мелкие комнаты: 0 — как есть, 1 — экранная подпись, 2 — скрыть до приближения, 3 — короткое имя
const SHORT = { "КООРДИНАТОР": "КООРД.", "МЕДКАБИНЕТ": "МЕДКАБ.", "ТОННЕЛЬ К ПОРТАЛУ": "ТОННЕЛЬ", "РУКОВОДИТЕЛЬ": "РУКОВ.", "СНАРЯЖЕНИЕ": "СНАРЯЖ.", "СКЛАД ПРОДУКТОВ": "СКЛАД\nПРОД.", "ХОЛОДНЫЙ СКЛАД": "ХОЛОД.\nСКЛАД",
  "ХОЗ. ПОМЕЩЕНИЕ": "ХОЗ.", "АВАРИЙНЫЙ ВЫХОД": "АВАР.\nВЫХОД", "ДУШЕВАЯ": "ДУШ", "САНУЗЕЛ": "С/У", "СЛУЖЕБНЫЙ КОРИДОР": "КОРИДОР" };
let measurer = null;
function textLen(str) {   // длина строки при кегле 1 (с разрядкой LS)
  if (!measurer) measurer = el("text", { "font-family": FONT, style: "font-stretch:75%", "font-weight": 600, "font-size": 100, "letter-spacing": 100 * LS, x: -1e5, y: -1e5 }, svg);
  measurer.textContent = str; return measurer.getComputedTextLength() / 100;
}
const segDist = (px, py, ax, ay, bx, by) => { const dx = bx - ax, dy = by - ay, t = Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy || 1)));
  return Math.hypot(px - ax - t * dx, py - ay - t * dy); };
function inside(P, x, y, m) {
  let c = false, d = 1e9;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) {
    const [xi, yi] = P[i], [xj, yj] = P[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c;
    d = Math.min(d, segDist(x, y, xi, yi, xj, yj));
  }
  return c && d >= m;
}
function boxFits(P, cx, cy, w, h, deg, m) {
  const a = (deg * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a);
  for (let i = 0; i <= 6; i++) for (const [u, v] of [[i / 6 - 0.5, -0.5], [i / 6 - 0.5, 0.5], [-0.5, i / 6 - 0.5], [0.5, i / 6 - 0.5]]) {
    const lx = u * w, ly = v * h;
    if (!inside(P, cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, m)) return false;
  }
  return true;
}
function fitLabel(L, lines0 = L.lines) {
  const P = L.pl.map(([x, y]) => T(L.li, x, y)), [X, Y] = T(L.li, ...L.c);
  const num = /^\d+$/.test(L.lines[0]), cap = (num ? 1.0 : 0.75) * S, m = 0.22 * S;
  const words = lines0.join(" ").split(" ");
  const layouts = [lines0, [words.join(" ")], words].filter((v, i, a) => a.findIndex((x) => x.join("|") === v.join("|")) === i);
  const A = axis(L.pl, L.c); let ax = (-A.th * 180) / Math.PI; if (ax > 90) ax -= 180; if (ax <= -90) ax += 180;
  // комната — надпись идёт к двери; дверь почти над или под надписью (круче 45°) — ровно, иначе буквы встанут на бок
  const dd = L.kind === "room" && !num && L.doors.length ? doorDeg(X, Y, L) : null;
  const pref = dd ?? 0;
  const degs = dd !== null ? [...new Set([dd, 0])] : num || Math.abs(ax) < 8 ? [0] : [0, ax];
  // надпись комнаты — строго по центру её прямоугольника (автор, 11.12); номер жилой ищет место мимо кровати (сетка точек)
  const xs = P.map((p) => p[0]), ys = P.map((p) => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const centers = [[X, Y]];
  if (num) for (let i = 1; i < 8; i++) for (let j = 1; j < 8; j++) { const cx = x0 + ((x1 - x0) * i) / 8, cy = y0 + ((y1 - y0) * j) / 8; if (inside(P, cx, cy, m)) centers.push([cx, cy]); }
  let best = { fs: 0 };
  for (const lines of layouts) {
    const k = Math.max(...lines.map(textLen)), hk = 0.74 + LH * (lines.length - 1);
    for (const deg of degs) for (const [cx, cy] of centers) {
      let lo = 0, hi = cap;
      for (let it = 0; it < 14; it++) { const f = (lo + hi) / 2; if (boxFits(P, cx, cy, k * f, hk * f, deg, m)) lo = f; else hi = f; }
      // середина комнаты в приоритете, одна строка и ровная надпись — тоже: чужое должно выигрывать заметно
      // поворот — только если ровно почти не помещается: косые надписи вразнобой читаются хуже
      const bonus = (cx === X && cy === Y ? 1.12 : 1) * (lines.length === 1 ? 1.04 : 1) * (deg === pref ? 1.6 : 1);
      if (lo * bonus > best.fs * (best.bonus || 1)) best = { fs: lo, bonus, x: cx, y: cy, deg, lines };
    }
  }
  if (!best.fs) best = { fs: 0.2 * S, x: X, y: Y, deg: 0, lines: lines0 };
  return best;
}
function doorDeg(X, Y, L) {
  const [dx, dy] = T(L.li, ...L.doors[0]);
  let d = (Math.atan2(dy - Y, dx - X) * 180) / Math.PI;
  if (d > 90) d -= 180; if (d <= -90) d += 180;
  return Math.abs(d) > 45 || Math.abs(d) < 6 ? 0 : Math.round(d);
}
// надпись по дуге кольца: центр дуги и кегль, при которых буквы целиком лежат на полу
function fitArc(L, lines0 = L.lines) {
  const P = L.pl.map(([x, y]) => T(L.li, x, y)), A = L.arc, m = 0.22 * S, cap = 0.75 * S;
  const str = lines0.join(" "), k = textLen(str), at = (r, t) => T(L.li, r * Math.cos(t), r * Math.sin(t));
  const fits = (tc, f) => {
    const half = (k * f) / 2 / (A.rm * S), h = (0.74 * f) / S;
    for (let i = 0; i <= 8; i++) { const t = tc - half + (2 * half * i) / 8;
      for (const r of [A.rm - h / 2, A.rm, A.rm + h / 2]) if (!inside(P, ...at(r, t), m)) return false; }
    return true;
  };
  let best = { fs: 0 };
  for (let j = 0; j <= 0; j++) {   // по дуге — тоже по центру помещения
    const tc = A.ac;
    let lo = 0, hi = cap;
    for (let it = 0; it < 14; it++) { const f = (lo + hi) / 2; if (fits(tc, f)) lo = f; else hi = f; }
    const bonus = 1 - Math.abs(j) * 0.03;
    if (lo * bonus > best.fs * (best.bonus || 1)) best = { fs: lo, bonus, tc };
  }
  if (!best.fs) return null;
  // путь по средней дуге; направление — чтобы читалось слева направо или снизу вверх
  const span = Math.max(best.tc - (A.ac + A.a0), A.ac + A.a1 - best.tc) + 0.2, pts = [];
  for (let i = 0; i <= 48; i++) pts.push(at(A.rm, best.tc - span + (2 * span * i) / 48));
  const [p0, p1] = [pts[23], pts[25]], ang = (Math.atan2(p1[1] - p0[1], p1[0] - p0[0]) * 180) / Math.PI;
  if (!(ang > -95 && ang <= 85)) pts.reverse();
  const [x, y] = at(A.rm, best.tc);
  return { fs: best.fs, x, y, deg: 0, lines: [str], path: "M" + pts.map((p) => p.map((v) => v.toFixed(1)).join(" ")).join(" L") };
}
function smallLabel(g, x, y, lines, u, fill) {
  g.setAttribute("filter", "url(#lsh)");
  lines.forEach((ln, i) => { const t = el("text", { x, y: y + (i - (lines.length - 1) / 2) * 13.5 * u + 4 * u, "font-family": FONT, style: "font-stretch:75%", fill,
    "text-anchor": "middle", "font-size": 11.5 * u, "letter-spacing": 2.2 * u, "fill-opacity": 0.95 }, g); t.textContent = ln; });
}
let U0 = 0;
const u0 = () => U0 || (U0 = (() => { const r = svg.getBoundingClientRect(), b = FITL(cur); return Math.max(b.w / r.width, b.h / r.height); })());
addEventListener("resize", () => (U0 = 0));
function drawLabels(u) {
  gLbl.innerHTML = "";
  if (LMODE === "1" || LMODE === "3") setShadow(u);
  for (const L of LSPEC) {
    if (L.li !== cur) continue;
    const [X, Y] = T(cur, ...L.c), fill = L.stair ? "#cfcdc6" : "#f1efe8", n = L.lines.length;
    const g = el("g", {}, gLbl);
    const text = (x, y, s, at) => { const t = el("text", { x, y, "font-family": FONT, style: "font-stretch:75%", fill, "text-anchor": "middle", ...at }, g); t.textContent = s; return t; };
    if (LMODE === "0") {
      L.lines.forEach((ln, i) => text(X, Y + (i - (n - 1) / 2) * 14 * u + 4 * u, ln, { "font-size": 12 * u, "letter-spacing": 1.6 * u,
        "fill-opacity": 0.8, stroke: "#000", "stroke-opacity": 0.75, "stroke-width": 3 * u, "paint-order": "stroke" }));
    } else if (LMODE === "1") {
      g.setAttribute("filter", "url(#lsh)");
      L.lines.forEach((ln, i) => text(X, Y + (i - (n - 1) / 2) * 13.5 * u + 4 * u, ln, { "font-size": 11.5 * u, "letter-spacing": 2.2 * u, "fill-opacity": 0.95 }));
    } else if (LMODE === "2") {
      const ts = L.lines.map((ln, i) => text(X, Y + (i - (n - 1) / 2) * 12.5 * u + 3.6 * u, ln, { "font-size": 10.5 * u, "letter-spacing": 1.8 * u }));
      const bb = ts.map((t) => t.getBBox()), x0 = Math.min(...bb.map((b) => b.x)), x1 = Math.max(...bb.map((b) => b.x + b.width));
      const y0 = Math.min(...bb.map((b) => b.y)), y1 = Math.max(...bb.map((b) => b.y + b.height));
      g.insertBefore(el("rect", { x: x0 - 5 * u, y: y0 - 2.5 * u, width: x1 - x0 + 10 * u, height: y1 - y0 + 5 * u,
        fill: "rgba(11,11,11,.74)", stroke: "rgba(236,235,230,.42)", "stroke-width": u }), g.firstChild);
    } else if (LMODE === "3") {
      // «краской на полу»: самый крупный кегль, при котором надпись целиком лежит на полу комнаты (fitLabel)
      let F = L.fit || (L.fit = (L.arc && fitArc(L)) || fitLabel(L));
      let px = F.fs / u;   // высота буквы на экране
      const sh = SHORT[L.lines.join(" ")];
      if (px < LMIN && LFB === "3" && sh) { F = L.fitS || (L.fitS = (L.arc && fitArc(L, sh.split("\n"))) || fitLabel(L, sh.split("\n"))); px = F.fs / u; }
      if (px < LMIN && LFB === "1") { smallLabel(g, F.x, F.y, L.lines, u, fill); continue; }
      if (px < LMIN && LFB === "2") continue;
      // приблизили — надпись растёт медленнее карты: читается издалека, вблизи не закрывает вещи
      const num = /^\d+$/.test(L.lines[0]);
      const fs = Math.min(F.fs, u * Math.max(F.fs / u0(), num ? 17 : 13) * Math.pow(u0() / u, 0.15));
      // надписи комнат стоят по центру (fitLabel); уменьшенный номер жилой уходит к точке «в комнате»
      // между дверью и кроватью, чтобы не сливаться с белой кроватью
      let x = F.x, y = F.y;
      const nd = num && fs < F.fs && GNODES.get("r_" + L.lines[0]);
      if (nd) { const [tx, ty] = T(L.li, nd.x, nd.y), k = Math.min(1, 2 * (1 - fs / F.fs)); x += (tx - x) * k; y += (ty - y) * k; }
      // номера жилых стоят на светлых кроватях — им плотнее краска, без осветления
      if (!num) g.setAttribute("style", "mix-blend-mode:screen");
      const at = { "font-size": fs, "letter-spacing": fs * LS, "font-weight": 600, "fill-opacity": num ? 0.72 : 0.5 };
      if (F.path) {
        const id = "lp" + LSPEC.indexOf(L);
        el("path", { id, d: F.path, fill: "none" }, el("defs", {}, g));
        const t = el("text", { "font-family": FONT, style: "font-stretch:75%", fill, "dominant-baseline": "central", ...at }, g);
        const tp = el("textPath", { href: "#" + id, startOffset: "50%", "text-anchor": "middle" }, t); tp.textContent = F.lines[0];
        continue;
      }
      g.setAttribute("transform", `rotate(${F.deg} ${x} ${y})`);
      F.lines.forEach((ln, i) => text(x, y + (i - (F.lines.length - 1) / 2) * fs * LH + fs * 0.36, ln, at));
    }
  }
}

// ================================================================ состояние
const landNode = g.nodes.get("land");
function fresh() {
  return { v: 2, t: parseTime("8:44:00"), sel: null, lv: 0,
    toks: { "Адам Коул": { start: parseTime("8:44:00"), pts: [{ lvl: "up", x: landNode.x, y: landNode.y }] } } };
}
let state = (() => { try { const s = JSON.parse(localStorage.getItem(KEY)); return s && s.v === 2 ? s : fresh(); } catch { return fresh(); } })();
for (const t of Object.values(state.toks)) t.start = Math.round(t.start);   // время выхода — на целой секунде
const save = () => localStorage.setItem(KEY, JSON.stringify(state));
let plans = new Map();
const replan = () => { plans = new Map(Object.entries(state.toks).map(([w, t]) => [w, planTrip(g, t)])); };
let cur = state.lv === 1 ? 1 : 0;

// 12.12: каждый щелчок сразу входит в путь (без черновика «через»); время на карте — только при наведении на точку
const HOVERDEV = matchMedia("(hover: hover)").matches;   // мышь; на телефоне таблички времени видны всегда
let hoverK = -1, tagHold = -1, hideT = null;            // точка пути под мышью: 0…n-1 — начало участка, n — конец
let hover = null;     // место под мышью (для красного пути)
let playing = false;
let showLbl = true;

const liOfZ = (z) => (onLv(0, z) ? 0 : 1);
// atStart — выбор со шкалы: показать ярус и место начала пути, где табличка времени выхода
function select(who, atStart = false) {
  state.sel = who;
  hover = null; hoverK = -1; tagHold = -1;
  const p = who && plans.get(who), tok = who && state.toks[who];
  if (atStart && tok) {
    const a = tok.pts[0], li = LV.indexOf(a.lvl);
    if (li !== cur) setLevel(li);
    const [X, Y] = T(cur, a.x, a.y);
    if (X < vb.x || X > vb.x + vb.w || Y < vb.y || Y > vb.y + vb.h) { vb = { ...vb, x: X - vb.w / 2, y: Y - vb.h / 2 }; applyVb(); }
  } else if (p) { const li = liOfZ(tripAt(p, state.t).z); if (li !== cur) setLevel(li); }
  refresh();
}

// ================================================================ вид: приближение, сдвиг, ярус
let vb = FITL(cur);
const unit = () => { const r = svg.getBoundingClientRect(); return Math.max(vb.w / r.width, vb.h / r.height) || 1; }; // единиц на пиксель
const SCALES = [0.1, 0.2, 0.5, 1, 2, 3, 5, 10, 20, 50];
function applyVb() {
  svg.setAttribute("viewBox", `${vb.x} ${vb.y} ${vb.w} ${vb.h}`);
  const u = unit();
  drawLabels(u);
  // масштаб: самое длинное круглое число метров, что помещается в 70 точек (столбец справа — 112)
  const pxm = S / u, m = [...SCALES].reverse().find((m) => m * pxm <= 70) || SCALES[0];
  $("scale").querySelector(".bar").style.width = `${Math.round(m * pxm)}px`;
  $("scaleTxt").textContent = m < 1 ? `${Math.round(m * 100)} СМ` : `${m} М`;
  updateHi();
  redraw();
}
function zoomAt(k, cx, cy) {
  const F = FITL(cur);
  const nw = Math.max(F.w / (TILES.length ? 40 : 4), Math.min(F.w * 1.3, vb.w * k));
  const f = nw / vb.w;
  vb = { x: cx - (cx - vb.x) * f, y: cy - (cy - vb.y) * f, w: nw, h: vb.h * f };
  applyVb();
}
// ярус: вид не двигается (ярусы в одних координатах) — меняется, какой яркий
function setLevel(li, draw = true) {
  if (li === cur) return;
  cur = li; state.lv = li;
  hover = null; hoverK = -1; clearTimeout(ghostT); ghostT = null;
  applyLayers();
  if (draw) { applyVb(); placeExit(); save(); }
}
const toSvg = (cx, cy) => { const pt = svg.createSVGPoint(); pt.x = cx; pt.y = cy; return pt.matrixTransform(svg.getScreenCTM().inverse()); };
const toScreen = (x, y) => { const pt = svg.createSVGPoint(); pt.x = x; pt.y = y; return pt.matrixTransform(svg.getScreenCTM()); };
function worldAt(cx, cy, li = cur) {
  const q = toSvg(cx, cy);
  return { lvl: LV[li], li, x: q.x / S + U.mx, y: U.My - (q.y - HEAD) / S };
}
// место над призраком: на активном ярусе тут ни пола, ни стены рядом, а на другом — пол
function ghostAt(cx, cy) {
  const w = worldAt(cx, cy), o = 1 - cur;
  if (locate(g, w.lvl, w.x, w.y)) return null;
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; if (locate(g, w.lvl, w.x + 0.7 * Math.cos(a), w.y + 0.7 * Math.sin(a))) return null; }
  return locate(g, LV[o], w.x, w.y) ? { lvl: LV[o], li: o, x: w.x, y: w.y } : null;
}
let ghostT = null;
svg.addEventListener("wheel", (e) => { e.preventDefault(); const q = toSvg(e.clientX, e.clientY); zoomAt(e.deltaY > 0 ? 1.15 : 1 / 1.15, q.x, q.y); }, { passive: false });
$("zin").onclick = () => zoomAt(1 / 1.3, vb.x + vb.w / 2, vb.y + vb.h / 2);
$("zout").onclick = () => zoomAt(1.3, vb.x + vb.w / 2, vb.y + vb.h / 2);
document.querySelectorAll("#lv .tile").forEach((b) => (b.onclick = () => setLevel(+b.dataset.lv)));
// служебное: T — плитки, L — подписи, 0 — весь ярус
addEventListener("keydown", (e) => {
  if (e.target.closest?.("input")) return;
  if (e.code === "KeyT" && TILES.length) { showTiles = !showTiles; applyLayers(); updateHi(); }
  if (e.code === "KeyL") { showLbl = !showLbl; applyLayers(); }
  if (e.code === "Digit0") { vb = FITL(cur); applyVb(); }
  if (e.code === "Tab") { e.preventDefault(); setLevel(1 - cur); }   // 12.12: Tab — другой ярус ярким
  if (e.code === "PageUp") { e.preventDefault(); setLevel(0); }
  if (e.code === "PageDown") { e.preventDefault(); setLevel(1); }
});

// ================================================================ лица слева
function renderRoster() {
  const box = $("roster");
  box.innerHTML = "";
  for (const p of PEOPLE) {
    const d = document.createElement("div");
    d.className = "chip" + (state.toks[p.who] ? " placed" : "") + (state.sel === p.who ? " sel" : "");
    d.title = p.who;
    d.innerHTML = `<img src="${P[p.who].face}" style="border-color:${p.c}" alt=""><div class="ab">${p.ab}</div>`;
    d.addEventListener("pointerdown", (e) => startChipDrag(e, p.who));
    box.appendChild(d);
  }
}

// перетаскивание лица на план
const ghost = $("ghost");
let chipDrag = null;
function startChipDrag(e, who) {
  e.preventDefault();
  chipDrag = { who, x0: e.clientX, y0: e.clientY, moved: false };
  const im = ghost.querySelector("img");
  im.src = P[who].face; im.style.borderColor = P[who].c;
  window.addEventListener("pointermove", chipMove);
  window.addEventListener("pointerup", chipUp, { once: true });
}
function chipMove(e) {
  if (!chipDrag) return;
  if (Math.hypot(e.clientX - chipDrag.x0, e.clientY - chipDrag.y0) > 5) chipDrag.moved = true;
  if (!chipDrag.moved) return;
  ghost.style.display = "block";
  ghost.style.left = e.clientX + "px";
  ghost.style.top = e.clientY + "px";
  const w = overMap(e) ? worldAt(e.clientX, e.clientY) : null;
  ghost.classList.toggle("bad", !(w && locate(g, w.lvl, w.x, w.y)));
}
function chipUp(e) {
  window.removeEventListener("pointermove", chipMove);
  ghost.style.display = "none";
  const d = chipDrag;
  chipDrag = null;
  if (!d) return;
  if (!d.moved) { if (state.toks[d.who]) select(state.sel === d.who ? null : d.who); return; }
  if (!overMap(e)) return;
  const w = worldAt(e.clientX, e.clientY);
  if (!locate(g, w.lvl, w.x, w.y)) return;
  const pt = { lvl: w.lvl, x: w.x, y: w.y };
  if (state.toks[d.who]) state.toks[d.who].pts[0] = pt;
  else state.toks[d.who] = { start: Math.round(state.t), pts: [pt] };
  select(d.who);
}
const overMap = (e) => { const r = $("map").getBoundingClientRect(); return e.clientX > r.left && e.clientX < r.right && e.clientY > r.top && e.clientY < r.bottom; };
const overRoster = (e) => e.clientX < $("roster").getBoundingClientRect().right;

// ================================================================ пути и фишки (только текущий ярус)
// куски пути [a, b] (метры) на текущем ярусе → списки экранных точек
function runs(poly, a, b, li = cur) {
  const pts = [], q = poly.pts, c = poly.cum;
  const A = pointAt(poly, a), B = pointAt(poly, b);
  pts.push([A.x, A.y, A.z]);
  for (let i = 0; i < q.length; i++) if (c[i] > a && c[i] < b) pts.push(q[i]);
  pts.push([B.x, B.y, B.z]);
  const out = []; let run = [];
  for (const p of pts) { if (onLv(li, p[2])) run.push(T(li, p[0], p[1])); else { if (run.length > 1) out.push(run); run = []; } }
  if (run.length > 1) out.push(run);
  return out;
}
const line = (par, rs, at) => rs.forEach((r) => el("polyline", { points: r.map((p) => p.join(",")).join(" "), fill: "none", "stroke-linecap": "round", "stroke-linejoin": "round", ...at }, par));
// табличка «→ 44:47» и подобные: тёмная, рамка цвета, экранного размера
function tag(par, X, Y, txt, c, u, dx = 10) {
  const w = (txt.length * 7.4 + 12) * u;
  el("rect", { x: X + dx * u, y: Y - 9 * u, width: w, height: 18 * u, fill: "#0b0b0b", stroke: c, "stroke-width": u }, par);
  const t = el("text", { x: X + dx * u + w / 2, y: Y + 4.5 * u, "text-anchor": "middle", "font-family": "Consolas, monospace", "font-size": 12.5 * u, fill: "#f1efe8" }, par);
  t.textContent = txt;
}

// ---- вид линии пути (?ln=0…4, варианты 11.12): 0 — как было (чёрная подложка); 1 — тонкая, мягкая тень;
// 2 — «краской на полу»: широкая полупрозрачная полоса и тонкая середина; 3 — трубка: цветной контур, тёмная середина;
// 4 — тонкая со свечением своего цвета
const LN = new URLSearchParams(location.search).get("ln") || "1";   // принято 11.12: C1 — тонкая, лёгкая тень
function lnFilter(id, make) {
  let f = defs.querySelector("#" + id);
  if (!f) { f = el("filter", { id, filterUnits: "userSpaceOnUse", x: -1e5, y: -1e5, width: 2e5, height: 2e5 }, defs); make(f); }
  return f;
}
function pathLine(gg, R, c, u) {
  if (LN === "0") {
    line(gg, R, { stroke: "#000", "stroke-width": 5.5 * u, opacity: 0.45 });
    line(gg, R, { stroke: c, "stroke-width": 3 * u });
  } else if (LN === "1") {
    const f = lnFilter("lnsh", (f) => el("feDropShadow", { dx: 0, dy: 0, "flood-color": "#000", "flood-opacity": 0.51 }, f));
    f.firstChild.setAttribute("stdDeviation", 1.6 * u);
    const g = el("g", { filter: "url(#lnsh)" }, gg);
    line(g, R, { stroke: c, "stroke-width": 1.76 * u });
  } else if (LN === "2") {
    line(gg, R, { stroke: c, "stroke-width": 8 * u, opacity: 0.26 });
    line(gg, R, { stroke: c, "stroke-width": 1.8 * u, opacity: 0.95 });
  } else if (LN === "3") {
    line(gg, R, { stroke: c, "stroke-width": 5 * u });
    line(gg, R, { stroke: "#121212", "stroke-width": 2.2 * u, opacity: 0.9 });
  } else if (LN === "4") {
    const f = lnFilter("lngl", (f) => el("feGaussianBlur", { in: "SourceGraphic" }, f));
    f.firstChild.setAttribute("stdDeviation", 3 * u);
    line(el("g", { filter: "url(#lngl)", opacity: 0.75 }, gg), R, { stroke: c, "stroke-width": 4 * u });
    line(gg, R, { stroke: c, "stroke-width": 1.6 * u });
  }
}
const xy = ([X, Y]) => ({ cx: X, cy: Y });
function ghostLine(gg, R, c, u) {
  line(gg, R, { stroke: "#000", "stroke-width": 3 * u, opacity: 0.35, "stroke-dasharray": `${5 * u} ${4 * u}` });
  line(gg, R, { stroke: c, "stroke-width": 1.76 * u, opacity: 0.85, "stroke-dasharray": `${5 * u} ${4 * u}` });
}
function pathEnd(gg, X, Y, c, u, end) {
  if (LN === "0") {
    if (end) el("circle", { cx: X, cy: Y, r: 6 * u, fill: "#0b0b0b", stroke: c, "stroke-width": 2.6 * u }, gg);
    else el("circle", { cx: X, cy: Y, r: 4 * u, fill: c, stroke: "#000", "stroke-width": u }, gg);
  } else if (LN === "1" || LN === "4") {
    el("circle", { cx: X, cy: Y, r: (end ? 4.5 : 3) * u, fill: end ? "#0b0b0b" : c, stroke: c, "stroke-width": 1.3 * u }, gg);
  } else if (LN === "2") {
    el("circle", { cx: X, cy: Y, r: 7 * u, fill: c, opacity: 0.26 }, gg);
    el("circle", { cx: X, cy: Y, r: (end ? 3.2 : 2.4) * u, fill: end ? "#0b0b0b" : c, stroke: c, "stroke-width": 1.4 * u }, gg);
  } else if (LN === "3") {
    el("circle", { cx: X, cy: Y, r: 5 * u, fill: "#121212", stroke: c, "stroke-width": 1.8 * u }, gg);
    if (!end) el("circle", { cx: X, cy: Y, r: 1.8 * u, fill: c }, gg);
  }
}

function drawRoutes() {
  const u = unit();
  gRoutes.innerHTML = "";
  const order = Object.keys(state.toks).sort((a, b) => (a === state.sel) - (b === state.sel));
  for (const who of order) {
    const p = plans.get(who), tok = state.toks[who];
    if (!p || !p.len) continue;
    const c = P[who].c, sel = who === state.sel;
    const gg = el("g", { opacity: state.sel && !sel ? DIM : 1 }, gRoutes);
    // путь — сплошной целиком (решение автора, вариант 3): выбранный 100 %, остальные прозрачнее; без штриха «впереди»
    // путь — по участкам между остановками (11.12: несколько остановок)
    const segs = p.segs && p.segs.length ? p.segs : [p];
    // другой ярус (призрак) — тот же цвет пунктиром; там, где путь на лестнице, он и так сплошной
    for (const sg of segs) if (sg.len) ghostLine(gg, runs(sg.poly, 0, sg.len, 1 - cur), c, u);
    const B0 = segs[segs.length - 1].poly.pts.at(-1);
    if (!onLv(cur, B0[2])) el("circle", { ...xy(T(cur, B0[0], B0[1])), r: 4 * u, fill: "#0b0b0b", stroke: c, "stroke-width": 1.3 * u, opacity: 0.8 }, gg);
    for (const sg of segs) if (sg.len) pathLine(gg, runs(sg.poly, 0, sg.len), c, u);
    const A = segs[0].poly.pts[0], lq = segs[segs.length - 1].poly.pts, B = lq[lq.length - 1];
    if (onLv(cur, A[2])) { const [X, Y] = T(cur, A[0], A[1]); pathEnd(gg, X, Y, c, u, false); }
    let nStop = 0;
    segs.slice(0, -1).forEach((sg) => {                    // остановка — кружок с номером; точка «через» — малый кружок
      const w = tok.pts[sg.to], stop = w && (w.stop || w.dep != null);
      if (stop) nStop++;
      const q = sg.poly.pts, S = q[q.length - 1];
      if (!onLv(cur, S[2])) return;
      const [X, Y] = T(cur, S[0], S[1]);
      if (!stop) { if (sel) el("circle", { cx: X, cy: Y, r: 4 * u, fill: "#0b0b0b", stroke: c, "stroke-width": 2 * u }, gg); return; }
      el("circle", { cx: X, cy: Y, r: 7.5 * u, fill: "#0b0b0b", stroke: c, "stroke-width": 1.6 * u }, gg);
      const t = el("text", { x: X, y: Y + 3.6 * u, "text-anchor": "middle", "font-family": "Bahnschrift, Arial", "font-weight": 600, "font-size": 10 * u, fill: c, "pointer-events": "none" }, gg);
      t.textContent = nStop;
    });
    if (onLv(cur, B[2])) {
      const [X, Y] = T(cur, B[0], B[1]);
      pathEnd(gg, X, Y, c, u, true);
      if (sel && (!HOVERDEV || hoverK === segs.length)) tag(gg, X, Y, "→ " + ms(p.arrive), c, u);   // приход — у выбранного, при наведении на конец
    }
    // переход на другой ярус — кружок со стрелкой у лестницы; щелчок открывает тот ярус
    for (const sg of segs) {
      const q = sg.poly.pts;
      for (let i = 0; i + 1 < q.length; i++) {
        const a = onLv(cur, q[i][2]), b = onLv(cur, q[i + 1][2]);
        if (a === b) continue;
        const m = a ? q[i] : q[i + 1], [X, Y] = T(cur, m[0], m[1]);
        const gl = el("g", { "data-golv": 1 - cur, style: "cursor:pointer" }, gg);
        el("circle", { cx: X, cy: Y, r: 9 * u, fill: "#0b0b0b", stroke: c, "stroke-width": 1.6 * u }, gl);
        const t = el("text", { x: X, y: Y + 4.5 * u, "text-anchor": "middle", "font-size": 13 * u, fill: c, "pointer-events": "none" }, gl);
        t.textContent = cur === 0 ? "↓" : "↑";
      }
    }
  }
}

// красный путь за мышью
function drawEdit() {
  gEdit.innerHTML = "";
  const tok = state.toks[state.sel];
  if (!tok || playing) return;
  const u = unit();
  if (!hover) return;
  const pl = plans.get(state.sel), from = tok.pts[tok.pts.length - 1];       // следующий участок — от последней точки
  const p = planRoute(g, { start: pl && pl.len ? Math.ceil(pl.arrive - 1e-9) : tok.start, pts: [from, hover] });
  if (!p || !p.len) return;
  line(gEdit, runs(p.poly, 0, p.len, 1 - cur), { stroke: EDIT, "stroke-width": 2 * u, opacity: 0.8, "stroke-dasharray": `${5 * u} ${4 * u}` });
  line(gEdit, runs(p.poly, 0, p.len), { stroke: EDIT, "stroke-width": 3 * u });
  const [X, Y] = T(cur, hover.x, hover.y);
  el("circle", { cx: X, cy: Y, r: 6 * u, fill: EDIT }, gEdit);
  // 12.12: без таблички метров и времени — только путь (автор: «отвлекает»); время — на шкале после щелчка
}

// фишка: лицо в кольце цвета, жёлтая табличка с буквой (ST-4 v6)
const SMALL = matchMedia("(max-width: 900px), (max-height: 500px)").matches;   // телефон: лица на карте мельче
function face(par, X, Y, who, u, r = SMALL ? 14 : 20) {
  el("circle", { cx: X + 2 * u, cy: Y + 3 * u, r: (r + 2) * u, fill: "#000", opacity: 0.55 }, par);
  el("image", { href: P[who].face, x: X - r * u, y: Y - r * u, width: 2 * r * u, height: 2 * r * u, "clip-path": "url(#faceClip)", preserveAspectRatio: "xMidYMid slice" }, par);
  el("circle", { cx: X, cy: Y, r: r * u, fill: "none", stroke: P[who].c, "stroke-width": 1.92 * u }, par);
  el("circle", { cx: X, cy: Y, r: (r + 1.32) * u, fill: "none", stroke: "#111", "stroke-width": 0.72 * u }, par);
  el("rect", { x: X + r * 0.5 * u, y: Y - r * 1.4 * u, width: 18 * u, height: 18 * u, rx: 2 * u, fill: YEL, stroke: "#111", "stroke-width": 1.2 * u }, par);
  const t = el("text", { x: X + (r * 0.5 + 9) * u, y: Y + (14 - r * 1.4) * u, "text-anchor": "middle", "font-family": "Bahnschrift, Arial", "font-weight": 600, "font-size": 13.5 * u, fill: "#111", "pointer-events": "none" }, par);
  t.textContent = P[who].ab;
}
function drawTokens() {
  const u = unit();
  gTok.innerHTML = ""; gTokG.innerHTML = "";
  const seen = new Map();
  for (const who of Object.keys(state.toks).sort((a, b) => (a === state.sel) - (b === state.sel))) {
    const p = plans.get(who);
    if (!p) continue;
    const pos = tripAt(p, state.t);
    const off_ = !onLv(cur, pos.z);   // 12.12: на другом ярусе — тусклое лицо под активным, щёлкать сквозь
    const key = `${pos.x.toFixed(1)},${pos.y.toFixed(1)}`;
    const k = seen.get(key) || 0;
    seen.set(key, k + 1);
    const off = k ? [Math.cos(k * 2.1) * 1.6, Math.sin(k * 2.1) * 1.6] : [0, 0];
    const sel = who === state.sel;
    const [X, Y] = T(cur, pos.x + off[0], pos.y + off[1]);
    // пока ведём одну фишку, остальные не мешают щёлкать (сквозь них)
    const passive = (state.sel && !sel) || off_;
    const grp = el("g", passive ? { "pointer-events": "none", opacity: off_ ? 0.4 : 1 } : { "data-who": who, style: "cursor:grab" }, off_ ? gTokG : gTok);
    if (sel) el("circle", { cx: X, cy: Y, r: (SMALL ? 20 : 28) * u, fill: "none", stroke: YEL, "stroke-width": 2 * u, "stroke-dasharray": `${5 * u} ${4 * u}` }, grp);
    face(grp, X, Y, who, u);
  }
}

// ================================================================ время выхода — табличка у начала каждого участка (C2)
// У старта — выход; у каждой остановки — приход (→) и выход дальше. ‹ › — на 1 с (Shift — на 10), двойной щелчок — ввести.
// Сдвиг выхода участка двигает и все следующие участки: сколько человек стоял на остановках — не меняется.
const segsOf = (who) => { const p = plans.get(who); return p && p.segs && p.segs.length ? p.segs : null; };
function shiftFrom(who, k, d) {
  const tok = state.toks[who], segs = segsOf(who);
  if (!tok || !d) return;
  const W = (i) => tok.pts[segs[i].from];
  if (segs) segs.forEach((sg, i) => { if (i && (W(i).stop || W(i).dep != null)) W(i).dep = sg.start; });   // сколько стоял — не меняется
  if (segs && k > 0) d = Math.max(d, Math.ceil(segs[k - 1].arrive - 1e-9) - segs[k].start);           // раньше прихода не выйти
  if (!k) tok.start = Math.round(tok.start + d);
  if (segs) segs.forEach((sg, i) => { if (i >= Math.max(1, k) && (i === k || W(i).dep != null)) W(i).dep = Math.round(sg.start + d); });
  if (segs && k > 0 && !W(k).stop && W(k).dep - segs[k - 1].arrive < 1) delete W(k).dep;              // точку «через» вернули — без остановки
}
const depOf = (who, k) => { const segs = segsOf(who); return segs ? segs[k].start : state.toks[who].start; };
function parseIn(str, ref) {
  const p = str.trim().split(/[:.\s,]+/).filter(Boolean);
  if (!p.length || p.length > 3 || p.some((x) => !/^\d{1,2}$/.test(x))) return null;
  const n = p.map(Number), h0 = Math.floor(ref / 3600), m0 = Math.floor((ref % 3600) / 60);
  const [h, m, s] = n.length === 3 ? n : n.length === 2 ? [h0, ...n] : [h0, m0, n[0]];
  return h > 23 || m > 59 || s > 59 ? null : h * 3600 + m * 60 + s;
}
const tags = [];
function mkTag(k) {
  const d = document.createElement("div");
  d.className = "xtag";
  d.innerHTML = `<span class="arr"></span><button data-d="-1" title="выход на 1 с раньше (Shift — на 10 с)">‹</button>` +
    `<input readonly title="щелчок — ввести время (8:44:43, 44:43 или 43), Enter — принять"><button data-d="1" title="выход на 1 с позже (Shift — на 10 с)">›</button>`;
  if (!k) { d.id = "exitTag"; d.querySelector("input").id = "tin"; }
  const tin = d.querySelector("input");
  d.querySelectorAll("button").forEach((b) => (b.onclick = (e) => { if (!state.sel) return; shiftFrom(state.sel, k, Number(b.dataset.d) * (e.shiftKey ? 10 : 1)); refresh(); }));
  const endEdit = (apply) => {
    const who = state.sel;
    if (apply && who) {
      const t = parseIn(tin.value, depOf(who, k));
      if (t == null) { tin.classList.add("bad"); tin.select(); return false; }
      shiftFrom(who, k, t - depOf(who, k));
    }
    tin.readOnly = true; tin.classList.remove("bad", "edit"); tin.blur();
    if (who) refresh();
    return true;
  };
  tin.addEventListener("pointerdown", (e) => {               // 12.12: один щелчок — сразу набирать время
    if (!state.sel || !tin.readOnly) return;
    e.preventDefault(); tin.readOnly = false; tin.classList.add("edit"); tin.focus(); tin.select();
  });
  tin.addEventListener("keydown", (e) => { e.stopPropagation(); if (e.key === "Enter") endEdit(true); if (e.key === "Escape") endEdit(false); });
  tin.addEventListener("blur", () => { if (!tin.readOnly && !endEdit(true)) endEdit(false); setHoverK(-1); });   // ушли с неверным временем — остаётся прежнее
  tin.addEventListener("input", () => tin.classList.remove("bad"));
  d.addEventListener("pointerdown", (e) => e.stopPropagation());
  d.addEventListener("contextmenu", (e) => e.stopPropagation());
  d.addEventListener("pointerenter", () => { clearTimeout(hideT); tagHold = k; });
  d.addEventListener("pointerleave", () => { if (tagHold === k) tagHold = -1; setHoverK(-1); });
  $("map").appendChild(d);
  return { el: d, tin, arr: d.querySelector(".arr") };
}
function placeExit() {
  const who = state.sel, tok = state.toks[who], p = who && plans.get(who);
  const segs = segsOf(who) || (tok ? [{ start: tok.start, from: 0 }] : []);
  while (tags.length < segs.length) tags.push(mkTag(tags.length));
  const m = $("map").getBoundingClientRect(), pos = p && tripAt(p, state.t);
  tags.forEach((tg, k) => {
    const sg = segs[k];
    const w = sg && tok.pts[sg.from];
    const shown = !HOVERDEV || k === hoverK || k === tagHold || document.activeElement === tg.tin || (tlDrag && tlDrag.who === who && tlDrag.k === k);
    if (!sg || playing || !w || w.lvl !== LV[cur] || !shown) { tg.el.style.display = "none"; return; }
    const S = k ? sg.poly.pts[0] : [w.x, w.y], [X, Y] = T(cur, S[0], S[1]), s = toScreen(X, Y);
    // начало участка за краем карты — таблички нет (не прижимать к краю: она стояла бы не у начала)
    if (s.x < m.left || s.x > m.right || s.y < m.top || s.y > m.bottom) { tg.el.style.display = "none"; return; }
    tg.el.style.display = "flex";
    tg.el.style.borderColor = P[who].c;
    tg.arr.textContent = k ? "→ " + ms(segs[k - 1].arrive) : "";
    tg.arr.style.display = k ? "" : "none";
    if (document.activeElement !== tg.tin) tg.tin.value = hms(sg.start);
    // фишка стоит здесь — табличку правее лица
    const here = pos && Math.hypot(pos.x - S[0], pos.y - S[1]) < 1.2 && pos.state !== "moving";
    let left = s.x - m.left + (here ? 34 : 14), top = s.y - m.top - 16;
    left = Math.max(4, Math.min(m.width - tg.el.offsetWidth - 4, left));
    top = Math.max(4, Math.min(m.height - tg.el.offsetHeight - 4, top));
    tg.el.style.left = left + "px";
    tg.el.style.top = top + "px";
  });
}

// ================================================================ мышь на карте (12.12, автор: карта, фишки и путь — разными кнопками)
// левая: по фишке — тащить (откуда вышел) или выбрать; щелчок по плану у выбранного — точка пути, сразу в путь и на шкалу;
// протяжка по плану — сдвиг карты (как было; правая и средняя с протяжкой — тоже). Правая щелчком: по точке — убрать, по фишке — человека.
// колесо — приближение. Палец на телефоне — сдвиг, касание — как щелчок.
let down = null; // {kind: 'tok'|'pan'|'click'|'lv', who, x0, y0, vb0, moved, btn}
let noCtx = false;
// точки пути выбранного, у которых бывает табличка времени: начала участков и конец
function anchors() {
  const who = state.sel, tok = state.toks[who], p = who && plans.get(who);
  if (!tok || !p) return [];
  const segs = segsOf(who), out = [];
  if (!segs) return [{ k: 0, x: tok.pts[0].x, y: tok.pts[0].y, lvl: tok.pts[0].lvl }];
  segs.forEach((sg, k) => { const q = k ? sg.poly.pts[0] : [tok.pts[0].x, tok.pts[0].y, null]; out.push({ k, x: q[0], y: q[1], lvl: k ? null : tok.pts[0].lvl, z: k ? q[2] : null }); });
  const L = segs[segs.length - 1].poly.pts, B = L[L.length - 1];
  out.push({ k: segs.length, x: B[0], y: B[1], z: B[2] });
  return out.filter((a) => (a.lvl ? a.lvl === LV[cur] : onLv(cur, a.z)));
}
function setHoverK(k) {
  if (k >= 0) { clearTimeout(hideT); if (k !== hoverK) { hoverK = k; drawRoutes(); drawEdit(); placeExit(); } return; }
  if (hoverK < 0) return;
  clearTimeout(hideT);
  hideT = setTimeout(() => { if (tagHold >= 0) return; hoverK = -1; drawRoutes(); drawEdit(); placeExit(); }, 450);   // успеть дойти до таблички
}
function anchorAt(cx, cy) {
  let bk = -1, bd = 14;
  for (const a of anchors()) { const s = toScreen(...T(cur, a.x, a.y)); const d = Math.hypot(s.x - cx, s.y - cy); if (d < bd) { bd = d; bk = a.k; } }
  return bk;
}
svg.addEventListener("mousedown", (e) => { if (e.button === 1) e.preventDefault(); });   // средняя — без автопрокрутки Windows
svg.addEventListener("pointerdown", (e) => {
  const grp = e.target.closest("g[data-who]"), gl = e.target.closest("g[data-golv]");
  const touch = e.pointerType === "touch";
  let kind;
  if (e.button === 1 || e.button === 2) kind = "pan";
  else kind = grp ? "tok" : gl ? "lv" : "pan";   // 12.12: левая протяжка снова двигает карту, щелчок — точка пути
  down = { kind, who: grp && grp.dataset.who, lv: gl && +gl.dataset.golv, x0: e.clientX, y0: e.clientY, vb0: { ...vb }, moved: false, btn: e.button, touch };
  svg.setPointerCapture(e.pointerId);
});
svg.addEventListener("pointermove", (e) => {
  if (down) {
    if (Math.hypot(e.clientX - down.x0, e.clientY - down.y0) > 5) down.moved = true;
    if (!down.moved) return;
    if (down.kind === "pan" || down.kind === "lv") {
      const u = unit();
      vb = { ...down.vb0, x: down.vb0.x - (e.clientX - down.x0) * u, y: down.vb0.y - (e.clientY - down.y0) * u };
      svg.style.cursor = "grabbing";
      applyVb(); placeExit();
    } else if (down.kind === "tok") {
      const w = worldAt(e.clientX, e.clientY);
      if (locate(g, w.lvl, w.x, w.y)) {
        state.toks[down.who].pts[0] = { lvl: w.lvl, x: w.x, y: w.y };
        if (state.sel !== down.who) state.sel = down.who;
        hover = null;
        replan(); drawRoutes(); drawEdit(); drawTokens(); placeExit(); renderRoster();
      }
      svg.style.cursor = overRoster(e) ? "no-drop" : "grabbing";
    }
    return;
  }
  const gh = !playing ? ghostAt(e.clientX, e.clientY) : null;
  svg.style.cursor = gh ? "pointer" : "";
  if (gh && state.toks[state.sel]) {
    if (!ghostT) ghostT = setTimeout(() => { ghostT = null; setLevel(gh.li); hover = { lvl: gh.lvl, x: gh.x, y: gh.y }; drawEdit(); }, 60);
  } else if (ghostT) { clearTimeout(ghostT); ghostT = null; }
  if (state.sel && !playing) {
    const k = HOVERDEV ? anchorAt(e.clientX, e.clientY) : -1;
    setHoverK(k);
    const w = worldAt(e.clientX, e.clientY);
    hover = locate(g, w.lvl, w.x, w.y) ? { lvl: w.lvl, x: w.x, y: w.y } : null;
    drawEdit();
  }
});
svg.addEventListener("pointerup", (e) => {
  const d = down;
  down = null;
  svg.style.cursor = "";
  if (!d) return;
  if (d.btn === 2) { noCtx = d.moved; return; }      // правая: протянули — это был сдвиг, щелчок разберёт contextmenu
  if (d.btn === 1) return;
  if (d.kind === "tok") {
    if (d.moved) refresh();
    else select(state.sel === d.who ? null : d.who);
    return;
  }
  if (d.moved) return;
  if (d.kind === "lv") { setLevel(d.lv); return; }
  onMapClick(e);
});
svg.addEventListener("pointerleave", () => { clearTimeout(ghostT); ghostT = null; if (!down) { hover = null; drawEdit(); } });
// два пальца на телефоне — приближение щипком (сдвиг одним пальцем — как мышью)
const touches = new Map(); let pinch = null;
const pinchGeo = () => { const [a, b] = [...touches.values()]; return { d: Math.hypot(a.x - b.x, a.y - b.y), mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2 }; };
svg.addEventListener("pointerdown", (e) => {
  if (e.pointerType !== "touch") return;
  touches.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (touches.size === 2) { down = null; pinch = pinchGeo(); }
}, true);
svg.addEventListener("pointermove", (e) => {
  if (!touches.has(e.pointerId)) return;
  touches.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (!pinch || touches.size !== 2) return;
  e.stopImmediatePropagation();
  const p = pinchGeo(), u = unit();
  vb = { ...vb, x: vb.x - (p.mx - pinch.mx) * u, y: vb.y - (p.my - pinch.my) * u }; applyVb();
  if (p.d > 0 && pinch.d > 0) { const q = toSvg(p.mx, p.my); zoomAt(pinch.d / p.d, q.x, q.y); }
  pinch = p; placeExit();
}, true);
const touchEnd = (e) => { touches.delete(e.pointerId); if (touches.size < 2 && pinch) { pinch = null; down = null; } };
svg.addEventListener("pointerup", touchEnd, true); svg.addEventListener("pointercancel", touchEnd, true);
svg.addEventListener("contextmenu", (e) => {
  e.preventDefault();
  if (noCtx) { noCtx = false; return; }
  if (playing) return;
  const scr = (lvl, x, y) => (lvl === LV[cur] ? toScreen(...T(cur, x, y)) : null);
  const dist = (s) => (s ? Math.hypot(s.x - e.clientX, s.y - e.clientY) : 1e9);
  // 1) 12.12: правая в любом месте — убрать последнюю поставленную точку выбранного
  const tok = state.toks[state.sel];
  if (tok && tok.pts.length > 1) { hoverK = -1; undoPoint(); return; }
  // 2) точек нет — правая по фишке убирает человека с карты
  let bw = null, bd = (SMALL ? 16 : 22);
  for (const who of Object.keys(state.toks)) {
    const p = plans.get(who); if (!p) continue;
    const pos = tripAt(p, state.t); if (!onLv(cur, pos.z)) continue;
    const d = dist(toScreen(...T(cur, pos.x, pos.y))); if (d < bd) { bd = d; bw = who; }
  }
  if (bw) { delete state.toks[bw]; if (state.sel === bw) select(null); else refresh(); }
});
// фишку, утащенную с плана на лица слева, убираем
window.addEventListener("pointerup", (e) => {
  if (down && down.kind === "tok" && down.moved && overRoster(e)) { delete state.toks[down.who]; down = null; select(null); }
}, true);

const isPass = (q) => { const a = areaAt(g, q.lvl, q.x, q.y); return !!a && (a.kind === "door" || WALK(a) || a.name.startsWith("Общая лестница")); };
function onMapClick(e) {
  const tok = state.toks[state.sel];
  if (!tok) { const gh = ghostAt(e.clientX, e.clientY); if (gh) setLevel(gh.li); return; }
  const gh = ghostAt(e.clientX, e.clientY);
  if (gh) setLevel(gh.li);
  const w = worldAt(e.clientX, e.clientY);
  if (!locate(g, w.lvl, w.x, w.y)) { select(null); return; }
  const n = tok.pts.length;
  // прежний конец: в комнате — остановка (стоял там, своё время выхода), в коридоре или двери — шёл через
  if (n > 1) { const L = { ...tok.pts[n - 1] }; if (isPass(L)) delete L.stop; else L.stop = true; tok.pts[n - 1] = L; }
  tok.pts = [...tok.pts, { lvl: w.lvl, x: w.x, y: w.y }];
  refresh();
}
function undoPoint() {
  const tok = state.toks[state.sel];
  if (!tok || tok.pts.length < 2) return;
  tok.pts.pop();
  if (tok.pts.length > 1) delete tok.pts[tok.pts.length - 1].stop;
  refresh();
}
document.addEventListener("keydown", (e) => {
  if (e.target.closest?.("input")) return;   // время вводят в табличке — клавиши карты не срабатывают
  if (e.code === "Space") { e.preventDefault(); setPlaying(!playing); }
  if (e.key === "Escape") select(null);
  if (!state.toks[state.sel]) return;
  if (e.key === "Backspace" || (e.code === "KeyZ" && (e.ctrlKey || e.metaKey))) { e.preventDefault(); undoPoint(); }   // убрать последнюю точку
  if (e.key === "Delete") { e.preventDefault(); state.toks[state.sel].pts.length = 1; refresh(); }                  // стереть путь, человек остаётся
});

// ================================================================ шкала времени: имена слева, риски 1 / 5 / 10 с, сетка (A2), числа у концов (B1)
const tl = $("tl");
const NAMEW = 128, RUL = 36;
let t0 = 0, t1 = 1, TW = 1000, LEFT = NAMEW + 24, RGT = 890;
const X = (t) => LEFT + ((t - t0) / (t1 - t0)) * (RGT - LEFT);
const tAt = (cx) => { const r = tl.getBoundingClientRect(); return t0 + (((cx - r.left) * TW / r.width) - LEFT) / (RGT - LEFT) * (t1 - t0); };
let F0 = 0, F1 = 1, tlView = null;   // весь отрезок и окно приближения (null — весь)
function tlRange() {
  const ps = [...plans.values()].filter((p) => p && p.len);
  if (!ps.length) { F0 = Math.floor(state.t / 10) * 10 - 20; F1 = F0 + 60; }
  else {
    F0 = Math.floor((Math.min(...ps.map((p) => p.start)) - 10) / 10) * 10;
    F1 = Math.ceil((Math.max(...ps.map((p) => p.arrive)) + 10) / 10) * 10;
    if (F1 - F0 < 40) F1 = F0 + 40;
  }
  if (tlView) { t0 = tlView.t0; t1 = tlView.t1; } else { t0 = F0; t1 = F1; }
}
// колесо по шкале — приближение у курсора; Shift + колесо или жест вбок — сдвиг; двойной щелчок по пустому — весь отрезок
tl.addEventListener("wheel", (e) => {
  e.preventDefault();
  const span = t1 - t0;
  if (e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) {
    if (!tlView) return;
    tlPanTo(t0 + ((e.deltaX || e.deltaY) > 0 ? 1 : -1) * span * 0.12); return;
  } else {
    const tc = Math.max(t0, Math.min(t1, tAt(e.clientX)));
    const ns = Math.max(3, Math.min(F1 - F0, span * (e.deltaY > 0 ? 1.25 : 0.8)));   // дальше всего отрезка — нельзя
    if (ns >= F1 - F0 - 1e-6) { tlView = null; drawTimeline(); return; }
    const n0 = tc - (tc - t0) * ns / span;
    tlView = { t0: n0, t1: n0 + ns }; tlPanTo(n0); return;
  }
  drawTimeline();
}, { passive: false });
// сдвиг окна приближения: не уходить за весь отрезок
function tlPanTo(n0) {
  if (!tlView) return;
  const sp = tlView.t1 - tlView.t0;
  n0 = Math.max(F0, Math.min(F1 - sp, n0));
  tlView = { t0: n0, t1: n0 + sp };
  drawTimeline();
}
tl.addEventListener("dblclick", (e) => { if (e.target.closest("[data-bar],[data-flag],[data-name]")) return; tlView = null; drawTimeline(); });
const txt = (par, x, y, s, o = {}) => { const t = el("text", { x, y, "font-family": o.f || "Consolas, monospace", "font-size": o.s || 12.5, fill: o.c || "#ecebe6", "text-anchor": o.a || "start", "letter-spacing": o.ls ?? 0, opacity: o.o ?? 1, "pointer-events": "none" }, par); t.textContent = s; return t; };
function drawTimeline(keepRange) {
  if (!keepRange) tlRange();
  TW = Math.max(400, tl.clientWidth || 1000); RGT = TW - 110;
  const moving = Object.keys(state.toks).filter((w) => plans.get(w) && plans.get(w).len);
  const LANE = moving.length > 5 ? 22 : 30;
  const H = RUL + 14 + Math.max(1, moving.length) * LANE;
  tl.setAttribute("viewBox", `0 0 ${TW} ${H}`);
  tl.style.height = `${H * (tl.clientWidth / TW || 1)}px`;
  tl.innerHTML = "";
  el("rect", { x: 0, y: 0, width: TW, height: H, fill: "transparent" }, tl);   // без рамки (12.12): фон даёт затемнение снизу
  el("line", { x1: NAMEW, x2: NAMEW, y1: 0, y2: H, stroke: "#ecebe6", "stroke-opacity": 0.25 }, tl);
  const pps = (RGT - LEFT) / (t1 - t0);
  // шаги по масштабу (12.12: при отдалении подписи налезали): крупные подписи «44:10», мелкие «05», риски
  const MAJ = [10, 30, 60, 120, 300, 600].find((v) => v * pps >= 64) || 600;
  const SUB = [1, 5].find((v) => v * pps >= 30 && v < MAJ);
  const MIN = [0.1, 1, 5, 10, 30, 60].find((v) => v * pps >= 5) || 60;
  const on = (t, v) => Math.abs(t / v - Math.round(t / v)) < 1e-6;
  for (let i = Math.ceil(t0 / MIN - 1e-9); i * MIN <= t1 + 1e-9; i++) {
    const t = Math.round(i * MIN * 10) / 10, x = X(t);
    if (x < LEFT - 1 || x > RGT + 1) continue;
    const maj = on(t, MAJ), whole = on(t, 1), five = on(t, 5);
    el("line", { x1: x, x2: x, y1: RUL - (maj ? 12 : five ? 8 : whole ? 4 : on(t, 0.5) ? 5 : 2.5), y2: RUL, stroke: "#ecebe6", "stroke-opacity": maj ? 1 : five ? 0.75 : whole ? 0.45 : 0.3 }, tl);
    if (maj) txt(tl, x, RUL - 16, ms(t), { a: "middle", s: 13 });
    else if (SUB && on(t, SUB)) txt(tl, x, RUL - 11, String(Math.round(t) % 60).padStart(2, "0"), { a: "middle", s: 10.5, o: five ? 0.6 : 0.45 });
    if (whole) el("line", { x1: x, x2: x, y1: RUL + 2, y2: H - 4, stroke: "#ecebe6", "stroke-opacity": maj ? 0.22 : five ? 0.13 : 0.05 }, tl);
  }
  el("line", { x1: LEFT, x2: RGT, y1: RUL, y2: RUL, stroke: "#ecebe6", "stroke-opacity": 0.5 }, tl);
  const clip = el("clipPath", { id: "tlclip" }, el("defs", {}, tl));
  el("rect", { x: NAMEW + 1, y: 0, width: TW - NAMEW - 2, height: H }, clip);
  moving.forEach((who, i) => {
    const p = plans.get(who), y = RUL + 14 + i * LANE + LANE / 2, c = P[who].c, sel = who === state.sel;
    const gg = el("g", { opacity: state.sel && !sel ? 0.55 : 1 }, tl);
    el("rect", { "data-name": who, x: 0, y: y - LANE / 2, width: NAMEW, height: LANE, fill: "transparent", style: "cursor:pointer" }, gg);
    el("rect", { x: 14, y: y - 6, width: 4, height: 12, fill: c, "pointer-events": "none" }, gg);
    txt(gg, 26, y + 5, P[who].n, { f: "Bahnschrift, Arial Narrow, Arial", s: 14.5, ls: 1.8 });
    const gb = el("g", { "clip-path": "url(#tlclip)" }, gg);
    // 12.12: полосу тянут за любое место — сдвигается весь путь (D3); у каждой точки риска — её тянут отдельно:
    // начало — весь путь, остановка — сколько стоял, точка «через» — стоял там (вернули к приходу — снова «через»)
    const segs = p.segs && p.segs.length ? p.segs : [p];
    const tok = state.toks[who];
    segs.forEach((sg, k) => {
      const x0 = X(sg.start), x1 = X(sg.arrive);
      if (k) {                                              // стоит на остановке — тонкая линия
        const xa = X(segs[k - 1].arrive), gap = x0 - xa;
        el("line", { x1: xa, x2: x0, y1: y, y2: y, stroke: c, "stroke-width": 2, "stroke-opacity": 0.5, "stroke-dasharray": "2 3", "pointer-events": "none" }, gb);
        if (gap >= 48) txt(gb, xa + 6, y - 9, ms(segs[k - 1].arrive), { s: 10.5, o: 0.75 });
        if (gap >= 100) txt(gb, x0 - 6, y - 9, ms(sg.start), { s: 10.5, o: 0.75, a: "end" });
      }
      el("rect", { "data-bar": who, "data-k": 0, x: x0, y: y - 11, width: Math.max(6, x1 - x0), height: 22, fill: "transparent", style: "cursor:grab" }, gb);
      el("rect", { x: x0, y: y - 5, width: Math.max(2, x1 - x0), height: 10, fill: c, "pointer-events": "none" }, gb);
      const pass = k > 0 && sg.pass;
      if (pass) el("rect", { x: x0 - 1, y: y - 8, width: 2, height: 16, fill: "#f1efe8", stroke: "#111", "stroke-width": 0.6, "pointer-events": "none" }, gb);
      else el("rect", { x: x0 - 3, y: y - 11, width: 6, height: 22, fill: c, stroke: "#111", "pointer-events": "none" }, gb);
      el("rect", { "data-flag": who, "data-k": k, x: x0 - 5, y: y - 13, width: 10, height: 26, fill: "transparent", style: "cursor:ew-resize" }, gb);
    });
    txt(gb, X(p.start) - 8, y + 4.5, ms(p.start), { a: "end" });
    txt(gb, X(p.arrive) + 8, y + 4.5, `${ms(p.arrive)} · ${dur(p.duration)}`);
  });
  const ph = el("g", { id: "ph", "pointer-events": "none" }, el("g", { "clip-path": "url(#tlclip)" }, tl));
  el("line", { x1: 0, x2: 0, y1: RUL - 2, y2: H - 4, stroke: YEL, "stroke-width": 2 }, ph);
  el("path", { d: `M-7,${RUL - 2} L7,${RUL - 2} L0,${RUL + 7} Z`, fill: YEL }, ph);
  placePlayhead();
}
const placePlayhead = () => { const ph = tl.querySelector("#ph"); if (ph) ph.setAttribute("transform", `translate(${X(state.t)},0)`); };
let tlDrag = null;
tl.addEventListener("contextmenu", (e) => e.preventDefault());
tl.addEventListener("mousedown", (e) => { if (e.button === 1) e.preventDefault(); });
tl.addEventListener("pointerdown", (e) => {
  if (e.button === 1 || e.button === 2) {        // 12.12: средняя или правая с протяжкой — двигать приближенную шкалу
    tlDrag = { pan: true, x0: e.clientX, v0: t0, k: tAt(e.clientX + 100) - tAt(e.clientX) };
    tl.setPointerCapture(e.pointerId); tl.style.cursor = "grabbing"; return;
  }
  const nm = e.target.closest("[data-name]");
  if (nm) { select(state.sel === nm.dataset.name ? null : nm.dataset.name, true); return; }
  const f = e.target.closest("[data-flag]"), b = e.target.closest("[data-bar]");
  if (b || f) {
    // взялись за полосу или флажок — этот человек выбирается, табличка времени выхода на карте меняется вместе со шкалой
    const who = b ? b.dataset.bar : f.dataset.flag;
    if (state.sel !== who) select(who, true);
    const k = +((b || f).dataset.k || 0);
    tlDrag = { who, k, off: b ? tAt(e.clientX) - depOf(who, k) : 0 };
  } else tlDrag = { scrub: true };
  tl.setPointerCapture(e.pointerId);
  tlMove(e);
});
function tlMove(e) {
  if (!tlDrag) return;
  if (tlDrag.pan) { tlPanTo(tlDrag.v0 - (e.clientX - tlDrag.x0) / 100 * tlDrag.k); return; }
  const raw = tAt(e.clientX);
  if (tlDrag.who) {
    const st = Math.round(raw - tlDrag.off);          // время выхода — всегда на целой секунде
    const d = st - depOf(tlDrag.who, tlDrag.k);
    if (!d) return;
    shiftFrom(tlDrag.who, tlDrag.k, d); replan(); drawRoutes(); drawTimeline(true); frame();
  } else { state.t = Math.round(Math.max(t0, Math.min(t1, raw))); frame(); }
}
tl.addEventListener("pointermove", tlMove);
tl.addEventListener("pointerup", () => { const w = tlDrag && tlDrag.who; tlDrag = null; tl.style.cursor = ""; if (w) refresh(); else save(); });

// ================================================================ проигрывание
let last = null, speed = 3;
const SPEEDS = [1, 3, 10];
$("speed").onclick = () => { speed = SPEEDS[(SPEEDS.indexOf(speed) + 1) % SPEEDS.length]; $("speed").textContent = speed + "×"; };
const BTN = new URLSearchParams(location.search).get("btn") || "2";   // вид кнопок пуска и скорости: автор 12.12 выбрал B2 (круг + подпись «3×»)
if (BTN !== "0") document.body.classList.add("b" + BTN);
document.querySelectorAll("#spd3 button").forEach((b) => (b.onclick = () => {
  speed = +b.dataset.s; $("speed").textContent = speed + "×";
  document.querySelectorAll("#spd3 button").forEach((x) => x.classList.toggle("on", x === b));
}));
const PLAY = `<svg width="22" height="24" viewBox="0 0 22 24"><path d="M4,2 L20,12 L4,22 Z" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>`;
const PAUSE = `<svg width="22" height="24" viewBox="0 0 22 24"><path d="M5,3 V21 M17,3 V21" stroke="currentColor" stroke-width="2.4"/></svg>`;
function tick(ts) {
  if (!playing) return;
  if (last != null) state.t += ((ts - last) / 1000) * speed;
  last = ts;
  if (state.t >= F1) { state.t = F1; setPlaying(false); return; }
  if (tlView && state.t > t1) { const sp = t1 - t0; tlView = { t0: state.t - sp * 0.1, t1: state.t + sp * 0.9 }; drawTimeline(); }
  frame();
  requestAnimationFrame(tick);
}
function setPlaying(on) {
  playing = on;
  $("play").innerHTML = on ? PAUSE : PLAY;
  last = null;
  drawEdit();
  if (on) { if (state.t >= F1 - 0.5) { state.t = F0; if (tlView) { const sp = t1 - t0; tlView = { t0: F0, t1: F0 + sp }; drawTimeline(); } } requestAnimationFrame(tick); }
  else { state.t = Math.round(state.t); frame(); save(); }
  hint();
}
$("play").onclick = () => setPlaying(!playing);

// ================================================================ сборка
function frame() {
  $("clock").textContent = hms(state.t);
  placePlayhead();
  drawRoutes();
  drawTokens();
  placeExit();
}
function hint() {
  const w = state.sel, tok = state.toks[w];
  let h = "";
  if (!playing) {
    if (!w && Object.keys(state.toks).length < 2) h = "перетащите лицо слева на план";
    else if (tok) h = "щелчок — точка пути · навести на тусклый ярус — он станет ярким · Tab — другой ярус · правая — убрать последнюю точку · Esc — готово";
    else h = "протяжка — двигать карту · колесо — приближение · щелчок по тусклому ярусу или Tab — сделать его ярким · щелчок по лицу — вести путь";
  }
  $("hint").textContent = h;
}
function redraw() { drawRoutes(); drawEdit(); drawTokens(); placeExit(); }
function refresh() {
  replan();
  renderRoster();
  drawRoutes();
  drawEdit();
  drawTimeline();
  frame();
  hint();
  save();
}

$("play").innerHTML = PLAY;
replan();
drawBase();
applyVb();
refresh();
window.addEventListener("resize", () => { drawTimeline(); applyVb(); });
// для проверки кадрами
window.__exp = {
  setTime: (s) => { state.t = parseTime(s); frame(); }, state: () => state, plans: () => plans, select, setLevel,
  reset: () => { state = fresh(); select(null); },
  screenOf: (lvl, x, y) => { const li = LV.indexOf(lvl), [X, Y] = T(li, x, y), s = toScreen(X, Y); return [s.x, s.y]; },
  nodeScreen: (id) => { const n = g.nodes.get(id); return window.__exp.screenOf(n.lvl, n.x, n.y); },
  spaceScreen: (name) => { const s = data.spaces.find((s) => s.name === name); const c = centroid(s.polys[0]); return window.__exp.screenOf(s.lvl, c[0], c[1]); },
};
window.__ready = true;
