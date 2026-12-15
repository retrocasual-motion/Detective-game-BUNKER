// bankbag.js — пакет банка «Aspen Bank · содержимое сейфовой ячейки» (вид BB-1, выбор автора 15.12.2026): белый непрозрачный
// сейф-пакет с бордовой полосой вскрытия. Внутри — всё, что лежало в ячейке (решение автора 15.12): лист (сложен пополам),
// диктофон Адама и микрокассета в футляре.
// Вещь лежит лицом вверх: X — ширина, Z — высота пакета (верх с полосой у −Z), Y — вверх, оборот на y = 0.
//
// Карты — tools/make_maps.py из фотографий NB3 (лицо, оборот, записи рукой): bankbag.json одним файлом.
// Форма — «подушка»: сварные края плоские, под полосой плёнка склеена, ниже — карман с воздухом и листом, в нём два бугра: диктофон и футляр кассеты.
// Силуэт — геометрией по контуру пакета с фото (bankbag_outline.js, пишет make_maps.py): прозрачности нет, край сглаживает сам экран,
// и вещь в руках ложится на кадр комнаты без каймы. Охват вещи известен сразу, до загрузки карт.
// opts: pack — уже загруженный bankbag.json; url — его адрес (иначе файл рядом с модулем); anisotropy; onChange;
//       tint (1) — множитель цвета плёнки: под настольной лампой белый пакет ставят чуть темнее; relief (0.45) — сила рельефа складок.
// userData: ready (Promise), dims { w, h, t } — ширина, высота, толщина, м; parts; dispose. Набор карт один (loadMapSet нет — страница комнаты не ищет «подробные» карты).
import { OUTLINE as O } from './bankbag_outline.js';
export function buildBankBag(THREE, o = {}) {
  const g = new THREE.Group(); let done; const ready = new Promise((r) => { done = r; });
  const IW = O.img_w, IH = O.img_h, STRIP = O.strip_bottom;                  // прямоугольник карты, м; низ полосы вскрытия от верха пакета
  const SEAM = 0.009, FLAT = 0.0003, GLUE = 0.0008, AIR = 0.0135;             // боковой шов; толщина плёнок, склейки под полосой, кармана
  const IN = [{ u: 0.4, zt: 0.2, hw: 0.04, hd: 0.016, h: 0.0095, soft: 0.085, p: 1.15 },      // диктофон 110 × 60 × 22,5 мм, лежит поперёк посередине; пакет толстый весь (правка автора 15.12: «не такой облегающей… вся форма толще») — плёнка идёт от вещи к швам одним пологим скатом, вещь только угадывается: место — доля ширины и метры от верха
    { u: 0.8, zt: 0.215, hw: 0.02, hd: 0.012, h: 0.003, soft: 0.05, p: 1.2 }];              // футляр микрокассеты 55 × 39 × 12 мм
  const sm = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
  const at = (a, t) => { const f = Math.max(0, Math.min(1, t)) * (a.length - 1), i = Math.min(a.length - 2, Math.floor(f)); return a[i] + (a[i + 1] - a[i]) * (f - i); };
  // точка пакета: u — поперёк (0 — левый край), v — вдоль (0 — верх). Края — по контуру с фото; высота лица — по расстоянию до краёв
  const pt = (u, v) => {
    const xl = at(O.l, v), xr = at(O.r, v), zt = at(O.t, u), zb = at(O.b, u), w = xr - xl, h = zb - zt, x = xl + u * w, z = zt + v * h;
    const ex = Math.min(u, 1 - u) * w, top = v * h, eb = (1 - v) * h;
    const side = sm((ex - SEAM) / 0.062), low = sm((eb - 0.007) / 0.066), up = sm((top - STRIP + 0.012) / 0.07), glue = sm((top - 0.04) / 0.008) * sm((ex - SEAM * 0.5) / 0.01);
    let bump = 0; for (const c of IN) { const dx = Math.max(0, Math.abs((u - c.u) * w) - c.hw), dz = Math.max(0, Math.abs(top - c.zt) - c.hd); bump = Math.max(bump, c.h * Math.pow(sm(1 - Math.hypot(dx, dz) / c.soft), c.p)); }      /* плёнка натянута на вещь шатром: углы скруглены, склон пологий */
    bump *= side * low * up;
    return [x, FLAT + (GLUE - FLAT) * glue + AIR * Math.pow(side * low * up, 0.8) + bump, z];
  };
  const NX = 96, NZ = 128, pos = [], uv = [], pb = [], ub = [], nb = [], idx = [], ib = []; let tMax = 0;
  for (let j = 0; j <= NZ; j += 1) for (let i = 0; i <= NX; i += 1) { const [x, y, z] = pt(i / NX, j / NZ), s = x / IW + 0.5, t = 0.5 - z / IH; pos.push(x, y, z); uv.push(s, t); pb.push(x, 0, z); ub.push(1 - s, t); nb.push(0, -1, 0); tMax = Math.max(tMax, y); }
  for (let j = 0; j < NZ; j += 1) for (let i = 0; i < NX; i += 1) { const a = j * (NX + 1) + i, b = a + 1, c = a + NX + 1, d = c + 1; idx.push(a, c, b, b, c, d); ib.push(a, b, c, b, d, c); }
  const gf = new THREE.BufferGeometry(); gf.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); gf.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); gf.setIndex(idx); gf.computeVertexNormals();
  // оборот: смотрит вниз. Снимок оборота сделан с пакета, перевёрнутого через боковой край: левый край снимка — правый край лица (u зеркален)
  const gb = new THREE.BufferGeometry(); gb.setAttribute('position', new THREE.Float32BufferAttribute(pb, 3)); gb.setAttribute('uv', new THREE.Float32BufferAttribute(ub, 2)); gb.setAttribute('normal', new THREE.Float32BufferAttribute(nb, 3)); gb.setIndex(ib);
  const tint = new THREE.Color().setScalar(o.tint == null ? 1 : o.tint), mf = new THREE.MeshStandardMaterial({ color: tint, roughness: 0.5, metalness: 0 }), mb = new THREE.MeshStandardMaterial({ color: tint, roughness: 0.52, metalness: 0 });
  const front = new THREE.Mesh(gf, mf), back = new THREE.Mesh(gb, mb); front.castShadow = front.receiveShadow = true; back.castShadow = true; front.name = 'bankbag-front'; back.name = 'bankbag-back'; g.add(front, back);
  Object.assign(g.userData, { ready, dims: { w: O.w, h: O.h, t: tMax }, parts: { front, back },
    dispose: () => g.traverse((q) => { if (q.isMesh) { q.geometry.dispose(); for (const k of ['map', 'normalMap', 'roughnessMap']) if (q.material[k]) q.material[k].dispose(); q.material.dispose(); } }) });
  const init = (P) => {
    const M = P.meta || {}; if (M.img_w_m && (Math.abs(M.img_w_m - IW) > 0.0002 || Math.abs(M.img_h_m - IH) > 0.0002)) console.warn('пакет банка: карты и контур собраны в разное время', M.img_w_m, M.img_h_m);
    const rl = o.relief == null ? 0.45 : o.relief; const L = new THREE.TextureLoader(); let left = 1; const fin = () => { left -= 1; if (o.onChange) o.onChange(); if (!left) done(); };
    const tex = (n, srgb) => { left += 1; const t = L.load(P[n], fin, undefined, fin); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = o.anisotropy || 16; return t; };
    mf.map = tex('front_a', true); mf.normalMap = tex('front_n'); mf.normalScale = new THREE.Vector2(rl, rl); mf.roughnessMap = tex('front_r'); mf.roughness = 1; mf.needsUpdate = true;
    mb.map = tex('back_a', true); mb.normalMap = tex('back_n'); mb.normalScale = new THREE.Vector2(rl, rl); mb.needsUpdate = true;
    fin();
  };
  if (o.pack) init(o.pack); else fetch(o.url || new URL('./bankbag.json', import.meta.url).href).then((r) => r.json()).then(init).catch((e) => { console.warn('пакет банка: карты не загрузились', e); done(); });
  return g;
}
