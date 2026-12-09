// disc.js — диск «Сервер объекта» (итерация 38): белый записываемый CD-R «под печать», надпись маркером, зеркальная записанная сторона.
// Размеры — по стандарту компакт-диска: диаметр 120 мм, отверстие 15 мм, толщина 1,2 мм.
// Записанная сторона (автор 08.12: «дискошар… раз в 10 слабее… диск маленький, не тратить ресурсы»; затем: «сзади — металлический, отражательный… радуга периодически
// переливалась, когда свет на неё попадает либо когда двигаем») — не расчёт дифракции, а подделка в несколько строк: зеркало + серебристый веер вдоль радиуса (металл, всегда)
// + радужная полоса только в узком окне углов (как первый порядок у настоящего диска): при повороте вспыхивает, цвет проходит от синего к красному, и гаснет.
// Сила и потолок яркости блика идут за светом комнаты (uShL ставит страница по лампе): в темноте гаснут; ореола от диска нет.
// Карты (tools/disc_maps.py): tex/disc_top.jpg — сторона с надписью; tex/disc_wear.png — износ: R царапины, G отпечатки, B пыль.
export const DISC = { R: 0.06, hole: 0.0075, th: 0.0012, coatR0: 0.01955, coatR1: 0.0589, mirR0: 0.019, dataR0: 0.0225, dataR1: 0.058, layR1: 0.0586,
  sh: '0.13', shW: '0.2', shCap: '0.3', sil: '0.07', smudge: '0.85', wear: '0.4,0.26,0.13', wearTop: '2.2,3.0,1.2' };

const GLSL_PARS = `
uniform float uShK; uniform float uShW; uniform float uShCap; uniform float uShL; uniform float uSil; uniform float uSmudge; uniform float uRec; uniform vec3 uTintRec; uniform vec3 uTintRaw; uniform float uR0; uniform float uR1;
uniform sampler2D uWear; uniform vec3 uWearK;
varying vec3 vDiscG; varying vec3 vDiscO; varying vec2 vDiscUv;
`;
/* износ записанной стороны: отпечаток — жирная плёнка (мутнее, чуть рассеивает), царапина — матовая борозда, пыль — не металл */
const GLSL_WEAR = `
vec3 dW = texture2D( uWear, vDiscUv ).rgb; dW.g = mix( dW.g, texture2D( uWear, vDiscUv, 3.5 ).g, uSmudge ); dW *= uWearK;      /* отпечаток — размытый жирный след: берём мелкий уровень карты, рисунок линий едва виден */
metalnessFactor *= 1.0 - clamp( dW.g * 0.30 + dW.r * 0.30 + dW.b * 0.95, 0.0, 1.0 );
roughnessFactor = clamp( roughnessFactor + dW.g * 0.30 + dW.r * 0.55 + dW.b * 0.80, 0.04, 1.0 );
diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.42, 0.40, 0.37 ), clamp( dW.b + dW.g * 0.5 + dW.r * 0.4, 0.0, 1.0 ) );
`;
const GLSL_MAIN = `
{
  float dR = length( vDiscO.xy ); float dZone = smoothstep( uR0, uR0 + 0.0004, dR ) * ( 1.0 - smoothstep( uR1 - 0.0004, uR1, dR ) );
  dZone *= ( 1.0 - 0.6 * clamp( dW.g, 0.0, 1.0 ) ) * ( 1.0 - clamp( dW.r + dW.b, 0.0, 1.0 ) );
  vec3 dN = normalize( normal ); vec3 dg = normalize( vDiscG - dN * dot( vDiscG, dN ) ); vec3 dt = cross( dN, dg );
  vec3 dH = normalize( vViewPosition ) + vec3( 0.30, 0.52, 0.80 );      /* взгляд + условный свет сверху справа, в координатах камеры */
  float da = abs( dot( dH, dg ) ), db = dot( dH, dt ), db2 = db * db;
  /* металл: серебристый веер вдоль радиуса (как блик на точёном металле) — без цвета, виден всегда */
  vec3 dSil = vec3( 0.86, 0.93, 0.90 ) * ( 0.22 + 0.78 * exp( -db2 / 0.3 ) ) * uSil;
  /* радуга — только там, где у настоящего диска первый порядок: угол к дорожкам в узком окне; повернул диск — полоса вспыхнула, цвет прошёл от синего к красному и ушла */
  float dWin = smoothstep( 0.20, 0.30, da ) * ( 1.0 - smoothstep( 0.46, 0.60, da ) ) * exp( -db2 / ( uShW * uShW ) );
  vec3 dC = 0.5 + 0.5 * cos( 6.2832 * ( 0.72 * ( 1.0 - clamp( ( da - 0.22 ) / 0.32, 0.0, 1.0 ) ) + vec3( 0.0, 0.67, 0.33 ) ) );
  /* блик источников и отражение комнаты: мягкий потолок яркости (не выгорает в белое пятно); в окне радуги блик слегка окрашен */
  vec3 dS = reflectedLight.directSpecular; reflectedLight.directSpecular = dS * mix( vec3( 1.0 ), dC * 1.6, 0.45 * dWin * dZone ) / ( 1.0 + max( max( dS.r, dS.g ), dS.b ) / ( uShCap * uShL ) );
  dS = reflectedLight.indirectSpecular; dS = mix( vec3( dot( dS, vec3( 0.3333 ) ) ), dS, 0.55 ); reflectedLight.indirectSpecular = dS / ( 1.0 + max( max( dS.r, dS.g ), dS.b ) / ( uShCap * uShL ) );      /* отражение комнаты — тот же потолок и приглушённый цвет: зелёный плафон под скользящим углом не заливает диск */
  reflectedLight.indirectSpecular += ( dSil + dC * dWin * uShK ) * dZone * uShL;      /* uShL — сколько света в комнате (страница ставит по лампе): погашена — всё гаснет вместе с ней */
}
`;
const VERT_PARS = '#include <common>\nvarying vec3 vDiscG; varying vec3 vDiscO; varying vec2 vDiscUv;';
const VERT_MAIN = '#include <begin_vertex>\nvDiscG = normalMatrix * vec3( position.xy, 0.0 ); vDiscO = position; vDiscUv = position.xy / 0.12 + 0.5;';

// слой с дорожками: зеркало + слабый перелив + износ; цвет — краситель записываемого диска. Обычный материал без слоя лака: вещь маленькая
function trackMat(THREE, o) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 1, roughness: 0.12, envMapIntensity: 1 });
  const U = { uShK: { value: +o.sh }, uShW: { value: +o.shW }, uShCap: { value: +o.shCap }, uShL: { value: 1 }, uSil: { value: +o.sil }, uSmudge: { value: +o.smudge }, uRec: { value: o.rec }, uTintRec: { value: new THREE.Color(...o.tintRec) }, uTintRaw: { value: new THREE.Color(...o.tintRaw) },
    uR0: { value: DISC.dataR0 }, uR1: { value: DISC.dataR1 }, uWear: { value: o.wear }, uWearK: { value: new THREE.Vector3(...o.wearK) } };
  m.userData.U = U;
  m.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', VERT_PARS).replace('#include <begin_vertex>', VERT_MAIN);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + GLSL_PARS)
      .replace('#include <color_fragment>', '#include <color_fragment>\n{ float dR0 = length( vDiscO.xy ); diffuseColor.rgb *= mix( uTintRec, uTintRaw, smoothstep( uRec - 0.00015, uRec + 0.00015, dR0 ) ); }')
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n' + GLSL_WEAR)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + GLSL_MAIN); };
  m.customProgramCacheKey = () => 'disc-track-38j';
  return m;
}
// сторона с надписью: матовое белое покрытие «под печать»; чернила маркера чуть глаже покрытия; отпечатки — жирный след (глаже и темнее), пыль — серые точки
function coatMat(THREE, o) {
  const m = new THREE.MeshPhysicalMaterial({ map: o.top, color: 0xffffff, metalness: 0, roughness: 0.82, side: THREE.DoubleSide });
  const U = { uWear: { value: o.wear }, uWearK: { value: new THREE.Vector3(...o.wearK) } }; m.userData.U = U;
  m.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', VERT_PARS).replace('#include <begin_vertex>', VERT_MAIN);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uWear; uniform vec3 uWearK; varying vec2 vDiscUv;')
      .replace('#include <map_fragment>', '#include <map_fragment>\nfloat cL = dot( diffuseColor.rgb, vec3( 0.3333 ) ); vec2 cU = vec2( 0.5 ) + mat2( -0.766, 0.643, -0.643, -0.766 ) * ( vDiscUv - 0.5 ); vec3 cW = texture2D( uWear, cU ).rgb * uWearK;\n'
        + 'diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vec3( 0.84, 0.81, 0.76 ), clamp( cW.g, 0.0, 1.0 ) ); diffuseColor.rgb *= 1.0 - 0.22 * clamp( cW.r, 0.0, 1.0 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.40, 0.38, 0.35 ), clamp( cW.b * 0.55, 0.0, 1.0 ) );')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = clamp( mix( 0.50, roughnessFactor, smoothstep( 0.08, 0.5, cL ) ) - cW.g * 0.32, 0.2, 1.0 );'); };
  m.customProgramCacheKey = () => 'disc-coat-38c';
  return m;
}

// opt: { top, wear — текстуры; kind: 'cd' | 'dvd'; rec — радиус записанной части, м; sh — сила перелива, shW — ширина веера, shCap — потолок яркости блика, sil — серебристый веер, smudge — размытие отпечатков; wearK: [царапины, отпечатки, пыль]; clear: false — без прозрачных частей }
export function discBuild(THREE, opt = {}) {
  const D = DISC, kind = opt.kind || 'cd', g = new THREE.Group(); g.name = 'disc'; const h = D.th / 2;
  const K = kind === 'dvd' ? { tintRec: [0.50, 0.42, 0.78], tintRaw: [0.62, 0.52, 0.86] } : { tintRec: [0.74, 0.86, 0.80], tintRaw: [0.84, 0.93, 0.86] };
  const wearK = (opt.wearK || D.wear.split(',').map(Number));
  const ring = (r0, r1, y, up, mat, seg = 256) => { const gm = new THREE.RingGeometry(r0, r1, seg, 1), ps = gm.attributes.position, uv = gm.attributes.uv; for (let i = 0; i < ps.count; i++) uv.setXY(i, ps.getX(i) / 0.12 + 0.5, ps.getY(i) / 0.12 + 0.5);   /* развёртка — кадр 120 × 120 мм с центром в центре диска */
    const m = new THREE.Mesh(gm, mat); m.rotation.x = up ? -Math.PI / 2 : Math.PI / 2; m.position.y = y; mat.shadowSide = THREE.DoubleSide; return m; };
  const lathe = (pts) => new THREE.LatheGeometry(pts.reverse().map((p) => new THREE.Vector2(p[0], p[1])), 256).toNonIndexed();   // плоские грани: кромки остаются резкими
  // 1. прозрачные части из поликарбоната: ступица (зажимная зона с валиком снизу и канавкой сверху) и ободок у кромки
  // clear: 'fast' — для комнаты: прозрачность без преломления (transmission рисует всю сцену второй раз); на столе ступица — три сантиметра, разницы не видно
  const clearF = new THREE.MeshPhysicalMaterial({ color: 0xc9d4cf, metalness: 0, roughness: 0.06, transparent: true, opacity: 0.2, depthWrite: false, specularIntensity: 1, envMapIntensity: 1 });
  const clearT = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 0, roughness: 0.05, transmission: 1, thickness: D.th, ior: 1.585, attenuationColor: new THREE.Color(0.90, 0.96, 0.93), attenuationDistance: 0.012, specularIntensity: 1, envMapIntensity: 1 }), clear = opt.clear === 'fast' ? clearF : clearT;
  const c = 0.00012, hub = new THREE.Mesh(lathe([[D.hole, -h + c], [D.hole, h - c], [D.hole + c, h], [0.0104, h], [0.0106, h - 0.0001], [0.0111, h - 0.0001], [0.0113, h], [0.0162, h], [0.01635, h - 0.00008], [0.0166, h - 0.00008], [0.01675, h],
    [D.mirR0 + 0.00002, h], [D.mirR0 + 0.00002, -h], [0.0186, -h], [0.0183, -h - 0.00022], [0.0176, -h - 0.00022], [0.0173, -h], [0.0122, -h], [0.012, -h + 0.0001], [0.0116, -h + 0.0001], [0.0114, -h], [D.hole + c, -h], [D.hole, -h + c]]), clear); hub.name = 'disc_hub';
  const rim = new THREE.Mesh(lathe([[D.layR1 - 0.0001, -h], [D.layR1 - 0.0001, h], [D.R - 0.00015, h], [D.R, h - 0.00015], [D.R, -h + 0.00015], [D.R - 0.00015, -h], [D.layR1 - 0.0001, -h]]), clear); rim.name = 'disc_rim';
  for (const o of [hub, rim]) { o.geometry.computeVertexNormals(); o.castShadow = true; o.visible = opt.clear !== false; g.add(o); }
  // 2. записанная сторона: зеркальный слой с дорожками, виден снизу
  const tm = trackMat(THREE, { tintRec: K.tintRec, tintRaw: K.tintRaw, rec: opt.rec ?? 0.047, sh: opt.sh ?? D.sh, shW: opt.shW ?? D.shW, shCap: opt.shCap ?? D.shCap, sil: opt.sil ?? D.sil, smudge: opt.smudge ?? D.smudge, wear: opt.wear, wearK });
  const data = ring(D.mirR0, D.layR1, -h, false, tm); data.name = 'disc_data'; data.castShadow = true; g.add(data);
  // 3. сторона с надписью: белое покрытие, лежит поверх всего
  const cm = coatMat(THREE, { top: opt.top, wear: opt.wear, wearK: (opt.wearTop || D.wearTop.split(',').map(Number)) });
  const top = ring(D.coatR0, D.coatR1, h + 0.00003, true, cm); top.name = 'disc_label'; top.castShadow = true; g.add(top);
  // 4. сверху между ступицей и белым покрытием и у самой кромки виден узкий серебряный поясок отражающего слоя (у CD-R он лежит сразу под покрытием)
  const sm = new THREE.MeshPhysicalMaterial({ color: 0xdfe3e2, metalness: 1, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08 });
  const band = ring(D.mirR0, D.layR1, h + 0.00001, true, sm); band.name = 'disc_band'; g.add(band);
  return { group: g, hub, rim, data, top, band, trackMat: tm, coatMat: cm, clearF, clearT, kind };
}
