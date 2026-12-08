// disc.js — диск «Сервер объекта»: форма и материалы (проба; итерация 38).
// Размеры — по стандарту компакт-диска: диаметр 120 мм, отверстие 15 мм, толщина 1,2 мм, шаг дорожек CD 1,6 мкм, DVD 0,74 мкм.
// Радужный отлив — дифракция на дорожках: sin(угол падения) + sin(угол выхода) = m·λ/шаг вдоль радиуса; вдоль дорожки луч отражается как от зеркала.
// Цвет длины волны — по приближению функций цветового соответствия CIE 1931 (Wyman, Sloan, Shirley, 2013).
export const DISC = { R: 0.06, hole: 0.0075, th: 0.0012, clampR: 0.019, dataR0: 0.0225, dataR1: 0.058, diffK: '1.6', sig: '0.035', envK: '1.0' };

const GLSL_PARS = `
uniform float uPitch; uniform float uDiffK; uniform float uSig; uniform float uEnvK; uniform float uRec; uniform vec3 uTintRec; uniform vec3 uTintRaw; uniform float uR0; uniform float uR1;
varying vec3 vDiscG; varying vec3 vDiscO;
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
const GLSL_MAIN = `
{
  float dR = length( vDiscO.xy ); float dZone = smoothstep( uR0, uR0 + 0.0004, dR ) * ( 1.0 - smoothstep( uR1 - 0.0004, uR1, dR ) );
  vec3 dN = normalize( normal ); vec3 dg = vDiscG - dN * dot( vDiscG, dN ); dg = normalize( dg ); vec3 dt = cross( dN, dg ); vec3 dV = normalize( vViewPosition );
  #if NUM_POINT_LIGHTS > 0
  for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
    vec3 dLv = pointLights[ i ].position + vViewPosition; float dD = length( dLv ); vec3 dL = dLv / dD;
    vec3 dC = pointLights[ i ].color * getDistanceAttenuation( dD, pointLights[ i ].distance, pointLights[ i ].decay );
    reflectedLight.directSpecular += dC * saturate( dot( dN, dL ) * 4.0 ) * dPoint( dL, dV, dg, dt, dZone );
  }
  #endif
  #if NUM_DIR_LIGHTS > 0
  for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) { vec3 dL = directionalLights[ i ].direction; reflectedLight.directSpecular += directionalLights[ i ].color * saturate( dot( dN, dL ) * 4.0 ) * dPoint( dL, dV, dg, dt, dZone ); }
  #endif
  #if defined( USE_ENVMAP ) && defined( ENVMAP_TYPE_CUBE_UV )
  { /* отлив от окружения: для каждой длины волны ищем, откуда должен прийти свет, чтобы после дорожек попасть в глаз */
    float vg = dot( dV, dg ), vt = dot( dV, dt ); vec3 acc = vec3( 0.0 ), ws = vec3( 0.0 ); float jit = dNoise( gl_FragCoord.xy );
    for ( int i = 0; i < 8; i ++ ) { float l = 395.0 + 310.0 * ( float( i ) + jit ) / 8.0; vec3 w = dWave( l ); ws += w;
      for ( int m = 1; m <= 2; m ++ ) { float k = float( m ) * l / uPitch;
        for ( int s = 0; s < 2; s ++ ) { float lg = -vg + ( s == 0 ? k : -k ), n2 = 1.0 - lg * lg - vt * vt;
          if ( n2 > 0.0004 ) { vec3 Lw = inverseTransformDirection( dg * lg - dt * vt + dN * sqrt( n2 ), viewMatrix );
            acc += w * textureCubeUV( envMap, envMapRotation * Lw, 0.22 ).rgb / float( m * m ); } } } }
    reflectedLight.indirectSpecular += acc / max( ws, vec3( 0.001 ) ) * dZone * uEnvK * envMapIntensity * 0.5;
  }
  #endif
}
`;

// материал слоя с дорожками: зеркало + отлив; цвет — краситель записываемого диска
function trackMat(THREE, o) {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 1, roughness: 0.16, envMapIntensity: 1 });
  const U = { uPitch: { value: o.pitch }, uDiffK: { value: +o.diffK }, uSig: { value: +o.sig }, uEnvK: { value: +o.envK }, uRec: { value: o.rec }, uTintRec: { value: new THREE.Color(...o.tintRec) }, uTintRaw: { value: new THREE.Color(...o.tintRaw) }, uR0: { value: DISC.dataR0 }, uR1: { value: DISC.dataR1 } };
  m.userData.U = U;
  m.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vDiscG; varying vec3 vDiscO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvDiscG = normalMatrix * vec3( position.xy, 0.0 ); vDiscO = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + GLSL_PARS)
      .replace('#include <color_fragment>', '#include <color_fragment>\n{ float dR0 = length( vDiscO.xy ); diffuseColor.rgb *= mix( uTintRec, uTintRaw, smoothstep( uRec - 0.00015, uRec + 0.00015, dR0 ) ); }')
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + GLSL_MAIN); };
  m.customProgramCacheKey = () => 'disc-track-38';
  return m;
}

export function discBuild(THREE, opt = {}) {
  const D = DISC, kind = opt.kind || 'cd', g = new THREE.Group(); g.name = 'disc';
  const K = kind === 'dvd' ? { pitch: 740, tintRec: [0.50, 0.42, 0.78], tintRaw: [0.62, 0.52, 0.86], layer: 0.0 } : { pitch: 1600, tintRec: [0.74, 0.86, 0.80], tintRaw: [0.84, 0.93, 0.86], layer: D.th / 2 - 0.00005 };
  const ring = (r0, r1, y, up, mat, seg = 192) => { const m = new THREE.Mesh(new THREE.RingGeometry(r0, r1, seg, 1), mat); m.rotation.x = up ? -Math.PI / 2 : Math.PI / 2; m.position.y = y; mat.shadowSide = THREE.DoubleSide; return m; };
  // 1. тело из поликарбоната: прозрачное, с валиком у зажимной зоны (снизу, со стороны записи)
  const h = D.th / 2, pts = [[D.hole, -h], [D.hole, h], [D.R - 0.00015, h], [D.R, h - 0.00015], [D.R, -h + 0.00015], [D.R - 0.00015, -h], [0.0186, -h], [0.0183, -h - 0.00022], [0.0176, -h - 0.00022], [0.0173, -h], [D.hole, -h]].reverse().map((p) => new THREE.Vector2(p[0], p[1]));
  const body = new THREE.Mesh(new THREE.LatheGeometry(pts, 192).toNonIndexed(), new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 0, roughness: 0.04, transmission: 1, thickness: D.th, ior: 1.585, attenuationColor: new THREE.Color(0.93, 0.97, 0.95), attenuationDistance: 0.02, specularIntensity: 1, envMapIntensity: 1 }));
  body.geometry.computeVertexNormals(); body.castShadow = true; body.name = 'disc_body'; g.add(body);
  // 2. отражающий слой: у CD — под самой этикеткой, у DVD — в середине; виден снизу сквозь поликарбонат
  const tm = trackMat(THREE, { pitch: K.pitch, tintRec: K.tintRec, tintRaw: K.tintRaw, rec: opt.rec ?? 0.047, diffK: opt.diffK ?? D.diffK, sig: opt.sig ?? D.sig, envK: opt.envK ?? D.envK });
  const data = ring(D.clampR, D.dataR1 + 0.0006, K.layer - 0.00002, false, tm); data.name = 'disc_data'; data.castShadow = true; g.add(data);
  // 3. сторона с надписью: пока заглушка — модель выбирает автор
  const top = ring(D.clampR, D.dataR1 + 0.0009, K.layer + 0.00002, true, new THREE.MeshPhysicalMaterial({ color: 0xd9dcdf, metalness: 1, roughness: 0.34 })); top.name = 'disc_label'; g.add(top);
  return { group: g, body, data, top, trackMat: tm, kind };
}
