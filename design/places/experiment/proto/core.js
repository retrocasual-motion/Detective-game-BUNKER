// Карта «следственный эксперимент» (EX-B), логика без интерфейса.
// Чистые функции: VS Code подключает этот файл как есть (F3). Данные — bunker_graph_v3.json (F0).
// Время — секунды от полуночи. Скорость 3 м/с (правило A-237). Вывода за игрока модуль не делает:
// он считает путь, длину, время прихода и положение фишки, но не сравнивает их с событиями.

export const SPEED = 3;
const STAIR_NODES = ["st_foot", "st_top", "march_bot", "march_top"];
// RT-A: готовые варианты, как в experiment_graph.py → alternatives()
const VARIANTS = [
  { name: "через общую лестницу", ban: ["march_bot", "march_top"] },
  { name: "через восточную лестницу", ban: ["st_foot", "st_top"] },
];

export function buildGraph(data) {
  const nodes = new Map(data.nodes.map((n) => [n.id, n]));
  const adj = new Map();
  for (const e of data.edges) {
    if (!adj.has(e.a)) adj.set(e.a, []);
    if (!adj.has(e.b)) adj.set(e.b, []);
    adj.get(e.a).push({ to: e.b, len: e.len, edge: e, rev: false });
    adj.get(e.b).push({ to: e.a, len: e.len, edge: e, rev: true });
  }
  const zTop = Math.max(...data.nodes.map((n) => n.z));
  for (const e of data.edges) e.cum = edgeCum(e);
  return { nodes, adj, places: data.places, edges: data.edges, spaces: data.spaces, doors: data.doors, zTop };
}

// ---------------------------------------------------------------- точки в любом месте (F2, вторая версия)
// Фишку можно поставить и вести в любую точку комнаты или коридора: точка «прицепляется» к ближайшей оси пути
// в том же помещении коротким прямым отрезком, ось в этом месте разрезается.

export const onLevel = (g, lvl, z) => (lvl === "up" ? z > 0.3 : z < g.zTop - 0.3);

function edgeCum(e) {
  const c = [0];
  for (let i = 1; i < e.pts.length; i++) {
    const [a, b] = [e.pts[i - 1], e.pts[i]];
    c.push(c[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]));
  }
  const k = c[c.length - 1] > 0 ? e.len / c[c.length - 1] : 1;
  return c.map((v) => v * k);
}

function pip(x, y, poly) {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
}

// Помещение (или проём двери) под точкой на уровне lvl.
export function areaAt(g, lvl, x, y) {
  for (const d of g.doors) if (d.lvl === lvl && pip(x, y, d.rect)) return { name: d.name, kind: "door", polys: [d.rect] };
  for (const s of g.spaces) if (s.lvl === lvl && s.polys.some((p) => pip(x, y, p))) return s;
  return null;
}

function projectEdge(g, e, lvl, x, y) {
  let best = null;
  for (let i = 1; i < e.pts.length; i++) {
    const [a, b] = [e.pts[i - 1], e.pts[i]];
    // только отрезки, целиком лежащие на этом уровне: точка не цепляется к середине марша
    const flat = (z) => (lvl === "up" ? z > g.zTop - 0.3 : z < 0.3);
    if (!flat(a[2]) || !flat(b[2])) continue;
    const dx = b[0] - a[0], dy = b[1] - a[1];
    const L2 = dx * dx + dy * dy;
    const t = L2 > 0 ? Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / L2)) : 0;
    const q = [a[0] + dx * t, a[1] + dy * t, a[2] + (b[2] - a[2]) * t];
    const d = Math.hypot(q[0] - x, q[1] - y);
    if (!best || d < best.d) best = { d, q, s: e.cum[i - 1] + (e.cum[i] - e.cum[i - 1]) * t };
  }
  return best;
}

// Точка на плане → место на сети путей; null, если точка вне помещений или в помещении без пути.
export function locate(g, lvl, x, y) {
  const area = areaAt(g, lvl, x, y);
  if (!area) return null;
  const inArea = (px, py) => area.polys.some((p) => pip(px, py, p));
  let best = null;
  for (const e of g.edges) {
    const pr = projectEdge(g, e, lvl, x, y);
    if (!pr) continue;
    const mid = [(pr.q[0] + x) / 2, (pr.q[1] + y) / 2];
    if (pr.d > 0.05 && !(inArea(pr.q[0], pr.q[1]) && inArea(mid[0], mid[1]))) continue;
    if (!best || pr.d < best.d) best = { ...pr, e };
  }
  if (!best) return null;
  return { lvl, x, y, z: best.q[2], e: best.e, s: best.s, q: best.q, area: area.name };
}

function subPts(e, s0, s1) {
  const at = (s) => {
    let i = 1;
    while (i < e.cum.length - 1 && e.cum[i] < s) i++;
    const t = (s - e.cum[i - 1]) / (e.cum[i] - e.cum[i - 1] || 1);
    const [a, b] = [e.pts[i - 1], e.pts[i]];
    return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  };
  const out = [at(s0)];
  for (let i = 0; i < e.pts.length; i++) if (e.cum[i] > s0 + 1e-6 && e.cum[i] < s1 - 1e-6) out.push(e.pts[i]);
  out.push(at(s1));
  return out;
}

// Путь через точки (старт, промежуточные, конец) в любом месте → {len, nodes, legs}
export function routeThrough(g, locs) {
  const nodes = new Map(g.nodes);
  const adj = new Map(g.adj);
  const own = new Set();
  const add = (a, b, len, pts) => {
    const e = { a, b, len, pts };
    for (const [u, v, rev] of [[a, b, false], [b, a, true]]) {
      if (!own.has(u)) { adj.set(u, [...(adj.get(u) || [])]); own.add(u); }
      adj.get(u).push({ to: v, len, edge: e, rev });
    }
  };
  const byEdge = new Map();
  locs.forEach((L, i) => {
    nodes.set(`~p${i}`, { id: `~p${i}`, x: L.x, y: L.y, z: L.z, lvl: L.lvl });
    nodes.set(`~v${i}`, { id: `~v${i}`, x: L.q[0], y: L.q[1], z: L.q[2], lvl: L.lvl });
    if (!byEdge.has(L.e)) byEdge.set(L.e, []);
    byEdge.get(L.e).push({ i, s: L.s });
  });
  for (const [e, list] of byEdge) {
    list.sort((p, q) => p.s - q.s);
    let prev = e.a, ps = 0;
    for (const it of list) {
      add(prev, `~v${it.i}`, it.s - ps, subPts(e, ps, it.s));
      prev = `~v${it.i}`; ps = it.s;
    }
    add(prev, e.b, e.len - ps, subPts(e, ps, e.len));
  }
  locs.forEach((L, i) => add(`~p${i}`, `~v${i}`, Math.hypot(L.x - L.q[0], L.y - L.q[1]), [[L.x, L.y, L.q[2]], L.q]));
  const G = { ...g, nodes, adj };
  const legs = [], ids = [`~p0`];
  let len = 0;
  for (let i = 0; i + 1 < locs.length; i++) {
    const p = shortestPathRaw(G, `~p${i}`, `~p${i + 1}`);
    if (!p) return null;
    legs.push(...p.legs); ids.push(...p.nodes.slice(1)); len += p.dist;
  }
  return { len: round1(len), nodes: ids, legs };
}

// Фишка второй версии: {who, start (с), pts: [{lvl, x, y}, …]} — первая точка старт, последняя — куда.
export function planRoute(g, tok) {
  const locs = tok.pts.map((p) => locate(g, p.lvl, p.x, p.y)).filter(Boolean);
  if (!locs.length) return null;
  if (locs.length === 1) {
    const L = locs[0];
    return { path: null, poly: { pts: [[L.x, L.y, L.z]], cum: [0], len: 0 }, len: 0, duration: 0, start: tok.start, arrive: tok.start, locs };
  }
  const path = routeThrough(g, locs);
  if (!path) return null;
  const poly = polyline(path);
  return { path, poly, len: path.len, duration: path.len / SPEED, start: tok.start, arrive: tok.start + path.len / SPEED, locs };
}

// Дейкстра; ban — узлы, через которые идти нельзя. → {len, nodes, legs} или null
export function shortestPath(g, a, b, ban = []) {
  const p = shortestPathRaw(g, a, b, ban);
  return p && { len: round1(p.dist), nodes: p.nodes, legs: p.legs };
}

function shortestPathRaw(g, a, b, ban = []) {
  const banned = new Set(ban.filter((x) => x !== a && x !== b));
  const dist = new Map([[a, 0]]);
  const prev = new Map();
  const done = new Set();
  const open = [[0, a]];
  while (open.length) {
    open.sort((p, q) => p[0] - q[0]);
    const [d, u] = open.shift();
    if (done.has(u)) continue;
    done.add(u);
    if (u === b) break;
    for (const st of g.adj.get(u) || []) {
      if (banned.has(st.to) || done.has(st.to)) continue;
      const nd = d + st.len;
      if (nd < (dist.has(st.to) ? dist.get(st.to) : Infinity) - 1e-9) {
        dist.set(st.to, nd);
        prev.set(st.to, { from: u, step: st });
        open.push([nd, st.to]);
      }
    }
  }
  if (!dist.has(b)) return null;
  const legs = [];
  const ids = [b];
  for (let v = b; v !== a; ) {
    const p = prev.get(v);
    legs.unshift(p.step);
    ids.unshift(p.from);
    v = p.from;
  }
  return { dist: dist.get(b), nodes: ids, legs };
}

function samePath(p, q) {
  return p.nodes.length === q.nodes.length && p.nodes.every((v, i) => v === q.nodes[i]);
}

// Готовые варианты маршрута между двумя точками (RT-A).
export function routeVariants(g, a, b) {
  const out = [];
  for (const v of VARIANTS) {
    const p = shortestPath(g, a, b, v.ban);
    if (!p || out.some((o) => samePath(o.path, p))) continue;
    const usesStair = p.nodes.some((n) => STAIR_NODES.includes(n));
    out.push({ name: usesStair ? v.name : "по своему уровню", len: p.len, path: p });
  }
  return out;
}

// Маршрут через точки, выбранные игроком щелчком (по порядку).
export function routeVia(g, a, vias, b) {
  const stops = [a, ...vias, b];
  const legs = [];
  const ids = [a];
  let len = 0;
  for (let i = 0; i + 1 < stops.length; i++) {
    if (stops[i] === stops[i + 1]) continue;
    const p = shortestPath(g, stops[i], stops[i + 1]);
    if (!p) return null;
    legs.push(...p.legs);
    ids.push(...p.nodes.slice(1));
    len += p.len;
  }
  return { len: round1(len), nodes: ids, legs };
}

// Ломаная пути в метрах: точки [x, y, z] и накопленная длина.
export function polyline(path) {
  const pts = [];
  for (const st of path.legs) {
    const seg = st.rev ? [...st.edge.pts].reverse() : st.edge.pts;
    for (const q of seg) {
      const last = pts[pts.length - 1];
      if (!last || Math.hypot(q[0] - last[0], q[1] - last[1], q[2] - last[2]) > 1e-6) pts.push(q);
    }
  }
  const cum = [0];
  for (let i = 1; i < pts.length; i++) {
    const [a, b] = [pts[i - 1], pts[i]];
    cum.push(cum[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]));
  }
  // рёбра графа хранят длину по канону; ломаная может отличаться на сантиметры — тянем к ней
  const k = cum.length > 1 && cum[cum.length - 1] > 0 ? path.len / cum[cum.length - 1] : 1;
  return { pts, cum: cum.map((c) => c * k), len: path.len };
}

export function pointAt(poly, s) {
  const { pts, cum } = poly;
  if (pts.length === 0) return null;
  if (s <= 0 || pts.length === 1) return { x: pts[0][0], y: pts[0][1], z: pts[0][2] };
  if (s >= cum[cum.length - 1]) {
    const q = pts[pts.length - 1];
    return { x: q[0], y: q[1], z: q[2] };
  }
  let i = 1;
  while (cum[i] < s) i++;
  const t = (s - cum[i - 1]) / (cum[i] - cum[i - 1] || 1);
  const [a, b] = [pts[i - 1], pts[i]];
  return { x: a[0] + (b[0] - a[0]) * t, y: a[1] + (b[1] - a[1]) * t, z: a[2] + (b[2] - a[2]) * t };
}

// Фишка: {id, who, from, to, start (с), variant (индекс готового варианта), vias: [id узлов]}
// → {variants, path, poly, len, duration, start, arrive}
export function planToken(g, tok) {
  const variants = tok.from === tok.to ? [] : routeVariants(g, tok.from, tok.to);
  let path;
  let label;
  if (tok.vias && tok.vias.length) {
    path = routeVia(g, tok.from, tok.vias, tok.to);
    label = "через выбранные точки";
  } else if (variants.length) {
    const v = variants[Math.min(tok.variant || 0, variants.length - 1)];
    path = v.path;
    label = v.name;
  } else {
    path = { len: 0, nodes: [tok.from], legs: [] };
    label = "на месте";
  }
  if (!path) return null;
  const poly = path.legs.length ? polyline(path) : { pts: [[g.nodes.get(tok.from).x, g.nodes.get(tok.from).y, g.nodes.get(tok.from).z]], cum: [0], len: 0 };
  const duration = path.len / SPEED;
  return { variants, label, path, poly, len: path.len, duration, start: tok.start, arrive: tok.start + duration };
}

// Положение фишки в момент t: до старта — на месте старта, после прихода — на месте прихода.
export function positionAt(plan, t) {
  const s = Math.max(0, Math.min(plan.len, (t - plan.start) * SPEED));
  const state = t < plan.start ? "before" : t >= plan.arrive ? "arrived" : "moving";
  return { ...pointAt(plan.poly, s), s, state };
}

export function fmt(sec, withSec = true) {
  const r = Math.round(sec);
  const h = Math.floor(r / 3600);
  const m = Math.floor((r % 3600) / 60);
  const s = r % 60;
  const p = (n) => String(n).padStart(2, "0");
  return withSec ? `${h}:${p(m)}:${p(s)}` : `${h}:${p(m)}`;
}

export function parseTime(str) {
  const m = String(str).trim().match(/^(\d{1,2})[:.](\d{2})(?:[:.](\d{2}))?$/);
  if (!m) return null;
  const [h, mi, s] = [Number(m[1]), Number(m[2]), Number(m[3] || 0)];
  if (mi > 59 || s > 59 || h > 23) return null;
  return h * 3600 + mi * 60 + s;
}

function round1(x) {
  return Math.round(x * 10) / 10;
}

// ---------------------------------------------------------------- несколько остановок (11.12, автор)
// Фишка: {start, pts: [{lvl,x,y, stop?, dep?}, …]}. Точка со stop:true (и последняя) — остановка: человек туда
// приходит и стоит до своего времени выхода dep; остальные промежуточные — «через». Каждый участок между
// остановками — отдельный ход: свой выход, свой приход. dep раньше прихода не бывает — выход тогда сразу по приходу
// (на целой секунде).
export function planTrip(g, tok) {
  const pts = tok.pts || [];
  if (!pts.length) return null;
  const cuts = [0];
  // 12.12: участок до каждой точки (риска на шкале у каждой); в точке «через» — без остановки, в остановке — выход на целой секунде
  for (let i = 1; i < pts.length; i++) cuts.push(i);
  const segs = [];
  let dep = tok.start;
  for (let k = 0; k + 1 < cuts.length; k++) {
    const a = cuts[k], b = cuts[k + 1];
    const p = planRoute(g, { start: dep, pts: pts.slice(a, b + 1) });
    if (!p) return null;
    segs.push({ ...p, from: a, to: b, dep, pass: a > 0 && !(pts[a].stop || pts[a].dep != null) });
    const stopHere = pts[b].stop || pts[b].dep != null;
    const arr = stopHere ? Math.ceil(p.arrive - 1e-9) : p.arrive;
    dep = b < pts.length - 1 ? Math.max(pts[b].dep ?? arr, arr) : null;
  }
  if (!segs.length) {
    const p = planRoute(g, { start: tok.start, pts: [pts[0]] });
    return p && { ...p, segs: [], stops: [] };
  }
  const len = Math.round(segs.reduce((s, q) => s + q.len, 0) * 10) / 10;
  const S = segs[0], E = segs[segs.length - 1];
  return { segs, len, start: S.start, arrive: E.arrive, duration: segs.reduce((s, q) => s + q.duration, 0),
           poly: S.poly, locs: S.locs };
}

// Положение в момент t по участкам: до выхода — на старте, между участками — стоит на остановке.
export function tripAt(trip, t) {
  const segs = trip.segs && trip.segs.length ? trip.segs : [trip];
  for (let i = 0; i < segs.length; i++) {
    const q = segs[i];
    if (t < q.start) return { ...positionAt(q, q.start), state: i ? "stop" : "before", seg: i };
    if (t < q.arrive) return { ...positionAt(q, t), seg: i };
  }
  const q = segs[segs.length - 1];
  return { ...positionAt(q, t), state: "arrived", seg: segs.length - 1 };
}
