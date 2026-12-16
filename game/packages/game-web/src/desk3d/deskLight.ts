import { roomUrl } from '@bunker/shared';
import {
  CustomBlending,
  DataTexture,
  DataUtils,
  HalfFloatType,
  type IUniform,
  LinearFilter,
  LinearSRGBColorSpace,
  type Material,
  OneFactor,
  OneMinusSrcAlphaFactor,
  RGBAFormat,
  ShaderMaterial,
  SrcAlphaFactor,
  Vector2,
  Vector3,
  Vector4,
} from 'three';
import { roomLight } from '../hold/props/roomLight.ts';
import { CORK_Y, ROOM_M, type Room } from '../room/camera.ts';
import {
  AGX_IN,
  AGX_MAX_EV,
  AGX_MIN_EV,
  AGX_OUT,
  decodeLight,
  type Grade,
  REC2020_TO_SRGB,
  SRGB_TO_REC2020,
} from '../room/frames/cardLight.ts';
import { type DeskMap, glslMat3, mixGrade } from './deskMap.ts';

/**
 * Свет вещей, которые кладёт игра (T-38; `DESK_ROOM_TASK.md`, раздел 5; демо — `lite.html`: `DSK_DECL`,
 * `DSK_LIGHT`, `deskPatch`, `deskPatchFlat`, `deskBlobMat`). Комната — готовый кадр, а листы, папки,
 * коробки и устройства игра кладёт сама. Свет им даёт карта света стола (`desk_on.png`,
 * `desk_off.png`, `desk.json`): для каждой точки столешницы — сколько света уходит от белой матовой
 * грани, смотрящей вверх, вправо, влево и к сидящему, и какая доля света лампы туда доходит.
 *
 * Один кусок шейдера (`deskPatch`) надевается на любой обычный материал: рассеянный свет вещи берётся
 * с карты по её месту и повороту грани, блик живых источников гаснет в тени монитора и телефона; затем
 * вещь проходит ту же обработку, что кадр комнаты (подъём теней, тёплая дымка, кривая плёнки AgX,
 * затемнение углов, насыщенность) — и встаёт в кадр тем же цветом, что в демо.
 *
 * Нет файлов карты (CI, чужая машина) — заплатка ничего не меняет (`uDK` = 0, `uInl` = 0): вещи
 * светятся прежним ровным светом.
 */

type U = Record<string, IUniform>;

const black = new DataTexture(new Uint16Array(4), 1, 1, RGBAFormat, HalfFloatType);
black.needsUpdate = true;

/** Общие числа света стола — одни на все материалы. */
const SHARED = {
  tD0: { value: black },
  tD1: { value: black },
  /** Свет лампы сейчас, 0…1. */
  uLampK: { value: 1 as number },
  /** Свет с карты включён (карта загружена). */
  uDOn: { value: 0 as number },
  /** Границы столешницы и поля участка карты. */
  uDB: { value: new Vector4(-1, 1, -1, 1) },
  uDT: { value: new Vector2(0, 0) },
  uDY: { value: ROOM_M.deskTop as number },
  /** Сжатие яркого света у лампы: с какого света начинается и насколько круто (демо, `dsoft`). */
  uDS: { value: new Vector2(0.8, 0.5) },
  /** Место лампы и сила рельефа бумаги под ней. */
  uDLp: { value: new Vector3(0, 1, 0) },
  uDRel: { value: 1 },
  /** Мир стола (px, y вверх) → метры комнаты демо: множитель и сдвиг. */
  uDM: { value: new Vector4(1, 0, 0, 0) },
  /** Обработка кадра. */
  uLift: { value: new Vector3() },
  uHaze: { value: new Vector3() },
  uSht: { value: new Vector3(1, 1, 1) },
  /** Середина кадра 16 : 9 в точках холста: середина по x, ширина, высота. */
  uFr: { value: new Vector3(1, 1, 1) },
};

/** Числа одной вещи: общие для всех её материалов. */
export interface ThingLight {
  /** Свет стола (1) или свой свет сцены (0). */
  uDK: IUniform<number>;
  /** Усиление света (наведение). */
  uGn: IUniform<number>;
  /** Подкраска (сюда класть нельзя): цвет и доля. */
  uTn: IUniform<Vector4>;
}

export const thingLight = (): ThingLight => ({
  uDK: { value: 1 },
  uGn: { value: 1 },
  uTn: { value: new Vector4(0.75, 0.16, 0.12, 0) },
});

const contrast = `vec3 dskCon( vec3 x ){ vec3 x2 = x * x, x4 = x2 * x2; return 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + 0.4298 * x2 + 0.1191 * x - 0.00232; }`;
/** Кривая плёнки AgX — та же, что в three (`tonemapping_pars_fragment`), числа — из `cardLight.ts`. */
const AGX = `${contrast}
vec3 dskAgx( vec3 c ){ c = ${glslMat3(AGX_IN)} * ( ${glslMat3(SRGB_TO_REC2020)} * c );
  c = clamp( ( log2( max( c, 1e-10 ) ) - ( ${AGX_MIN_EV} ) ) / ( ${AGX_MAX_EV} - ( ${AGX_MIN_EV} ) ), 0.0, 1.0 );
  c = pow( max( vec3( 0.0 ), ${glslMat3(AGX_OUT)} * dskCon( c ) ), vec3( 2.2 ) );
  return clamp( ${glslMat3(REC2020_TO_SRGB)} * c, 0.0, 1.0 ); }`;

const DECL = `
uniform sampler2D tD0; uniform sampler2D tD1; uniform float uLampK; uniform float uDOn; uniform vec4 uDB; uniform vec2 uDT; uniform float uDY;
uniform vec2 uDS; uniform vec3 uDLp; uniform float uDRel; uniform vec3 uLift; uniform vec3 uHaze; uniform vec3 uSht; uniform vec3 uFr;
uniform float uDK; uniform float uGn; uniform vec4 uTn; varying vec3 vWp;
vec3 dskE( vec2 q, vec2 t ){ vec2 uv = ( t + clamp( q, uDT, 1.0 - uDT ) ) / vec2( 3.0, 2.0 ); return mix( texture2D( tD1, uv ).rgb, texture2D( tD0, uv ).rgb, uLampK ); }
vec2 dskQ(){ return vec2( ( vWp.x - uDB.x ) / ( uDB.y - uDB.x ), ( uDB.w - vWp.z ) / ( uDB.w - uDB.z ) ); }
vec2 dskFr(){ return vec2( 0.5 + ( gl_FragCoord.x - uFr.x ) / uFr.y, gl_FragCoord.y / uFr.z ); }
${AGX}`;

const VERT_DECL = 'varying vec3 vWp; uniform vec4 uDM;';
const VERT_WP = 'vWp = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz * uDM.x + uDM.yzw;';

// Рассеянный свет вещи — с карты: грань вверх, вбок или к сидящему (доли — по квадратам нормали); у
// самого стола бока темнее (стол заслоняет им полнеба); блик живых источников — по доле света лампы.
const LIGHT = `{ float dK = uDK * uDOn; vec3 dN = inverseTransformDirection( normal, viewMatrix ), dW = dN * dN; vec2 dq = dskQ();
  vec3 dT = dskE( dq, vec2( 0.0, 0.0 ) ), dXp = dskE( dq, vec2( 1.0, 0.0 ) ), dXn = dskE( dq, vec2( 2.0, 0.0 ) ), dZ = dN.z > 0.0 ? dskE( dq, vec2( 0.0, 1.0 ) ) : 0.5 * ( dXp + dXn );
  float dUp = dW.y * step( 0.0, dN.y ), dAo = mix( 0.5 + 0.5 * smoothstep( 0.0, 0.035, vWp.y - uDY ), 1.0, dUp );
  vec3 dE = ( dW.x * ( dN.x > 0.0 ? dXp : dXn ) + dUp * dT + ( dW.y - dUp ) * 0.2 * dT + dW.z * dZ ) * dAo; float dV = dskE( dq, vec2( 1.0, 1.0 ) ).g;
#ifdef USE_NORMALMAP_TANGENTSPACE
  { vec3 dN0 = inverseTransformDirection( nonPerturbedNormal, viewMatrix ), dLl = normalize( uDLp - vWp ); vec2 dUv = clamp( dq, uDT, 1.0 - uDT ) / vec2( 3.0, 2.0 ); vec3 dLm = max( texture2D( tD0, dUv ).rgb - texture2D( tD1, dUv ).rgb, 0.0 ) * uLampK;
    dE += uDRel * smoothstep( 0.96, 0.995, dN0.y ) * dLm * ( clamp( dot( dN, dLl ) / max( dot( dN0, dLl ), 0.12 ), 0.0, 3.0 ) - 1.0 ); dE = max( dE, 0.0 ); }
#endif
  if ( uDS.y > 0.0 ) { float dL = max( dE.r, max( dE.g, dE.b ) ); if ( dL > uDS.x ) dE *= ( uDS.x + uDS.y * log( 1.0 + ( dL - uDS.x ) / uDS.y ) ) / dL; }
  // Наведение и «сюда нельзя» — долей света вещи; без карты — тем же множителем на свет сцены.
  vec3 dC = mix( material.diffuseColor, uTn.rgb, uTn.a ), dR = uGn * min( dC / max( material.diffuseColor, vec3( 0.02 ) ), vec3( 4.0 ) );
  reflectedLight.directDiffuse *= ( 1.0 - dK ) * dR; reflectedLight.indirectDiffuse = mix( reflectedLight.indirectDiffuse * dR, dE * uGn * dC, dK ); reflectedLight.directSpecular *= mix( 1.0, dV, dK ); }`;

// Обработка кадра: подъём теней, тёплая дымка по месту в кадре 16 : 9, раздельный тон, кривая плёнки.
const POST = `if ( uDOn > 0.5 ) { vec3 c = gl_FragColor.rgb; vec2 hq = ( dskFr() - vec2( 0.5, 0.70 ) ) * vec2( 1.5, 1.15 );
  c += uLift + uHaze * ( 0.02 + exp( -dot( hq, hq ) * 4.0 ) );
  float l = dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ); c *= mix( uSht, vec3( 1.04, 1.0, 0.94 ), smoothstep( 0.0, 0.45, l ) ); gl_FragColor.rgb = dskAgx( max( c, 0.0 ) ); }`;
// Плёнка — уже в цвете экрана, как у кадра комнаты (`frames/shaders.ts`): затемнение углов и насыщенность.
// Запас кадра — 1,35 × 1,2 его середины 16 : 9.
const FILM = `if ( uDOn > 0.5 ) { vec3 c = gl_FragColor.rgb; vec2 fq = dskFr(), q = vec2( ( fq.x - 0.5 ) / 1.35, fq.y / 1.2 - 0.44 ); q.y *= q.y > 0.0 ? 0.6 : 1.0;
  c *= mix( 1.0, smoothstep( 0.95, 0.22, length( q * vec2( 1.0, 1.1 ) ) ), 0.6 ); float l = dot( c, vec3( 0.299, 0.587, 0.114 ) ); gl_FragColor.rgb = max( mix( vec3( l ), c, 1.14 ), 0.0 ); }`;

type Shader = { uniforms: U; vertexShader: string; fragmentShader: string };

// Карты света нет (нет файлов комнаты: CI, чужая машина) — от заплатки остаётся только наведение и
// «сюда нельзя» множителем на свет сцены. Выборки из карты и обработка кадра в программу не
// попадают вовсе (T-51): условие в шейдере их не спасало — программная отрисовка считает обе ветки, и
// кадр стола без видеокарты шёл втрое дольше.
const DECL_PLAIN = 'uniform float uGn; uniform vec4 uTn;';
const LIGHT_PLAIN = `{ vec3 dC = mix( material.diffuseColor, uTn.rgb, uTn.a ), dR = uGn * min( dC / max( material.diffuseColor, vec3( 0.02 ) ), vec3( 4.0 ) );
  reflectedLight.directDiffuse *= dR; reflectedLight.indirectDiffuse *= dR; }`;

function inject(sh: Shader, light: ThingLight, flat: boolean, mapped: boolean): void {
  Object.assign(sh.uniforms, SHARED, light);
  if (!mapped) {
    // Деталь без своего света без карты не меняется совсем.
    if (flat) return;
    if (!sh.fragmentShader.includes('#include <lights_fragment_end>')) {
      console.warn('вещи стола: шейдер библиотеки изменился, свет стола не подключён');
      return;
    }
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>\n${DECL_PLAIN}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${LIGHT_PLAIN}`);
    return;
  }
  const need = [
    ['#include <opaque_fragment>', sh.fragmentShader],
    ['#include <colorspace_fragment>', sh.fragmentShader],
    ['#include <project_vertex>', sh.vertexShader],
    ...(flat ? [] : [['#include <lights_fragment_end>', sh.fragmentShader]]),
  ] as const;
  if (need.some(([chunk, src]) => !src.includes(chunk))) {
    console.warn('вещи стола: шейдер библиотеки изменился, свет стола не подключён');
    return;
  }
  sh.vertexShader = sh.vertexShader
    .replace('#include <common>', `#include <common>\n${VERT_DECL}`)
    .replace('#include <project_vertex>', `#include <project_vertex>\n${VERT_WP}`);
  let f = sh.fragmentShader.replace('#include <common>', `#include <common>\n${DECL}`);
  f = flat
    ? // Детали без своего света (стрелки приборов, погашенный экран): свет грани, смотрящей к сидящему.
      f.replace(
        '#include <opaque_fragment>',
        `{ float dK = uDK * uDOn; outgoingLight = mix( outgoingLight, diffuseColor.rgb * dskE( dskQ(), vec2( 0.0, 1.0 ) ) * uGn, dK ); }\n#include <opaque_fragment>\n${POST}`,
      )
    : f
        .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${LIGHT}`)
        .replace('#include <opaque_fragment>', `#include <opaque_fragment>\n${POST}`);
  sh.fragmentShader = f.replace(
    '#include <colorspace_fragment>',
    `#include <colorspace_fragment>\n${FILM}`,
  );
}

/** Материалы с заплаткой: карта света появилась или ушла — им собрать программу заново. */
const patched = new Set<Material>();

function patch<M extends Material>(m: M, light: ThingLight, flat: boolean): M {
  if (m.userData.dsk) return m;
  m.userData.dsk = light;
  const prev = m.onBeforeCompile;
  const key = m.customProgramCacheKey?.bind(m);
  m.onBeforeCompile = (sh, r) => {
    prev?.call(m, sh, r);
    inject(sh as unknown as Shader, light, flat, deskMapped());
  };
  // С картой и без неё — разные программы.
  m.customProgramCacheKey = () =>
    `${key ? key() : ''}|dsk${flat ? 'f' : ''}${deskMapped() ? 'm' : ''}`;
  m.needsUpdate = true;
  patched.add(m);
  m.addEventListener('dispose', () => patched.delete(m));
  return m;
}

/** Материал со светом сцены (`MeshStandardMaterial` и родня) — свет стола с карты. */
export const deskPatch = <M extends Material>(m: M, light: ThingLight): M => patch(m, light, false);
/** Материал без света (`MeshBasicMaterial`) — на столе берёт свет грани, смотрящей к сидящему. */
export const deskPatchFlat = <M extends Material>(m: M, light: ThingLight): M =>
  patch(m, light, true);

/**
 * Тень под вещью (демо, `deskBlobMat`): пятно касания по контуру (скруглённый прямоугольник) и полоса
 * от лампы — контур, протянутый вдоль сдвига; чем дальше от вещи, тем шире край и слабее. Числа — в
 * метрах комнаты демо: `uBC` — середина (x, z) и поворот (cos, sin); `uBH` — половины сторон, радиус
 * угла, ширина мягкого края; `uBL` — сдвиг полосы (x, z), сила полосы, сила пятна; `uBT` — цвет.
 */
export function blobShadow() {
  const u = {
    uBC: { value: new Vector4(0, 0, 1, 0) },
    uBH: { value: new Vector4(0.1, 0.1, 0.005, 0.01) },
    uBL: { value: new Vector4(0, 0, 0, 0.3) },
    uBT: { value: new Vector3(0, 0, 0) },
  };
  const mat = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: CustomBlending,
    blendSrc: SrcAlphaFactor,
    blendDst: OneMinusSrcAlphaFactor,
    blendSrcAlpha: OneFactor,
    blendDstAlpha: OneMinusSrcAlphaFactor,
    uniforms: { ...u, uDM: SHARED.uDM },
    vertexShader: `${VERT_DECL} void main(){ vec4 w = modelMatrix * vec4( position, 1.0 ); vWp = w.xyz * uDM.x + uDM.yzw; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `varying vec3 vWp; uniform vec4 uBC; uniform vec4 uBH; uniform vec4 uBL; uniform vec3 uBT;
float sdR( vec2 p ){ vec2 q = vec2( uBC.z * p.x - uBC.w * p.y, uBC.w * p.x + uBC.z * p.y ), d = abs( q ) - uBH.xy + uBH.z; return length( max( d, 0.0 ) ) + min( max( d.x, d.y ), 0.0 ) - uBH.z; }
void main(){ vec2 p = vWp.xz - uBC.xy; float a = uBL.w * ( 1.0 - smoothstep( -0.002, uBH.w, sdR( p ) ) ), s = 0.0, ll = length( uBL.xy );
  if ( uBL.z > 0.0 && ll > 1e-4 ) { float lo = 0.0, hi = 1.0;
    for ( int i = 0; i < 16; i++ ) { float m1 = mix( lo, hi, 0.3333 ), m2 = mix( lo, hi, 0.6667 ); if ( sdR( p - uBL.xy * m1 ) <= sdR( p - uBL.xy * m2 ) + 1e-6 ) hi = m2; else lo = m1; }
    float tm = 0.5 * ( lo + hi ), dm = sdR( p - uBL.xy * tm ), ta = tm;
    if ( dm < 0.0 ) { if ( sdR( p ) <= 0.0 ) ta = 0.0; else { float a0 = 0.0, a1 = tm; for ( int i = 0; i < 10; i++ ) { float c = 0.5 * ( a0 + a1 ); if ( sdR( p - uBL.xy * c ) > 0.0 ) a0 = c; else a1 = c; } ta = a1; } }
    float w = 0.003 + 0.16 * tm * ll; s = ( 1.0 - smoothstep( -w, w, dm ) ) * ( 1.0 - 0.7 * ta ); }
  gl_FragColor = vec4( uBT, 1.0 - ( 1.0 - a ) * ( 1.0 - uBL.z * s ) ); }`,
  });
  return { mat, u };
}

/** Свет стола: карта для расчётов (тень от лампы) и место лампы; null — карты нет. */
export const deskLight: {
  map: DeskMap | null;
  lamp: [number, number, number] | null;
  grade: { on: Grade; off: Grade } | null;
} = { map: null, lamp: null, grade: null };

/**
 * Состав источников сцены стола: меняется — программы материалов собираются заново (число источников
 * — часть программы). По нему вещи заранее собирают программу «в руке».
 */
export const sceneRev = { n: 0 };
/** Для какого состава источников и окружения сцены собраны программы (окружение — тоже часть программы). */
export const sceneKey = (scene: { environment: unknown }): number =>
  sceneRev.n * 2 + (scene.environment ? 1 : 0);

type Change = 'map' | 'lamp';
const listeners = new Set<(what: Change) => void>();
const changed = (what: Change) => {
  if (what === 'map') for (const m of patched) m.needsUpdate = true;
  for (const fn of listeners) fn(what);
};
/** Что-то сменилось (карта загрузилась, свет лампы) — холсту нужен кадр. Возвращает отписку. */
export function onDeskLight(fn: (what: Change) => void): () => void {
  listeners.add(fn);
  return () => {
    listeners.delete(fn);
  };
}

function applyGrade(): void {
  const g = deskLight.grade;
  if (!g) return;
  const m = mixGrade(g.on, g.off, SHARED.uLampK.value);
  SHARED.uLift.value.fromArray(m.lift);
  SHARED.uHaze.value.fromArray(m.haze);
  SHARED.uSht.value.fromArray(m.sht);
}

/** Свет лампы сейчас (0…1): пишет комната — у кадра и вещей стола он один. */
export function setDeskLamp(k: number): void {
  if (SHARED.uLampK.value !== k) {
    SHARED.uLampK.value = k;
    applyGrade();
    changed('lamp');
  }
}
export const deskLampK = (): number => SHARED.uLampK.value;

/** Окно и комната: перевод мира стола в метры демо и место середины кадра 16 : 9 на холсте. */
export function setDeskFrame(room: Room, dpr: number): void {
  const p = room.p;
  SHARED.uDM.value.set(1 / p, 0, CORK_Y, ROOM_M.deskFarZ);
  const h = 2 * p * Math.tan(Math.PI / 8) * dpr;
  SHARED.uFr.value.set((room.vp.width * dpr) / 2, (h * 16) / 9, h);
}

async function readMap(name: string, w: number, h: number): Promise<Float32Array> {
  const res = await fetch(roomUrl(name));
  if (!res.ok) throw new Error(`${name}: ${res.status}`);
  const bmp = await createImageBitmap(await res.blob(), {
    premultiplyAlpha: 'none',
    colorSpaceConversion: 'none',
  });
  if (bmp.width !== 2 * w || bmp.height !== h) throw new Error(`${name}: размер`);
  const c = document.createElement('canvas');
  c.width = 2 * w;
  c.height = h;
  const g = c.getContext('2d', { willReadFrequently: true });
  if (!g) throw new Error('2d');
  g.drawImage(bmp, 0, 0);
  bmp.close();
  return decodeLight(g.getImageData(0, 0, 2 * w, h).data, w, h);
}

function texture(rgb: Float32Array, w: number, h: number): DataTexture {
  const d = new Uint16Array(w * h * 4);
  const one = DataUtils.toHalfFloat(1);
  for (let k = 0; k < w * h; k++) {
    for (let ch = 0; ch < 3; ch++)
      d[k * 4 + ch] = DataUtils.toHalfFloat(Math.min(65000, rgb[k * 3 + ch] ?? 0));
    d[k * 4 + 3] = one;
  }
  const t = new DataTexture(d, w, h, RGBAFormat, HalfFloatType);
  t.colorSpace = LinearSRGBColorSpace;
  t.minFilter = t.magFilter = LinearFilter;
  t.needsUpdate = true;
  return t;
}

let loading: Promise<boolean> | null = null;

let roomOn = true;
/**
 * Есть ли кадр комнаты. Нет (файлы не отдались, серая комната-заглушка) — вещи стола идут прежним
 * ровным светом, как она: свет с карты на сером столе выглядел бы чужим.
 */
export function setDeskRoom(on: boolean): void {
  if (roomOn === on) return;
  roomOn = on;
  SHARED.uDOn.value = deskLight.map && on ? 1 : 0;
  changed('map');
}
/** Вещи стола сейчас освещены с карты (карта загружена и кадр комнаты есть). */
export const deskMapped = (): boolean => !!deskLight.map && roomOn;

/** Загрузить карту света стола (один раз за страницу); false — карты нет, свет прежний. */
export function loadDeskLight(): Promise<boolean> {
  loading ??= (async () => {
    try {
      const [res, light] = await Promise.all([fetch(roomUrl('desk.json')), roomLight()]);
      if (!res.ok || !light) return false;
      const j = (await res.json()) as {
        bb?: [number, number, number, number];
        y?: number;
        tile?: [number, number];
        grid?: [number, number];
      };
      if (!j.bb || !j.tile || j.y == null || j.grid?.[0] !== 3 || j.grid[1] !== 2) return false;
      const grade = (s: 'on' | 'off') => (light.states[s] as { grade?: Grade }).grade;
      const gOn = grade('on');
      const gOff = grade('off');
      if (!gOn || !gOff) return false;
      const [tw, th] = j.tile;
      const [on, off] = await Promise.all([
        readMap('desk_on.png', 3 * tw, 2 * th),
        readMap('desk_off.png', 3 * tw, 2 * th),
      ]);
      deskLight.map = { bb: j.bb, y: j.y, tile: j.tile, on, off };
      deskLight.grade = { on: gOn, off: gOff };
      const lamp = light.states.on.lights.find((l) => l.name === 'desk_lamp');
      deskLight.lamp = lamp ? lamp.pos : null;
      SHARED.tD0.value = texture(on, 3 * tw, 2 * th);
      SHARED.tD1.value = texture(off, 3 * tw, 2 * th);
      SHARED.uDB.value.fromArray(j.bb);
      SHARED.uDT.value.set(0.5 / tw, 0.5 / th);
      SHARED.uDY.value = j.y;
      if (lamp) SHARED.uDLp.value.fromArray(lamp.pos);
      applyGrade();
      SHARED.uDOn.value = roomOn ? 1 : 0;
      changed('map');
      return true;
    } catch {
      return false;
    }
  })();
  return loading;
}
