// Вид самой карты (этап дизайна, шаг 2): один рисовальщик для плоского плана, «2D + 3D» с низкими стенами,
// аксонометрии и ярусов стопкой. Проекция задаётся функцией; подписи вписываются в комнату на экране,
// а если не влезают — выносятся наружу с тонкой выноской.
import { pointAt } from "../proto/core.js";
import { el, PEOPLE } from "./mapdraw.js";

const SHORT = {
  "Радиопост": ["Радиопост"], "Узел связи": ["Узел связи"], "Машинный зал (агрегаты)": ["Машинный зал", "Машинный\nзал"],
  "Холодный склад": ["Холодный склад", "Холодный\nсклад"], "Кладовая": ["Кладовая"], "Техническая": ["Техническая", "Техни-\nческая"],
  "Кухня": ["Кухня"], "Склад": ["Склад"], "Снаряжение": ["Снаряжение", "Снаря-\nжение"],
  "Кабинет руководителя": ["Руководитель", "Руково-\nдитель"], "Комната анкет": ["Анкеты"], "Кабинет координатора": ["Координатор", "Коорди-\nнатор"],
  "Медкабинет": ["Медкабинет", "Мед-\nкабинет"], "Склад мед.": ["Склад мед.", "Склад\nмед."], "Общая зона": ["Общая зона", "Общая\nзона"],
  "Шлюз": ["Шлюз"], "Душевая": ["Душ"], "Санузлы": ["С/у"], "Хоз. помещение": ["Хоз."], "Аварийный выход": ["Авар. выход", "Авар.\nвыход"],
  "Жилая 1": ["1"], "Жилая 2": ["2"], "Жилая 3": ["3"], "Жилая 4": ["4"], "Жилая 5": ["5"], "Жилая 6": ["6"],
};
const WALK = (s) => ["corr", "hall", "fill"].includes(s.kind) || s.name.startsWith("ниша");
const STAIRS = new Set(["Площадка", "Шахта (подножие)", "Общая лестница (верх)", "Общая лестница (низ)", "Проём общей лестницы"]);

// ---------------------------------------------------------------- геометрия на экране
function inside(p, poly) {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > p[1]) !== (yj > p[1]) && p[0] < ((xj - xi) * (p[1] - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
}
function segDist(p, a, b) {
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1)));
  return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
}
const edgeDist = (p, poly) => Math.min(...poly.map((a, i) => segDist(p, a, poly[(i + 1) % poly.length])));
// точка, дальше всего от стен (грубый перебор + уточнение)
function pole(poly) {
  const xs = poly.map((p) => p[0]), ys = poly.map((p) => p[1]);
  let best = null, bd = -1;
  let [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  for (let pass = 0; pass < 3; pass++) {
    const n = 24;
    for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) {
      const p = [x0 + ((x1 - x0) * i) / n, y0 + ((y1 - y0) * j) / n];
      if (!inside(p, poly)) continue;
      const d = edgeDist(p, poly);
      if (d > bd) { bd = d; best = p; }
    }
    if (!best) return null;
    const w = (x1 - x0) / 6, h = (y1 - y0) / 6;
    [x0, x1, y0, y1] = [best[0] - w, best[0] + w, best[1] - h, best[1] + h];
  }
  return best;
}
// помещается ли прямоугольник (центр c, размеры w×h) внутрь многоугольника
function boxFits(c, w, h, poly, margin) {
  const pts = [];
  for (let i = 0; i <= 4; i++) for (const sy of [-1, 1]) pts.push([c[0] - w / 2 + (w * i) / 4, c[1] + (sy * h) / 2]);
  for (const sx of [-1, 1]) pts.push([c[0] + (sx * w) / 2, c[1]]);
  return pts.every((p) => inside(p, poly) && edgeDist(p, poly) >= margin);
}
const hull = (pts) => {
  const p = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (const q of p.reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  return lo.slice(0, -1).concat(up.slice(0, -1));
};
const shade = (hex, k) => {
  const n = parseInt(hex.slice(1), 16);
  const c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.max(0, Math.min(255, Math.round(v * k))));
  return `rgb(${c.join(",")})`;
};

// ---------------------------------------------------------------- проекции
// rot — поворот плана (град), sq — сжатие по глубине, kz — высота на экране на метр, S — масштаб
export function projector({ rot = 0, sq = 1, kz = 0, S = 20 }) {
  const a = (rot * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a);
  return (x, y, z = 0) => [(x * ca - y * sa) * S, -(x * sa + y * ca) * S * sq - z * S * kz];
}

// th: стиль; lay: { proj, off(li или zFrac) → [dx,dy], wallH, stacked }
export function drawMap(svg, data, th, lay, box) {
  const LV = ["up", "low"];
  const proj = lay.proj;
  // смещение уровня: для рядом — по индексу, для стопки — по высоте точки
  const offOf = (li) => lay.off[li];
  const P = (li, x, y, z = 0) => { const q = proj(x, y, z); const o = offOf(li); return [q[0] + o[0], q[1] + o[1]]; };
  const H = lay.wallH ?? 0;

  // проход 1: рамка всего рисунка
  const all = [];
  LV.forEach((lvl, li) => data.spaces.filter((s) => s.lvl === lvl).forEach((s) => s.polys.forEach((pl) => pl.forEach((q) => {
    all.push(P(li, q[0], q[1], 0)); if (H) all.push(P(li, q[0], q[1], H));
  }))));
  // приближение: рамка — заданный участок уровня (как колесом в игре), подписи раскладываются заново под него
  const fpts = lay.focus ? [P(lay.focus.li, lay.focus.x0, lay.focus.y0), P(lay.focus.li, lay.focus.x1, lay.focus.y1)] : all;
  const [mx, Mx, my, My] = [Math.min(...fpts.map((p) => p[0])), Math.max(...fpts.map((p) => p[0])), Math.min(...fpts.map((p) => p[1])), Math.max(...fpts.map((p) => p[1]))];
  // поля в пикселях экрана: сверху место под заголовки уровней, по краям — под выноски
  const headPx = lay.focus ? 0 : lay.headPx ?? 46, padPx = lay.focus ? 0 : lay.padPx ?? 22;
  const k = Math.min((box.w - 2 * padPx) / (Mx - mx), (box.h - headPx - 2 * padPx) / (My - my)); // пикселей на единицу
  const vw = box.w / k, vh = box.h / k;
  const vx = (mx + Mx) / 2 - vw / 2, vy = my - (headPx + padPx) / k - ((box.h - headPx - 2 * padPx) / k - (My - my)) / 2;
  svg.setAttribute("viewBox", `${vx} ${vy} ${vw} ${vh}`);
  const bounds = [vx, vx + vw, vy, vy + vh];
  const px = (v) => v / k;
  const defs = el("defs", {}, svg);
  const root = el("g", {}, svg);
  const ctx = { P, LV, k, px, root, defs, lay, th, bounds };
  if (th.underlay) th.underlay(ctx);

  LV.forEach((lvl, li) => {
    const g = el("g", {}, root);
    const sp = data.spaces.filter((s) => s.lvl === lvl);
    const fillOf = (s) => (STAIRS.has(s.name) || s.zone === "stair" ? th.stair : WALK(s) ? th.walk : th.zone[s.zone] ?? th.walk);
    const poly2 = (pl, z = 0) => pl.map((q) => P(li, q[0], q[1], z));
    const pts = (arr) => arr.map((p) => p.join(",")).join(" ");
    // тень всего уровня на бумаге (лёгкая) — только в объёме
    if (H && th.levelShadow) for (const s of sp) for (const pl of s.polys)
      el("polygon", { points: pts(poly2(pl).map((p) => [p[0] + px(5), p[1] + px(7)])), fill: th.levelShadow }, g);
    if (th.mode === "outline") { outline(g, li, lvl, sp, poly2, pts); drawHead(g, li, lvl, sp); ctx[`g${li}`] = g; return; }
    if (th.mode === "none") { drawHead(g, li, lvl, sp); ctx[`g${li}`] = g; return; }
    // полы: коридоры с обводкой-стеной снаружи, затем комнаты
    for (const s of sp.filter(WALK)) for (const pl of s.polys)
      el("polygon", { points: pts(poly2(pl)), fill: "none", stroke: th.wall, "stroke-width": px(th.wallW * 2), "stroke-linejoin": "round" }, g);
    for (const s of sp.filter(WALK)) for (const pl of s.polys)
      el("polygon", { points: pts(poly2(pl)), fill: fillOf(s), stroke: fillOf(s), "stroke-width": px(1) }, g);
    for (const s of sp.filter((s) => !WALK(s))) for (const pl of s.polys)
      el("polygon", { points: pts(poly2(pl)), fill: fillOf(s), stroke: H ? "none" : th.wall, "stroke-width": px(th.wallW), "stroke-linejoin": "round" }, g);
    // лестницы — штриховка ступеней по длинной оси
    for (const s of sp.filter((s) => STAIRS.has(s.name) && s.name !== "Площадка")) for (const pl of s.polys) {
      const id = `st_${li}_${Math.random().toString(36).slice(2, 7)}`;
      const cp = el("clipPath", { id }, defs); el("polygon", { points: pts(poly2(pl)) }, cp);
      const cx = pl.reduce((a, q) => a + q[0], 0) / pl.length, cy = pl.reduce((a, q) => a + q[1], 0) / pl.length;
      let sxx = 0, syy = 0, sxy = 0;
      for (const q of pl) { const dx = q[0] - cx, dy = q[1] - cy; sxx += dx * dx; syy += dy * dy; sxy += dx * dy; }
      const ang = 0.5 * Math.atan2(2 * sxy, sxx - syy), ux = Math.cos(ang), uy = Math.sin(ang);
      const L = Math.max(...pl.map((q) => Math.hypot(q[0] - cx, q[1] - cy))) + 1;
      const gs = el("g", { "clip-path": `url(#${id})` }, g);
      for (let t = -L; t <= L; t += 0.45) {
        const a0 = [cx + ux * t - uy * L, cy + uy * t + ux * L], a1 = [cx + ux * t + uy * L, cy + uy * t - ux * L];
        const [A, B] = [P(li, ...a0), P(li, ...a1)];
        el("line", { x1: A[0], y1: A[1], x2: B[0], y2: B[1], stroke: th.stairInk ?? th.wall, "stroke-width": px(1), opacity: .55 }, gs);
      }
    }
    // стены вверх: каждое ребро комнат и коридоров — грань; порядок — от дальних к ближним
    if (H) {
      const faces = [];
      const light = th.light ?? [-0.6, -0.8];
      const doorsHere = data.doors.filter((d) => d.lvl === lvl);
      for (const s of sp) {
        if (STAIRS.has(s.name)) continue;
        const base = WALK(s) ? th.walkWall ?? th.walk : th.zone[s.zone] ?? th.walk;
        for (const pl of s.polys) for (let i = 0; i < pl.length; i++) {
          const a = pl[i], b = pl[(i + 1) % pl.length];
          const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
          if (L < 0.05) continue;
          const ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L;
          // проёмы: двери, чей прямоугольник лежит на этом ребре
          const cuts = [];
          for (const d of doorsHere) {
            const cx = d.rect.reduce((s2, q) => s2 + q[0], 0) / 4, cy = d.rect.reduce((s2, q) => s2 + q[1], 0) / 4;
            const off = Math.abs((cx - a[0]) * uy - (cy - a[1]) * ux);
            if (off > 0.7) continue;
            const ts = d.rect.map((q) => (q[0] - a[0]) * ux + (q[1] - a[1]) * uy);
            const t0 = Math.max(0, Math.min(...ts)), t1 = Math.min(L, Math.max(...ts));
            if (t1 - t0 > 0.2) cuts.push([t0, t1]);
          }
          cuts.sort((p, q) => p[0] - q[0]);
          const pieces = []; let t = 0;
          for (const [c0, c1] of cuts) { if (c0 > t + 0.02) pieces.push([t, c0]); t = Math.max(t, c1); }
          if (L > t + 0.02) pieces.push([t, L]);
          const nx = uy, ny = -ux;
          const lit = Math.abs(nx * light[0] + ny * light[1]);
          for (const [p0, p1] of pieces) {
            const A = [a[0] + ux * p0, a[1] + uy * p0], B = [a[0] + ux * p1, a[1] + uy * p1];
            const A0 = P(li, A[0], A[1], 0), B0 = P(li, B[0], B[1], 0), A1 = P(li, A[0], A[1], H), B1 = P(li, B[0], B[1], H);
            faces.push({ depth: Math.max(A0[1], B0[1]), pts: [A0, B0, B1, A1], fill: shade(base, 0.72 + 0.22 * lit), top: [A1, B1] });
          }
        }
      }
      faces.sort((p, q) => p.depth - q.depth);
      for (const f of faces) {
        el("polygon", { points: pts(f.pts), fill: f.fill, stroke: f.fill, "stroke-width": px(0.6) }, g);
        el("line", { x1: f.top[0][0], y1: f.top[0][1], x2: f.top[1][0], y2: f.top[1][1], stroke: th.wall, "stroke-width": px(th.wallW), "stroke-linecap": "round" }, g);
      }
      // пол проёмов
      for (const d of doorsHere) el("polygon", { points: pts(d.rect.map((q) => P(li, q[0], q[1], 0))), fill: th.walk }, g);
    } else {
      for (const d of data.doors.filter((d) => d.lvl === lvl)) el("polygon", { points: pts(poly2(d.rect)), fill: th.walk }, g);
    }
    drawHead(g, li, lvl, sp);
    ctx[`g${li}`] = g;
  });
  return ctx;

  function drawHead(g, li, lvl, sp) {
    if (th.levelHead) {
      const pp = sp.flatMap((s) => s.polys.flat()).map((q) => P(li, q[0], q[1], H));
      const lx = Math.min(...pp.map((p) => p[0])), ly = Math.min(...pp.map((p) => p[1]));
      if (lay.stacked && li === 1) {
        const pb = sp.flatMap((s) => s.polys.flat()).map((q) => P(li, q[0], q[1], 0));
        th.levelHead(g, Math.min(...pb.map((p) => p[0])) + px(60), Math.max(...pb.map((p) => p[1])) + px(34), px, lvl);
      } else th.levelHead(g, lx, ly - px(16), px, lvl);
    }
  }
  // только стены линией поверх рендера (проёмы дверей вырезаны маской); по желанию — тонировка зон
  function outline(g, li, lvl, sp, poly2, pts) {
    const id = `dm_${li}`;
    const m = el("mask", { id, maskUnits: "userSpaceOnUse", x: bounds[0], y: bounds[2], width: bounds[1] - bounds[0], height: bounds[3] - bounds[2] }, defs);
    el("rect", { x: bounds[0], y: bounds[2], width: bounds[1] - bounds[0], height: bounds[3] - bounds[2], fill: "#fff" }, m);
    for (const d of data.doors.filter((d) => d.lvl === lvl)) el("polygon", { points: pts(poly2(d.rect)), fill: "#000", stroke: "#000", "stroke-width": px(1.5) }, m);
    if (th.tint) for (const s of sp.filter((s) => !WALK(s) && !STAIRS.has(s.name))) for (const pl of s.polys)
      el("polygon", { points: pts(poly2(pl)), fill: th.zone[s.zone] ?? "none", opacity: th.tint, style: "mix-blend-mode:multiply" }, g);
    const w = el("g", { mask: `url(#${id})` }, g);
    for (const s of sp) for (const pl of s.polys)
      el("polygon", { points: pts(poly2(pl)), fill: "none", stroke: th.wall, "stroke-width": px(th.wallW), "stroke-linejoin": "round", opacity: th.wallOp ?? 1 }, w);
  }
}

// подписи — после всего, чтобы лежали сверху. Порядок попыток:
// 1) ровно по горизонтали внутри комнаты; 2) вдоль комнаты (по её длинной оси), если наклон не круче 60°;
// 3) снаружи, рядом, по горизонтали, с тонкой выноской — в первую свободную сторону (не на полу, не на других подписях, не за краем).
export function drawLabels(ctx, data, th) {
  const { P, px, root, bounds } = ctx;
  const g = el("g", {}, root);
  const meas = el("text", { "font-family": th.label.font, style: "font-stretch:75%;font-weight:300", "letter-spacing": px(th.label.spacing ?? 0), visibility: "hidden" }, root);
  const width = (s, fs) => { meas.setAttribute("font-size", fs); meas.textContent = s; return meas.getBBox().width; };
  const placed = []; // повёрнутые прямоугольники подписей: [cx, cy, w, h, ang]
  const report = [];
  const floors = ctx.LV.map((lvl, li) => data.spaces.filter((s) => s.lvl === lvl).flatMap((s) => s.polys.flatMap((pl) => {
    const f = [pl.map((q) => P(li, q[0], q[1], 0))];
    if (ctx.lay.wallH) f.push(pl.map((q) => P(li, q[0], q[1], ctx.lay.wallH)));
    return f;
  })));
  const rot = (p, c, a) => { const ca = Math.cos(a), sa = Math.sin(a), dx = p[0] - c[0], dy = p[1] - c[1]; return [c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca]; };
  const corners = (c, w, h, a) => [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2], [0, 0], [-w / 4, 0], [w / 4, 0]].map(([x, y]) => rot([c[0] + x, c[1] + y], c, a));
  const overlapsPlaced = (c, w, h, a) => {
    const mine = corners(c, w, h, a);
    return placed.some((b) => {
      const other = corners([b[0], b[1]], b[2] + px(4), b[3] + px(2), b[4]);
      const inBox = (p, bb) => { const q = rot(p, [bb[0], bb[1]], -bb[4]); return Math.abs(q[0] - bb[0]) <= bb[2] / 2 && Math.abs(q[1] - bb[1]) <= bb[3] / 2; };
      return mine.some((p) => inBox(p, [b[0], b[1], b[2] + px(4), b[3] + px(2), b[4]])) || other.some((p) => inBox(p, [c[0], c[1], w, h, a]));
    });
  };
  ctx.LV.forEach((lvl, li) => {
    const sp = data.spaces.filter((s) => s.lvl === lvl);
    // центр кольца — по коридорам уровня
    const wp = sp.filter(WALK).flatMap((s) => s.polys.flat()).map((q) => P(li, q[0], q[1], 0));
    const ring = wp.reduce((a, p) => [a[0] + p[0] / wp.length, a[1] + p[1] / wp.length], [0, 0]);
    // сначала крупные комнаты, чтобы мелким доставались выноски, а не наоборот
    const rooms = sp.filter((s) => SHORT[s.name]).map((s) => {
      const raw = s.polys.reduce((a, b) => (b.length > a.length ? b : a));
      const pl = raw.map((q) => P(li, q[0], q[1], 0));
      const plTop = /^\d$/.test(SHORT[s.name][0]) ? raw.map((q) => P(li, q[0], q[1], 0)) : raw.map((q) => P(li, q[0], q[1], (ctx.lay.wallH ?? 0) * 0.8));
      let A = 0; for (let i = 0; i < pl.length; i++) { const [x0, y0] = pl[i], [x1, y1] = pl[(i + 1) % pl.length]; A += x0 * y1 - x1 * y0; }
      return { s, pl, plTop, area: Math.abs(A / 2) };
    }).sort((a, b) => b.area - a.area);
    for (const { s, pl, plTop } of rooms) {
      const opts = SHORT[s.name];
      const c = pole(pl);
      if (!c) continue;
      const num = /^\d$/.test(opts[0]);
      // кандидаты центра: точки внутри, далеко от стен; угол — 0 и вдоль ближайшей стены (не круче 60°)
      const xs = pl.map((p) => p[0]), ys = pl.map((p) => p[1]);
      const cand = [];
      const N = 36;
      for (let i = 1; i < N; i++) for (let j = 1; j < N; j++) {
        const p = [Math.min(...xs) + ((Math.max(...xs) - Math.min(...xs)) * i) / N, Math.min(...ys) + ((Math.max(...ys) - Math.min(...ys)) * j) / N];
        if (!inside(p, pl) || !inside(p, plTop)) continue;
        const d = Math.min(edgeDist(p, pl), edgeDist(p, plTop));
        if (d < px(6)) continue;
        // направление ближайшей стены
        let bi = 0, bd = Infinity;
        for (let e = 0; e < pl.length; e++) { const dd = segDist(p, pl[e], pl[(e + 1) % pl.length]); if (dd < bd) { bd = dd; bi = e; } }
        const A = pl[bi], B = pl[(bi + 1) % pl.length];
        let t = Math.atan2(B[1] - A[1], B[0] - A[0]);
        if (t > Math.PI / 2) t -= Math.PI; if (t < -Math.PI / 2) t += Math.PI;
        cand.push({ p, d, t });
      }
      if (inside(c, plTop)) cand.unshift({ p: c, d: Math.min(edgeDist(c, pl), edgeDist(c, plTop)), t: 0 });
      cand.sort((x, y) => y.d - x.d);
      const top = cand.slice(0, 60);
      let done = false;
      outer: for (const fsPx of [th.label.max, th.label.max - 3, th.label.min]) {
        const fs = px(fsPx);
        for (const o of opts) {
          const txt = th.label.upper ? o.toUpperCase() : o;
          const lines = txt.split("\n");
          const w = Math.max(...lines.map((l) => width(l, fs))) + px(8), h = fs * (1.0 * lines.length) + px(4);
          for (const cd of top) {
            if (cd.d < h / 2) continue;
            const angs = [0]; if (Math.abs(cd.t) > 0.08 && Math.abs(cd.t) <= (40 * Math.PI) / 180) angs.push(cd.t);
            for (const a of angs) {
              const rp = pl.map((p) => rot(p, cd.p, -a)), rt = plTop.map((p) => rot(p, cd.p, -a));
              if (boxFits(cd.p, w, h, rp, px(2)) && boxFits(cd.p, w, h, rt, px(2)) && !overlapsPlaced(cd.p, w, h, a)) {
                write(cd.p, lines, fs, num, a); report.push([s.name, fsPx, a ? "along" : "in"]); done = true; break outer;
              }
            }
          }
        }
      }
      if (done) continue;
      // снаружи: направления от «наружу из кольца», поворачивая в обе стороны
      const txt = th.label.upper ? opts[0].toUpperCase() : opts[0];
      const fs = px(th.label.min + 1), w = width(txt, fs) + px(8), h = fs + px(4);
      let base = Math.atan2(c[1] - ring[1], c[0] - ring[0]);
      let best = null;
      for (const dA of [0, 0.35, -0.35, 0.7, -0.7, 1.1, -1.1, 1.6, -1.6, 2.2, -2.2, Math.PI]) {
        const d = base + dA, ux = Math.cos(d), uy = Math.sin(d);
        for (let r = px(10); r < px(170); r += px(5)) {
          const q = [c[0] + ux * r, c[1] + uy * r];
          // центр подписи сдвинут так, чтобы ближний край был у конца выноски
          const qc = [q[0] + (ux * w) / 2, q[1] + (uy * h) / 2];
          const cs = corners(qc, w, h, 0);
          if (cs.some((p) => p[0] < bounds[0] + px(4) || p[0] > bounds[1] - px(4) || p[1] < bounds[2] + px(4) || p[1] > bounds[3] - px(4))) break;
          if (cs.some((p) => floors[li].some((f) => inside(p, f)) || floors[1 - li].some((f) => inside(p, f)))) continue;
          if (overlapsPlaced(qc, w, h, 0)) continue;
          if (!best || r < best.r) best = { r, q, qc };
          break;
        }
        if (best && best.r <= px(30)) break;
      }
      if (!best) { report.push([s.name, 0, "none"]); continue; }
      // точка на краю комнаты по направлению выноски
      let e = c; const dx = best.q[0] - c[0], dy = best.q[1] - c[1], dl = Math.hypot(dx, dy);
      for (let t = 0; t <= dl; t += px(1)) { const p = [c[0] + (dx * t) / dl, c[1] + (dy * t) / dl]; if (!inside(p, pl)) { e = p; break; } }
      el("line", { x1: c[0], y1: c[1], x2: best.q[0], y2: best.q[1], stroke: th.label.color, "stroke-width": px(0.9), opacity: .65 }, g);
      el("circle", { cx: c[0], cy: c[1], r: px(2), fill: th.label.color, opacity: .8 }, g);
      write(best.qc, [txt], fs, false, 0);
      report.push([s.name, th.label.min + 1, "out"]);
    }
  });
  meas.remove();
  function write(c, lines, fs, num, a) {
    const deg = (a * 180) / Math.PI;
    lines.forEach((ln, i) => {
      const t = el("text", { x: c[0], y: c[1] + fs * 0.36 + (i - (lines.length - 1) / 2) * fs * 1.0, "text-anchor": "middle",
        "font-family": th.label.font, "font-size": num ? fs * 1.1 : fs, "letter-spacing": px(th.label.spacing ?? 0),
        fill: num ? th.label.numColor ?? th.label.color : th.label.color,
        style: "font-stretch:75%;font-weight:300" + (th.label.halo ? `;paint-order:stroke;stroke:${th.label.halo};stroke-width:${px(3.2)}px;stroke-linejoin:round` : ""),
        transform: a ? `rotate(${deg} ${c[0]} ${c[1]})` : "" }, g);
      t.textContent = ln;
    });
    placed.push([c[0], c[1], Math.max(...lines.map((l) => width(l, fs))) + px(8), fs * lines.length + px(4), a]);
  }
  return report;
}

// знаки общих лестниц A/B; в стопке — ещё и пунктир между ярусами
export function drawStairMarks(ctx, th) {
  const { P, px, root } = ctx;
  const g = el("g", {}, root);
  const marks = [["A", 9.0, 18.0], ["B", -10.5, 3.0]];
  if (ctx.lay.stacked) for (const [, x, y] of marks) {
    const a = P(1, x, y, 0), b = P(0, x, y, 0);
    el("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: th.wall, "stroke-width": px(1.4), "stroke-dasharray": `${px(5)} ${px(5)}`, opacity: .8 }, g);
  }
  for (let li = 0; li < 2; li++) for (const [ch, x, y] of marks) {
    const [X, Y] = P(li, x, y, 0);
    el("circle", { cx: X, cy: Y, r: px(12), fill: th.walk, stroke: th.wall, "stroke-width": px(1.5) }, g);
    const t = el("text", { x: X, y: Y + px(5.5), "text-anchor": "middle", "font-family": th.label.font, "font-size": px(16), fill: th.wall, style: "font-stretch:75%;font-weight:300" }, g);
    t.textContent = ch;
  }
}

// маршрут: в «рядом» режется по уровням; в «стопке» идёт непрерывно, лестница соединяет ярусы
export function drawRoute3(ctx, parent, poly, attrs, upto = Infinity) {
  const { P, px } = ctx;
  const { pts, cum } = poly;
  const cut = [];
  for (let i = 0; i < pts.length; i++) {
    if (cum[i] <= upto) cut.push(pts[i]);
    else { const q = pointAt(poly, upto); cut.push([q.x, q.y, q.z]); break; }
  }
  const a = { fill: "none", "stroke-linecap": "round", "stroke-linejoin": "round", ...attrs, "stroke-width": px(attrs["stroke-width"]) };
  if (attrs["stroke-dasharray"]) a["stroke-dasharray"] = attrs["stroke-dasharray"].split(" ").map((v) => px(+v)).join(" ");
  if (ctx.lay.stacked) {
    const sc = cut.map((q) => { const f = Math.max(0, Math.min(1, q[2] / 4)); const A = P(1, q[0], q[1], 0), B = P(0, q[0], q[1], 0); return [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f]; });
    el("polyline", { points: sc.map((p) => p.join(",")).join(" "), ...a }, parent);
    return;
  }
  for (let li = 0; li < 2; li++) {
    const on = (z) => (li === 0 ? z > 0.3 : z < 3.7);
    let run = [];
    const flush = () => { if (run.length > 1) el("polyline", { points: run.map((q) => P(li, q[0], q[1], 0).join(",")).join(" "), ...a }, parent); run = []; };
    for (const q of cut) { if (on(q[2])) run.push(q); else flush(); }
    flush();
  }
}
export function where3(ctx, poly, s) {
  const q = pointAt(poly, Math.min(s, poly.cum[poly.cum.length - 1]));
  if (ctx.lay.stacked) {
    const f = Math.max(0, Math.min(1, q.z / 4)); const A = ctx.P(1, q.x, q.y, 0), B = ctx.P(0, q.x, q.y, 0);
    return [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f];
  }
  return ctx.P(q.z > 2 ? 0 : 1, q.x, q.y, 0);
}
export function token3(ctx, parent, X, Y, who, o = {}) {
  const { px } = ctx;
  const r = px(o.r ?? 18), id = `c_${who}_${Math.random().toString(36).slice(2, 7)}`;
  const g = el("g", {}, parent);
  const cp = el("clipPath", { id }, ctx.defs); el("circle", { cx: X, cy: Y - px(o.lift ?? 0), r }, cp);
  if (o.lift) { // фишка-стойка: тень на полу и ножка
    el("ellipse", { cx: X, cy: Y, rx: r * 0.7, ry: r * 0.28, fill: "rgba(40,25,10,.35)" }, g);
    el("line", { x1: X, y1: Y, x2: X, y2: Y - px(o.lift) + r, stroke: PEOPLE[who].c, "stroke-width": px(2.5) }, g);
  } else el("circle", { cx: X + px(3), cy: Y + px(5), r: r + px(4), fill: "rgba(40,25,10,.35)", filter: "url(#chipsh)" }, g);
  const cy = Y - px(o.lift ?? 0);
  el("circle", { cx: X, cy, r: r + px(5), fill: "#e9e1cc" }, g);
  el("image", { href: `assets/p_${who}.jpg`, x: X - r, y: cy - r, width: 2 * r, height: 2 * r, "clip-path": `url(#${id})`, preserveAspectRatio: "xMidYMid slice" }, g);
  el("circle", { cx: X, cy, r, fill: "none", stroke: PEOPLE[who].c, "stroke-width": px(3) }, g);
}

// раскладка: два уровня рядом (зазор gap в единицах экрана) или стопкой (нижний сдвинут на [dx, dy])
function bboxOf(data, lvl, proj, H) {
  const p = data.spaces.filter((s) => s.lvl === lvl).flatMap((s) => s.polys.flat()).flatMap((q) => [proj(q[0], q[1], 0), proj(q[0], q[1], H)]);
  return [Math.min(...p.map((v) => v[0])), Math.max(...p.map((v) => v[0])), Math.min(...p.map((v) => v[1])), Math.max(...p.map((v) => v[1]))];
}
export function layoutSide(data, proj, H, gap) {
  const u = bboxOf(data, "up", proj, H), l = bboxOf(data, "low", proj, H);
  // нижний — справа, верхние края выровнены
  return [[0, 0], [u[1] + gap - l[0], u[2] - l[2]]];
}
export function layoutStack(data, proj, H, dx, dy) {
  return [[0, 0], [dx, dy]];
}
