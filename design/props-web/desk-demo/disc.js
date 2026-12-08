// disc.js — диск «Сервер объекта» (итерация 38): белый записываемый CD-R «под печать», надпись маркером, зеркальная записанная сторона.
// Размеры — по стандарту компакт-диска: диаметр 120 мм, отверстие 15 мм, толщина 1,2 мм, шаг дорожек CD 1,6 мкм (DVD — 0,74 мкм).
// Радужный отлив — дифракция на дорожках: sin(угол падения) + sin(угол выхода) = m·λ/шаг вдоль радиуса; вдоль дорожки луч отражается как от зеркала.
// Цвет длины волны — по приближению функций цветового соответствия CIE 1931 (Wyman, Sloan, Shirley, 2013).
// Карты (tools/disc_maps.py): tex/disc_top.jpg — сторона с надписью; tex/disc_wear.png — износ: R царапины, G отпечатки, B пыль.
export const DISC = { R: 0.06, hole: 0.0075, th: 0.0012, coatR0: 0.01955, coatR1: 0.0589, mirR0: 0.019, dataR0: 0.0225, dataR1: 0.058, layR1: 0.0586,
  diffK: '36', sig: '0.02', envK: '1.0', wear: '0.4,0.35,0.13', wearTop: '2.2,3.0,1.2' };

const GLSL_PARS = `
uniform float uPitch; uniform float uDiffK; uniform float uSig; uniform float uEnvK; uniform float uRec; uniform vec3 uTintRec; uniform vec3 uTintRaw; uniform float uR0; uniform float uR1;
uniform sampler2D uWear; uniform vec3 uWearK;
varying vec3 vDiscG; varying vec3 vDiscO; varying vec2 vDiscUv;
float dGp( float x, float m, float s1, float s2 ) { float t = ( x - m ) / ( x < m ? s1 : s2 ); return exp( -0.5 * t * t ); }
vec3 dWave( float l ) {
  float x = 1.056 * dGp( l, 599.8, 37.9, 31.0 ) + 0.362 * dGp( l, 442.0, 16.0, 26.7 ) - 0.065 * dGp( l, 501.1, 20.4, 26.2 );
  float y = 0.821 * dGp( l, 568.8, 46.9, 40.5 ) + 0.286 * dGp( l, 530.9, 16.3, 31.1 );
  float z = 1.217 * dGp( l, 437.0, 11.8, 36.0 ) + 0.681 * dGp( l, 459.0, 26.0, 13.8 );
  return max( vec3( 3.2406 * x - 1.5372 * y - 0.4986 * z, -0.9689 * x + 1.8758 * y + 0.0415 * z, 0.0557 * x - 0.2040 * y + 1.0570 * z ), 0.0 );
}
float dNoise( vec2 p ) { return fract( 52.9829189 * fract( dot( p, vec2( 0.06711056, 0.00583715 ) ) ) ); }
/* отлив от точечного источника: L — на источник, V — на глаз, g — вдоль радиуса, t — вдоль дорожки */
vec3 dPoint( vec3 L, vec3 V, vec3 g, vec3 t, float zone ) {
  float a = abs( dot( L, g ) + dot( V, g ) ), b = dot( L, t ) + dot( V, t );
  float w = exp( -( b * b ) / ( uSig * uSig ) ); vec3 c = vec3( 0.0 );
  for ( int m = 1; m <= 3; m ++ ) { float fm = float( m ); c += dWave( a * uPitch / fm ) / ( fm * fm ); }
  return c * w * zone * uDiffK;
}
`;
/* износ записанной стороны: отпечаток — жирная плёнка (мутнее, чуть рассеивает), царапина — матовая борозда, пыль — не металл */
const GLSL_WEAR = `
vec3 dW = texture2D( uWear, vDiscUv ).rgb * uWearK;
metalnessFactor *= 1.0 - clamp( dW.g * 0.30 + dW.r * 0.30 + dW.b * 0.95, 0.0, 1.0 );
roughnessFactor = clamp( roughnessFactor + dW.g * 0.30 + dW.r * 0.55 + dW.b * 0.80, 0.04, 1.0 );
diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.42, 0.40, 0.37 ), clamp( dW.b + dW.g * 0.5 + dW.r * 0.4, 0.0, 1.0 ) );
`;
const GLSL_MAIN = `
#ifdef USE_CLEARCOAT
  material.clearcoatRoughness = clamp( material.clearcoatRoughness + dW.g * 0.35 + dW.r * 0.50 + dW.b, 0.0, 1.0 );
#endif
{
  float dR = length( vDiscO.xy ); float dZone = smoothstep( uR0, uR0 + 0.0004, dR ) * ( 1.0 - smoothstep( uR1 - 0.0004, uR1, dR ) );
  dZone *= ( 1.0 - 0.6 * clamp( dW.g, 0.0, 1.0 ) ) * ( 1.0 - clamp( dW.r + dW.b, 0.0, 1.0 ) );
  vec3 dN = normalize( normal ); vec3 dg = vDiscG - dN * dot( vDiscG, dN ); dg = normalize( dg ); vec3 dt = cross( dN, dg ); vec3 dV = normalize( vViewPosition );
  #if NUM_POINT_LIGHTS > 0
  for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
    vec3 dLv = pointLights[ i ].position + vViewPosition; float dD = length( dLv ); vec3 dL = dLv / dD;
    vec3 dC = pointLights[ i ].color * getDistanceAttenuation( dD, pointLights[ i ].distance, pointLights[ i ].decay );
    reflectedLight.directSpecular += dC * saturate( dot( dN, dL ) * 4.0 ) * dPoint( dL, dV, dg, dt, dZone );
  }
  #endif
  #if NUM_SPOT_LIGHTS > 0
  for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
    vec3 dLv = spotLights[ i ].position + vViewPosition; float dD = length( dLv ); vec3 dL = dLv / dD;
    vec3 dC = spotLights[ i ].color * getSpotAttenuation( spotLights[ i ].coneCos, spotLights[ i ].penumbraCos, dot( dL, spotLights[ i ].direction ) ) * getDistanceAttenuation( dD, spotLights[ i ].distance, spotLights[ i ].decay );
    reflectedLight.directSpecular += dC * saturate( dot( dN, dL ) * 4.0 ) * dPoint( dL, dV, dg, dt, dZone );
  }
  #endif
  #if NUM_DIR_LIGHTS > 0
  for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) { vec3 dL = directionalLights[ i ].direction; reflectedLight.directSpecular += directionalLights[ i ].color * saturate( dot( dN, dL ) * 4.0 ) * dPoint( dL, dV, dg, dt, dZone ); }
  #endif
  #if defined( USE_ENVMAP ) && defined( ENVMAP_TYPE_CUBE_UV )
  { /* отлив от окружения: для каждой длины волны ищем, откуда должен прийти свет, чтобы после дорожек попасть в глаз */
    float vg = dot( dV, dg ), vt = dot( dV, dt ); vec3 acc = vec3( 0.0 ), ws = vec3( 0.0 ); float jit = dNoise( gl_FragCoord.xy );
    for ( int i = 0; i < DISC_EN; i ++ ) { float l = 395.0 + 310.0 * ( float( i ) + jit ) / float( DISC_EN ); vec3 w = dWave( l ); ws += w;
      for ( int m = 1; m <= DISC_EM; m ++ ) { float k = float( m ) * l / uPitch;
        for ( int s = 0; s < 2; s ++ ) { float lg = -vg + ( s == 0 ? k : -k ), n2 = 1.0 - lg * lg - vt * vt;
          if ( n2 > 0.0004 ) { vec3 Lw = inverseTransformDirection( dg * lg - dt * vt + dN * sqrt( n2 ), viewMatrix );
            acc += w * textureCubeUV( envMap, envMapRotation * Lw, 0.22 ).rgb / float( m * m ); } } } }
    reflectedLight.indirectSpecular += acc / max( ws, vec3( 0.001 ) ) * dZone * uEnvK * envMapIntensity * 0.5;
  }
  #endif
}
`;
const VERT_PARS = '#include <common>\nvarying vec3 vDiscG; varying vec3 vDiscO; varying vec2 vDiscUv;';
const VERT_MAIN = '#include <begin_vertex>\nvDiscG = normalMatrix * vec3( position.xy, 0.0 ); vDiscO = position; vDiscUv = position.xy / 0.12 + 0.5;';

// слой с дорожками: зеркало под поликарбонатом (блик поверхности — слой лака clearcoat) + отлив + износ; цвет — краситель записываемого диска
function trackMat(THREE, o) {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 1, roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.03, envMapIntensity: 1 });
  const U = { uPitch: { value: o.pitch }, uDiffK: { value: +o.diffK }, uSig: { value: +o.sig }, uEnvK: { value: +o.envK }, uRec: { value: o.rec }, uTintRec: { value: new THREE.Color(...o.tintRec) }, uTintRaw: { value: new THREE.Color(...o.tintRaw) },
    uR0: { value: DISC.dataR0 }, uR1: { value: DISC.dataR1 }, uWear: { value: o.wear }, uWearK: { value: new THREE.Vector3(...o.wearK) } };
  m.userData.U = U; const EN = Math.max(1, Math.round(o.envN || 8)), EM = Math.max(1, Math.round(o.envM || 2));      /* отлив от окружения: длин волн и порядков; лёгкая страница берёт меньше */
  m.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', VERT_PARS).replace('#include <begin_vertex>', VERT_MAIN);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n#define DISC_EN ' + EN + '\n#define DISC_EM ' + EM + '\n' + GLSL_PARS)
      .replace('#include <color_fragment>', '#include <color_fragment>\n{ float dR0 = length( vDiscO.xy ); diffuseColor.rgb *= mix( uTintRec, uTintRaw, smoothstep( uRec - 0.00015, uRec + 0.00015, dR0 ) ); }')
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n' + GLSL_WEAR)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + GLSL_MAIN); };
  m.customProgramCacheKey = () => 'disc-track-38d-' + EN + '-' + EM;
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

// opt: { top, wear — текстуры; kind: 'cd' | 'dvd'; rec — радиус записанной части, м; diffK, sig, envK; wearK: [царапины, отпечатки, пыль]; clear: false — без прозрачных частей }
export function discBuild(THREE, opt = {}) {
  const D = DISC, kind = opt.kind || 'cd', g = new THREE.Group(); g.name = 'disc'; const h = D.th / 2;
  const K = kind === 'dvd' ? { pitch: 740, tintRec: [0.50, 0.42, 0.78], tintRaw: [0.62, 0.52, 0.86] } : { pitch: 1600, tintRec: [0.74, 0.86, 0.80], tintRaw: [0.84, 0.93, 0.86] };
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
  const tm = trackMat(THREE, { pitch: K.pitch, tintRec: K.tintRec, tintRaw: K.tintRaw, rec: opt.rec ?? 0.047, diffK: opt.diffK ?? D.diffK, sig: opt.sig ?? D.sig, envK: opt.envK ?? D.envK, envN: opt.envN, envM: opt.envM, wear: opt.wear, wearK });
  const data = ring(D.mirR0, D.layR1, -h, false, tm); data.name = 'disc_data'; data.castShadow = true; g.add(data);
  // 3. сторона с надписью: белое покрытие, лежит поверх всего
  const cm = coatMat(THREE, { top: opt.top, wear: opt.wear, wearK: (opt.wearTop || D.wearTop.split(',').map(Number)) });
  const top = ring(D.coatR0, D.coatR1, h + 0.00003, true, cm); top.name = 'disc_label'; top.castShadow = true; g.add(top);
  // 4. сверху между ступицей и белым покрытием и у самой кромки виден узкий серебряный поясок отражающего слоя (у CD-R он лежит сразу под покрытием)
  const sm = new THREE.MeshPhysicalMaterial({ color: 0xdfe3e2, metalness: 1, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08 });
  const band = ring(D.mirR0, D.layR1, h + 0.00001, true, sm); band.name = 'disc_band'; g.add(band);
  return { group: g, hub, rim, data, top, band, trackMat: tm, coatMat: cm, clearF, clearT, kind };
}
