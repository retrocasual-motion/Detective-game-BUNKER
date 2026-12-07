// Интерфейс серого прототипа (F2). Вся арифметика — в core.js.
import { buildGraph, planToken, positionAt, fmt, parseTime, SPEED } from "./core.js";

const WHO = ["Адам Коул", "Эмма Пирс", "Дэн Миллер", "Кейт Уолш", "Лея Моро", "Мика Сато", "Ник Харт", "Габриэль Силва"];
// События записи 50 — строки, как их слышит игрок (пакет v3.5, лист 50). В игре — только открытые материалы.
const EVENTS = [
  { t: "8:44:20", to: "8:44:31", text: "эфир: перебор станций" },
  { t: "8:44:31", text: "«…Лондон…»" },
  { t: "8:44:40", text: "площадка: шаги, стихли" },
  { t: "8:44:46", text: "марш: шаги вниз" },
  { t: "8:44:52", text: "наверху возня, скрежет" },
  { t: "8:45:02", text: "треск, удар у подножия, лязг" },
].map((e) => ({ ...e, s: parseTime(e.t), e: e.to ? parseTime(e.to) : null }));

const S = 20; // единиц viewBox на метр
const KEY = "bunker-exp-proto-v1";
const SVGNS = "http://www.w3.org/2000/svg";
const $ = (id) => document.getElementById(id);
const el = (tag, attrs = {}, parent) => {
  const n = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (parent) parent.appendChild(n);
  return n;
};
const short = (who) => who.slice(0, 2);

const data = await (await fetch("../bunker_graph_v3.json")).json();
const g = buildGraph(data);
const PLACE_IDS = Object.keys(g.places);

// ---------------------------------------------------------------- геометрия листа
// у каждого уровня своя рамка (по его помещениям), оба — в одном масштабе, верх выровнен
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
const zTop = Math.max(...data.nodes.map((n) => n.z));
const T = (li, x, y) => [OX[li] + (x - BOX[li].mx) * S, HEAD + (BOX[li].My - y) * S];
const onLevel = (li, z) => (LV[li] === "up" ? z > 0.3 : z < zTop - 0.3);
const ptsAttr = (li, pl) => pl.map((q) => T(li, q[0], q[1]).join(",")).join(" ");

const svg = $("svg");
svg.setAttribute("viewBox", `0 0 ${VW} ${VH}`);
svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
const gBase = el("g", {}, svg);
const gRoutes = el("g", {}, svg);
const gMarks = el("g", {}, svg);
const gTok = el("g", {}, svg);

function drawBase() {
  const walk = (s) => ["corr", "hall", "fill"].includes(s.kind) || s.name.startsWith("ниша");
  const fillOf = (s) => (s.kind === "void" ? "#d6d3cd" : walk(s) ? "#ecebe6" : s.zone === "stair" ? "#cdcac4" : "#e2dfd8");
  LV.forEach((lvl, li) => {
    const lay = el("g", {}, gBase);
    const t = el("text", { x: OX[li] + 6, y: 32, "font-size": 28, "font-weight": "bold", fill: "#2b2b2d" }, lay);
    t.textContent = lvl === "up" ? "ВЕРХНИЙ УРОВЕНЬ" : "НИЖНИЙ УРОВЕНЬ";
    const sp = data.spaces.filter((s) => s.lvl === lvl);
    // стены прохода: толстый контур, затем заливка без контура — внутренние швы закрываются соседями
    for (const s of sp.filter(walk)) for (const pl of s.polys) el("polygon", { points: ptsAttr(li, pl), fill: "none", stroke: "#2b2b2d", "stroke-width": 5, "stroke-linejoin": "round" }, lay);
    for (const s of sp.filter(walk)) for (const pl of s.polys) el("polygon", { points: ptsAttr(li, pl), fill: fillOf(s), stroke: fillOf(s), "stroke-width": 1 }, lay);
    for (const s of sp.filter((s) => !walk(s))) for (const pl of s.polys) el("polygon", { points: ptsAttr(li, pl), fill: fillOf(s), stroke: "#2b2b2d", "stroke-width": 2.5, "stroke-linejoin": "round" }, lay);
    for (const d of data.doors.filter((d) => d.lvl === lvl)) el("polygon", { points: ptsAttr(li, d.rect), fill: "#ecebe6", stroke: "none" }, lay);
    for (const s of sp) {
      let name = LABEL[s.name] ?? s.name;
      if (s.name.startsWith("Жилая")) name = s.name.split("|")[0].split(" ").pop();
      if (!name) continue;
      const pl = s.polys.reduce((a, b) => (b.length > a.length ? b : a));
      const [cx, cy] = centroid(pl);
      const [X, Y] = T(li, cx, cy);
      const lines = name.split("\n");
      lines.forEach((ln, i) => {
        const tx = el("text", { x: X, y: Y + (i - (lines.length - 1) / 2) * 21 + 7, "text-anchor": "middle", "font-size": 19,
          fill: s.kind === "void" || s.zone === "stair" ? "#8a8782" : "#2b2b2d", "font-weight": s.kind === "room" ? "bold" : "normal", "pointer-events": "none" }, lay);
        tx.textContent = ln;
      });
    }
    // точки, через которые можно перестроить маршрут (двери, коридоры, лестницы)
    for (const n of data.nodes) {
      if (n.lvl !== lvl || !CLICKABLE(n)) continue;
      const [X, Y] = T(li, n.x, n.y);
      el("circle", { cx: X, cy: Y, r: 3.2, fill: "#b9b5ad" }, lay);
    }
    // места для фишек
    for (const id of PLACE_IDS) {
      const n = g.nodes.get(id);
      if (n.lvl !== lvl) continue;
      const [X, Y] = T(li, n.x, n.y);
      el("circle", { cx: X, cy: Y, r: 9, fill: "none", stroke: "#8a8782", "stroke-width": 2, "stroke-dasharray": "3 2" }, lay);
    }
  });
}
const CLICKABLE = (n) => n.id.endsWith("_door") || ["corr", "hall", "stair"].includes(n.kind);
const LABEL = {
  "Восточный служебный коридор": "", "Поворот": "", "Коридор жилого блока": "", "Тоннель к порталу (BP1)": "тоннель к порталу",
  "Узел переходов": "Узел\nпереходов", "Кабинет руководителя": "Кабинет\nруководителя", "Комната анкет": "Комната\nанкет",
  "Хоз. помещение": "Хоз.", "Кабинет координатора": "Кабинет\nкоординатора", "Машинный зал (агрегаты)": "Машинный зал",
  "Холодный склад": "Холодный\nсклад", "Аварийный выход": "Авар.\nвыход", "Общая лестница (верх)": "", "Проём общей лестницы": "общая\nлестница",
  "Общая лестница (низ)": "общая\nлестница", "Площадка": "площадка", "Шахта (подножие)": "подножие", "стык лестницы и F": "",
  "ниша С": "", "ниша Ю": "", "Медкабинет": "Мед-\nкабинет", "Склад мед.": "Склад\nмед.", "Склад": "Склад\nпродуктов",
  "Снаряжение": "Снаряже-\nние", "Душевая": "Душ", "Санузлы": "С/у", "Верхний коридор": "", "Нижний коридор": "", "Западная галерея": "",
};
function centroid(pl) {
  let a = 0, cx = 0, cy = 0;
  for (let i = 0; i < pl.length; i++) {
    const [x0, y0] = pl[i], [x1, y1] = pl[(i + 1) % pl.length];
    const c = x0 * y1 - x1 * y0;
    a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c;
  }
  return Math.abs(a) < 1e-9 ? pl[0] : [cx / (3 * a), cy / (3 * a)];
}

// ---------------------------------------------------------------- состояние
let state = load() || { toks: [], sel: null, t: parseTime("8:44:00") };
let playing = false;
let plans = new Map();
function load() { try { return JSON.parse(localStorage.getItem(KEY)); } catch { return null; } }
function save() { localStorage.setItem(KEY, JSON.stringify(state)); }
function replan() {
  plans = new Map(state.toks.map((t) => [t.id, planToken(g, t)]));
}
function selTok() { return state.toks.find((t) => t.id === state.sel); }

// ---------------------------------------------------------------- список фишек
function renderList() {
  const box = $("list");
  box.innerHTML = "";
  for (const tok of state.toks) {
    const p = plans.get(tok.id);
    const d = document.createElement("div");
    d.className = "tok" + (tok.id === state.sel ? " sel" : "");
    d.onclick = (e) => { if (!["SELECT", "INPUT", "BUTTON", "OPTION"].includes(e.target.tagName)) { state.sel = tok.id; refresh(); } };
    const opts = (cur) => PLACE_IDS.map((id) => `<option value="${id}" ${id === cur ? "selected" : ""}>${g.places[id]}</option>`).join("");
    const whoOpts = WHO.map((w) => `<option ${w === tok.who ? "selected" : ""}>${w}</option>`).join("");
    d.innerHTML = `
      <div class="row"><select data-k="who">${whoOpts}</select><button class="x" title="убрать">×</button></div>
      <div class="row"><label>откуда</label><select data-k="from">${opts(tok.from)}</select></div>
      <div class="row"><label>в</label><input class="t" data-k="start" value="${fmt(tok.start)}"><span class="note" style="color:#8a8782;font-size:12px">выходит</span></div>
      <div class="row"><label>куда</label><select data-k="to">${opts(tok.to)}</select></div>
      <div class="vars"></div>
      <div class="arr"></div>`;
    const vars = d.querySelector(".vars");
    if (p) {
      p.variants.forEach((v, i) => {
        const on = !tok.vias.length && (tok.variant || 0) === i;
        vars.insertAdjacentHTML("beforeend", `<label class="var"><input type="radio" name="v${tok.id}" data-i="${i}" ${on ? "checked" : ""}>${v.name} — ${v.len.toFixed(1)} м · ${(v.len / SPEED).toFixed(1)} с</label>`);
      });
      if (tok.vias.length) {
        vars.insertAdjacentHTML("beforeend", `<label class="var"><input type="radio" checked>через выбранные точки (${tok.vias.length}) — ${p.len.toFixed(1)} м · ${p.duration.toFixed(1)} с <button class="small" data-reset>сбросить</button></label>`);
      }
      d.querySelector(".arr").innerHTML = tok.from === tok.to ? "на месте" : `приход <b>${fmt(p.arrive)}</b>`;
    }
    d.querySelectorAll("select, input.t").forEach((inp) => {
      inp.onchange = () => {
        const k = inp.dataset.k;
        if (k === "start") {
          const v = parseTime(inp.value);
          if (v == null) { inp.classList.add("bad"); return; }
          tok.start = v;
        } else {
          tok[k] = inp.value;
          if (k === "from" || k === "to") { tok.vias = []; tok.variant = 0; }
        }
        state.sel = tok.id;
        refresh();
      };
    });
    d.querySelectorAll("input[data-i]").forEach((r) => (r.onchange = () => { tok.variant = Number(r.dataset.i); tok.vias = []; state.sel = tok.id; refresh(); }));
    const rs = d.querySelector("[data-reset]");
    if (rs) rs.onclick = () => { tok.vias = []; refresh(); };
    d.querySelector(".x").onclick = () => { state.toks = state.toks.filter((t) => t !== tok); if (state.sel === tok.id) state.sel = null; refresh(); };
    box.appendChild(d);
  }
  $("hint").textContent = selTok()
    ? `Фишка «${selTok().who}»: щёлкните по двери или коридору — путь пойдёт через эту точку. Фишку можно перетащить на другое место.`
    : "Добавьте фишку слева или выберите её на плане.";
}

$("add").onclick = () => {
  const used = new Set(state.toks.map((t) => t.who));
  const who = WHO.find((w) => !used.has(w)) || WHO[0];
  const tok = { id: Date.now().toString(36), who, from: "hall_c", to: "land", start: state.t, variant: 0, vias: [] };
  state.toks.push(tok);
  state.sel = tok.id;
  refresh();
};

// ---------------------------------------------------------------- маршруты и фишки на плане
function drawRoutes() {
  gRoutes.innerHTML = "";
  gMarks.innerHTML = "";
  const ends = new Map();
  for (const tok of state.toks) {
    const p = plans.get(tok.id);
    if (!p || p.len === 0) continue;
    const sel = tok.id === state.sel;
    LV.forEach((_, li) => {
      // ломаная по кускам, лежащим на этом уровне
      let run = [];
      const flush = () => {
        if (run.length > 1) el("polyline", { points: run.map((q) => T(li, q[0], q[1]).join(",")).join(" "), fill: "none",
          stroke: sel ? "#1f3b57" : "#9b978f", "stroke-width": sel ? 4 : 2.5, "stroke-dasharray": sel ? "" : "8 6", "stroke-linecap": "round", "stroke-linejoin": "round" }, gRoutes);
        run = [];
      };
      for (const q of p.poly.pts) { if (onLevel(li, q[2])) run.push(q); else flush(); }
      flush();
    });
    if (sel) for (const v of tok.vias) {
      const n = g.nodes.get(v);
      LV.forEach((_, li) => {
        if (!onLevel(li, n.z)) return;
        const [X, Y] = T(li, n.x, n.y);
        el("rect", { x: X - 6, y: Y - 6, width: 12, height: 12, fill: "#fff", stroke: "#1f3b57", "stroke-width": 2.5 }, gMarks);
      });
    }
    // AR-A: время прихода в конце маршрута
    const end = g.nodes.get(tok.to);
    const k = ends.get(tok.to) || 0;
    ends.set(tok.to, k + 1);
    LV.forEach((lvl, li) => {
      if (end.lvl !== lvl) return;
      const [X, Y] = T(li, end.x, end.y);
      const tx = el("text", { x: X + 30, y: Y - 14 + k * 24, "font-size": 21, "font-weight": sel ? "bold" : "normal", fill: "#2b2b2d", stroke: "#f3f1ec", "stroke-width": 4, "paint-order": "stroke" }, gMarks);
      tx.textContent = `${short(tok.who)} ${fmt(p.arrive)}`;
    });
  }
}

function drawTokens() {
  gTok.innerHTML = "";
  const seen = new Map();
  for (const tok of state.toks) {
    const p = plans.get(tok.id);
    if (!p) continue;
    const pos = positionAt(p, state.t);
    const key = `${pos.x.toFixed(1)},${pos.y.toFixed(1)}`;
    const k = seen.get(key) || 0;
    seen.set(key, k + 1);
    const off = k ? [Math.cos(k * 2.1) * 1.5, Math.sin(k * 2.1) * 1.5] : [0, 0];
    const sel = tok.id === state.sel;
    LV.forEach((_, li) => {
      if (!onLevel(li, pos.z)) return;
      const [X, Y] = T(li, pos.x + off[0], pos.y + off[1]);
      const grp = el("g", { "data-id": tok.id, style: "cursor:grab" }, gTok);
      el("circle", { cx: X, cy: Y, r: 17, fill: pos.state === "moving" ? "#2b2b2d" : "#fbfaf7", stroke: sel ? "#1f3b57" : "#2b2b2d", "stroke-width": sel ? 4 : 2 }, grp);
      const tx = el("text", { x: X, y: Y + 6, "text-anchor": "middle", "font-size": 17, "font-weight": "bold", fill: pos.state === "moving" ? "#fbfaf7" : "#2b2b2d", "pointer-events": "none" }, grp);
      tx.textContent = short(tok.who);
    });
  }
}

// ---------------------------------------------------------------- щелчки и перетаскивание по плану
function svgPoint(evt) {
  const pt = svg.createSVGPoint();
  pt.x = evt.clientX; pt.y = evt.clientY;
  const q = pt.matrixTransform(svg.getScreenCTM().inverse());
  const li = q.x > OX[1] - GAP / 2 ? 1 : 0;
  return { li, x: (q.x - OX[li]) / S + BOX[li].mx, y: BOX[li].My - (q.y - HEAD) / S };
}
function nearest(li, x, y, filter, maxD) {
  let best = null, bd = maxD;
  for (const n of data.nodes) {
    if (n.lvl !== LV[li] || !filter(n)) continue;
    const d = Math.hypot(n.x - x, n.y - y);
    if (d < bd) { bd = d; best = n; }
  }
  return best;
}
let drag = null;
svg.addEventListener("pointerdown", (e) => {
  const grp = e.target.closest("g[data-id]");
  if (grp) {
    state.sel = grp.dataset.id;
    drag = { id: grp.dataset.id, moved: false, x0: e.clientX, y0: e.clientY };
    svg.setPointerCapture(e.pointerId);
    refresh();
  }
});
svg.addEventListener("pointermove", (e) => { if (drag && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) > 5) drag.moved = true; });
svg.addEventListener("pointerup", (e) => {
  const p = svgPoint(e);
  if (drag) {
    if (drag.moved) {
      const n = nearest(p.li, p.x, p.y, (n) => PLACE_IDS.includes(n.id), 4);
      const tok = state.toks.find((t) => t.id === drag.id);
      if (n && tok) { tok.from = n.id; tok.vias = []; tok.variant = 0; refresh(); }
    }
    drag = null;
    return;
  }
  const tok = selTok();
  if (!tok) return;
  const n = nearest(p.li, p.x, p.y, CLICKABLE, 1.5);
  if (!n) return;
  if (tok.vias.includes(n.id)) tok.vias = tok.vias.filter((v) => v !== n.id);
  else tok.vias.push(n.id);
  refresh();
});

// ---------------------------------------------------------------- шкала времени
const tl = $("tl");
const TLW = 1400, ROWH = 20, TOP = 80;
let t0 = 0, t1 = 1;
function tlRange() {
  let a = parseTime("8:43:00"), b = parseTime("8:45:30");
  for (const tok of state.toks) {
    const p = plans.get(tok.id);
    if (!p) continue;
    a = Math.min(a, p.start - 10);
    b = Math.max(b, p.arrive + 10);
  }
  t0 = Math.floor(a / 10) * 10; t1 = Math.ceil(b / 10) * 10;
}
const X = (t) => 60 + ((t - t0) / (t1 - t0)) * (TLW - 80);
function drawTimeline() {
  tlRange();
  const rows = state.toks.length;
  const H = TOP + rows * ROWH + 22;
  tl.setAttribute("viewBox", `0 0 ${TLW} ${H}`);
  tl.style.height = `${Math.min(240, H * (tl.clientWidth / TLW || 1))}px`;
  tl.innerHTML = "";
  el("rect", { x: 0, y: 0, width: TLW, height: H, fill: "#f3f1ec" }, tl);
  const step = t1 - t0 > 400 ? 60 : t1 - t0 > 180 ? 30 : 10;
  for (let t = Math.ceil(t0 / step) * step; t <= t1; t += step) {
    el("line", { x1: X(t), x2: X(t), y1: TOP - 14, y2: H - 14, stroke: "#dcd8d0" }, tl);
    const tx = el("text", { x: X(t), y: H - 2, "font-size": 12, "text-anchor": "middle", fill: "#8a8782" }, tl);
    if (t % 60 === 0 || step < 60) tx.textContent = fmt(t, t % 60 !== 0);
  }
  // подписи событий — по строкам, чтобы не наползали
  const rowEnd = [];
  EVENTS.forEach((ev) => {
    const label = `${ev.t} ${ev.text}`;
    const w = label.length * 7.4;
    let r = rowEnd.findIndex((e) => e < X(ev.s) - 6);
    if (r < 0) { r = rowEnd.length; rowEnd.push(0); }
    rowEnd[r] = X(ev.s) + w;
    const y = 14 + r * 16;
    if (ev.e) el("rect", { x: X(ev.s), y: TOP - 10, width: X(ev.e) - X(ev.s), height: 6, fill: "#bdb8ae" }, tl);
    el("line", { x1: X(ev.s), x2: X(ev.s), y1: y + 3, y2: H - 14, stroke: ev.e ? "#bdb8ae" : "#6f6b64", "stroke-width": 1.5 }, tl);
    const tx = el("text", { x: X(ev.s) + 3, y, "font-size": 13, fill: "#2b2b2d" }, tl);
    tx.textContent = label;
  });
  state.toks.forEach((tok, r) => {
    const p = plans.get(tok.id);
    if (!p) return;
    const y = TOP + r * ROWH;
    const sel = tok.id === state.sel;
    const lab = el("text", { x: 4, y: y + 12, "font-size": 14, "font-weight": sel ? "bold" : "normal", fill: "#2b2b2d" }, tl);
    lab.textContent = short(tok.who);
    el("rect", { x: X(p.start), y: y + 2, width: Math.max(2, X(p.arrive) - X(p.start)), height: 12, fill: sel ? "#1f3b57" : "#8f8b83", rx: 2 }, tl);
    const at = el("text", { x: X(p.arrive) + 4, y: y + 12, "font-size": 13, fill: "#2b2b2d" }, tl);
    at.textContent = fmt(p.arrive);
  });
  el("line", { id: "ph", x1: X(state.t), x2: X(state.t), y1: 0, y2: H, stroke: "#1f3b57", "stroke-width": 2.5 }, tl);
}
function scrub(e) {
  const pt = tl.createSVGPoint();
  pt.x = e.clientX; pt.y = e.clientY;
  const q = pt.matrixTransform(tl.getScreenCTM().inverse());
  state.t = Math.round(t0 + ((q.x - 60) / (TLW - 80)) * (t1 - t0));
  state.t = Math.max(t0, Math.min(t1, state.t));
  frame();
}
let scrubbing = false;
tl.addEventListener("pointerdown", (e) => { scrubbing = true; tl.setPointerCapture(e.pointerId); scrub(e); });
tl.addEventListener("pointermove", (e) => scrubbing && scrub(e));
tl.addEventListener("pointerup", () => { scrubbing = false; save(); });

// ---------------------------------------------------------------- проигрывание
let last = null;
function tick(ts) {
  if (!playing) return;
  if (last != null) state.t += ((ts - last) / 1000) * Number($("speed").value);
  last = ts;
  if (state.t >= t1) { state.t = t1; setPlaying(false); }
  frame();
  requestAnimationFrame(tick);
}
function setPlaying(on) {
  playing = on;
  $("play").textContent = on ? "❚❚" : "▶";
  last = null;
  if (on) {
    if (state.t >= t1) state.t = t0;
    requestAnimationFrame(tick);
  } else save();
}
$("play").onclick = () => setPlaying(!playing);
document.addEventListener("keydown", (e) => {
  if (e.code === "Space" && !["INPUT", "SELECT"].includes(e.target.tagName)) { e.preventDefault(); setPlaying(!playing); }
});

function frame() {
  $("clock").textContent = fmt(state.t);
  const ph = tl.querySelector("#ph");
  if (ph) { ph.setAttribute("x1", X(state.t)); ph.setAttribute("x2", X(state.t)); }
  drawTokens();
}
function refresh() {
  replan();
  renderList();
  drawRoutes();
  drawTimeline();
  frame();
  save();
}

drawBase();
refresh();
window.addEventListener("resize", drawTimeline);
// для проверки кадрами (F2): window.__exp.setTime("8:44:46")
window.__exp = {
  setTime: (s) => { state.t = parseTime(s); frame(); }, state: () => state, plans: () => plans,
  select: (id) => { state.sel = id; refresh(); },
  screenOf: (id) => {
    const n = g.nodes.get(id), li = n.lvl === "up" ? 0 : 1, [x, y] = T(li, n.x, n.y);
    const pt = svg.createSVGPoint(); pt.x = x; pt.y = y;
    const q = pt.matrixTransform(svg.getScreenCTM()); return [q.x, q.y];
  },
};
