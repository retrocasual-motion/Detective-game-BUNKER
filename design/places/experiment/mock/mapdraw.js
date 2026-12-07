// Общий рисовальщик плана для макетов OP (где в игре живёт карта эксперимента).
// Геометрия — настоящая (bunker_graph_v3.json), маршруты — из proto/core.js.
// Оболочка (стол, компьютер, доска, экран игры) задаётся темой; план во всех макетах один и тот же,
// чтобы автор сравнивал место, а не рисунок карты (рисунок карты — следующий шаг).
import { buildGraph, shortestPath, polyline, pointAt } from "../proto/core.js";

const NS = "http://www.w3.org/2000/svg";
export const el = (tag, attrs = {}, parent) => {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (parent) parent.appendChild(n);
  return n;
};

export const PEOPLE = {
  adam: { n: "Адам", c: "#3d3d3f" }, emma: { n: "Эмма", c: "#2f6f9f" }, dan: { n: "Дэн", c: "#a8742a" },
  kate: { n: "Кейт", c: "#6a52a3" }, lea: { n: "Лея", c: "#2e8a87" }, mika: { n: "Мика", c: "#b35d8f" },
  nik: { n: "Ник", c: "#6b7d3a" }, gabriel: { n: "Габриэль", c: "#7b5a44" },
};
export const ORDER = ["adam", "emma", "dan", "kate", "lea", "mika", "nik", "gabriel"];

// Подписи: меньше и крупнее. Коридоры и мелочь — без подписи.
const SHORT = {
  "Радиопост": "Радиопост", "Узел связи": "Узел связи", "Машинный зал (агрегаты)": "Машинный зал", "Холодный склад": "Холод. склад",
  "Кладовая": "Кладовая", "Техническая": "Техническая", "Кухня": "Кухня", "Склад": "Склад", "Снаряжение": "Снаряжение",
  "Кабинет руководителя": "Руководитель", "Комната анкет": "Анкеты", "Кабинет координатора": "Координатор",
  "Медкабинет": "Медкабинет", "Общая зона": "Общая зона", "Шлюз": "Шлюз", "Душевая": "Душ",
  "Жилая 1": "1", "Жилая 2": "2", "Жилая 3": "3", "Жилая 4": "4", "Жилая 5": "5", "Жилая 6": "6",
};
const WALK = (s) => ["corr", "hall", "fill"].includes(s.kind) || s.name.startsWith("ниша");

export async function load() {
  const data = await (await fetch("../bunker_graph_v3.json")).json();
  return { data, g: buildGraph(data) };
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

// Рисует оба уровня рядом в одном масштабе. Возвращает контекст с преобразованием координат.
export function drawPlan(svg, data, th) {
  const S = 20, GAP = th.gap ?? 70, HEAD = th.head ?? 70;
  const LV = ["up", "low"];
  const BOX = LV.map((lvl) => {
    const pts = data.spaces.filter((s) => s.lvl === lvl).flatMap((s) => s.polys.flat());
    const b = { mx: Math.min(...pts.map((p) => p[0])) - 1.5, Mx: Math.max(...pts.map((p) => p[0])) + 1.5,
                my: Math.min(...pts.map((p) => p[1])) - 1.5, My: Math.max(...pts.map((p) => p[1])) + 1.5 };
    return { ...b, w: (b.Mx - b.mx) * S, h: (b.My - b.my) * S };
  });
  const OX = [0, BOX[0].w + GAP];
  const VW = OX[1] + BOX[1].w, VH = HEAD + Math.max(BOX[0].h, BOX[1].h);
  // нижний уровень ниже по высоте: опускаем его к низу листа, чтобы общие лестницы читались рядом
  const OY = [HEAD, HEAD + (th.lowDrop ?? 0)];
  const T = (li, x, y) => [OX[li] + (x - BOX[li].mx) * S, OY[li] + (BOX[li].My - y) * S];
  const P = (li, pl) => pl.map((q) => T(li, q[0], q[1]).join(",")).join(" ");
  svg.setAttribute("viewBox", `${-th.pad} ${-th.pad} ${VW + 2 * th.pad} ${VH + (th.lowDrop ?? 0) * 0 + 2 * th.pad}`);
  const root = el("g", {}, svg);
  const defs = el("defs", {}, svg);
  if (th.defs) th.defs(defs);

  LV.forEach((lvl, li) => {
    const lay = el("g", {}, root);
    const sp = data.spaces.filter((s) => s.lvl === lvl);
    const fillOf = (s) => (WALK(s) ? th.walk : s.zone === "stair" ? th.stair : th.zone[s.zone] ?? th.walk);
    // коридоры: обводка снаружи (стены), заливка поверх
    for (const s of sp.filter(WALK)) for (const pl of s.polys)
      el("polygon", { points: P(li, pl), fill: "none", stroke: th.wall, "stroke-width": th.wallW * 2, "stroke-linejoin": "round" }, lay);
    for (const s of sp.filter(WALK)) for (const pl of s.polys)
      el("polygon", { points: P(li, pl), fill: fillOf(s), stroke: fillOf(s), "stroke-width": 1 }, lay);
    for (const s of sp.filter((s) => !WALK(s))) for (const pl of s.polys)
      el("polygon", { points: P(li, pl), fill: fillOf(s), stroke: th.wall, "stroke-width": th.wallW, "stroke-linejoin": "round" }, lay);
    for (const d of data.doors.filter((d) => d.lvl === lvl)) el("polygon", { points: P(li, d.rect), fill: th.walk }, lay);
    // подписи
    for (const s of sp) {
      const name = SHORT[s.name];
      if (!name) continue;
      const pl = s.polys.reduce((a, b) => (b.length > a.length ? b : a));
      const [X, Y] = T(li, ...centroid(pl));
      const small = /^\d$/.test(name);
      const t = el("text", { x: X, y: Y + th.label.size * 0.35, "text-anchor": "middle", "font-family": th.label.font,
        "font-size": small ? th.label.size * 1.05 : th.label.size, "font-weight": th.label.weight ?? "normal",
        "letter-spacing": th.label.spacing ?? 0, fill: small ? th.label.numColor ?? th.label.color : th.label.color }, lay);
      t.textContent = th.label.upper ? name.toUpperCase() : name;
    }
    // заголовок уровня
    if (th.levelHead) th.levelHead(lay, OX[li], OY[li], BOX[li].w, lvl);
  });
  // общие лестницы — один и тот же знак на обоих уровнях (A — восточная, B — общая)
  const ctx = { svg, root, T, OX, OY, BOX, S, VW, VH, LV, th, data };
  if (th.stairMark) {
    const mark = (li, x, y, ch) => th.stairMark(root, ...T(li, x, y), ch);
    mark(0, 9.0, 18.0, "A"); mark(1, 9.0, 18.0, "A");
    mark(0, -10.5, 3.0, "B"); mark(1, -10.5, 3.0, "B");
  }
  return ctx;
}

// Маршрут между узлами графа, обрезанный к моменту s (метров от начала)
export function route(g, a, b) {
  const p = shortestPath(g, a, b);
  return polyline(p);
}
export function drawRoute(ctx, parent, poly, attrs, upto = Infinity) {
  const zTop = 4;
  const on = (li, z) => (ctx.LV[li] === "up" ? z > 0.3 : z < zTop - 0.3);
  const { pts, cum } = poly;
  const cut = [];
  for (let i = 0; i < pts.length; i++) {
    if (cum[i] <= upto) cut.push(pts[i]);
    else { const q = pointAt(poly, upto); cut.push([q.x, q.y, q.z]); break; }
  }
  for (let li = 0; li < 2; li++) {
    let run = [];
    const flush = () => {
      if (run.length > 1) el("polyline", { points: run.map((q) => ctx.T(li, q[0], q[1]).join(",")).join(" "), fill: "none",
        "stroke-linecap": "round", "stroke-linejoin": "round", ...attrs }, parent);
      run = [];
    };
    for (const q of cut) { if (on(li, q[2])) run.push(q); else flush(); }
    flush();
  }
}
export function where(ctx, poly, s) {
  const q = pointAt(poly, Math.min(s, poly.cum[poly.cum.length - 1]));
  const li = q.z > 2 ? 0 : 1;
  return { li, X: ctx.T(li, q.x, q.y)[0], Y: ctx.T(li, q.x, q.y)[1], q };
}

// Фишка-портрет
export function token(parent, X, Y, who, o = {}) {
  const r = o.r ?? 22, id = `clip_${who}_${Math.round(X)}_${Math.round(Y)}`;
  const g = el("g", {}, parent);
  const defs = el("defs", {}, g);
  const cp = el("clipPath", { id }, defs);
  el("circle", { cx: X, cy: Y, r }, cp);
  if (o.shadow !== false) el("circle", { cx: X + (o.sx ?? 0), cy: Y + (o.sy ?? 3), r: r + 2, fill: o.shadowColor ?? "rgba(0,0,0,.35)", filter: o.shadowFilter ?? "" }, g);
  if (o.base) el("circle", { cx: X, cy: Y, r: r + (o.baseW ?? 4), fill: o.base }, g);
  const im = el("image", { href: `assets/p_${who}.jpg`, x: X - r, y: Y - r, width: 2 * r, height: 2 * r, "clip-path": `url(#${id})`,
    preserveAspectRatio: "xMidYMid slice" }, g);
  if (o.filter) im.setAttribute("style", `filter:${o.filter}`);
  el("circle", { cx: X, cy: Y, r, fill: "none", stroke: o.ring ?? PEOPLE[who].c, "stroke-width": o.ringW ?? 4 }, g);
  return g;
}

// Сцена для всех макетов: 08:44:46, три фишки на плане, остальные в стопке.
// Маршруты — примеры для макета, не версия дела.
export const T0 = 8 * 3600 + 44 * 60, T1 = T0 + 120, NOW = T0 + 46;
export function scene(g) {
  return [
    { who: "adam", a: "land", b: "foot", start: T0 + 40 },
    { who: "emma", a: "co_in", b: "hall_c", start: T0 + 25 },
    { who: "dan", a: "rad_desk", b: "com_in", start: T0 + 30 },
  ].map((o) => {
    const poly = route(g, o.a, o.b);
    const len = poly.cum[poly.cum.length - 1];
    return { ...o, poly, len, arrive: o.start + len / 3, s: Math.max(0, (NOW - o.start) * 3) };
  });
}
export const hms = (t) => {
  const h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60), s = Math.floor(t % 60);
  return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
};

// Шкала времени: линейка, полосы фишек от выхода до прихода, флажок выхода, бегунок.
// st: { font, ink, faint, bar(who)→color, head, headW, rowH, flag(…) }
export function drawTimeline(svg, W, H, items, st) {
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const L = st.left ?? 10, R = W - (st.right ?? 20);
  const X = (t) => L + ((t - T0) / (T1 - T0)) * (R - L);
  const top = st.rulerH ?? 26;
  for (let t = T0; t <= T1; t += 5) {
    const big = (t - T0) % 30 === 0, mid = (t - T0) % 10 === 0;
    el("line", { x1: X(t), x2: X(t), y1: top - (big ? 12 : mid ? 7 : 4), y2: top, stroke: big ? st.ink : st.faint, "stroke-width": big ? 1.5 : 1 }, svg);
    if (big) { const tx = el("text", { x: X(t) + 4, y: top - 12, "font-family": st.font, "font-size": st.fontSize ?? 15, fill: st.ink, "letter-spacing": st.spacing ?? 0 }, svg); tx.textContent = hms(t); }
  }
  el("line", { x1: L, x2: R, y1: top, y2: top, stroke: st.faint, "stroke-width": 1 }, svg);
  const rowH = st.rowH ?? 18;
  items.forEach((it, i) => {
    const y = top + 10 + i * rowH;
    const c = st.bar ? st.bar(it.who) : PEOPLE[it.who].c;
    el("rect", { x: X(it.start), y: y + 2, width: Math.max(3, X(it.arrive) - X(it.start)), height: st.barH ?? 7, rx: (st.barH ?? 7) / 2, fill: c, opacity: st.barOp ?? 0.9 }, svg);
    if (st.flag) st.flag(svg, X(it.start), y + 2 + (st.barH ?? 7) / 2, it.who, c);
  });
  // бегунок
  const px = X(NOW);
  el("line", { x1: px, x2: px, y1: 4, y2: H - 2, stroke: st.head, "stroke-width": st.headW ?? 2 }, svg);
  el("path", { d: `M${px - 7},2 L${px + 7},2 L${px},11 Z`, fill: st.head }, svg);
  return X;
}
