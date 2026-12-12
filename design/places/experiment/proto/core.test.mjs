// node --test design/places/experiment/proto/core.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { buildGraph, routeVariants, routeVia, shortestPath, planToken, planRoute, locate, positionAt, fmt, parseTime, SPEED } from "./core.js";

const data = JSON.parse(readFileSync(new URL("../bunker_graph_v3.json", import.meta.url), "utf8"));
const g = buildGraph(data);
const lens = (a, b) => routeVariants(g, a, b).map((v) => [v.name, v.len]);

test("варианты до площадки — числа канона v3 (A-302; RP-B, AX-C2 — граф 11.12)", () => {
  assert.deepEqual(lens("rad_desk", "land"), [["через общую лестницу", 85.9], ["через восточную лестницу", 70.5]]);
  assert.deepEqual(lens("kit_term", "land"), [["через общую лестницу", 76.6], ["через восточную лестницу", 49.2]]);
  assert.deepEqual(lens("tech_panel", "land"), [["через общую лестницу", 65.8], ["через восточную лестницу", 46.4]]);
  assert.deepEqual(lens("co_in", "land"), [["по своему уровню", 37.7]]);
});

test("до подножия и прочие отрезки канона", () => {
  assert.equal(shortestPath(g, "rad_desk", "foot").len, 62.4);
  assert.equal(shortestPath(g, "kit_term", "foot").len, 41.1);
  assert.equal(shortestPath(g, "tech_panel", "foot").len, 38.3);
  assert.equal(shortestPath(g, "land", "med_desk").len, 52.7);
  assert.equal(shortestPath(g, "med_desk", "kit_term").len, 46.1);   // 11.12: зал в обход обеденного стола (канон R13 принят автором: 46,1)
  assert.equal(shortestPath(g, "com_door", "foot").len, 8.6);
});

test("щелчок по точке перестраивает путь через неё", () => {
  const direct = shortestPath(g, "kit_term", "land");
  const via = routeVia(g, "kit_term", ["st_top"], "land");
  assert.ok(via.nodes.includes("st_top"));
  assert.ok(via.len > direct.len);
  assert.equal(via.len, 76.6);   // 11.12: кухня — проход между шкафом и столом
});

test("время прихода и положение фишки", () => {
  const start = parseTime("8:44:00");
  const p = planToken(g, { from: "rad_desk", to: "land", start, variant: 0, vias: [] });
  assert.equal(p.len, 85.9);
  assert.equal(fmt(p.arrive), fmt(start + 85.9 / SPEED));
  assert.equal(positionAt(p, start - 10).state, "before");
  assert.equal(positionAt(p, start + 10).state, "moving");
  assert.ok(Math.abs(positionAt(p, start + 10).s - 30) < 1e-9);
  const end = positionAt(p, p.arrive + 5);
  const land = g.nodes.get("land");
  assert.equal(end.state, "arrived");
  assert.ok(Math.hypot(end.x - land.x, end.y - land.y) < 1e-6);
});

test("разбор времени", () => {
  assert.equal(parseTime("8:44:46"), 8 * 3600 + 44 * 60 + 46);
  assert.equal(parseTime("08.44"), 8 * 3600 + 44 * 60);
  assert.equal(parseTime("8:61"), null);
  assert.equal(fmt(parseTime("8:44:46")), "8:44:46");
});

const at = (id) => { const n = g.nodes.get(id); return { lvl: n.lvl, x: n.x, y: n.y }; };

test("точки в любом месте: в узлах — те же метры канона", () => {
  const r = planRoute(g, { start: 0, pts: [at("rad_desk"), at("land")] });
  assert.equal(r.len, 70.5);
  const viaCommon = planRoute(g, { start: 0, pts: [at("rad_desk"), at("st_top"), at("land")] });
  assert.equal(viaCommon.len, 85.9);
  assert.equal(planRoute(g, { start: 0, pts: [at("kit_term"), at("foot")] }).len, 41.1);
});

test("точка посреди коридора режет ось, а не срезает угол", () => {
  const e = g.edges.filter((e) => e.kind === "corr" && g.nodes.get(e.a).lvl === "up").sort((p, q) => q.len - p.len)[0];
  assert.ok(e && e.len > 15, "длинное ребро верхнего коридора");
  const mid = e.pts[Math.floor(e.pts.length / 2)];
  const L = locate(g, "up", mid[0], mid[1]);
  assert.ok(L && L.e === e);
  const r1 = planRoute(g, { start: 0, pts: [at(e.a), { lvl: "up", x: mid[0], y: mid[1] }] });
  const r2 = planRoute(g, { start: 0, pts: [{ lvl: "up", x: mid[0], y: mid[1] }, at(e.b)] });
  assert.ok(Math.abs(r1.len + r2.len - e.len) <= 0.2, `${r1.len} + ${r2.len} vs ${e.len}`);
});

test("вне помещений точку не поставить", () => {
  assert.equal(locate(g, "up", 0, 0), null);
});

test("точка на площадке остаётся наверху, не на марше", () => {
  const sp = g.spaces.find((s) => s.name === "Площадка");
  const pl = sp.polys[0];
  const cx = pl.reduce((a, p) => a + p[0], 0) / pl.length, cy = pl.reduce((a, p) => a + p[1], 0) / pl.length;
  const L = locate(g, "up", cx, cy);
  assert.ok(L && L.z > g.zTop - 0.3, `z=${L && L.z}`);
});

test("несколько остановок: стоит до своего выхода, дальше идёт", async () => {
  const { planTrip, tripAt } = await import("./core.js");
  const at = (id) => { const n = g.nodes.get(id); return { lvl: n.lvl, x: n.x, y: n.y }; };
  const a = at("rad_desk"), b = { ...at("land"), stop: true }, c = at("kit_term");
  const one = planRoute(g, { start: 100, pts: [a, at("land")] });
  b.dep = 100 + 60;
  const tr = planTrip(g, { start: 100, pts: [a, b, c] });
  assert.equal(tr.segs.length, 2);
  assert.equal(tr.segs[0].len, one.len);
  assert.equal(tr.segs[1].start, 160);
  assert.equal(tripAt(tr, 150).state, "stop");
  assert.ok(Math.hypot(tripAt(tr, 150).x - b.x, tripAt(tr, 150).y - b.y) < 0.6);
  assert.equal(tripAt(tr, 161).state, "moving");
  // выход раньше прихода — выходит сразу по приходу, на целой секунде
  b.dep = 0;
  const tr2 = planTrip(g, { start: 100, pts: [a, b, c] });
  assert.equal(tr2.segs[1].start, Math.ceil(one.arrive));
  // без остановок — как прежде один ход
  const tr3 = planTrip(g, { start: 100, pts: [a, at("land")] });
  assert.equal(tr3.segs.length, 1); assert.equal(tr3.arrive, one.arrive);
  // точка «через» — свой участок (риска на шкале), но без остановки: приход как у одного хода
  const whole = planRoute(g, { start: 100, pts: [a, at("land"), c] });
  const tr4 = planTrip(g, { start: 100, pts: [a, at("land"), c] });
  assert.equal(tr4.segs.length, 2); assert.ok(tr4.segs[1].pass);
  assert.ok(Math.abs(tr4.arrive - whole.arrive) < 0.1, `${tr4.arrive} vs ${whole.arrive}`);
  // точку «через» потянули позже — стоит там
  const tr5 = planTrip(g, { start: 100, pts: [a, { ...at("land"), dep: 170 }, c] });
  assert.equal(tr5.segs[1].start, 170); assert.ok(!tr5.segs[1].pass);
});
