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
  return { nodes, adj, places: data.places, edges: data.edges };
}

// Дейкстра; ban — узлы, через которые идти нельзя. → {len, nodes, legs} или null
export function shortestPath(g, a, b, ban = []) {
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
  return { len: round1(dist.get(b)), nodes: ids, legs };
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
