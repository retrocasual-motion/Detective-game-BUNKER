// radiopost50.js — стойка радиопоста (материал дела № 50, E07, A-267), построенная кодом three.js.
// Без файлов-моделей: форма — геометрией, поверхности — фото-карты PBR и вёрстка (шкала, таблички, надписи).
// Вид — выбор автора 01.12.2026: RS-C (тёмно-серые панели, тонкая серебристая окантовка, шкала со стрелкой и стрелочный
// прибор рядом, чёрная ручка с серебристой юбкой) в креплении MT-C (две боковины с вырезами для рук); антенна — сзади вбок.
// На приборах только то, что игрок может тронуть (правило автора): у приёмника — ручка настройки и переключатель
// «РУЧН. / ПОИСК», у регистратора — четыре клавиши и колесо масштаба, у блока питания органов управления нет.
// Модуль не зависит от страницы: buildRadiopost50(THREE, opts) -> THREE.Group.
//
// Оси: X — вправо, если смотреть на перед; Y — вверх; +Z — перед. Центр — в середине стойки. Единицы — метры.
// Размер 478 × 390 × 298 мм. Сверху вниз: приёмник (200 мм), регистратор RL-2 (64 мм), блок питания (110 мм).
//
// opts: pbr (true), pbrBase, mapSet: 'full' | 'low', lowPower, anisotropy, onChange; label — false: без ярлыка бюро;
//   power (true) — питание включено: лампочка, прибор блока питания, экран, подсветка шкалы; tuning (0,38) — стрелка;
//   mode ('search' | 'manual'); antenna (true — выдвинута).
// root.userData: ready, loadMapSet(set), stats, dims, dispose(),
//   keys — btn_prev, btn_play, btn_next, btn_mark; setKeyPressed, pressKey, keyDepth, keyFromHit;
//   partFromHit(hit) — 'knob_tune' | 'sw_mode' | 'jog' | 'antenna' | 'plate_installer' | 'label_bureau' | клавиша | null;
//   setTuning(v), tuning(), turnKnob(dv) — стрелка в долях ширины шкалы (0,10…0,96; 0,38 — у метки «гражд.») и ручка; setMode(m), mode(); turnJog(a), jogAngle();
//   setAntenna(open), antennaOpen(); setPower(on), power(); setSignal(v) — стрелка прибора уровня;
//   screenCanvas, screenChanged() — холст экрана регистратора 1024 × 287: рисует игра (в пробе — страница).
//   Движение частей — здесь, по времени (ART-91); что они делают в игре, решает игра.

const MM = 0.001;
export const RADIO50 = {
  W: 470, D: 290, tC: 4, gap: 4, rx: 200, rec: 64, psu: 110,
  cheek: { d: 298, h: 390, hole: { w: 72, h: 26, y: 150, z: -40 } },
  // приёмник, мм от центра его панели (x вправо, y вверх)
  bezel: { x0: -215, x1: 215, y0: 22, y1: 88, band: 4, split: 101 },
  scale: { x0: -209, x1: 95, y0: 28, y1: 82, t0: 0.10, t1: 0.96 },
  meterSig: { x0: 107, x1: 209, y0: 28, y1: 82 },
  knob: { x: -55, y: -40, r: 29, skirt: 42, h: 30, turns: 5 },
  sw: { x: -195, y: -36 },
  grille: { x0: 112, x1: 208, y0: -90, y1: 6, pitch: 6.4, r: 1.6 },
  plate: { x: -188, y: -84, w: 66, h: 22 },
  // регистратор
  screen: { x0: -195, x1: -45, h: 42 },
  keys: { x: [-3, 27, 57, 87], y: -7, w: 24, h: 15, travel: 0.8, lens: [18.6, 9.6] },
  recSticker: { x: 42, y: 19.5, w: 88, h: 8.5 },
  jog: { x: 165, y: 0, r: 21, h: 16, ring: 4.5 },
  // блок питания
  slots: { x0: -205, n: 22, pitch: 9, w: 4, h: 34, rows: [24, -24] },
  meterPsu: { x: 95, y: 2, w: 62, h: 46 },
  lamp: { x: 165, y: 20, r: 3.5 },
  antenna: { x: 196, z: -131, len: 400, n: 5 },
  socket: { x: -150, y: 40 },
  label: { w: 70, h: 40, x: -150, z: 80 },
  // зад: bx — вправо, если смотреть сзади; by — вверх от центра своего прибора (мм)
  back: {
    rx: { ant: [-185, 55], gnd: [-140, 55], coil: [-150, -32, 40], clamp: [-150, 14], out: [160, 55], dc: [200, 55], plate: [40, -52, 92, 34], vents: { x0: -45, n: 16, pitch: 10, w: 3, h: 22, rows: [58, 28] } },
    rec: { in1: [160, 6], in2: [125, 6], dc: [200, 6], plate: [-10, 0, 72, 26] },
    psu: { sink: [-110, 0, 200, 92, 26, 18], posts: [[40, 12], [62, 12]], fuse: [112, 12], iec: [176, 0], plate: [70, -34, 84, 24] },
  },
  screwsFront: 9, stripe: [1.0, 3.8],   // винты по углам лицевых панелей — отступ от края, мм
};

function rngFactory(seed) {
  let s = seed >>> 0;
  return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function mkCanvas(w, h) {
  if (typeof OffscreenCanvas !== 'undefined' && typeof document === 'undefined') return new OffscreenCanvas(w, h);
  const c = document.createElement('canvas'); c.width = w; c.height = h; return c;
}

// =====================================================================================
export function buildRadiopost50(THREE, opts = {}) {
  const L = RADIO50;
  const rel = (p) => { try { return new URL(p, import.meta.url).href; } catch (e) { return p; } };
  const coarse = typeof matchMedia !== 'undefined' && matchMedia('(pointer: coarse)').matches;
  const smallWin = typeof innerWidth !== 'undefined' && Math.min(innerWidth, innerHeight) < 700;
  const o = Object.assign({ pbr: true, pbrBase: rel('./textures/pbr/'), anisotropy: 8, lowPower: coarse || smallWin, power: true, tuning: 0.38, mode: 'search', antenna: true }, opts);
  let mapSet = o.mapSet || (o.lowPower ? 'low' : 'full');
  const SEG = o.lowPower ? 40 : 72;
  const rng = rngFactory(5050);
  const disposables = [];
  const root = new THREE.Group(); root.name = 'radiopost50';
  const W = L.W * MM, D = L.D * MM, H = (L.rx + L.rec + L.psu + 2 * L.gap) * MM, zF = D / 2;
  const yPSU = -H / 2 + L.psu * MM / 2, yREC = -H / 2 + (L.psu + L.gap + L.rec / 2) * MM, yRX = H / 2 - L.rx * MM / 2;

  // ---------- карты ----------
  const loads = [], texReg = [];
  const packUrl = (file, set) => o.pbrBase + (set === 'full' ? 'pack/' : 'pack_' + set + '/') + file;
  function loadInto(t, url) {
    return new Promise((res) => {
      if (typeof Image === 'undefined') { res(false); return; }
      const img = new Image();
      img.onload = () => { if (t.image) t.dispose(); t.image = img; t.needsUpdate = true; res(true); };
      img.onerror = () => { console.warn('[radiopost50] нет карты ' + url); res(false); };
      img.src = url;
    });
  }
  function loadTex(file, srgb, rep) {
    const t = new THREE.Texture();
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = o.anisotropy;
    if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping;
    disposables.push(t); texReg.push({ t, file }); loads.push(loadInto(t, packUrl(file, mapSet))); return t;
  }
  const set3 = (p) => ({ a: loadTex(p + '_a.jpg', true), n: loadTex(p + '_n.png', false), o: loadTex(p + '_orm.jpg', false) });
  const M = o.pbr ? {
    rx: set3('rx'), low: set3('low'), cheek: set3('cheek'), cover: set3('cover'), back: set3('back'), keys: set3('keys'), keysE: loadTex('keys_e.jpg', true), knobTop: set3('knobtop'), skirt: set3('skirt'), plateSet: set3('plate'),
    screws: { a: loadTex('screws_a.jpg', true), n: loadTex('screws_n.png', false) },
    wrinkle: { n: loadTex('mwrinkle_n.png', false, true), o: loadTex('mwrinkle_o.jpg', false, true) },
    paint: { n: loadTex('mpaint_n.png', false, true), o: loadTex('mpaint_o.jpg', false, true) },
    alu: { n: loadTex('malu_n.png', false, true), o: loadTex('malu_o.jpg', false, true) },
    scale: loadTex('scale_a.jpg', true), marks: loadTex('scale_marks.png', true), meterSig: loadTex('meter_sig_a.jpg', true), meterPsu: loadTex('meter_psu_a.jpg', true),
    label: o.label !== false ? loadTex('label_a.jpg', true) : null,
  } : null;
  const phys = (p) => { const m = new THREE.MeshPhysicalMaterial(p); disposables.push(m); return m; };
  const basic = (p) => { const m = new THREE.MeshBasicMaterial(p); disposables.push(m); return m; };

  // Слой мелкой фактуры материала поверх общей карты (ART-112), без видимого повтора плитки (ART-113): два некратных
  // масштаба, каждый — смесь двух сдвинутых образцов плитки по плавной маске; сила слоя меняется по поверхности.
  const TILE = 0.010;
  const DETAIL_GLSL = `
uniform sampler2D detailN;
uniform sampler2D detailO;
uniform vec2 detailRep;
uniform vec4 detailK;
uniform vec2 detailMask;
vec2 rp50Mask( vec2 uv ) {
	vec2 m = uv * detailMask;
	float a = sin( 6.2832 * m.x + 4.1 * m.y + 0.7 ) + sin( 11.3 * m.x - 6.7 * m.y + 2.1 ) + sin( 17.9 * m.x + 2.3 * m.y + 4.4 ) + sin( 5.3 * m.y + 1.0 );
	float b = sin( 5.1 * m.x - 2.9 * m.y + 3.3 ) + sin( 9.7 * m.x + 4.7 * m.y + 5.2 ) + sin( 3.1 * m.y + 0.4 );
	return vec2( smoothstep( - 0.9, 0.9, a ), 0.85 + 0.12 * b );
}
vec4 rp50Fine( sampler2D t, vec2 uv, float w ) {
	vec2 f = uv * detailRep;
	return mix( texture2D( t, f ), texture2D( t, f + vec2( 0.37, 0.53 ) ), w );
}
vec4 rp50Coarse( sampler2D t, vec2 uv, float w ) {
	vec2 c = uv * detailRep * vec2( 0.27, 0.31 );
	return mix( texture2D( t, c + vec2( 0.81, 0.13 ) ), texture2D( t, c + vec2( 0.37, 0.61 ) ), w );
}
`;
  const DETAIL_ROUGH = `
	{
		vec2 pm = rp50Mask( vNormalMapUv );
		roughnessFactor = clamp( roughnessFactor + pm.y * ( ( rp50Fine( detailO, vNormalMapUv, pm.x ).g - 0.5 ) * detailK.y + ( rp50Coarse( detailO, vNormalMapUv, pm.x ).g - 0.5 ) * detailK.w ), 0.04, 1.0 );
	}
`;
  const DETAIL_NORMAL = ` { vec2 pm = rp50Mask( vNormalMapUv ); mapN.xy += pm.y * ( ( rp50Fine( detailN, vNormalMapUv, pm.x ).xy * 2.0 - 1.0 ) * detailK.x + ( rp50Coarse( detailN, vNormalMapUv, pm.x ).xy * 2.0 - 1.0 ) * detailK.z ); }`;
  // Износ кромок рамок (вид TR-C, слова автора 01.12: «чуть больше износа у рамок, у окантовки»): краска или анодировка стёрта до
  // металла неровными пятнами у наружного края и у окон. Расстояние до края считается по форме рамки (прямоугольник с окнами),
  // пятна — шумом. wear = { outer: [полуширина, полувысота, радиус], holes: [[cx, cy, hw, hh]], width — ширина зоны, м; k — сила;
  // thr — порог: чем выше, тем пятна реже; corner — если задан, пятна только в этом радиусе (м) от углов рамки; col — цвет металла }.
  // После отзыва автора 01.12 («белые штучки не очень нравятся… либо очень редко… у зелёной — только редкие в углах») пятна редкие:
  // у бирюзовых рамок — единичные у самой кромки, у оливковой окантовки — только у углов.
  const WEAR_VERT = `
varying vec3 rpPos;
`;
  const WEAR_GLSL = `
varying vec3 rpPos;
uniform vec4 wearOuter;
uniform vec4 wearHoleA;
uniform vec4 wearHoleB;
uniform vec4 wearK;
uniform vec3 wearCol;
float rpW = 0.0;
float rpBox( vec2 p, vec2 b, float r ) { vec2 q = abs( p ) - b + r; return length( max( q, 0.0 ) ) + min( max( q.x, q.y ), 0.0 ) - r; }
float rpHash( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
float rpNoise( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f );
	return mix( mix( rpHash( i ), rpHash( i + vec2( 1.0, 0.0 ) ), f.x ), mix( rpHash( i + vec2( 0.0, 1.0 ) ), rpHash( i + vec2( 1.0, 1.0 ) ), f.x ), f.y ); }
float rpWear() {
	float d = - rpBox( rpPos.xy, wearOuter.xy, wearOuter.z );
	if ( wearHoleA.z > 0.0 ) d = min( d, rpBox( rpPos.xy - wearHoleA.xy, wearHoleA.zw, 0.001 ) );
	if ( wearHoleB.z > 0.0 ) d = min( d, rpBox( rpPos.xy - wearHoleB.xy, wearHoleB.zw, 0.001 ) );
	float e = 1.0 - clamp( d * wearK.x, 0.0, 1.0 );
	float n = 0.45 * rpNoise( rpPos.xy * 140.0 + rpPos.z * 90.0 + 3.1 ) + 0.35 * rpNoise( rpPos.xy * 420.0 + rpPos.z * 300.0 ) + 0.2 * rpNoise( rpPos.xy * 1500.0 + 7.3 );
	float w = smoothstep( wearK.w, wearK.w + 0.10, e * 0.5 + n * 0.75 ) * wearK.y;
	if ( wearK.z > 0.0 ) w *= 1.0 - clamp( length( abs( rpPos.xy ) - wearOuter.xy ) / wearK.z, 0.0, 1.0 );
	return w;
}
`;
  function addDetail(mat, tex, sizeM, kN, kR, k2 = [0, 0], tile = TILE, wear = null) {
    if (!tex || !mat.normalMap) return mat;
    const chunk = THREE.ShaderChunk.normal_fragment_maps, mark = 'mapN.xy *= normalScale;';
    if (!chunk.includes(mark)) { console.warn('[radiopost50] слой мелкой фактуры не подключён: другой шейдер three.js'); return mat; }
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.detailN = { value: tex.n }; sh.uniforms.detailO = { value: tex.o };
      sh.uniforms.detailRep = { value: new THREE.Vector2(sizeM[0] / tile, sizeM[1] / tile) }; sh.uniforms.detailK = { value: new THREE.Vector4(kN, kR, k2[0], k2[1]) };
      sh.uniforms.detailMask = { value: new THREE.Vector2(sizeM[0] / 0.09, sizeM[1] / 0.09) };
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', '#include <common>' + DETAIL_GLSL)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>' + DETAIL_ROUGH)
        .replace('#include <normal_fragment_maps>', chunk.replace(mark, mark + DETAIL_NORMAL));
      if (wear) {
        const hl = (i) => { const q = wear.holes && wear.holes[i]; return new THREE.Vector4(q ? q[0] : 0, q ? q[1] : 0, q ? q[2] : 0, q ? q[3] : 0); };
        sh.uniforms.wearOuter = { value: new THREE.Vector4(wear.outer[0], wear.outer[1], wear.outer[2], 0) }; sh.uniforms.wearHoleA = { value: hl(0) }; sh.uniforms.wearHoleB = { value: hl(1) };
        sh.uniforms.wearK = { value: new THREE.Vector4(1 / wear.width, wear.k, wear.corner || 0, wear.thr) }; sh.uniforms.wearCol = { value: wear.col };
        sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>' + WEAR_VERT).replace('#include <begin_vertex>', '#include <begin_vertex>\n\trpPos = position;');
        sh.fragmentShader = sh.fragmentShader
          .replace('#include <common>', '#include <common>' + WEAR_GLSL)
          .replace('#include <color_fragment>', '#include <color_fragment>\n\trpW = rpWear(); diffuseColor.rgb = mix( diffuseColor.rgb, wearCol, rpW );')
          .replace(DETAIL_ROUGH, DETAIL_ROUGH + '\n\troughnessFactor = mix( roughnessFactor, 0.38, rpW );')
          .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n\tmetalnessFactor = mix( metalnessFactor, 1.0, rpW );');
      }
    };
    mat.customProgramCacheKey = () => (wear ? 'rp50-detail-wear' : 'rp50-detail');
    return mat;
  }
  // Крашеная сталь с общей картой (set) на плоскости размером sizeM; без карт — ровная краска.
  // Лицевые панели — мелкофактурная эмаль радиоаппаратуры (плитка 12 мм); корпус (боковины, крышка, зад) — «муар»,
  // морщинистая чёрная краска приборных корпусов (плитка 25 мм). Фактура видна и вплотную, и с расстояния.
  const painted = (set, sizeM, col = 0x2a2b2d, wrinkle = false) => !M ? phys({ color: col, roughness: 0.5, metalness: 0 })
    : addDetail(phys({ map: set.a, normalMap: set.n, normalScale: new THREE.Vector2(0.9, 0.9), roughnessMap: set.o, roughness: 1, metalnessMap: set.o, metalness: 1, aoMap: set.o, aoMapIntensity: 1 }),
      wrinkle ? M.wrinkle : M.paint, sizeM, wrinkle ? 0.5 : 1.0, wrinkle ? 0.16 : 0.24, wrinkle ? [0.10, 0.04] : [0.35, 0.10], wrinkle ? 0.025 : 0.012);   // «муар» — мягко
  // шлифованный анодированный алюминий (окантовка, юбка ручки); UV детали — в метрах
  const flatN = (() => { const c = mkCanvas(4, 4), q = c.getContext('2d'); q.fillStyle = 'rgb(128,128,255)'; q.fillRect(0, 0, 4, 4); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; disposables.push(t); return t; })();
  const tiled = (tex, sizeM, base, kN, kR, wear = null) => !M ? phys(base) : addDetail(phys(Object.assign({ normalMap: flatN }, base)), tex, sizeM, kN, kR, [kN * 0.4, kR * 0.4], TILE, wear);
  // Вид TR-C (выбор автора 01.12): рамки приборов (шкала с прибором, экран, вольтметр) — бирюзовый анодированный алюминий, как кольца ручек;
  // тонкая окантовка секций — оливковая эмаль, как боковины. У кромок покрытие стёрто до металла.
  const BARE = new THREE.Color(0.46, 0.46, 0.48);
  const tealFrame = (hw, hh, r, holes) => tiled(M && M.alu, [1, 1], { color: new THREE.Color(0.010, 0.072, 0.088), roughness: 0.38, metalness: 1 }, 0.45, 0.2, { outer: [hw, hh, r], holes, width: 0.0011, k: 0.85, thr: 1.035, col: BARE });
  const trimFrame = (hw, hh, r, band) => o.trim === 'steel' ? tiled(M && M.alu, [1, 1], { color: new THREE.Color(0.22, 0.22, 0.23), roughness: 0.42, metalness: 1 }, 0.5, 0.22)
    : tiled(M && M.paint, [1, 1], { color: new THREE.Color(0.040, 0.038, 0.014), roughness: 0.5, metalness: 0 }, 0.5, 0.2, { outer: [hw, hh, r], holes: [[0, 0, hw - band, hh - band]], width: 0.0009, k: 0.8, thr: 0.985, corner: 0.014, col: BARE });
  const mAlu = tiled(M && M.alu, [1, 1], { color: new THREE.Color(0.74, 0.74, 0.75), roughness: 0.34, metalness: 1 }, 0.5, 0.22);
  const mKnob = tiled(M && M.paint, [1, 1], { color: 0x0b0b0c, roughness: 0.38, metalness: 0 }, 0.35, 0.16);
  // Вид AC-F (выбор автора 01.12). Клавиши: чёрный корпус и линза одной картой (клетка — 24 × 15 мм), свечение — отдельная карта,
  // его сила идёт за питанием. Ручки: лицо — фото чёрного пластика со следами пальцев; юбка и кольцо колеса — бирюзовый
  // анодированный алюминий (шлифовка вокруг оси, у кромки стёрт до металла), на юбке — охристая дуга; риска ручки — охра.
  const mKey = M ? addDetail(phys({ map: M.keys.a, normalMap: M.keys.n, normalScale: new THREE.Vector2(1.0, 1.0), roughnessMap: M.keys.o, roughness: 1, metalness: 0,
      emissive: new THREE.Color(1, 1, 1), emissiveMap: M.keysE, emissiveIntensity: 0 }), M.paint, [0.096, 0.015], 0.12, 0.05)
    : phys({ color: 0x8a6a2c, roughness: 0.4, metalness: 0, emissive: new THREE.Color(1.0, 0.7, 0.3), emissiveIntensity: 0 });
  const mKnobTop = M ? addDetail(phys({ map: M.knobTop.a, normalMap: M.knobTop.n, normalScale: new THREE.Vector2(1.0, 1.0), roughnessMap: M.knobTop.o, roughness: 1, metalness: 0 }), M.paint, [0.05, 0.05], 0.25, 0.10)
    : phys({ color: 0x0b0b0c, roughness: 0.42, metalness: 0 });
  const mSkirt = M ? addDetail(phys({ map: M.skirt.a, normalMap: M.skirt.n, normalScale: new THREE.Vector2(1.0, 1.0), roughnessMap: M.skirt.o, roughness: 1, metalnessMap: M.skirt.o, metalness: 1 }), M.alu, [0.17, 0.085], 0.22, 0.10)
    : phys({ color: 0x1f5c63, roughness: 0.36, metalness: 0.9 });
  const mOchre = phys({ color: 0xb08a3a, roughness: 0.5, metalness: 0 });
  const OLIVE = 0x4f4f36;                                                                            // без карт: олива служебных зон
  const mBlackMetal = tiled(M && M.alu, [1, 1], { color: 0x0e0e0f, roughness: 0.42, metalness: 0.75 }, 0.35, 0.14);   // чёрный анодированный алюминий (рёбра охлаждения)
  const mCable = phys({ color: 0x0c0c0c, roughness: 0.6, metalness: 0 }), mCableGrey = phys({ color: 0x4a4c4f, roughness: 0.55, metalness: 0 });
  const mRed = phys({ color: 0x7a0f0c, roughness: 0.4, metalness: 0 }), mWhite = phys({ color: 0xcfccc4, roughness: 0.5, metalness: 0 });
  const mBlack = tiled(M && M.paint, [1, 1], { color: 0x101011, roughness: 0.5, metalness: 0 }, 0.4, 0.14);
  const mChrome = tiled(M && M.alu, [1, 1], { color: new THREE.Color(0.86, 0.86, 0.87), roughness: 0.16, metalness: 1 }, 0.3, 0.1);
  const mHole = basic({ color: 0x030303 });
  const mGlass = phys({ color: 0xffffff, roughness: 0.06, metalness: 0, transparent: true, opacity: 0.1, depthWrite: false, ior: 1.5, specularIntensity: 1 });
  const mRubber = phys({ color: 0x0c0c0c, roughness: 0.85, metalness: 0 });

  // ---------- геометрия: помощники ----------
  let tris = 0, meshes = 0;
  const mesh = (geo, mat, name, parent = root, cast = true) => {
    const m = new THREE.Mesh(geo, mat); if (name) m.name = name; m.castShadow = cast; m.receiveShadow = true;
    parent.add(m); tris += geo.index ? geo.index.count / 3 : geo.attributes.position.count / 3; meshes++; disposables.push(geo); return m;
  };
  const rr = (w, h, r) => { const s = new THREE.Shape(), x = -w / 2, y = -h / 2; r = Math.min(r, w / 2, h / 2);
    s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0, false); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2, false);
    s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI, false); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5, false); return s; };
  // пластина w × h толщиной t, лицом к +Z (лицевая плоскость z = 0); UV — 0…1 по лицу; holes — [Shape]
  const plateGeo = (w, h, t, r, bev = 0.0005, holes = [], uvMeters = false) => {
    const s = rr(w, h, r); for (const hl of holes) s.holes.push(hl);
    const g = new THREE.ExtrudeGeometry(s, { depth: t - 2 * bev, bevelEnabled: bev > 0, bevelThickness: bev, bevelSize: bev, bevelSegments: 2, curveSegments: 8 });
    g.translate(0, 0, -(t - bev));
    const uv = g.attributes.uv, p = g.attributes.position;
    for (let i = 0; i < uv.count; i++) uvMeters ? uv.setXY(i, p.getX(i) + p.getZ(i), p.getY(i) + p.getZ(i) * 0.7) : uv.setXY(i, (p.getX(i) + p.getZ(i)) / w + 0.5, (p.getY(i) + p.getZ(i) * 0.7) / h + 0.5);   // на торце UV идёт по толщине: фактура не тянется полосами
    return g;
  };
  const frameGeo = (w, h, r, band, t) => plateGeo(w, h, t, r, 0.0003, [rr(w - 2 * band, h - 2 * band, Math.max(0.0005, r - band))], true);
  const boxUV = (g) => { const uv = g.attributes.uv, p = g.attributes.position, n = g.attributes.normal;   // UV граней коробки — в метрах
    for (let i = 0; i < uv.count; i++) { const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)); ax > 0.5 ? uv.setXY(i, p.getZ(i), p.getY(i)) : ay > 0.5 ? uv.setXY(i, p.getX(i), p.getZ(i)) : uv.setXY(i, p.getX(i), p.getY(i)); } return g; };
  const lathe = (pts, seg = SEG) => { const g = new THREE.LatheGeometry(pts.map((p) => new THREE.Vector2(p[0] * MM, p[1] * MM)), seg); g.rotateX(Math.PI / 2);
    const uv = g.attributes.uv, p = g.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, Math.atan2(p.getY(i), p.getX(i)) / 6.2832 * 0.2 + 0.5, p.getZ(i) + Math.hypot(p.getX(i), p.getY(i))); return g; };

  // Винт: головка телом вращения, сверху — фото головки (клетка карты screws_*: 0 — чёрный крестовой, 1 — оцинкованный
  // крестовой, 2 — чёрный под шестигранник). Каждый винт повёрнут по-своему.
  const mScrew = [0, 1, 2].map((k) => M ? phys({ map: M.screws.a, normalMap: M.screws.n, normalScale: new THREE.Vector2(1.4, 1.4), roughness: k === 1 ? 0.34 : 0.48, metalness: k === 1 ? 0.9 : 0.4 })
    : phys({ color: k === 1 ? 0xb8b8b4 : 0x141414, roughness: 0.45, metalness: k === 1 ? 0.9 : 0.4 }));
  const screwGeo = {};
  const screw = (parent, name, kind, r, pos, rot) => {            // r — радиус головки, м; rot — куда смотрит головка (по умолчанию +Z)
    const key = kind + ':' + r;
    if (!screwGeo[key]) { const prof = kind === 2 ? [[r, 0], [r, r * 0.86], [r * 0.9, r * 0.98], [0, r * 0.98]] : [[r, 0], [r, r * 0.12], [r * 0.93, r * 0.36], [r * 0.7, r * 0.52], [r * 0.3, r * 0.6], [0, r * 0.6]];
      const g = new THREE.LatheGeometry(prof.map((p) => new THREE.Vector2(p[0], p[1])), 22); g.rotateX(Math.PI / 2);
      const uv = g.attributes.uv, p = g.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, (kind + 0.5 + p.getX(i) / (2.15 * r)) / 3, 0.5 + p.getY(i) / (2.15 * r)); screwGeo[key] = g; disposables.push(g); }
    const m = new THREE.Mesh(screwGeo[key], mScrew[kind]); m.name = name; m.position.copy(pos); if (rot) m.rotation.copy(rot); m.rotateZ(rng() * 6.2832); m.castShadow = true; m.receiveShadow = true;
    m.raycast = () => {}; parent.add(m); tris += 88; meshes++; return m;
  };
  // кабель: труба по плавной кривой через точки
  const cable = (pts, r, mat, name, parent = root) => { const c = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.5); const m = mesh(new THREE.TubeGeometry(c, Math.max(24, pts.length * 14), r, 10, false), mat, name, parent); m.raycast = () => {}; return m; };

  // ---------- корпуса трёх приборов ----------
  const mCover = painted(M && M.cover, [W, D], OLIVE, true);
  const mBack = painted(M && M.back, [W, H], 0x161718, true);
  const backUV = (m, yc, h) => { const uv = m.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, (uv.getY(i) - 0.5) * h / H + 0.5 + yc / H); };
  const mBody = M ? phys({ color: 0x1a1b1c, roughness: 0.6, metalness: 0 }) : phys({ color: 0x1f2022, roughness: 0.6 });
  const hole = (x0, x1, y0, y1, r = 0.002) => { const p = rr((x1 - x0) * MM, (y1 - y0) * MM, r); return new THREE.Path(p.getPoints(16).map((v) => new THREE.Vector2(v.x + (x0 + x1) / 2 * MM, v.y + (y0 + y1) / 2 * MM))); };
  const unit = (name, yc, hmm, set, holes = []) => {
    const h = hmm * MM, g = new THREE.Group(); g.name = name; g.position.set(0, yc, 0); root.add(g);
    mesh(new THREE.BoxGeometry(W - 0.04, h - 0.002, D - 0.026), mBody, name + '_body', g).position.z = -0.011;   // перед корпуса утоплен: за панелью — шкала, приборы, экран
    mesh(plateGeo(W, h, 0.003, 0.004, 0.0005, holes), painted(set, [W, h]), name + '_front', g).position.z = zF;
    const back = mesh(plateGeo(W, h, 0.002, 0.002), mBack, name + '_back', g); back.rotation.y = Math.PI; back.position.z = -zF; backUV(back, yc, h);
    { const e = L.screwsFront * MM; for (const sx of [-1, 1]) for (const sy of [-1, 1]) {                            // винты панелей: спереди чёрные, сзади оцинкованные
        screw(g, name + '_screw_f', 0, 0.0028, new THREE.Vector3(sx * (W / 2 - e), sy * (h / 2 - e), zF + 0.0001));
        screw(g, name + '_screw_b', 1, 0.0028, new THREE.Vector3(sx * (W / 2 - e), sy * (h / 2 - e), -zF - 0.0001), new THREE.Euler(0, Math.PI, 0)); } }
    mesh(frameGeo(W + 0.0012, h + 0.0012, 0.0046, 0.0016, 0.0012), trimFrame((W + 0.0012) / 2, (h + 0.0012) / 2, 0.0046, 0.0016), name + '_trim', g).position.z = zF + 0.0005;   // тонкая окантовка лица: оливковая эмаль
    return g;
  };
  const yLow = (yREC + L.rec * MM / 2 + yPSU - L.psu * MM / 2) / 2, hLow = (L.rec + L.gap + L.psu) * MM;   // общая карта двух нижних панелей
  // у двух нижних панелей — одна карта: UV каждой панели пересчитывается в её долю
  const lowUV = (m, yc, h) => { const uv = m.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, (uv.getY(i) - 0.5) * h / hLow + 0.5 + (yc - yLow) / hLow); };
  const gRX = unit('receiver', yRX, L.rx, M && M.rx, [hole(L.scale.x0, L.scale.x1, L.scale.y0, L.scale.y1), hole(L.meterSig.x0, L.meterSig.x1, L.meterSig.y0, L.meterSig.y1)]);
  const gREC = unit('recorder', yREC, L.rec, M && M.low, [hole(L.screen.x0, L.screen.x1, -L.screen.h / 2, L.screen.h / 2)]); lowUV(gREC.getObjectByName('recorder_front'), yREC, L.rec * MM);
  const gPSU = unit('psu', yPSU, L.psu, M && M.low, [hole(L.meterPsu.x - L.meterPsu.w / 2, L.meterPsu.x + L.meterPsu.w / 2, L.meterPsu.y - L.meterPsu.h / 2, L.meterPsu.y + L.meterPsu.h / 2)]); lowUV(gPSU.getObjectByName('psu_front'), yPSU, L.psu * MM);
  // крышка и дно, тёмные прокладки между приборами
  { const lid = new THREE.BoxGeometry(W, 0.002, D); const uv = lid.attributes.uv, p = lid.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, p.getX(i) / W + 0.5, -p.getZ(i) / D + 0.5);
    mesh(lid, mCover, 'lid').position.y = H / 2 + 0.001; mesh(lid.clone(), mCover, 'bottom').position.y = -H / 2 - 0.001;
    for (const y of [yRX - L.rx * MM / 2 - L.gap * MM / 2, yPSU + L.psu * MM / 2 + L.gap * MM / 2]) mesh(new THREE.BoxGeometry(W - 0.006, L.gap * MM, D - 0.008), mHole, 'gap', root, false).position.set(0, y, -0.001); }

  // ---------- боковины (MT-C): стальные пластины с вырезом для руки ----------
  {
    const C = L.cheek, d = C.d * MM, h = C.h * MM, hole = rr(C.hole.w * MM, C.hole.h * MM, C.hole.h * MM / 2); hole.translate = null;
    const mk = (side) => {
      const hs = new THREE.Path(); { const w = C.hole.w * MM, hh = C.hole.h * MM, r = hh / 2, cx = -side * C.hole.z * MM, cy = C.hole.y * MM;   // вырез ближе к заду
        hs.moveTo(cx - w / 2 + r, cy - r); hs.lineTo(cx + w / 2 - r, cy - r); hs.absarc(cx + w / 2 - r, cy, r, -Math.PI / 2, Math.PI / 2, false); hs.lineTo(cx - w / 2 + r, cy + r); hs.absarc(cx - w / 2 + r, cy, r, Math.PI / 2, Math.PI * 1.5, false); }
      const s = rr(d, h, 0.006); s.holes.push(hs);
      const g = new THREE.ExtrudeGeometry(s, { depth: L.tC * MM - 0.001, bevelEnabled: true, bevelThickness: 0.0005, bevelSize: 0.0005, bevelSegments: 2, curveSegments: 10 });
      g.translate(0, 0, -(L.tC * MM - 0.0005));
      const uv = g.attributes.uv, p = g.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, side * (p.getX(i) + p.getZ(i)) / d + 0.5, (p.getY(i) + p.getZ(i) * 0.7) / h + 0.5);
      const m = mesh(g, painted(M && M.cheek, [d, h], OLIVE, true), side > 0 ? 'cheek_right' : 'cheek_left');
      m.rotation.y = side * Math.PI / 2; m.position.set(side * (W / 2 + L.tC * MM), 0, 0.004);
      // винты заподлицо
      for (const [zz, yy] of [[0.11, 0.17], [-0.11, 0.17], [0.11, 0.02], [-0.11, 0.02], [0.11, -0.16], [-0.11, -0.16]]) {
        screw(root, 'cheek_screw', 2, 0.0042, new THREE.Vector3(side * (W / 2 + L.tC * MM + 0.0001), yy, zz + 0.004), new THREE.Euler(0, side * Math.PI / 2, 0)); }
    };
    mk(1); mk(-1);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) mesh(new THREE.CylinderGeometry(0.011, 0.012, 0.006, 24), mRubber, 'foot').position.set(sx * (W / 2 - 0.03), -H / 2 - 0.005, sz * (D / 2 - 0.035));
  }

  // ---------- приёмник ----------
  let mScaleMat, mMeterSig, mMeterPsu, mLamp, mScreen;
  const rx = (x, y, z = 0) => new THREE.Vector3(x * MM, y * MM, zF + z * MM);
  const face = (w, h) => new THREE.PlaneGeometry(w, h);
  {
    const B = L.bezel, bw = (B.x1 - B.x0) * MM, bh = (B.y1 - B.y0) * MM, bc = rx((B.x0 + B.x1) / 2, (B.y0 + B.y1) / 2);
    // окантовка окна: рамка с перемычкой между шкалой и прибором
    const S = L.scale, Mt = L.meterSig, win = (x0, x1, y0, y1, r) => { const p = rr((x1 - x0) * MM, (y1 - y0) * MM, r); const q = new THREE.Path(p.getPoints(24).map((v) => new THREE.Vector2(v.x + ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) * MM, v.y + ((y0 + y1) / 2 - (B.y0 + B.y1) / 2) * MM))); return q; };
    const bz = mesh(plateGeo(bw, bh, 0.0045, 0.005, 0.0008, [win(S.x0, S.x1, S.y0, S.y1, 0.002), win(Mt.x0, Mt.x1, Mt.y0, Mt.y1, 0.002)], true), tealFrame(bw / 2, bh / 2, 0.005, [[((S.x0 + S.x1) / 2 - (B.x0 + B.x1) / 2) * MM, ((S.y0 + S.y1) / 2 - (B.y0 + B.y1) / 2) * MM, (S.x1 - S.x0) / 2 * MM, (S.y1 - S.y0) / 2 * MM], [((Mt.x0 + Mt.x1) / 2 - (B.x0 + B.x1) / 2) * MM, ((Mt.y0 + Mt.y1) / 2 - (B.y0 + B.y1) / 2) * MM, (Mt.x1 - Mt.x0) / 2 * MM, (Mt.y1 - Mt.y0) / 2 * MM]]), 'bezel', gRX); bz.position.copy(bc).setZ(zF + 0.0027);
    // шкала: карта за стеклом, красная стрелка перед ней, карандашные метки — на стекле
    const sw = (S.x1 - S.x0) * MM, sh = (S.y1 - S.y0) * MM, sc = rx((S.x0 + S.x1) / 2, (S.y0 + S.y1) / 2);
    mScaleMat = new THREE.MeshStandardMaterial({ map: M ? M.scale : null, color: M ? 0xcfcfcf : 0xe8e0c8, roughness: 0.7, metalness: 0, emissive: new THREE.Color(1.0, 0.86, 0.62), emissiveMap: M ? M.scale : null, emissiveIntensity: 0 }); disposables.push(mScaleMat);
    mesh(face(sw + 0.004, sh + 0.004), mScaleMat, 'scale', gRX, false).position.copy(sc).setZ(zF - 0.006);
    mesh(new THREE.BoxGeometry(sw + 0.006, sh + 0.006, 0.0005), mHole, 'scale_well', gRX, false).position.copy(sc).setZ(zF - 0.0068);
    const ptr = mesh(new THREE.BoxGeometry(0.0009, sh + 0.002, 0.0006), basic({ color: 0xc8261c }), 'pointer', gRX, false); ptr.position.copy(sc).setZ(zF - 0.0035); ptr.raycast = () => {};
    mesh(face(sw, sh), mGlass, 'scale_glass', gRX, false).position.copy(sc).setZ(zF + 0.0004);
    if (M) { const mm = basic({ map: M.marks, transparent: true, depthWrite: false, toneMapped: true }); const pm = mesh(face(sw, sh), mm, 'scale_marks', gRX, false); pm.position.copy(sc).setZ(zF + 0.0006); pm.renderOrder = 3; pm.raycast = () => {}; }
    // прибор уровня сигнала
    const mw = (Mt.x1 - Mt.x0) * MM, mh = (Mt.y1 - Mt.y0) * MM, mc = rx((Mt.x0 + Mt.x1) / 2, (Mt.y0 + Mt.y1) / 2);
    mMeterSig = new THREE.MeshStandardMaterial({ map: M ? M.meterSig : null, color: M ? 0xcfcfcf : 0xd9b36a, roughness: 0.7, emissive: new THREE.Color(1.0, 0.62, 0.22), emissiveMap: M ? M.meterSig : null, emissiveIntensity: 0 }); disposables.push(mMeterSig);
    mesh(face(mw + 0.004, mh + 0.004), mMeterSig, 'meter_sig', gRX, false).position.copy(mc).setZ(zF - 0.006);
    const ns = new THREE.Group(); ns.name = 'meter_sig_needle'; ns.position.copy(mc).setY(mc.y - mh * 0.42).setZ(zF - 0.0045); gRX.add(ns);
    mesh(new THREE.BoxGeometry(0.0005, mh * 0.78, 0.0003).translate(0, mh * 0.39, 0), basic({ color: 0x151515 }), 'meter_sig_needle_bar', ns, false).raycast = () => {};
    mesh(face(mw, mh), mGlass, 'meter_sig_glass', gRX, false).position.copy(mc).setZ(zF + 0.0004);
  }
  // ручка настройки: бирюзовая юбка с охристой дугой и чёрная ручка с ямкой под палец и охристой риской
  // кольцо-юбка: тело вращения, карта — видом спереди (клетка 0 — с дугой, 1 — без)
  const skirtGeo = (prof, R, cell) => { const g = lathe(prof); const uv = g.attributes.uv, p = g.attributes.position;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, (cell + 0.5 + p.getX(i) / (2.03 * R * MM)) / 2, 0.5 + p.getY(i) / (2.03 * R * MM)); return g; };
  const dial = (name, parent, pos, r, hh, skirt) => {
    const g = new THREE.Group(); g.name = name; g.position.copy(pos); parent.add(g);
    if (skirt) mesh(skirtGeo([[skirt, 0], [skirt, 1.2], [skirt - 1.5, 2.6], [r + 3.2, 5.2], [r + 1.2, 6.0], [r + 0.6, 6.0]], skirt, 0), mSkirt, name + '_skirt', parent).position.copy(pos);
    const z0 = skirt ? 5.6 : 0.5;
    const side = [[r - 0.2, z0], [r, z0 + 0.8], [r, hh - 2.2], [r - 0.8, hh - 0.8], [r - 2.2, hh]];
    const gs = lathe(side, SEG * 2); { const nrm = gs.attributes.normal, p = gs.attributes.position;   // насечка по краю: нормали «гармошкой»
      for (let i = 0; i < nrm.count; i++) { const a = Math.atan2(p.getY(i), p.getX(i)), k = Math.sin(a * 46) * 0.55, rx_ = Math.hypot(nrm.getX(i), nrm.getY(i)); if (rx_ > 0.6) { const ca = Math.cos(a + k), sa = Math.sin(a + k); nrm.setXYZ(i, ca * rx_, sa * rx_, nrm.getZ(i)); } } }
    mesh(gs, mKnob, name + '_side', g);
    const rt = (r - 2.2) * MM, faceUV = (geo) => { const uv = geo.attributes.uv, p = geo.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, p.getX(i) / (2 * rt) + 0.5, p.getY(i) / (2 * rt) + 0.5); return geo; };   // лицо — фото одним кругом
    const dr = r * 0.26, dd = r * 0.58, top = new THREE.Shape(); top.absarc(0, 0, rt, 0, Math.PI * 2, false); const hp = new THREE.Path(); hp.absarc(0, dd * MM, dr * MM, 0, Math.PI * 2, true); top.holes.push(hp);
    mesh(faceUV(new THREE.ShapeGeometry(top, 40)), mKnobTop, name + '_top', g).position.z = hh * MM;
    const dish = []; for (let i = 8; i >= 0; i--) { const t = i / 8; dish.push([dr * t, hh - dr * 0.34 * (1 - t * t)]); }   // от края к центру: нормали — наружу, к пальцу
    const gd = lathe(dish, 28); gd.translate(0, dd * MM, 0); mesh(faceUV(gd), mKnobTop, name + '_dimple', g);
    if (skirt) { const a = -Math.PI / 4, rad = r * 0.70 * MM, il = mesh(new THREE.BoxGeometry(0.0012, r * 0.30 * MM, 0.0002), mOchre, name + '_index', g);   // риска: охристая вставка
      il.position.set(Math.cos(a) * rad, Math.sin(a) * rad, hh * MM + 0.00003); il.rotation.z = a - Math.PI / 2; }
    return g;
  };
  const knob = dial('knob_tune', gRX, rx(L.knob.x, L.knob.y), L.knob.r, L.knob.h, L.knob.skirt);
  // переключатель «РУЧН. / ПОИСК»: гайка, втулка, рычажок
  const lever = new THREE.Group();
  {
    const p = rx(L.sw.x, L.sw.y), g = new THREE.Group(); g.name = 'sw_mode'; g.position.copy(p); gRX.add(g);
    mesh(lathe([[8.2, 0], [8.2, 0.5], [7.6, 0.7], [4.2, 0.7]], 28), mChrome, 'sw_mode_washer', g);                                  // шайба
    mesh(lathe([[6.6, 0.7], [6.6, 2.4], [5.9, 3.0], [3.9, 3.0]], 6), mChrome, 'sw_mode_nut', g);                                      // гайка с фаской
    { const th = [[3.7, 3.0]]; for (let i = 0; i < 6; i++) th.push([3.75, 3.1 + i * 0.55], [3.35, 3.38 + i * 0.55]); th.push([3.2, 6.6], [2.4, 6.9], [0, 6.9]); mesh(lathe(th, 24), mChrome, 'sw_mode_bush', g); }   // резьбовая втулка
    lever.position.z = 0.0058; g.add(lever);
    mesh(lathe([[1.25, 0], [1.2, 2.5], [1.5, 6.0], [2.25, 10.5], [2.45, 12.6], [2.2, 14.0], [1.4, 14.9], [0, 15.2]], 20), mChrome, 'sw_mode_lever', lever);   // рычажок-«бита»
  }
  // решётка динамика: отверстия (тёмные донышки), кромки — в карте панели
  {
    const G = L.grille, list = []; const nx = Math.floor((G.x1 - G.x0) / G.pitch), ny = Math.floor((G.y1 - G.y0) / G.pitch);
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) list.push([G.x0 + (G.x1 - G.x0 - nx * G.pitch) / 2 + i * G.pitch, G.y0 + (G.y1 - G.y0 - ny * G.pitch) / 2 + j * G.pitch]);
    const im = new THREE.InstancedMesh(new THREE.CircleGeometry(G.r * MM, 12), mHole, list.length), m4 = new THREE.Matrix4();
    list.forEach((q, i) => { m4.makeTranslation(q[0] * MM, q[1] * MM, zF + 0.00012); im.setMatrixAt(i, m4); }); im.name = 'grille_holes'; im.raycast = () => {}; gRX.add(im); disposables.push(im.geometry); tris += list.length * 12; meshes++;
    root.userData.grille = list;
  }
  // табличка монтажника
  { const P = L.plate, g = new THREE.Group(); g.name = 'plate_installer'; g.position.copy(rx(P.x, P.y, 0.9)); gRX.add(g);
    const pm = M ? addDetail(phys({ map: M.plateSet.a, normalMap: M.plateSet.n, normalScale: new THREE.Vector2(1.2, 1.2), roughnessMap: M.plateSet.o, roughness: 1, metalnessMap: M.plateSet.o, metalness: 1 }), M.alu, [P.w * MM, P.h * MM], 0.35, 0.14)
      : phys({ color: 0xb9b9b4, roughness: 0.4, metalness: 0.85 });
    mesh(plateGeo(P.w * MM, P.h * MM, 0.0012, 0.002, 0.0003), pm, 'plate_installer_face', g);
    mesh(frameGeo(P.w * MM - 0.0016, P.h * MM - 0.0016, 0.0014, 0.0009, 0.00035), mAlu, 'plate_installer_border', g).position.z = 0.0003;   // выпуклый бортик
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) { const rp = new THREE.Vector3(sx * (P.w / 2 - 3.6) * MM, sy * (P.h / 2 - 3.6) * MM, 0);
      mesh(lathe([[1.75, 0], [1.7, 0.35], [1.3, 0.7], [0.6, 0.88], [0, 0.92]], 16), mAlu, 'plate_rivet', g).position.copy(rp); } }

  // ---------- регистратор RL-2 ----------
  const keys = {}, K = L.keys, halos = [];
  let screenCanvas = null, screenTex = null;
  {
    const S = L.screen, sw = (S.x1 - S.x0) * MM, sh = S.h * MM, p = new THREE.Vector3((S.x0 + S.x1) / 2 * MM, 0, zF);
    mesh(frameGeo(sw + 0.012, sh + 0.012, 0.003, 0.0055, 0.0022), tealFrame(sw / 2 + 0.006, sh / 2 + 0.006, 0.003, [[0, 0, sw / 2 + 0.0005, sh / 2 + 0.0005]]), 'screen_bezel', gREC).position.copy(p).setZ(zF + 0.0012);
    screenCanvas = mkCanvas(1024, Math.round(1024 * S.h / (S.x1 - S.x0))); { const q = screenCanvas.getContext('2d'); q.fillStyle = '#0a140c'; q.fillRect(0, 0, screenCanvas.width, screenCanvas.height); }
    screenTex = new THREE.CanvasTexture(screenCanvas); screenTex.colorSpace = THREE.SRGBColorSpace; screenTex.anisotropy = o.anisotropy; disposables.push(screenTex);
    mScreen = basic({ map: screenTex, toneMapped: false }); const sm = mesh(face(sw + 0.002, sh + 0.002), mScreen, 'screen', gREC, false); sm.position.copy(p).setZ(zF - 0.0012);
    mesh(face(sw + 0.002, sh + 0.002), mGlass, 'screen_glass', gREC, false).position.copy(p).setZ(zF + 0.0002);
    // светящиеся клавиши: чёрный корпус с фаской, сверху — линза (выступает на 1 мм); цвета: переходы — охра, пуск — бирюза, метка — кремовая
    const KZ = 0.0024, GLOW = [[1.0, 0.60, 0.20], [0.20, 0.95, 0.75], [1.0, 0.60, 0.20], [1.0, 0.92, 0.76]];
    const haloTex = (() => { const c = mkCanvas(128, 96), q = c.getContext('2d'), im = q.createImageData(128, 96), hw = K.lens[0] / 2, hh = K.lens[1] / 2, sx = (K.w + 16) / 128, sy = (K.h + 16) / 96;
      for (let y = 0; y < 96; y++) for (let x = 0; x < 128; x++) { const dx = Math.max(0, Math.abs((x + 0.5 - 64) * sx) - hw), dy = Math.max(0, Math.abs((y + 0.5 - 48) * sy) - hh), v = Math.exp(-Math.hypot(dx, dy) / 2.6), k = (y * 128 + x) * 4;
        im.data[k] = im.data[k + 1] = im.data[k + 2] = Math.round(255 * v * v); im.data[k + 3] = 255; }
      q.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; disposables.push(t); return t; })();
    for (const [i, name] of [[0, 'btn_prev'], [1, 'btn_play'], [2, 'btn_next'], [3, 'btn_mark']]) {
      const g = new THREE.Group(); g.name = name; g.position.set(K.x[i] * MM, K.y * MM, zF); gREC.add(g);
      const cellUV = (geo) => { const uv = geo.attributes.uv, p = geo.attributes.position;     // клетка карты — место клавиши; бока корпуса берут чёрный пластик с края клетки
        for (let q = 0; q < uv.count; q++) uv.setXY(q, (i + Math.min(0.985, Math.max(0.015, p.getX(q) / (K.w * MM) + 0.5))) / 4, Math.min(0.985, Math.max(0.015, p.getY(q) / (K.h * MM) + 0.5))); return geo; };
      { const kg = new THREE.ExtrudeGeometry(rr(K.w * MM - 0.0022, K.h * MM - 0.0022, 0.0016), { depth: 0.0034, bevelEnabled: true, bevelThickness: 0.0011, bevelSize: 0.0011, bevelSegments: 4, curveSegments: 8 });
        kg.translate(0, 0, -0.0034); mesh(cellUV(kg), mKey, name + '_cap', g).position.z = KZ - 0.0011; }
      { const lg = new THREE.ExtrudeGeometry(rr(K.lens[0] * MM, K.lens[1] * MM, 0.0012), { depth: 0.0005, bevelEnabled: true, bevelThickness: 0.0005, bevelSize: 0.0005, bevelSegments: 3, curveSegments: 8 });
        lg.translate(0, 0, -0.0005); const dz0 = lg.attributes.position; for (let q = 0; q < dz0.count; q++) dz0.setZ(q, Math.max(dz0.getZ(q), -0.0008));
        const uv = lg.attributes.uv, p = lg.attributes.position; for (let q = 0; q < uv.count; q++) uv.setXY(q, (i + p.getX(q) * 0.96 / (K.w * MM) + 0.5) / 4, p.getY(q) * 0.96 / (K.h * MM) + 0.5);   // бока линзы берут цвет линзы
        mesh(lg, mKey, name + '_lens', g).position.z = KZ + 0.0005; }
      mesh(face(K.w * MM + 0.0008, K.h * MM + 0.0008), mHole, name + '_well', gREC, false).position.set(K.x[i] * MM, K.y * MM, zF + 0.00012);
      { const hm = basic({ map: haloTex, color: new THREE.Color(GLOW[i][0], GLOW[i][1], GLOW[i][2]), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
        const h = mesh(face((K.w + 16) * MM, (K.h + 16) * MM), hm, name + '_halo', gREC, false); h.position.set(K.x[i] * MM, K.y * MM, zF + 0.0003); h.renderOrder = 2; h.raycast = () => {}; h.visible = false; halos.push(h); }
      keys[name] = { obj: g, travel: K.travel * MM };
    }
  }
  const jog = dial('jog', gREC, new THREE.Vector3(L.jog.x * MM, L.jog.y * MM, zF), L.jog.r, L.jog.h, 0);
  { const R = L.jog.r + L.jog.ring; mesh(skirtGeo([[R, 0], [R, 0.8], [R - 0.9, 1.7], [L.jog.r + 0.4, 3.0]], R, 1), mSkirt, 'jog_ring', gREC).position.set(L.jog.x * MM, L.jog.y * MM, zF); }   // бирюзовое кольцо колеса

  // ---------- блок питания ----------
  const needlePsu = new THREE.Group();
  {
    const S = L.slots, sg = new THREE.ShapeGeometry(rr(S.w * MM, S.h * MM, S.w * MM / 2), 6), n = S.n * S.rows.length, im = new THREE.InstancedMesh(sg, mHole, n), m4 = new THREE.Matrix4(); let k = 0;
    for (const ry of S.rows) for (let i = 0; i < S.n; i++) { m4.makeTranslation((S.x0 + i * S.pitch) * MM, ry * MM, zF + 0.00012); im.setMatrixAt(k++, m4); }
    im.name = 'psu_slots'; im.raycast = () => {}; gPSU.add(im); disposables.push(sg); tris += n * 12; meshes++;
    const Mp = L.meterPsu, mw = Mp.w * MM, mh = Mp.h * MM, mc = new THREE.Vector3(Mp.x * MM, Mp.y * MM, zF);
    mesh(frameGeo(mw + 0.008, mh + 0.008, 0.003, 0.004, 0.003), tealFrame(mw / 2 + 0.004, mh / 2 + 0.004, 0.003, [[0, 0, mw / 2, mh / 2]]), 'meter_psu_frame', gPSU).position.copy(mc).setZ(zF + 0.0022);
    mMeterPsu = new THREE.MeshStandardMaterial({ map: M ? M.meterPsu : null, color: M ? 0xffffff : 0xe9e6dc, roughness: 0.7, emissive: new THREE.Color(1.0, 0.95, 0.85), emissiveMap: M ? M.meterPsu : null, emissiveIntensity: 0 }); disposables.push(mMeterPsu);
    mesh(face(mw + 0.002, mh + 0.002), mMeterPsu, 'meter_psu', gPSU, false).position.copy(mc).setZ(zF - 0.005);
    mesh(new THREE.BoxGeometry(mw + 0.004, mh + 0.004, 0.0005), mHole, 'meter_psu_well', gPSU, false).position.copy(mc).setZ(zF - 0.0058);
    needlePsu.name = 'meter_psu_needle'; needlePsu.position.copy(mc).setY(mc.y - mh * 0.40).setZ(zF - 0.0038); gPSU.add(needlePsu);
    mesh(new THREE.BoxGeometry(0.0005, mh * 0.74, 0.0003).translate(0, mh * 0.37, 0), basic({ color: 0x151515 }), 'meter_psu_needle_bar', needlePsu, false).raycast = () => {};
    mesh(face(mw, mh), mGlass, 'meter_psu_glass', gPSU, false).position.copy(mc).setZ(zF + 0.0003);
    mLamp = phys({ color: new THREE.Color(0.05, 0.16, 0.05), roughness: 0.15, metalness: 0, transparent: true, opacity: 0.9, emissive: new THREE.Color(0.25, 1.0, 0.3), emissiveIntensity: 0 });
    const lp = new THREE.Vector3(L.lamp.x * MM, L.lamp.y * MM, zF);
    mesh(new THREE.SphereGeometry(L.lamp.r * MM, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2).rotateX(Math.PI / 2), mLamp, 'lamp_psu', gPSU, false).position.copy(lp);
    mesh(lathe([[L.lamp.r + 1.6, 0], [L.lamp.r + 1.6, 1.0], [L.lamp.r + 0.2, 1.4]], 24), mChrome, 'lamp_psu_ring', gPSU).position.copy(lp);
  }

  // ---------- антенна: выдвижной штырь на шарнире у заднего правого угла крышки ----------
  const ant = new THREE.Group(), antSec = [];
  {
    const A = L.antenna, base = new THREE.Vector3(A.x * MM, H / 2 + 0.008, A.z * MM); ant.name = 'antenna'; ant.position.copy(base); root.add(ant);
    mesh(new THREE.BoxGeometry(0.016, 0.006, 0.012), mBlack, 'antenna_base').position.set(base.x, H / 2 + 0.005, base.z);
    mesh(new THREE.CylinderGeometry(0.0052, 0.0052, 0.013, 20).rotateX(Math.PI / 2), mChrome, 'antenna_hinge').position.copy(base);
    const secL = A.len / A.n * MM;
    for (let i = 0; i < A.n; i++) { const r = (3.4 - i * 0.52) * MM, g = new THREE.Group(); g.name = 'antenna_sec' + i; (i ? antSec[i - 1] : ant).add(g);
      mesh(new THREE.CylinderGeometry(r, r, secL, 16).translate(0, secL / 2, 0), mChrome, 'antenna_sec' + i + '_tube', g); antSec.push(g); }
    mesh(new THREE.SphereGeometry(0.0026, 14, 10), mChrome, 'antenna_tip', antSec[A.n - 1]).position.y = secL + 0.0018;
  }
  // ---------- зад: разъёмы, рёбра охлаждения, сетевой ввод, клеммы, кабели ----------
  // Как у настоящей стойки: у приёмника — гнездо наружной антенны (кабель отсоединён, A-267), клемма земли, линейный выход и
  // вход питания; у регистратора — два входа (1 — эфир, 2 — AUX, пуст) и питание; у блока питания — рёбра охлаждения,
  // клеммы 13,8 В, предохранитель и сетевой ввод (шнур снят). Координаты: bx — вправо, если смотреть сзади; by — вверх.
  {
    const Bk = L.back, RB = new THREE.Euler(0, Math.PI, 0), G = new THREE.Group(); G.name = 'back_parts'; root.add(G);
    const bp = (yc, bx, by, off = 0) => new THREE.Vector3(-bx * MM, yc + by * MM, -zF - off * MM);
    const put = (geo, mat, name, p) => { const m = mesh(geo, mat, name, G); m.position.copy(p); m.rotation.copy(RB); m.raycast = () => {}; return m; };
    const rca = (name, p) => { put(lathe([[6.2, 0], [6.2, 1.6], [5.6, 2.0], [4.3, 2.0]], 6), mChrome, name + '_nut', p); put(lathe([[4.2, 2.0], [4.2, 9.5], [3.8, 10.0], [3.1, 10.0]], 20), mChrome, name + '_barrel', p);
      put(new THREE.CircleGeometry(0.003, 16), mHole, name + '_hole', p.clone().setZ(p.z - 0.0101)); put(lathe([[3.0, 9.2], [1.7, 9.2]], 16), mWhite, name + '_ins', p); };
    const dcJack = (name, p) => { put(lathe([[6.4, 0], [6.4, 1.4], [5.6, 1.8], [4.6, 1.8]], 20), mBlack, name + '_body', p); put(new THREE.CircleGeometry(0.0038, 16), mHole, name + '_hole', p.clone().setZ(p.z - 0.0019)); };
    const plugRca = (name, p, mat) => { put(lathe([[4.9, 10], [4.9, 22], [4.4, 30], [2.6, 33]], 18), mat, name + '_body', p); put(lathe([[4.6, 9.6], [4.6, 12.5]], 18), mChrome, name + '_ring', p); };
    const plugDc = (name, p) => put(lathe([[3.9, 1.8], [4.6, 3.0], [4.6, 13], [3.0, 17]], 16), mCable, name + '_body', p);
    // --- приёмник ---
    { const R = Bk.rx, a = bp(yRX, R.ant[0], R.ant[1]);
      put(plateGeo(0.0254, 0.0254, 0.0018, 0.0022, 0.0004, [], true), mChrome, 'ant_flange', a.clone().setZ(a.z - 0.0018));
      for (const sx of [-1, 1]) for (const sy of [-1, 1]) screw(G, 'ant_flange_screw', 1, 0.0019, new THREE.Vector3(a.x + sx * 0.0091, a.y + sy * 0.0091, a.z - 0.0019), RB);
      { const th = [[7.9, 1.8]]; for (let i = 0; i < 9; i++) th.push([8.0, 2.2 + i * 1.05], [7.45, 2.7 + i * 1.05]); th.push([7.6, 12.2], [6.6, 12.6]); put(lathe(th, 28), mChrome, 'ant_barrel', a); }
      put(lathe([[6.6, 12.4], [2.2, 12.4]], 24), mWhite, 'ant_insulator', a); put(new THREE.CircleGeometry(0.0022, 14), mHole, 'ant_pin_hole', a.clone().setZ(a.z - 0.01245));
      const gp = bp(yRX, R.gnd[0], R.gnd[1]);                                                     // клемма земли: шпилька с барашком
      put(lathe([[5.0, 0], [5.0, 0.8], [2.4, 0.8], [2.4, 11], [0, 11]], 16), mChrome, 'gnd_stud', gp); put(lathe([[4.6, 3.2], [4.6, 6.6], [2.5, 6.6]], 6), mChrome, 'gnd_nut', gp);
      put(new THREE.BoxGeometry(0.019, 0.0058, 0.0032), mChrome, 'gnd_wing', gp.clone().setZ(gp.z - 0.0052));
      rca('rx_out', bp(yRX, R.out[0], R.out[1])); dcJack('rx_dc', bp(yRX, R.dc[0], R.dc[1]));
      // вентиляционные прорези
      const V = R.vents, sg = new THREE.ShapeGeometry(rr(V.w * MM, V.h * MM, V.w * MM / 2), 6), im = new THREE.InstancedMesh(sg, mHole, V.n * V.rows.length), m4 = new THREE.Matrix4(), qb = new THREE.Quaternion().setFromEuler(RB); let k = 0;
      for (const ry of V.rows) for (let i = 0; i < V.n; i++) { m4.compose(bp(yRX, V.x0 + i * V.pitch, ry, 0.12), qb, new THREE.Vector3(1, 1, 1)); im.setMatrixAt(k++, m4); }
      im.name = 'rx_back_vents'; im.raycast = () => {}; G.add(im); disposables.push(sg); tris += V.n * 2 * 12; meshes++;
      // отсоединённый кабель наружной антенны: хвост с разъёмом свёрнут в три витка, стянут стяжкой и висит на скобе
      const cc = R.coil, pts = [], turns = 2.75, n = 90;
      for (let i = 0; i <= n; i++) { const t = i / n, ang = Math.PI * 0.5 + t * turns * Math.PI * 2, rad = cc[2] - 1.5 + 3 * Math.sin(t * 9);
        pts.push(bp(yRX, cc[0] + Math.cos(ang) * rad, cc[1] + Math.sin(ang) * rad, 9 + t * turns * 6.6)); }
      const end = pts[pts.length - 1].clone(); pts.push(end.clone().add(new THREE.Vector3(-0.012, -0.03, -0.003)), end.clone().add(new THREE.Vector3(-0.016, -0.062, -0.004)));   // хвост вниз, к разъёму
      cable(pts, 0.0031, mCable, 'antenna_cable', G);
      const pe = pts[pts.length - 1], pl = new THREE.Group(); pl.name = 'antenna_plug'; pl.position.copy(pe); pl.rotation.set(Math.PI / 2 + 0.08, 0, 0.25); G.add(pl);   // разъём PL-259 смотрит вниз
      mesh(lathe([[4.2, -2], [5.6, 0], [5.6, 9], [8.9, 9.6], [8.9, 21], [8.2, 21.6], [6.0, 21.6]], 28), mChrome, 'antenna_plug_body', pl).raycast = () => {};
      mesh(lathe([[5.9, 21.6], [5.9, 27], [1.2, 27], [1.2, 33], [0, 33.4]], 20), mChrome, 'antenna_plug_tip', pl).raycast = () => {};
      const cl = bp(yRX, R.clamp[0], R.clamp[1]);                                                 // скоба на винте и стяжка вокруг витков
      put(plateGeo(0.016, 0.03, 0.0012, 0.003, 0.0003, [], true), mAlu, 'cable_clamp_base', cl.clone().setZ(cl.z - 0.0012)); screw(G, 'cable_clamp_screw', 1, 0.0026, bp(yRX, R.clamp[0], R.clamp[1] + 9, 1.3), RB);
      { const t = new THREE.Mesh(new THREE.TorusGeometry(0.0125, 0.0012, 8, 28), mWhite); t.name = 'cable_tie'; t.position.copy(bp(yRX, cc[0], cc[1] + cc[2] - 0.5, 18)); t.rotation.set(0, Math.PI / 2, 0); t.scale.set(1.25, 0.62, 1); t.raycast = () => {}; G.add(t); disposables.push(t.geometry); meshes++; tris += 448; }
      put(new THREE.BoxGeometry(0.0052, 0.0044, 0.0036), mWhite, 'cable_tie_lock', bp(yRX, cc[0], cc[1] + cc[2] + 7.6, 18));
    }
    // --- регистратор ---
    { const R = Bk.rec; rca('rec_in1', bp(yREC, R.in1[0], R.in1[1])); rca('rec_in2', bp(yREC, R.in2[0], R.in2[1])); dcJack('rec_dc', bp(yREC, R.dc[0], R.dc[1])); }
    // --- блок питания ---
    { const R = Bk.psu, S = R.sink, sc = bp(yPSU, S[0], S[1]);
      put(new THREE.BoxGeometry(S[2] * MM, S[3] * MM, 0.004), mBlackMetal, 'sink_base', sc.clone().setZ(sc.z - 0.002));
      const fg = new THREE.BoxGeometry(0.0024, S[3] * MM, S[4] * MM), im = new THREE.InstancedMesh(fg, mBlackMetal, S[5]), m4 = new THREE.Matrix4();
      for (let i = 0; i < S[5]; i++) { m4.makeTranslation(sc.x + (i / (S[5] - 1) - 0.5) * (S[2] - 3) * MM, sc.y, sc.z - 0.004 - S[4] * MM / 2); im.setMatrixAt(i, m4); }
      im.name = 'sink_fins'; im.castShadow = true; im.receiveShadow = true; im.raycast = () => {}; G.add(im); disposables.push(fg); tris += S[5] * 12; meshes++;
      R.posts.forEach((q, i) => { const p = bp(yPSU, q[0], q[1]);                                  // клеммы 13,8 В: красная и чёрная
        put(lathe([[6.4, 0], [6.4, 2.2], [5.6, 2.6], [3.6, 2.6]], 6), i ? mBlack : mRed, 'post_base' + i, p); put(lathe([[2.2, 2.6], [2.2, 9]], 14), mChrome, 'post_stud' + i, p);
        put(lathe([[5.2, 8.6], [5.6, 9.4], [5.6, 16.5], [4.6, 17.6], [0, 17.6]], 18), i ? mBlack : mRed, 'post_cap' + i, p); });
      const fp = bp(yPSU, R.fuse[0], R.fuse[1]); put(lathe([[7.4, 0], [7.4, 1.6], [6.2, 2.2], [6.2, 7.2], [5.4, 8.0], [0, 8.0]], 22), mBlack, 'fuse_cap', fp);
      put(new THREE.BoxGeometry(0.0076, 0.0013, 0.0008), mHole, 'fuse_slot', fp.clone().setZ(fp.z - 0.0081));
      const ip = bp(yPSU, R.iec[0], R.iec[1]);                                                   // сетевой ввод: рамка, колодец, три штыря; шнур снят
      put(frameGeo(0.032, 0.026, 0.003, 0.0042, 0.0026), mBlack, 'iec_frame', ip.clone().setZ(ip.z - 0.0026)); put(new THREE.PlaneGeometry(0.0236, 0.0176), mHole, 'iec_well', ip.clone().setZ(ip.z - 0.0002));
      for (const [dx, dy] of [[-0.007, -0.0025], [0.007, -0.0025], [0, 0.0035]]) put(new THREE.BoxGeometry(0.0038, 0.0014, 0.009), mChrome, 'iec_pin', new THREE.Vector3(ip.x + dx, ip.y + dy, ip.z + 0.0035));
      for (const sx of [-1, 1]) screw(G, 'iec_screw', 0, 0.002, new THREE.Vector3(ip.x + sx * 0.0195, ip.y, ip.z - 0.0001), RB);
    }
    // --- кабели: питание от клемм к регистратору и приёмнику, звук от приёмника на вход 1 регистратора ---
    { const P = Bk.psu.posts, pc = bp(yPSU, (P[0][0] + P[1][0]) / 2, P[0][1], 12), rd = Bk.rec.dc, xd = Bk.rx.dc, ro = Bk.rx.out, ri = Bk.rec.in1;
      plugDc('plug_dc_rec', bp(yREC, rd[0], rd[1])); plugDc('plug_dc_rx', bp(yRX, xd[0], xd[1]));
      cable([bp(yPSU, P[0][0], P[0][1], 6), bp(yPSU, P[0][0] + 6, P[0][1] + 16, 20), bp(yPSU, 120, 50, 27), bp(yREC, 178, -26, 30), bp(yREC, rd[0] - 2, rd[1] - 10, 26), bp(yREC, rd[0], rd[1], 17)], 0.0021, mCable, 'cable_dc_rec', G);
      cable([bp(yPSU, P[1][0], P[1][1], 6), bp(yPSU, P[1][0] + 10, P[1][1] + 18, 22), bp(yPSU, 150, 52, 31), bp(yREC, 222, -20, 34), bp(yREC, 224, 30, 36), bp(yRX, 222, -70, 36), bp(yRX, 214, 20, 32), bp(yRX, xd[0] + 2, xd[1] - 12, 26), bp(yRX, xd[0], xd[1], 17)], 0.0021, mCable, 'cable_dc_rx', G);
      plugRca('plug_out', bp(yRX, ro[0], ro[1]), mCableGrey); plugRca('plug_in1', bp(yREC, ri[0], ri[1]), mCableGrey);
      cable([bp(yRX, ro[0], ro[1], 33), bp(yRX, ro[0] - 3, ro[1] - 14, 44), bp(yRX, ro[0] - 14, -20, 48), bp(yRX, ro[0] - 12, -90, 46), bp(yREC, ri[0] - 3, ri[1] + 16, 44), bp(yREC, ri[0], ri[1], 33)], 0.0023, mCableGrey, 'cable_audio', G);
    }
  }
  // ярлык бюро на крышке (гладкая наклейка, ART-76)
  if (M && M.label) { const B = L.label, g = mesh(face(B.w * MM, B.h * MM), phys({ map: M.label, roughness: 0.78, metalness: 0 }), 'label_bureau', root, false);
    g.rotation.x = -Math.PI / 2; g.position.set(B.x * MM, H / 2 + 0.0022, B.z * MM); }

  // ---------- движение: клавиши, ручка и стрелка, переключатель, колесо, антенна ----------
  const nowMs = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());
  const raf = typeof requestAnimationFrame !== 'undefined' ? (f) => requestAnimationFrame(f) : null;
  const calm = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ease = (t) => t * t * (3 - 2 * t), changed = () => { if (o.onChange) o.onChange(); };
  const kst = {}; for (const n in keys) kst[n] = { t: 0, want: false, hold: 0, z0: keys[n].obj.position.z };
  const st = { tune: o.tuning, mode: o.mode === 'manual' ? 0 : 1, modeWant: o.mode === 'manual' ? 0 : 1, ant: o.antenna ? 1 : 0, antWant: o.antenna ? 1 : 0, jog: 0, power: !!o.power, sig: 0, sigWant: 0, psu: 0 };
  const pointer = gRX.getObjectByName('pointer'), needleSig = gRX.getObjectByName('meter_sig_needle');
  const S = L.scale;
  function apply() {
    for (const n in keys) keys[n].obj.position.z = kst[n].z0 - keys[n].travel * ease(kst[n].t);
    pointer.position.x = (S.x0 + (S.x1 - S.x0) * st.tune) * MM; knob.rotation.z = -(st.tune - S.t0) / (S.t1 - S.t0) * L.knob.turns * Math.PI * 2;
    lever.rotation.x = (ease(st.mode) - 0.5) * 2 * 0.36;                          // вниз — «ПОИСК», вверх — «РУЧН.»
    jog.rotation.z = -st.jog;
    const a = ease(st.ant), secL = L.antenna.len / L.antenna.n * MM;
    ant.rotation.z = (90 - 25 * a) * Math.PI / 180;                              // сложена — лежит вдоль заднего края, выдвинута — вверх и влево
    antSec.forEach((g, i) => { if (i) g.position.y = secL * (0.06 + 0.94 * a); });
    needleSig.rotation.z = 0.62 - 1.24 * st.sig; needlePsu.rotation.z = 0.62 - 1.24 * st.psu;
    const p = st.power ? 1 : 0; mLamp.emissiveIntensity = 2.2 * p; mScaleMat.emissiveIntensity = 0.16 * p; mMeterSig.emissiveIntensity = 0.26 * p; mMeterPsu.emissiveIntensity = 0.12 * p;
    mScreen.color.setScalar(st.power ? 1 : 0.06);
    mKey.emissiveIntensity = 1.8 * p; for (const h of halos) { h.visible = p > 0; h.material.opacity = 0.3 * p; }   // клавиши светятся, пока есть питание
  }
  let anim = false, last = 0;
  function step() {
    const t = nowMs(), dt = Math.min(50, Math.max(1, t - last)); last = t; let busy = false;
    for (const n in kst) { const k = kst[n], down = k.want || t < k.hold, tg = down ? 1 : 0, sp = calm ? 1 : (down ? dt / 45 : dt / 80);
      if (k.t !== tg) { k.t = tg > k.t ? Math.min(1, k.t + sp) : Math.max(0, k.t - sp); busy = true; } else if (down && !k.want) busy = true; }
    const go = (key, want, ms) => { if (st[key] !== want) { const sp = calm ? 1 : dt / ms; st[key] = want > st[key] ? Math.min(want, st[key] + sp) : Math.max(want, st[key] - sp); busy = true; } };
    go('mode', st.modeWant, 110); go('ant', st.antWant, 700); go('sig', st.sigWant, 260); go('psu', st.power ? 0.69 : 0, 320);
    apply(); changed();
    if (busy && raf) raf(step); else anim = false;
  }
  const kick = () => { if (!raf) { for (const n in kst) kst[n].t = kst[n].want ? 1 : 0; st.mode = st.modeWant; st.ant = st.antWant; st.sig = st.sigWant; st.psu = st.power ? 0.69 : 0; apply(); changed(); return; }
    if (!anim) { anim = true; last = nowMs(); raf(step); } };
  st.psu = st.power ? 0.69 : 0; apply();
  const setKeyPressed = (name, down) => { const k = kst[name]; if (!k) return false; k.want = !!down; if (down) k.hold = nowMs() + 90; kick(); return true; };
  const pressKey = (name, ms = 120) => { const k = kst[name]; if (!k) return false; k.want = false; k.hold = nowMs() + Math.max(90, ms); kick(); return true; };
  const PARTS = ['knob_tune', 'sw_mode', 'jog', 'antenna', 'plate_installer', 'label_bureau'];
  const partFromHit = (hit) => { for (let ob = hit && hit.object; ob && ob !== root; ob = ob.parent) { if (keys[ob.name]) return ob.name; if (PARTS.includes(ob.name)) return ob.name; if (/^knob_tune_|^antenna_sec|^antenna_(tip|hinge|base)$/.test(ob.name)) return ob.name.startsWith('knob') ? 'knob_tune' : 'antenna'; } return null; };
  const keyFromHit = (hit) => { const p = partFromHit(hit); return keys[p] ? p : null; };
  const setTuning = (v) => { st.tune = Math.max(S.t0, Math.min(S.t1, v)); apply(); changed(); };

  // ---------- итог ----------
  const texMB = () => { let b = 0; const seen = new Set();
    for (const t of disposables) if (t.isTexture && t.image && !seen.has(t)) { seen.add(t); b += (t.image.width || 0) * (t.image.height || 0) * 4 * 4 / 3; }
    return Math.round(b / 1048576 * 10) / 10; };
  const stats = { triangles: Math.round(tris), meshes, mapSet, get texMB() { return texMB(); } };
  const finish = () => { changed(); return true; };
  root.visible = !o.pbr;
  const ready = Promise.all(loads).then((r) => { root.userData.mapsOk = r.every(Boolean); root.visible = true; return finish(); });
  const loadMapSet = (set) => {
    if (!o.pbr || set === mapSet) return Promise.resolve(true);
    mapSet = set; stats.mapSet = set; root.userData.mapSet = set;
    return Promise.all(texReg.map((e) => loadInto(e.t, packUrl(e.file, set)))).then(finish);
  };
  const envMats = () => disposables.filter((d) => d.isMeshPhysicalMaterial);
  Object.assign(root.userData, { ready, loadMapSet, mapSet, stats, dims: L, size: [W + 2 * L.tC * MM, L.cheek.h * MM, L.cheek.d * MM],
    keys: Object.keys(keys), setKeyPressed, pressKey, keyFromHit, keyDepth: (n) => (kst[n] ? kst[n].t : 0), partFromHit,
    setTuning, tuning: () => st.tune, turnKnob: (dv) => setTuning(st.tune + dv),
    setMode: (m) => { st.modeWant = m === 'manual' ? 0 : 1; kick(); }, mode: () => (st.modeWant ? 'search' : 'manual'), modeT: () => st.mode,
    turnJog: (a) => { st.jog += a; apply(); changed(); }, jogAngle: () => st.jog,
    setAntenna: (open) => { st.antWant = open ? 1 : 0; kick(); }, antennaOpen: () => !!st.antWant, antennaT: () => st.ant,
    setPower: (on) => { st.power = !!on; kick(); apply(); changed(); }, power: () => st.power,
    setSignal: (v) => { st.sigWant = Math.max(0, Math.min(1, v)); kick(); },
    setEnv: (tex, k) => { for (const m of envMats()) { m.envMap = tex || null; m.envMapIntensity = tex && k != null ? k : 1; m.needsUpdate = true; } changed(); },
    screenCanvas, screenChanged: () => { screenTex.needsUpdate = true; changed(); },
    dispose() { for (const d of disposables) d.dispose(); } });
  return root;
}
