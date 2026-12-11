// Интерфейс прототипа (F2, вторая версия по замечаниям автора 07.12).
// Слева — только фишки. Всё остальное — на карте: перетащить фишку, выбрать её, вести мышью красный путь,
// щёлкнуть, куда идёт. Время выхода — в карточке у фишки (TS-A: по ползунку). Адам стоит на площадке (AD-A).
// Арифметика — в core.js.
import { buildGraph, planRoute, positionAt, locate, areaAt, fmt, parseTime } from "./core.js";

const PEOPLE = [
  { who: "Адам Коул", ab: "Ад", c: "#3d3d3f" },
  { who: "Эмма Пирс", ab: "Эм", c: "#2f6f9f" },
  { who: "Дэн Миллер", ab: "Дэ", c: "#a8742a" },
  { who: "Кейт Уолш", ab: "Ке", c: "#6a52a3" },
  { who: "Лея Моро", ab: "Ле", c: "#2e8a87" },
  { who: "Мика Сато", ab: "Ми", c: "#b35d8f" },
  { who: "Ник Харт", ab: "Ни", c: "#6b7d3a" },
  { who: "Габриэль Силва", ab: "Га", c: "#7b5a44" },
];
const P = Object.fromEntries(PEOPLE.map((p) => [p.who, p]));
const EDIT = "#d6402c";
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

const data = await (await fetch("../bunker_graph_v3.json")).json();
const g = buildGraph(data);
// плитки комнат (принятые генерации; design/places/experiment/assemble_map.py proto) — если их нет, план серый, как был
// формат 09.12: один сшитый слой на ярус {levels:[{lvl,file,x0,y1,w_m,h_m}], redo:{…}}; 11.12 (sm_proto.py): + grid — куски полной чёткости
const TJ = await fetch("tiles/tiles.json").then((r) => (r.ok ? r.json() : {})).catch(() => ({}));
const TILES = Array.isArray(TJ.levels) ? TJ.levels : [];
let showTiles = TILES.length > 0;
// 11.12: общий вид яруса (<ярус>_ov.webp) виден сразу; куски 1024 px полной чёткости (sm_proto.py) подгружаются,
// когда на экране в метре больше точек, чем в общем виде, и только те, что в кадре
const HI = [];
function updateHi() {
  if (!HI.length || !showTiles) return;
  const r = svg.getBoundingClientRect(), upp = Math.max(vb.w / r.width, vb.h / r.height) / devicePixelRatio;
  for (const h of HI) {
    const gr = h.t.grid, ovPxm = 4096 / Math.max(gr.W, gr.H) * gr.px_per_m, need = S / upp > ovPxm * 1.1;
    const su = S / gr.px_per_m;                        // единиц svg на точку куска
    for (let rr = 0; rr < gr.rows; rr++) for (let cc = 0; cc < gr.cols; cc++) {
      const key = rr + "_" + cc, x = h.X + cc * gr.px * su, y = h.Y + rr * gr.px * su, w = gr.px * su;
      const vis = need && x < vb.x + vb.w && x + w > vb.x && y < vb.y + vb.h && y + w > vb.y;
      if (vis && !h.have.has(key)) {
        const tw = Math.min(gr.px, gr.W - cc * gr.px) * su, th = Math.min(gr.px, gr.H - rr * gr.px) * su;
        h.have.set(key, el("image", { href: `tiles/${gr.dir}/${key}.webp`, x, y, width: tw, height: th,
          preserveAspectRatio: "none", "pointer-events": "none" }, h.g));
      }
    }
    h.g.style.display = need ? "" : "none";
  }
}

// ================================================================ лист: два уровня в одном масштабе
const LV = ["up", "low"];
const GAP = 40, HEAD = 46;
const BOX = LV.map((lvl) => {
  const pts = data.spaces.filter((s) => s.lvl === lvl).flatMap((s) => s.polys.flat());
  const b = { mx: Math.min(...pts.map((p) => p[0])) - 2, Mx: Math.max(...pts.map((p) => p[0])) + 2,
              my: Math.min(...pts.map((p) => p[1])) - 2, My: Math.max(...pts.map((p) => p[1])) + 2 };
  return { ...b, w: (b.Mx - b.mx) * S, h: (b.My - b.my) * S };
});
const OX = [0, BOX[0].w + GAP];
const VW = OX[1] + BOX[1].w, VH = HEAD + Math.max(BOX[0].h, BOX[1].h);
const T = (li, x, y) => [OX[li] + (x - BOX[li].mx) * S, HEAD + (BOX[li].My - y) * S];
const zTop = g.zTop;
const onLv = (li, z) => (LV[li] === "up" ? z > 0.3 : z < zTop - 0.3);
const ptsAttr = (li, pl) => pl.map((q) => T(li, q[0], q[1]).join(",")).join(" ");

const svg = $("svg");
const gBase = el("g", {}, svg), gRoutes = el("g", {}, svg), gEdit = el("g", {}, svg), gTok = el("g", {}, svg);

const LABEL = {
  "Восточный служебный коридор": "", "Поворот": "", "Коридор жилого блока": "", "Тоннель к порталу (BP1)": "тоннель к порталу",
  "Узел переходов": "Узел\nпереходов", "Кабинет руководителя": "Кабинет\nруководителя", "Комната анкет": "Комната\nанкет",
  "Хоз. помещение": "Хоз.", "Кабинет координатора": "Кабинет\nкоординатора", "Машинный зал (агрегаты)": "Машинный зал",
  "Холодный склад": "Холодный\nсклад", "Аварийный выход": "Авар.\nвыход", "Общая лестница (верх)": "", "Проём общей лестницы": "общая\nлестница",
  "Общая лестница (низ)": "общая\nлестница", "Площадка": "площадка", "Шахта (подножие)": "подножие", "стык лестницы и F": "",
  "ниша С": "", "ниша Ю": "", "Медкабинет": "Мед-\nкабинет", "Склад мед.": "Склад\nмед.", "Склад": "Склад\nпродуктов",
  "Снаряжение": "Снаряже-\nние", "Душевая": "Душ", "Санузлы": "С/у", "Верхний коридор": "", "Нижний коридор": "", "Западная галерея": "",
};
const WALK = (s) => ["corr", "hall", "fill"].includes(s.kind) || s.name.startsWith("ниша");

function drawBase() {
  const fillOf = (s) => (WALK(s) ? "#ecebe6" : s.zone === "stair" ? "#d3d0ca" : "#e2dfd8");
  LV.forEach((lvl, li) => {
    const lay = el("g", {}, gBase);
    const t = el("text", { x: OX[li] + 6, y: 32, "font-size": 28, "font-weight": "bold", fill: "#2b2b2d" }, lay);
    t.textContent = lvl === "up" ? "ВЕРХНИЙ УРОВЕНЬ" : "НИЖНИЙ УРОВЕНЬ";
    const sp = data.spaces.filter((s) => s.lvl === lvl);
    for (const s of sp.filter(WALK)) for (const pl of s.polys) el("polygon", { points: ptsAttr(li, pl), fill: "none", stroke: "#2b2b2d", "stroke-width": 5, "stroke-linejoin": "round" }, lay);
    for (const s of sp.filter(WALK)) for (const pl of s.polys) el("polygon", { points: ptsAttr(li, pl), fill: fillOf(s), stroke: fillOf(s), "stroke-width": 1 }, lay);
    for (const s of sp.filter((s) => !WALK(s))) for (const pl of s.polys) el("polygon", { points: ptsAttr(li, pl), fill: fillOf(s), stroke: "#2b2b2d", "stroke-width": 2.5, "stroke-linejoin": "round" }, lay);
    for (const d of data.doors.filter((d) => d.lvl === lvl)) el("polygon", { points: ptsAttr(li, d.rect), fill: "#ecebe6" }, lay);
    const gT = el("g", { class: "tiles" }, lay);
    if (!showTiles) gT.style.display = "none";
    for (const t of TILES.filter((t) => t.lvl === lvl)) {
      const [X, Y] = T(li, t.x0, t.y1);
      el("image", { href: `tiles/${t.file}`, x: X, y: Y, width: t.w_m * S, height: t.h_m * S,
        preserveAspectRatio: "none", "pointer-events": "none" }, gT);
      if (t.grid) HI.push({ t, X, Y, g: el("g", {}, gT), have: new Map() });   // куски полной чёткости — при приближении
    }
    for (const s of sp) {
      let name = LABEL[s.name] ?? s.name;
      if (s.name.startsWith("Жилая")) name = s.name.split("|")[0].split(" ").pop();
      if (!name) continue;
      const pl = s.polys.reduce((a, b) => (b.length > a.length ? b : a));
      const [X, Y] = T(li, ...centroid(pl));
      const lines = name.split("\n");
      const gL = el("g", { class: "lblg", "data-x": X, "data-y": Y }, lay);   // при приближении подпись не растёт
      lines.forEach((ln, i) => {
        const tx = el("text", { x: X, y: Y + (i - (lines.length - 1) / 2) * 21 + 7, "text-anchor": "middle", "font-size": 19,
          stroke: "rgba(241,239,234,.85)", "stroke-width": 4, "paint-order": "stroke", class: "lbl",
          fill: s.zone === "stair" ? "#8a8782" : "#5a5852", "font-weight": s.kind === "room" ? "bold" : "normal", "pointer-events": "none" }, gL);
        tx.textContent = ln;
      });
    }
  });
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

// ================================================================ вид: приближение и сдвиг
const FIT = { x: -20, y: 0, w: VW + 40, h: VH + 10 };
let vb = { ...FIT };
const applyVb = () => {
  svg.setAttribute("viewBox", `${vb.x} ${vb.y} ${vb.w} ${vb.h}`);
  const k = Math.min(1, vb.w / FIT.w * 1.4);   // подписи держат экранный размер при приближении
  svg.querySelectorAll("g.lblg").forEach((n) => { const x = +n.dataset.x, y = +n.dataset.y;
    n.setAttribute("transform", k < 1 ? `translate(${x} ${y}) scale(${k}) translate(${-x} ${-y})` : ""); });
  updateHi();
  redraw();
};
const unit = () => { const r = svg.getBoundingClientRect(); return Math.max(vb.w / r.width, vb.h / r.height); }; // единиц на пиксель
function zoomAt(k, cx, cy) {
  const nw = Math.max(VW / (TILES.length ? 60 : 6), Math.min(VW * 1.3, vb.w * k));
  const f = nw / vb.w;
  vb = { x: cx - (cx - vb.x) * f, y: cy - (cy - vb.y) * f, w: nw, h: vb.h * f };
  applyVb();
}
const toSvg = (cx, cy) => { const pt = svg.createSVGPoint(); pt.x = cx; pt.y = cy; return pt.matrixTransform(svg.getScreenCTM().inverse()); };
const toScreen = (x, y) => { const pt = svg.createSVGPoint(); pt.x = x; pt.y = y; return pt.matrixTransform(svg.getScreenCTM()); };
function worldAt(cx, cy) {
  const q = toSvg(cx, cy);
  const li = q.x > OX[1] - GAP / 2 ? 1 : 0;
  return { lvl: LV[li], li, x: (q.x - OX[li]) / S + BOX[li].mx, y: BOX[li].My - (q.y - HEAD) / S };
}
svg.addEventListener("wheel", (e) => { e.preventDefault(); const q = toSvg(e.clientX, e.clientY); zoomAt(e.deltaY > 0 ? 1.15 : 1 / 1.15, q.x, q.y); }, { passive: false });
$("zin").onclick = () => zoomAt(1 / 1.3, vb.x + vb.w / 2, vb.y + vb.h / 2);
$("zout").onclick = () => zoomAt(1.3, vb.x + vb.w / 2, vb.y + vb.h / 2);
$("zfit").onclick = () => { vb = { ...FIT }; applyVb(); };
// плитки и подписи: кнопка ▦ и клавиша T — плитки, L — подписи
const toggleTiles = () => { showTiles = !showTiles; svg.querySelectorAll("g.tiles").forEach((n) => (n.style.display = showTiles ? "" : "none")); $("ztiles")?.classList.toggle("on", showTiles); updateHi(); };
let showLbl = true;
const toggleLbl = () => { showLbl = !showLbl; svg.querySelectorAll("text.lbl").forEach((n) => (n.style.display = showLbl ? "" : "none")); };
if ($("ztiles")) { $("ztiles").onclick = toggleTiles; $("ztiles").classList.toggle("on", showTiles); if (!TILES.length) $("ztiles").style.display = "none"; }
addEventListener("keydown", (e) => { if (e.target.closest?.("input,textarea")) return; if (e.code === "KeyT") toggleTiles(); if (e.code === "KeyL") toggleLbl(); });

// ================================================================ состояние
const landNode = g.nodes.get("land");
function fresh() {
  return { v: 2, t: parseTime("8:44:00"), sel: null,
    toks: { "Адам Коул": { start: parseTime("8:44:00"), pts: [{ lvl: "up", x: landNode.x, y: landNode.y }] } } };
}
let state = (() => { try { const s = JSON.parse(localStorage.getItem(KEY)); return s && s.v === 2 ? s : fresh(); } catch { return fresh(); } })();
const save = () => localStorage.setItem(KEY, JSON.stringify(state));
let plans = new Map();
const replan = () => { plans = new Map(Object.entries(state.toks).map(([w, t]) => [w, planRoute(g, t)])); };

let editWps = [];     // точки «через», поставленные в текущем редактировании выбранной фишки
let hover = null;     // место под мышью (для красного пути)
let playing = false;

function select(who) {
  state.sel = who;
  editWps = [];
  hover = null;
  refresh();
}

// ================================================================ фишки слева
function renderRoster() {
  const box = $("roster");
  box.innerHTML = "";
  for (const p of PEOPLE) {
    const d = document.createElement("div");
    d.className = "chip" + (state.toks[p.who] ? " placed" : "") + (state.sel === p.who ? " sel" : "");
    d.innerHTML = `<div class="disc" style="background:${p.c}">${p.ab}</div><div class="nm">${p.who.replace(" ", "<br>")}</div>`;
    d.addEventListener("pointerdown", (e) => startChipDrag(e, p.who));
    box.appendChild(d);
  }
}

// перетаскивание из списка на план
const ghost = $("ghost");
let chipDrag = null;
function startChipDrag(e, who) {
  e.preventDefault();
  chipDrag = { who, x0: e.clientX, y0: e.clientY, moved: false };
  ghost.style.background = P[who].c;
  ghost.textContent = P[who].ab;
  window.addEventListener("pointermove", chipMove);
  window.addEventListener("pointerup", chipUp, { once: true });
}
function chipMove(e) {
  if (!chipDrag) return;
  if (Math.hypot(e.clientX - chipDrag.x0, e.clientY - chipDrag.y0) > 5) chipDrag.moved = true;
  if (!chipDrag.moved) return;
  ghost.style.display = "flex";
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

// ================================================================ рисование путей и фишек
function drawPoly(parent, pts, attrs) {
  LV.forEach((_, li) => {
    let run = [];
    const flush = () => {
      if (run.length > 1) el("polyline", { points: run.map((q) => T(li, q[0], q[1]).join(",")).join(" "), fill: "none", "stroke-linecap": "round", "stroke-linejoin": "round", ...attrs }, parent);
      run = [];
    };
    for (const q of pts) { if (onLv(li, q[2])) run.push(q); else flush(); }
    flush();
  });
}
function drawLabel(parent, li, x, y, text, color, u, bold, row = 0) {
  const [X, Y] = T(li, x, y);
  const tx = el("text", { x: X + 22 * u, y: Y - 14 * u + row * 18 * u, "font-size": 15 * u, "font-weight": bold ? "bold" : "normal", fill: color,
    stroke: "#f1efea", "stroke-width": 4 * u, "paint-order": "stroke", "pointer-events": "none" }, parent);
  tx.textContent = text;
}

function drawRoutes() {
  const u = unit();
  gRoutes.innerHTML = "";
  const ends = [];
  for (const [who, tok] of Object.entries(state.toks)) {
    const p = plans.get(who);
    if (!p || !p.len) continue;
    const sel = who === state.sel;
    drawPoly(gRoutes, p.poly.pts, { stroke: P[who].c, "stroke-width": (sel ? 6 : 4) * u, opacity: sel ? 0.95 : 0.7 });
    const end = p.poly.pts[p.poly.pts.length - 1];
    const lastLoc = p.locs[p.locs.length - 1];
    LV.forEach((lvl, li) => {
      if (lvl !== lastLoc.lvl) return;
      const [X, Y] = T(li, end[0], end[1]);
      el("circle", { cx: X, cy: Y, r: 6 * u, fill: "#fff", stroke: P[who].c, "stroke-width": 3 * u }, gRoutes);
      const row = ends.filter((q) => q.lvl === lvl && Math.hypot(q.x - end[0], q.y - end[1]) < 4).length;
      ends.push({ lvl, x: end[0], y: end[1] });
      drawLabel(gRoutes, li, end[0], end[1], `${P[who].ab} ${fmt(p.arrive)}`, P[who].c, u, true, row); // AR-A: время прихода
    });
    if (sel) for (const w of tok.pts.slice(1, -1)) {
      const [X, Y] = T(LV.indexOf(w.lvl), w.x, w.y);
      el("circle", { cx: X, cy: Y, r: 5 * u, fill: "#fff", stroke: P[who].c, "stroke-width": 3 * u }, gRoutes);
    }
  }
}

// красный путь за мышью
function drawEdit() {
  gEdit.innerHTML = "";
  const tok = state.toks[state.sel];
  if (!tok || playing) return;
  const u = unit();
  for (const w of editWps) {
    const [X, Y] = T(LV.indexOf(w.lvl), w.x, w.y);
    el("circle", { cx: X, cy: Y, r: 7 * u, fill: "#fff", stroke: EDIT, "stroke-width": 3.5 * u }, gEdit);
  }
  if (!hover) return;
  const p = planRoute(g, { start: tok.start, pts: [tok.pts[0], ...editWps, hover] });
  if (!p || !p.len) return;
  drawPoly(gEdit, p.poly.pts, { stroke: EDIT, "stroke-width": 6 * u, opacity: 0.95 });
  const li = LV.indexOf(hover.lvl);
  const [X, Y] = T(li, hover.x, hover.y);
  el("circle", { cx: X, cy: Y, r: 7 * u, fill: EDIT }, gEdit);
  drawLabel(gEdit, li, hover.x, hover.y, `${p.len.toFixed(1)} м · ${p.duration.toFixed(1)} с → ${fmt(p.arrive)}`, EDIT, u, true);
}

function drawTokens() {
  const u = unit();
  gTok.innerHTML = "";
  const seen = new Map();
  for (const who of Object.keys(state.toks)) {
    const p = plans.get(who);
    if (!p) continue;
    const pos = positionAt(p, state.t);
    const key = `${pos.x.toFixed(1)},${pos.y.toFixed(1)}`;
    const k = seen.get(key) || 0;
    seen.set(key, k + 1);
    const off = k ? [Math.cos(k * 2.1) * 1.6, Math.sin(k * 2.1) * 1.6] : [0, 0];
    const sel = who === state.sel;
    LV.forEach((_, li) => {
      if (!onLv(li, pos.z)) return;
      const [X, Y] = T(li, pos.x + off[0], pos.y + off[1]);
      // пока ведём одну фишку, остальные не мешают щёлкать (полупрозрачные, сквозь них)
      const passive = state.sel && !sel;
      const grp = el("g", passive ? { opacity: 0.55, "pointer-events": "none" } : { "data-who": who, style: "cursor:grab" }, gTok);
      if (sel) el("circle", { cx: X, cy: Y, r: 25 * u, fill: "none", stroke: "#2b2b2d", "stroke-width": 3 * u }, grp);
      el("circle", { cx: X, cy: Y + 2 * u, r: 19 * u, fill: "rgba(0,0,0,.22)" }, grp);
      el("circle", { cx: X, cy: Y, r: 19 * u, fill: P[who].c, stroke: "#fff", "stroke-width": 3 * u }, grp);
      const tx = el("text", { x: X, y: Y + 6 * u, "text-anchor": "middle", "font-size": 16 * u, "font-weight": "bold", fill: "#fff", "pointer-events": "none" }, grp);
      tx.textContent = P[who].ab;
    });
  }
}

// ================================================================ карточка выбранной фишки
const pop = $("pop");
function renderPop() {
  const who = state.sel, tok = state.toks[who];
  if (!tok) { pop.style.display = "none"; return; }
  const p = plans.get(who);
  const route = p && p.len
    ? `${p.len.toFixed(1)} м · ${p.duration.toFixed(1)} с · приход <b>${fmt(p.arrive)}</b>`
    : `ведите мышь — путь красным`;
  pop.innerHTML = `
    <div class="who"><span class="dot" style="background:${P[who].c}"></span>${who}<span class="x" data-del title="убрать с плана">×</span></div>
    <div class="time"><span class="lbl">выходит</span><button class="tb" data-d="-1" title="−1 с (Shift: −10 с)">−</button><b>${fmt(tok.start)}</b><button class="tb" data-d="1" title="+1 с (Shift: +10 с)">+</button>
      <button class="now" data-now title="поставить время ползунка">⟵ ${fmt(state.t)}</button></div>
    <div class="route">${route}${p && p.len ? ' <span class="lnk" data-clear>сбросить</span>' : ""}</div>`;
  pop.querySelectorAll("[data-d]").forEach((b) => (b.onclick = (e) => { tok.start += Number(b.dataset.d) * (e.shiftKey ? 10 : 1); refresh(); }));
  pop.querySelector("[data-now]").onclick = () => { tok.start = Math.round(state.t); refresh(); };
  const clr = pop.querySelector("[data-clear]");
  if (clr) clr.onclick = () => { tok.pts = [tok.pts[0]]; editWps = []; refresh(); };
  pop.querySelector("[data-del]").onclick = () => { delete state.toks[who]; select(null); };
  pop.style.display = "block";
  placePop();
}
function placePop() {
  const who = state.sel, p = plans.get(who);
  if (!p || pop.style.display === "none") return;
  const pos = positionAt(p, state.t);
  const li = onLv(0, pos.z) ? 0 : 1;
  const [X, Y] = T(li, pos.x, pos.y);
  const s = toScreen(X, Y), m = $("map").getBoundingClientRect();
  let left = s.x - m.left + 32, top = s.y - m.top - 26;
  if (left + pop.offsetWidth > m.width - 50) left = s.x - m.left - 34 - pop.offsetWidth;
  top = Math.max(8, Math.min(m.height - pop.offsetHeight - 8, top));
  pop.style.left = left + "px";
  pop.style.top = top + "px";
}

// ================================================================ мышь на карте
let down = null; // {kind: 'tok'|'pan', who, x0, y0, vb0, moved}
let lastClick = { t: 0, x: 0, y: 0 };
svg.addEventListener("pointerdown", (e) => {
  if (e.button === 2) return;
  const grp = e.target.closest("g[data-who]");
  down = { kind: grp ? "tok" : "pan", who: grp && grp.dataset.who, x0: e.clientX, y0: e.clientY, vb0: { ...vb }, moved: false };
  svg.setPointerCapture(e.pointerId);
});
svg.addEventListener("pointermove", (e) => {
  if (down) {
    if (Math.hypot(e.clientX - down.x0, e.clientY - down.y0) > 5) down.moved = true;
    if (!down.moved) return;
    if (down.kind === "pan") {
      const u = unit();
      vb = { ...down.vb0, x: down.vb0.x - (e.clientX - down.x0) * u, y: down.vb0.y - (e.clientY - down.y0) * u };
      applyVb();
    } else {
      const w = worldAt(e.clientX, e.clientY);
      if (locate(g, w.lvl, w.x, w.y)) {
        state.toks[down.who].pts[0] = { lvl: w.lvl, x: w.x, y: w.y };
        if (state.sel !== down.who) { state.sel = down.who; editWps = []; }
        hover = null;
        replan(); drawRoutes(); drawEdit(); frame(); renderRoster();
      }
      svg.style.cursor = overRoster(e) ? "no-drop" : "grabbing";
    }
    return;
  }
  if (state.sel && !playing) {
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
  if (d.kind === "tok") {
    if (d.moved) refresh();
    else select(state.sel === d.who ? null : d.who);
    return;
  }
  if (d.moved) return;
  onMapClick(e);
});
svg.addEventListener("pointerleave", () => { if (!down) { hover = null; drawEdit(); } });
// 11.12: два пальца на телефоне — приближение щипком (сдвиг одним пальцем — как мышью)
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
  pinch = p;
}, true);
const touchEnd = (e) => { touches.delete(e.pointerId); if (touches.size < 2 && pinch) { pinch = null; down = null; } };
svg.addEventListener("pointerup", touchEnd, true); svg.addEventListener("pointercancel", touchEnd, true);
svg.addEventListener("contextmenu", (e) => { e.preventDefault(); if (editWps.length) { editWps.pop(); drawEdit(); } });
// фишку, утащенную с плана на список слева, убираем
window.addEventListener("pointerup", (e) => {
  if (down && down.kind === "tok" && down.moved && overRoster(e)) { delete state.toks[down.who]; down = null; select(null); }
}, true);

function onMapClick(e) {
  const tok = state.toks[state.sel];
  if (!tok) return;
  const w = worldAt(e.clientX, e.clientY);
  if (!locate(g, w.lvl, w.x, w.y)) { select(null); return; }
  const pt = { lvl: w.lvl, x: w.x, y: w.y };
  const now = performance.now();
  const dbl = now - lastClick.t < 350 && Math.hypot(e.clientX - lastClick.x, e.clientY - lastClick.y) < 8;
  lastClick = { t: now, x: e.clientX, y: e.clientY };
  const area = areaAt(g, w.lvl, w.x, w.y);
  const passage = area && (area.kind === "door" || WALK(area) || area.name.startsWith("Общая лестница"));
  if (passage && !dbl) { editWps.push(pt); drawEdit(); return; }       // через эту точку
  if (dbl && editWps.length) editWps.pop();                            // двойной щелчок в коридоре — остановиться тут
  tok.pts = [tok.pts[0], ...editWps, pt];                              // комната — сюда идёт
  editWps = [];
  refresh();
}
document.addEventListener("keydown", (e) => {
  if (e.code === "Space") { e.preventDefault(); setPlaying(!playing); }
  if (e.key === "Escape") { if (editWps.length) { editWps = []; drawEdit(); } else select(null); }
});

// ================================================================ шкала времени
const tl = $("tl");
const TLW = 1200, RULER = 30, ROWH = 18;
let t0 = 0, t1 = 1;
const X = (t) => 14 + ((t - t0) / (t1 - t0)) * (TLW - 60);
const tAt = (cx) => { const pt = tl.createSVGPoint(); pt.x = cx; pt.y = 0; const q = pt.matrixTransform(tl.getScreenCTM().inverse()); return t0 + ((q.x - 14) / (TLW - 60)) * (t1 - t0); };
function tlRange() {
  let a = parseTime("8:43:00"), b = parseTime("8:46:00");
  for (const p of plans.values()) if (p && p.len) { a = Math.min(a, p.start - 15); b = Math.max(b, p.arrive + 15); }
  t0 = Math.floor(a / 30) * 30; t1 = Math.ceil(b / 30) * 30;
}
function drawTimeline(keepRange) {
  if (!keepRange) tlRange();
  const moving = Object.keys(state.toks).filter((w) => plans.get(w) && plans.get(w).len);
  const H = RULER + Math.max(1, moving.length) * ROWH + 8;
  tl.setAttribute("viewBox", `0 0 ${TLW} ${H}`);
  tl.style.height = `${H * (tl.clientWidth / TLW || 1)}px`;
  tl.innerHTML = "";
  el("rect", { x: 0, y: 0, width: TLW, height: H, fill: "#e9e6e0" }, tl);
  el("rect", { x: 14, y: RULER - 4, width: TLW - 60, height: H - RULER, fill: "#f4f2ee", rx: 4 }, tl);
  for (let t = Math.ceil(t0 / 10) * 10; t <= t1; t += 10) {
    const big = t % 60 === 0, mid = t % 30 === 0;
    el("line", { x1: X(t), x2: X(t), y1: big ? 4 : mid ? 10 : 16, y2: RULER - 6, stroke: big ? "#2b2b2d" : "#8a8782", "stroke-width": big ? 2 : 1 }, tl);
    if (mid) { const tx = el("text", { x: X(t) + 3, y: 13, "font-size": 12, fill: "#2b2b2d", "font-weight": big ? "bold" : "normal" }, tl); tx.textContent = fmt(t, !big); }
  }
  moving.forEach((who, r) => {
    const p = plans.get(who);
    const y = RULER + r * ROWH + 4;
    // D3 (11.12): полосу тянут за любое место — сдвигается вся поездка, длина пути та же
    el("rect", { "data-bar": who, x: X(p.start), y: y - 2, width: Math.max(3, X(p.arrive) - X(p.start)), height: 16, fill: "transparent", style: "cursor:grab" }, tl);
    el("rect", { x: X(p.start), y: y + 2, width: Math.max(3, X(p.arrive) - X(p.start)), height: 8, rx: 4, fill: P[who].c, opacity: 0.85, "pointer-events": "none" }, tl);
    const at = el("text", { x: X(p.arrive) + 6, y: y + 10, "font-size": 11, fill: "#2b2b2d" }, tl);
    at.textContent = fmt(p.arrive);
    const flag = el("g", { "data-flag": who, style: "cursor:ew-resize" }, tl);
    el("circle", { cx: X(p.start), cy: y + 6, r: 8, fill: P[who].c, stroke: "#fff", "stroke-width": 2 }, flag);
    const tx = el("text", { x: X(p.start), y: y + 9, "font-size": 8, "font-weight": "bold", "text-anchor": "middle", fill: "#fff", "pointer-events": "none" }, flag);
    tx.textContent = P[who].ab;
  });
  const ph = el("g", { id: "ph", "pointer-events": "none" }, tl);
  el("line", { x1: 0, x2: 0, y1: 0, y2: H, stroke: EDIT, "stroke-width": 2.5 }, ph);
  el("path", { d: "M-7,0 L7,0 L0,9 Z", fill: EDIT }, ph);
  placePlayhead();
}
const placePlayhead = () => { const ph = tl.querySelector("#ph"); if (ph) ph.setAttribute("transform", `translate(${X(state.t)},0)`); };
let tlDrag = null;
tl.addEventListener("pointerdown", (e) => {
  const f = e.target.closest("g[data-flag]");
  const b = e.target.closest("rect[data-bar]");
  if (b) {
    // за какой конец ближе схватились, тот и встаёт ровно на секунду: приход из показаний ставится точно
    const p = plans.get(b.dataset.bar), t = tAt(e.clientX);
    tlDrag = { flag: b.dataset.bar, off: t - p.start, dur: p.arrive - p.start, snapEnd: t > (p.start + p.arrive) / 2 };
  } else tlDrag = f ? { flag: f.dataset.flag } : { scrub: true };
  tl.setPointerCapture(e.pointerId);
  tlMove(e);
});
function tlMove(e) {
  if (!tlDrag) return;
  const raw = Math.max(t0, Math.min(t1, tAt(e.clientX)));
  const t = Math.round(raw);
  if (tlDrag.flag) {
    let st = t;
    if (tlDrag.off !== undefined) {
      const s0 = raw - tlDrag.off;
      st = tlDrag.snapEnd ? Math.round(s0 + tlDrag.dur) - tlDrag.dur : Math.round(s0);
    }
    state.toks[tlDrag.flag].start = st; replan(); drawRoutes(); drawTimeline(true); frame(); renderPop();
  }
  else { state.t = t; frame(); }
}
tl.addEventListener("pointermove", tlMove);
tl.addEventListener("pointerup", () => { const f = tlDrag && tlDrag.flag; tlDrag = null; if (f) refresh(); else { renderPop(); save(); } });

// ================================================================ проигрывание
let last = null;
const speed = () => Number($("speed").querySelector(".on").dataset.v);
$("speed").querySelectorAll("button").forEach((b) => (b.onclick = () => { $("speed").querySelector(".on").classList.remove("on"); b.classList.add("on"); }));
function tick(ts) {
  if (!playing) return;
  if (last != null) state.t += ((ts - last) / 1000) * speed();
  last = ts;
  if (state.t >= t1) { state.t = t1; setPlaying(false); return; }
  frame();
  requestAnimationFrame(tick);
}
function setPlaying(on) {
  playing = on;
  $("play").textContent = on ? "❚❚" : "▶";
  last = null;
  drawEdit();
  $("hint").textContent = on ? "" : hintText();
  if (on) { if (state.t >= t1 - 0.5) state.t = t0; requestAnimationFrame(tick); }
  else { state.t = Math.round(state.t); frame(); renderPop(); save(); }
}
$("play").onclick = () => setPlaying(!playing);

// ================================================================ сборка
function frame() {
  $("clock").textContent = fmt(state.t);
  placePlayhead();
  drawTokens();
  placePop();
}
function hintText() {
  const w = state.sel;
  if (!w) return Object.keys(state.toks).length > 1 ? "Щёлкните по фишке, чтобы вести её путь" : "Перетащите фишки слева на план";
  return `${w}: щелчок по комнате — сюда идёт · по коридору или двери — через неё · двойной щелчок — стоп в коридоре · правая кнопка — убрать точку · Esc — другая фишка`;
}
function redraw() { drawRoutes(); drawEdit(); drawTokens(); placePop(); }
function refresh() {
  replan();
  renderRoster();
  drawRoutes();
  drawEdit();
  drawTimeline();
  frame();
  renderPop();
  $("hint").textContent = playing ? "" : hintText();
  save();
}

drawBase();
applyVb();
refresh();
window.addEventListener("resize", () => { drawTimeline(); redraw(); });
// для проверки кадрами
window.__exp = {
  setTime: (s) => { state.t = parseTime(s); frame(); }, state: () => state, plans: () => plans, select,
  reset: () => { state = fresh(); select(null); },
  screenOf: (lvl, x, y) => { const li = LV.indexOf(lvl), [X, Y] = T(li, x, y), s = toScreen(X, Y); return [s.x, s.y]; },
  nodeScreen: (id) => { const n = g.nodes.get(id); return window.__exp.screenOf(n.lvl, n.x, n.y); },
  spaceScreen: (name) => { const s = data.spaces.find((s) => s.name === name); const c = centroid(s.polys[0]); return window.__exp.screenOf(s.lvl, c[0], c[1]); },
};
