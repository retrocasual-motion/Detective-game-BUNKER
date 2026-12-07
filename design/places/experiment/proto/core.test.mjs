// node --test design/places/experiment/proto/core.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { buildGraph, routeVariants, routeVia, shortestPath, planToken, positionAt, fmt, parseTime, SPEED } from "./core.js";

const data = JSON.parse(readFileSync(new URL("../bunker_graph_v3.json", import.meta.url), "utf8"));
const g = buildGraph(data);
const lens = (a, b) => routeVariants(g, a, b).map((v) => [v.name, v.len]);

test("варианты до площадки — числа канона v3 (A-302)", () => {
  assert.deepEqual(lens("rad_desk", "land"), [["через общую лестницу", 88.1], ["через восточную лестницу", 72.7]]);
  assert.deepEqual(lens("kit_term", "land"), [["через общую лестницу", 77.3], ["через восточную лестницу", 50.0]]);
  assert.deepEqual(lens("tech_panel", "land"), [["через общую лестницу", 66.2], ["через восточную лестницу", 46.8]]);
  assert.deepEqual(lens("co_in", "land"), [["по своему уровню", 37.7]]);
});

test("до подножия и прочие отрезки канона", () => {
  assert.equal(shortestPath(g, "rad_desk", "foot").len, 64.6);
  assert.equal(shortestPath(g, "kit_term", "foot").len, 41.8);
  assert.equal(shortestPath(g, "tech_panel", "foot").len, 38.7);
  assert.equal(shortestPath(g, "land", "med_desk").len, 52.7);
  assert.equal(shortestPath(g, "med_desk", "kit_term").len, 47.9);
  assert.equal(shortestPath(g, "com_door", "foot").len, 8.6);
});

test("щелчок по точке перестраивает путь через неё", () => {
  const direct = shortestPath(g, "kit_term", "land");
  const via = routeVia(g, "kit_term", ["st_top"], "land");
  assert.ok(via.nodes.includes("st_top"));
  assert.ok(via.len > direct.len);
  assert.equal(via.len, 77.3);
});

test("время прихода и положение фишки", () => {
  const start = parseTime("8:44:00");
  const p = planToken(g, { from: "rad_desk", to: "land", start, variant: 0, vias: [] });
  assert.equal(p.len, 88.1);
  assert.equal(fmt(p.arrive), fmt(start + 88.1 / SPEED));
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
