import {
  AddEquation,
  type BufferGeometry,
  CustomBlending,
  MaxEquation,
  Mesh,
  NoBlending,
  OneFactor,
  OneMinusSrcAlphaFactor,
  OrthographicCamera,
  PlaneGeometry,
  Scene,
  ShaderMaterial,
  SrcAlphaFactor,
  type Texture,
  Vector2,
  Vector4,
  type WebGLRenderer,
  type WebGLRenderTarget,
  ZeroFactor,
} from 'three';
import type { Item, LiveMeta, Rect4 } from './live.ts';

/** Куда и что собирать: участок кадра (`view`, точки кадра) — в место `at` цели (точки от левого низа). */
export interface BlitTo {
  /** Какая часть кадра собирается; нет — весь кадр. */
  view?: Rect4;
  /** Левый нижний угол в цели; нет — на всю цель. */
  at?: readonly [number, number];
  /** Перерисовать только этот участок кадра (остальное в цели уже собрано). */
  clip?: Rect4;
}

/**
 * Составной кадр (T-36): исходный кадр целиком и поверх — участки живых частей (как `lvBlit` лёгкой
 * страницы демо). Участок — прямоугольник в точках кадра с картинкой или двумя клетками листа кадров
 * (между соседними кадрами хода — плавно); к краям сходит на нет, шва с кадром не видно. Цепочка
 * лампы — полоса: её строки едут вверх на недотянутый ход и отклоняются маятником, выше кромки
 * абажура не рисуются.
 *
 * В четвёртом числе собранного кадра — поправка маски «перед стеной» (за этими точками листы доски
 * не видны): 0,5 — как в кадре; у цепочки на месте покоя — меньше (там её больше нет), там, где она
 * сейчас, — больше. Иначе, качнувшись на лист доски, цепочка за ним пропадала бы.
 */

const PATCH_VS = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`;

const PATCH_FS = /* glsl */ `
uniform sampler2D tA;
uniform sampler2D tB;
uniform vec4 uA;
uniform vec4 uB;
uniform float uF;
uniform float uK;
uniform vec2 uPS;
uniform float uFe;
uniform float uAl;
varying vec2 vUv;
void main() {
  vec4 ta = texture2D( tA, uA.xy + vUv * uA.zw ), tb = texture2D( tB, uB.xy + vUv * uB.zw );
  vec3 c = mix( ta.rgb, tb.rgb, uF );
  vec2 e = min( vUv, 1.0 - vUv ) * uPS;
  float edge = uFe > 0.0 ? smoothstep( 0.0, uFe, min( e.x, e.y ) ) : 1.0;
  gl_FragColor = vec4( c, uK * edge * ( uAl > 0.5 ? max( ta.a, tb.a ) : 1.0 ) );
}`;

const BASE_FS = /* glsl */ `
uniform sampler2D tA;
varying vec2 vUv;
void main() {
  gl_FragColor = vec4( texture2D( tA, vUv ).rgb, 0.5 );
}`;

const CHAIN_VS = /* glsl */ `
uniform vec4 uR;
uniform vec4 uC;
uniform vec2 uL;
uniform float uPull;
uniform float uTh;
uniform vec4 uV;
varying vec2 vUv;
varying float vY;
void main() {
  vUv = uv;
  float sx = mix( uR.x, uR.z, uv.x ), sy = mix( uR.w, uR.y, uv.y );
  float s1 = ( sy - uC.z ) / uC.w, sp = s1 - ( 1.0 - uPull ) * uL.y;
  float f = uL.x * pow( max( sp, 0.0 ) / uL.x, 1.25 ), ux = uTh * f;
  float dx = sx + ux * uC.w + uC.y * ( sp - s1 );
  float dy = uC.z + ( sp - ux * ux / ( 2.0 * max( sp, 0.004 ) ) ) * uC.w;
  vY = dy;
  gl_Position = vec4( ( dx - uV.x ) / ( uV.z - uV.x ) * 2.0 - 1.0, 1.0 - ( dy - uV.y ) / ( uV.w - uV.y ) * 2.0, 0.0, 1.0 );
}`;

const CHAIN_FS = /* glsl */ `
uniform sampler2D tA;
uniform float uRim;
uniform vec2 uWide;
varying vec2 vUv;
varying float vY;
void main() {
  if ( vY < uRim ) discard;
  vec4 c = texture2D( tA, vUv );
  // Место покоя: линия цепочки с запасом в пару точек по сторонам — маска там гасится.
  if ( uWide.x > 0.0 ) {
    float a = c.a;
    for ( int i = 1; i <= 3; i++ ) {
      float d = float( i ) * uWide.x;
      a = max( a, max( texture2D( tA, vUv + vec2( d, 0.0 ) ).a, texture2D( tA, vUv - vec2( d, 0.0 ) ).a ) );
    }
    c = vec4( 0.0, 0.0, 0.0, clamp( a * 3.0, 0.0, 1.0 ) );
  }
  // Где цепочка сейчас: в маску — её линия (0,5…1).
  if ( uWide.y > 0.5 ) c = vec4( 0.0, 0.0, 0.0, 0.5 + 0.5 * clamp( c.a * 1.5, 0.0, 1.0 ) );
  gl_FragColor = c;
}`;

const ONE = [0, 0, 1, 1] as const;
/** Больше участков разом не бывает: лоток, огонёк, лампа вызова, письма, трубка, фон цепочки, кнопки. */
const PATCHES = 14;

const slot = <T>(value: T) => ({ value });

/** Участок красит цвет, четвёртое число кадра (маску) не трогает. */
const KEEP_ALPHA = {
  blending: CustomBlending,
  blendEquation: AddEquation,
  blendSrc: SrcAlphaFactor,
  blendDst: OneMinusSrcAlphaFactor,
  blendSrcAlpha: ZeroFactor,
  blendDstAlpha: OneFactor,
} as const;

function patchMaterial(black: Texture) {
  return new ShaderMaterial({
    depthTest: false,
    depthWrite: false,
    toneMapped: false,
    transparent: true,
    ...KEEP_ALPHA,
    vertexShader: PATCH_VS,
    fragmentShader: PATCH_FS,
    uniforms: {
      tA: slot<Texture>(black),
      tB: slot<Texture>(black),
      uA: slot(new Vector4(...ONE)),
      uB: slot(new Vector4(...ONE)),
      uF: slot(0),
      uK: slot(1),
      uPS: slot(new Vector2(1, 1)),
      uFe: slot(0),
      uAl: slot(0),
    },
  });
}

export class LiveLayer {
  private scene = new Scene();
  private cam = new OrthographicCamera(0, 1, 1, 0, -1, 1);
  private base: Mesh<BufferGeometry, ShaderMaterial>;
  private patches: Mesh<BufferGeometry, ShaderMaterial>[] = [];
  private chain: Mesh<BufferGeometry, ShaderMaterial>;
  /** Та же полоса на месте покоя: стирает там линию цепочки из маски. */
  private chainWas: Mesh<BufferGeometry, ShaderMaterial>;
  /** И там, где цепочка сейчас: вписывает её линию в маску. */
  private chainIs: Mesh<BufferGeometry, ShaderMaterial>;

  constructor(black: Texture, meta: LiveMeta, frame: [number, number]) {
    const quad = (m: ShaderMaterial, order: number) => {
      const g = new PlaneGeometry(1, 1);
      g.translate(0.5, 0.5, 0);
      const q = new Mesh(g, m);
      q.frustumCulled = false;
      q.renderOrder = order;
      this.scene.add(q);
      return q;
    };
    this.base = quad(
      new ShaderMaterial({
        depthTest: false,
        depthWrite: false,
        toneMapped: false,
        blending: NoBlending,
        vertexShader: PATCH_VS,
        fragmentShader: BASE_FS,
        uniforms: { tA: slot<Texture>(black) },
      }),
      0,
    );
    for (let i = 0; i < PATCHES; i++) this.patches.push(quad(patchMaterial(black), 1 + i));
    const C = meta.chain;
    const strip = (order: number, blend: object, wide: number, mark = 0) => {
      const q = new Mesh(
        new PlaneGeometry(1, 1, 1, 64),
        new ShaderMaterial({
          depthTest: false,
          depthWrite: false,
          toneMapped: false,
          transparent: true,
          ...blend,
          vertexShader: CHAIN_VS,
          fragmentShader: CHAIN_FS,
          uniforms: {
            tA: slot<Texture>(black),
            uR: slot(new Vector4(...C.rect)),
            uC: slot(new Vector4(C.ax, C.kx, C.ay, C.ky)),
            uL: slot(new Vector2(C.len, C.travel)),
            uPull: slot(0),
            uTh: slot(0),
            uRim: slot(C.rim),
            uV: slot(new Vector4(0, 0, frame[0], frame[1])),
            uWide: slot(new Vector2(wide / (C.rect[2] - C.rect[0]), mark)),
          },
        }),
      );
      q.frustumCulled = false;
      q.renderOrder = order;
      this.scene.add(q);
      return q;
    };
    // Место покоя: цвет не трогается, маска стирается по линии цепочки (шаг запаса — 1,5 точки кадра).
    this.chainWas = strip(
      19,
      {
        blending: CustomBlending,
        blendEquation: AddEquation,
        blendSrc: ZeroFactor,
        blendDst: OneFactor,
        blendSrcAlpha: ZeroFactor,
        blendDstAlpha: OneMinusSrcAlphaFactor,
      },
      1.5,
    );
    // Сама цепочка: цвет — поверх кадра, маска не трогается…
    this.chain = strip(20, KEEP_ALPHA, 0);
    // …и её линия — в маску (наибольшее из двух), цвет не трогается.
    this.chainIs = strip(
      21,
      {
        blending: CustomBlending,
        blendEquation: AddEquation,
        blendSrc: ZeroFactor,
        blendDst: OneFactor,
        blendEquationAlpha: MaxEquation,
        blendSrcAlpha: OneFactor,
        blendDstAlpha: OneFactor,
      },
      0,
      1,
    );
  }

  /**
   * Собрать кадр `w × h` (или его часть, `to.view`) в `rt`: `base` и участки поверх. Участок, чьей
   * картинки ещё нет (`tex` вернул undefined), пропускается.
   */
  blit(
    r: WebGLRenderer,
    rt: WebGLRenderTarget,
    base: Texture,
    items: readonly Item[],
    w: number,
    h: number,
    tex: (name: string) => Texture | undefined,
    to: BlitTo = {},
  ): void {
    const view = to.view ?? [0, 0, w, h];
    (this.base.material.uniforms as { tA: { value: Texture } }).tA.value = base;
    this.base.material.uniformsNeedUpdate = true;
    for (const q of [this.chain, this.chainWas, this.chainIs]) q.visible = false;
    let n = 0;
    for (const it of items) {
      const a = tex(it.a);
      if (!a) continue;
      if ('chain' in it) {
        for (const q of [this.chain, this.chainWas, this.chainIs]) {
          const u = q.material.uniforms as {
            tA: { value: Texture };
            uPull: { value: number };
            uTh: { value: number };
            uV: { value: Vector4 };
          };
          u.tA.value = a;
          u.uV.value.set(...view);
          // Полоса места покоя остаётся в покое.
          if (q !== this.chainWas) {
            u.uPull.value = it.pull;
            u.uTh.value = it.th;
          }
          q.material.uniformsNeedUpdate = true;
          q.visible = true;
        }
        continue;
      }
      const q = this.patches[n++];
      if (!q) break;
      const u = q.material.uniforms as {
        tA: { value: Texture };
        tB: { value: Texture };
        uA: { value: Vector4 };
        uB: { value: Vector4 };
        uF: { value: number };
        uK: { value: number };
        uPS: { value: Vector2 };
        uFe: { value: number };
        uAl: { value: number };
      };
      const [x0, y0, x1, y1] = it.r;
      q.visible = true;
      q.position.set(x0 / w, 1 - y1 / h, 0);
      q.scale.set((x1 - x0) / w, (y1 - y0) / h, 1);
      u.tA.value = a;
      u.tB.value = a;
      u.uA.value.set(...(it.ca ?? ONE));
      u.uB.value.set(...(it.cb ?? it.ca ?? ONE));
      u.uF.value = it.f ?? 0;
      u.uK.value = it.k ?? 1;
      u.uFe.value = it.fe ?? 0;
      u.uAl.value = it.al ? 1 : 0;
      u.uPS.value.set(x1 - x0, y1 - y0);
      q.material.uniformsNeedUpdate = true;
    }
    for (let i = n; i < this.patches.length; i++) {
      const q = this.patches[i];
      if (q) q.visible = false;
    }
    // Камера смотрит на нужную часть кадра (ось y кадра — вниз, цели — вверх).
    this.cam.left = view[0] / w;
    this.cam.right = view[2] / w;
    this.cam.top = 1 - view[1] / h;
    this.cam.bottom = 1 - view[3] / h;
    this.cam.updateProjectionMatrix();
    const vw = view[2] - view[0];
    const vh = view[3] - view[1];
    if (to.at) {
      rt.viewport.set(to.at[0], to.at[1], vw, vh);
      rt.scissor.set(to.at[0], to.at[1], vw, vh);
      rt.scissorTest = true;
    } else {
      rt.viewport.set(0, 0, rt.width, rt.height);
      const c = to.clip;
      // Участок кадра → точки цели (цель может быть меньше кадра не бывает: тот же размер).
      if (c) rt.scissor.set(c[0], h - c[3], c[2] - c[0], c[3] - c[1]);
      rt.scissorTest = !!c;
    }
    r.setRenderTarget(rt);
    // Исходный кадр кладётся без смешения — чистить цель не нужно.
    r.render(this.scene, this.cam);
    r.setRenderTarget(null);
  }

  dispose(): void {
    for (const q of [this.base, ...this.patches, this.chain, this.chainWas, this.chainIs]) {
      q.geometry.dispose();
      q.material.dispose();
    }
  }
}
