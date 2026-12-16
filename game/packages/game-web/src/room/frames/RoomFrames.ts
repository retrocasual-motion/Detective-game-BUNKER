import { type Camera, ROOM_CORK, roomUrl } from '@bunker/shared';
import {
  DataTexture,
  DoubleSide,
  LinearFilter,
  LinearMipmapLinearFilter,
  Matrix4,
  Mesh,
  NearestFilter,
  NoBlending,
  NoColorSpace,
  OrthographicCamera,
  PlaneGeometry,
  Quaternion,
  RepeatWrapping,
  Scene,
  ShaderMaterial,
  Texture,
  Vector2,
  Vector3,
  Vector4,
  WebGLRenderer,
  WebGLRenderTarget,
} from 'three';
import { watchGl } from '../../glLost.tsx';
import { CORK_Y, type Pose, type Room, walkLength } from '../camera.ts';
import { decodeLight, type Grade, lightImages } from './cardLight.ts';
import { LiveLayer } from './LiveLayer.ts';
import {
  cellOf,
  deskActive,
  deskCells,
  deskItems,
  flyItems,
  fullKey,
  type Item,
  itemTextures,
  LIVE_IDLE,
  type LiveMeta,
  type LiveState,
  liveFile,
  pathItems,
  type Rect4,
  routeKey,
} from './live.ts';
import { frameCamera, frameInWindow, keyAt, plateFix, ss } from './math.ts';
import { FIN_FS, QUAD_VS, WARP_FS, WARP_VS } from './shaders.ts';

/**
 * Комната следователя готовыми кадрами (T-34; лёгкая страница демо, ART-127): кадр стола при горящей
 * и погашенной лампе, плита доски, опорные кадры пути к доске и подлёта к телефону с глубиной. Между
 * опорными кадрами картинка не растворяется, а сдвигается как объёмная (сетка по глубине).
 *
 * Один холст WebGL на два слоя: сначала весь кадр (его копия ложится на задний холст, под доску),
 * затем только то, что стоит перед стеной (лампа, монитор — остаётся на холсте, поверх листов доски).
 *
 * Кадры грузятся по частям: сначала кадр стола и плита доски нынешнего состояния лампы, потом второе
 * состояние, потом опорные кадры пути и подлёта. Пока опорных кадров нет, переход не начинается
 * (`can`) — игрок не видит оборванного движения.
 */

export type LampSet = 'on' | 'off';
export type FrameRoute = 'wall' | 'phone';

/** Что показать. */
export interface FrameView {
  room: Room;
  /** Камера комнаты. */
  pose: Pose;
  /** Каким путём идёт камера и где она на нём: 0 — за столом, 1 — у доски или у телефона. */
  route: FrameRoute;
  u: number;
  /** Лампа: 0 — погашена, 1 — горит (между — разгорается или гаснет). */
  lamp: number;
  /** Камера доски (её двигает игрок): пробка плиты идёт за листами. */
  board: Camera;
}

interface KeyMeta {
  pos: [number, number, number];
  quat: [number, number, number, number];
  proj: number[];
  g?: number;
}
interface RouteMeta {
  K: number;
  grid: [number, number];
  dz: [number, number];
  frames: KeyMeta[];
  /** Размер опорных кадров и последнего кадра (телефон крупно), точки. */
  size?: [number, number];
  end?: [number, number];
}
interface Meta {
  /** Размер кадра стола, точки. */
  size?: [number, number];
  path: RouteMeta & {
    wx: { zt: number };
    plate: {
      z: number;
      hide: [number, number];
      cam: KeyMeta;
      /** Фактура пробки вблизи: сила, ширина образца (м), границы пробки (x0, x1, y0, y1). */
      ck?: { k: number; w: number; bb: [number, number, number, number] };
    };
  };
  fly: RouteMeta;
  wall?: { light: [number, number] };
  states?: { on: { grade: Grade }; off: { grade: Grade } };
}

/** Свет на листах доски: две картинки для умножения и их поля (доля размера пробки). */
export interface CardLight {
  on: string;
  ratio: string;
  padX: number;
  padY: number;
}

interface Key {
  d: Texture;
  m: Texture;
  W: Matrix4;
  SP: Vector4;
  g: number;
}

/** Составной кадр: исходный с участками живых частей — и при каком их состоянии он собран. */
interface Composite {
  rt: WebGLRenderTarget;
  key: string;
  /** Какой участок кадра заняли участки в прошлый раз (null — не известно: перерисовать всё). */
  box: Rect4 | null;
}

/**
 * Ячейки кадра стола с живыми частями — одной картинкой на состояние лампы: у каждой ячейки ключ
 * того, что в ней собрано.
 */
interface Atlas {
  rt: WebGLRenderTarget;
  keys: string[];
}

const other = (s: LampSet): LampSet => (s === 'on' ? 'off' : 'on');
/** Картинки живых частей кадра стола — грузятся заранее: первое движение цепочки не ждёт файла. */
const DESK_LIVE = (nm: LampSet) => [
  `chain_bg_${nm}`,
  `chain_fg_${nm}`,
  `led_${nm}`,
  `tray_${nm}_d0`,
  `tray_${nm}_d1`,
  `ring_${nm}`,
  `inbox_${nm}`,
  `hs_${nm}`,
  `key_${nm}_h0`,
  `key_${nm}_h1`,
  `key_${nm}_rg`,
];
/** Листы кадров лотка и трубки шире 4096 точек: видеокарте послабее живые части не даём. */
const LIVE_MIN_TEXTURE = 8192;
/** Сколько файлов грузится разом: крупные кадры не должны занимать всю очередь браузера. */
const PARALLEL = 3;
/** Нет ответа о кадрах дольше этого — игра идёт без них. */
const META_TIMEOUT_MS = 8000;

/** Какой участок кадра занимают участки (с запасом на растушёвку); цепочка — неизвестно какой. */
function itemsBox(items: readonly Item[]): Rect4 | null {
  if (!items.length || items.some((i) => 'chain' in i)) return null;
  const rs = items.flatMap((i) => ('chain' in i ? [] : [i.r]));
  return [
    Math.floor(Math.min(...rs.map((r) => r[0]))) - 2,
    Math.floor(Math.min(...rs.map((r) => r[1]))) - 2,
    Math.ceil(Math.max(...rs.map((r) => r[2]))) + 2,
    Math.ceil(Math.max(...rs.map((r) => r[3]))) + 2,
  ];
}
const unionBox = (a: Rect4, b: Rect4): Rect4 => [
  Math.min(a[0], b[0]),
  Math.min(a[1], b[1]),
  Math.max(a[2], b[2]),
  Math.max(a[3], b[3]),
];

const world = (k: KeyMeta) =>
  new Matrix4().compose(new Vector3(...k.pos), new Quaternion(...k.quat), new Vector3(1, 1, 1));
const lens = (k: KeyMeta) =>
  new Vector4(k.proj[0] ?? 1, k.proj[5] ?? 1, k.proj[8] ?? 0, k.proj[9] ?? 0);

const slot = <T>(value: T) => ({ value });

const finUniforms = (black: Texture) => ({
  tR0: slot(black),
  tR1: slot(black),
  tP0: slot(black),
  tP1: slot(black),
  tWA: slot(black),
  tWB: slot(black),
  tMk: slot(black),
  tL0: slot(black),
  tL1: slot(black),
  uLr: slot([new Vector4(), new Vector4(), new Vector4()]),
  uLa: slot([new Vector4(), new Vector4(), new Vector4()]),
  uLk: slot(new Vector3()),
  uFS: slot(new Vector2(5184, 2592)),
  tE0: slot(black),
  tE1: slot(black),
  uMode: slot(0),
  uF: slot(0),
  uHide: slot(0),
  uLamp: slot(1),
  uPx: slot(1),
  uOut: slot(0),
  uPl: slot(new Vector2()),
  uIPV: slot(new Matrix4()),
  uEye: slot(new Vector3()),
  uPlZ: slot(0),
  uPlVP: slot(new Matrix4()),
  uFr: slot(new Vector4(1, 1, 0, 0)),
  uBc: slot(new Vector2(0, CORK_Y)),
  uBd: slot(new Vector3(1, 0, 0)),
  tCk: slot(black),
  uCkB: slot(new Vector4()),
  uCkS: slot(new Vector4()),
  uCkK: slot(0),
});

const warpUniforms = (black: Texture) => ({
  tD: slot(black),
  tM: slot(black),
  tC: slot(black),
  tC2: slot(black),
  uSrc: slot(0),
  uLamp: slot(1),
  uSW: slot(new Matrix4()),
  uSP: slot(new Vector4()),
  uVP: slot(new Matrix4()),
  uWx: slot(new Vector2(1e3, 0)),
  uDZ: slot(new Vector2(1, 1)),
  uD16: slot(0),
  uG: slot(new Vector2(1, 1)),
});

export class RoomFrames {
  /** 'wait' — ещё неизвестно, есть ли кадры; 'on' — показываются; 'off' — кадров нет (заглушка). */
  state: 'wait' | 'on' | 'off' = 'wait';
  /** Свет на листах доски (готов чуть позже кадра стола). */
  cardLight: CardLight | null = null;
  private renderer: WebGLRenderer | null = null;
  private meta: Meta | null = null;
  private dead = false;
  private black: DataTexture;
  private fin: ShaderMaterial;
  private warpMat: ShaderMaterial;
  private fu: ReturnType<typeof finUniforms>;
  private wu: ReturnType<typeof warpUniforms>;
  private finScene = new Scene();
  private warpScene = new Scene();
  private cam = new OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private rtA: WebGLRenderTarget | null = null;
  private rtB: WebGLRenderTarget | null = null;
  private roomTex: Partial<Record<LampSet, Texture>> = {};
  private plateTex: Partial<Record<LampSet, Texture>> = {};
  private pathTex: Record<LampSet, (Texture | undefined)[]> = { on: [], off: [] };
  private flyTex: Record<LampSet, (Texture | undefined)[]> = { on: [], off: [] };
  private pathKey: (Key | undefined)[] = [];
  private flyKey: (Key | undefined)[] = [];
  private queue: (() => Promise<void>)[] = [];
  private running = 0;
  private asked = new Set<string>();
  private size = { w: 0, h: 0 };
  /** Живые части (T-36): описание, их состояние, слой сборки, картинки и собранные кадры. */
  private liveMeta: LiveMeta | null = null;
  private live: LiveState = LIVE_IDLE;
  private layer: LiveLayer | null = null;
  private liveTex = new Map<string, Texture>();
  private liveAsked = new Set<string>();
  private composites = new Map<string, Composite>();
  /** Ячейки кадра стола: место в кадре и в общей картинке ячеек (точки от левого низа). */
  private cells: { r: Rect4; at: [number, number] }[] = [];
  private atlasSize: [number, number] = [0, 0];
  private atlas: Partial<Record<LampSet, Atlas>> = {};
  /** Для какого состояния частей и лампы участки опорных кадров уже спрошены. */
  private routeAsked = '';

  constructor(
    private canvas: HTMLCanvasElement,
    private onChange: () => void,
  ) {
    this.black = new DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1);
    this.black.needsUpdate = true;
    this.fu = finUniforms(this.black);
    this.wu = warpUniforms(this.black);
    this.fin = new ShaderMaterial({
      depthTest: false,
      depthWrite: false,
      toneMapped: false,
      vertexShader: QUAD_VS,
      fragmentShader: FIN_FS,
      uniforms: this.fu,
    });
    this.warpMat = new ShaderMaterial({
      side: DoubleSide,
      blending: NoBlending,
      toneMapped: false,
      vertexShader: WARP_VS,
      fragmentShader: WARP_FS,
      uniforms: this.wu,
    });
    const quad = new Mesh(new PlaneGeometry(2, 2), this.fin);
    quad.frustumCulled = false;
    this.finScene.add(quad);
  }

  /**
   * Начать: узнать, есть ли кадры, и грузить их; `lamp` — нынешнее состояние лампы, `paper` — цвет
   * бумаги листа в разметке (sRGB, 0…1): по нему считается свет на листах доски.
   */
  start(lamp: LampSet, paper: [number, number, number]): void {
    const off = () => {
      if (this.dead || this.state !== 'wait') return;
      this.state = 'off';
      this.onChange();
    };
    const timer = window.setTimeout(off, META_TIMEOUT_MS);
    void (async () => {
      try {
        const res = await fetch(roomUrl('lite.json'));
        if (!res.ok) throw new Error(String(res.status));
        const meta = (await res.json()) as Meta;
        if (this.dead || this.state !== 'wait') return;
        if (!meta.path?.frames || !meta.path.plate || !meta.fly?.frames)
          throw new Error('lite.json');
        this.renderer = new WebGLRenderer({
          canvas: this.canvas,
          antialias: false,
          alpha: true,
          premultipliedAlpha: true,
          powerPreference: 'high-performance',
        });
        this.renderer.autoClear = false;
        watchGl({ gl: this.renderer });
        this.meta = meta;
        const grid = new Mesh(
          new PlaneGeometry(2, 2, meta.path.grid[0], meta.path.grid[1]),
          this.warpMat,
        );
        grid.frustumCulled = false;
        this.warpScene.add(grid);
        const plate = meta.path.plate;
        this.fu.uPlVP.value.multiplyMatrices(
          new Matrix4().fromArray(plate.cam.proj),
          world(plate.cam).invert(),
        );
        this.fu.uPlZ.value = plate.z;
        // Первым — то, без чего нет ни стола, ни доски.
        await Promise.all([this.room(lamp), this.plate(lamp), this.key('path', 0)]);
        window.clearTimeout(timer);
        if (this.dead || this.state !== 'wait') return;
        this.state = 'on';
        this.onChange();
        void this.light(paper).then(() => this.onChange());
        void this.cork().then(() => this.onChange());
        void this.liveStart(lamp).then(() => this.onChange());
        this.want('wall', lamp);
        void this.room(other(lamp)).then(() => this.onChange());
        void this.plate(other(lamp)).then(() => this.onChange());
        this.want('phone', lamp);
      } catch {
        window.clearTimeout(timer);
        off();
      }
    })();
  }

  /** Все ли кадры пути загружены (иначе переход не начинают). */
  can(route: FrameRoute, lamp: LampSet): boolean {
    const m = this.meta;
    if (!m || this.state !== 'on') return false;
    const R = route === 'wall' ? m.path : m.fly;
    const keys = route === 'wall' ? this.pathKey : this.flyKey;
    const tex = (route === 'wall' ? this.pathTex : this.flyTex)[lamp];
    if (!this.roomTex[lamp]) return false;
    if (route === 'wall' && !this.plateTex[lamp]) return false;
    for (let k = 0; k <= R.K; k++) if (!keys[k] || (k > 0 && !tex[k])) return false;
    // Участки живых частей на опорных кадрах (выдвинутый лоток, снятая трубка) — тоже загружены.
    return this.routeLive(route, lamp).every((n) => this.liveTex.has(n));
  }

  /** Что сейчас с живыми частями (цепочка, лоток, трубка, кнопки, письма); рисует следующий `draw`. */
  setLive(s: LiveState): void {
    this.live = s;
  }

  /** Цвет знаков экранчика телефона в кадре (0…255) при горящей и погашенной лампе. */
  get lcdInk(): { on: readonly number[]; off: readonly number[] } | null {
    return this.liveMeta?.phone?.lcd.ink ?? null;
  }

  /** Есть ли живые части (описание загружено, видеокарта тянет листы кадров). */
  get liveOn(): boolean {
    return !!this.layer;
  }

  /** Понадобится путь при таком состоянии лампы — грузить (повторный вызов ничего не делает). */
  want(route: FrameRoute, lamp: LampSet): void {
    const m = this.meta;
    if (!m) return;
    const id = `${route}:${lamp}`;
    if (this.asked.has(id)) return;
    this.asked.add(id);
    const R = route === 'wall' ? m.path : m.fly;
    const jobs: Promise<unknown>[] = [this.room(lamp)];
    if (route === 'wall') jobs.push(this.plate(lamp));
    for (let k = 0; k <= R.K; k++) {
      jobs.push(this.key(route === 'wall' ? 'path' : 'fly', k));
      if (k > 0) jobs.push(this.shot(route, lamp, k));
    }
    for (const n of this.routeLive(route, lamp)) this.askLive(n);
    void Promise.all(jobs).then(
      () => this.onChange(),
      () => this.asked.delete(id),
    );
  }

  /**
   * Нарисовать кадр; `back` — задний холст (под доской), на него ложится копия всего кадра. На самом
   * холсте остаётся только то, что стоит перед стеной.
   */
  draw(v: FrameView, back: HTMLCanvasElement | null): void {
    const r = this.renderer;
    const m = this.meta;
    if (!r || !m || this.state !== 'on') return;
    const { room } = v;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.round(room.vp.width * dpr);
    const h = Math.round(room.vp.height * dpr);
    if (w !== this.size.w || h !== this.size.h) {
      this.size = { w, h };
      r.setPixelRatio(1);
      r.setSize(w, h, false);
      this.rtA?.setSize(w, h);
      this.rtB?.setSize(w, h);
    }
    const u = this.fu;
    const lamp = Math.max(0, Math.min(1, v.lamp));
    const now: LampSet = lamp >= 0.5 ? 'on' : 'off';
    const cam = frameCamera(v.pose, room);
    const viewProj = new Matrix4().multiplyMatrices(cam.proj, cam.world.clone().invert());

    // Части сдвинулись (лоток выехал, сняли трубку) — их участки на опорных кадрах грузятся заранее:
    // переход камеры не ждёт.
    const L = this.liveMeta;
    if (L && this.layer) {
      const rk = `${now}|${routeKey(L, this.live)}`;
      if (rk !== this.routeAsked) {
        this.routeAsked = rk;
        for (const route of ['wall', 'phone'] as const)
          for (const n of this.routeLive(route, now)) this.askLive(n, true);
      }
    }

    const wall = v.route === 'wall';
    const R = wall ? m.path : m.fly;
    const keys = wall ? this.pathKey : this.flyKey;
    const end = this.flyTex[now][m.fly.K] ?? this.flyTex[other(now)][m.fly.K];
    let mode = v.u <= 0 ? 0 : v.u >= 1 ? (wall ? 1 : 3) : 2;
    // Опорных кадров пути нет (переход всё же попросили) — ближайший конец пути.
    if (mode === 2 && !this.can(v.route, now)) mode = v.u < 0.5 ? 0 : wall ? 1 : 3;
    if (mode === 3 && !end) mode = 0;

    const r0 = this.roomTex.on ?? this.roomTex.off ?? this.black;
    const r1 = this.roomTex.off ?? this.roomTex.on ?? this.black;
    if (mode === 2) {
      if (!this.rtA || !this.rtB) {
        const o = { minFilter: NearestFilter, magFilter: NearestFilter };
        this.rtA = new WebGLRenderTarget(w, h, o);
        this.rtB = new WebGLRenderTarget(w, h, o);
      }
      const { i, f } = keyAt(v.u, R.K);
      const wu = this.wu;
      const warp = (rt: WebGLRenderTarget, k: number) => {
        const key = keys[k];
        if (!key) return;
        wu.tD.value = key.d;
        wu.tM.value = key.m;
        wu.uSW.value = key.W;
        wu.uSP.value = key.SP;
        wu.uVP.value = viewProj;
        wu.uLamp.value = lamp;
        wu.uDZ.value.set(R.dz[0], R.dz[1]);
        wu.uD16.value = wall ? 0 : 1;
        wu.uG.value.set(R.grid[0], R.grid[1]);
        // К телефону вещи стоят на местах: идёт только камера.
        wu.uWx.value.set(wall ? m.path.wx.zt : 1e3, wall ? walkLength(room.vp) * v.u - key.g : 0);
        if (k === 0) {
          // Кадр стола целиком, с живыми частями; невидимое состояние лампы не пересчитывается.
          wu.uSrc.value = 0;
          wu.tC.value = this.deskShot('on', lamp > 0) ?? this.deskShot('off', lamp < 1) ?? r0;
          wu.tC2.value = this.deskShot('off', lamp < 1) ?? this.deskShot('on', lamp > 0) ?? r1;
        } else {
          wu.uSrc.value = 2;
          wu.tC.value = this.keyShot(v.route, now, k) ?? this.black;
        }
        this.warpMat.uniformsNeedUpdate = true;
        r.setRenderTarget(rt);
        r.setClearColor(0x000000, 0);
        r.clear();
        r.render(this.warpScene, this.cam);
      };
      warp(this.rtA, i);
      warp(this.rtB, i + 1);
      u.uF.value = f;
      u.tWA.value = this.rtA.texture;
      u.tWB.value = this.rtB.texture;
    }
    u.uMode.value = mode;
    u.uLamp.value = lamp;
    u.uPx.value = dpr;
    u.tR0.value = r0;
    u.tR1.value = r1;
    u.tMk.value = mode === 0 ? (this.pathKey[0]?.m ?? this.black) : this.black;
    // Живые части кадра стола — ячейками поверх кадра; невидимое состояние лампы не пересчитывается.
    const a0 = mode === 0 ? this.deskAtlas('on', lamp > 0) : null;
    const a1 = mode === 0 ? this.deskAtlas('off', lamp < 1) : null;
    const live = a0 ?? a1;
    u.tL0.value = (a0 ?? a1)?.tex ?? this.black;
    u.tL1.value = (a1 ?? a0)?.tex ?? this.black;
    u.uLk.value.set(live?.on[0] ? 1 : 0, live?.on[1] ? 1 : 0, live?.on[2] ? 1 : 0);
    u.tP0.value = this.plateTex.on ?? this.plateTex.off ?? this.black;
    u.tP1.value = this.plateTex.off ?? this.plateTex.on ?? this.black;
    if (mode === 3) {
      u.tE0.value = this.keyShot('phone', 'on', m.fly.K, lamp > 0) ?? end ?? this.black;
      u.tE1.value = this.keyShot('phone', 'off', m.fly.K, lamp < 1) ?? end ?? this.black;
    } else {
      u.tE0.value = this.flyTex.on[m.fly.K] ?? end ?? this.black;
      u.tE1.value = this.flyTex.off[m.fly.K] ?? end ?? this.black;
    }
    u.uFr.value.set(...frameInWindow(room));
    // Плита доски: у доски — весь кадр; в пути — стена за ушедшими вещами, в конце — целиком.
    const hide = m.path.plate.hide;
    const along = wall ? (mode === 1 ? 1 : mode === 2 ? v.u : 0) : 0;
    u.uHide.value = ss(hide[0], hide[1], along);
    u.uPl.value.set(
      mode === 2 && wall ? ss(0.03, 0.3, v.u) : 0,
      mode === 2 && wall ? ss(0, 0.08, v.u) : 0,
    );
    u.uIPV.value.multiplyMatrices(cam.world, cam.proj.clone().invert());
    u.uEye.value.copy(cam.eye);
    const fix = plateFix(room, v.board);
    u.uBd.value.set(fix.k, fix.dx, -fix.dy);
    this.fin.uniformsNeedUpdate = true;

    // Слой 1: весь кадр → задний холст.
    r.setRenderTarget(null);
    u.uOut.value = 0;
    r.setClearColor(0x000000, 1);
    r.clear();
    r.render(this.finScene, this.cam);
    if (back) {
      if (back.width !== w || back.height !== h) {
        back.width = w;
        back.height = h;
      }
      const ctx = back.getContext('2d');
      if (ctx) {
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.globalCompositeOperation = 'copy';
        ctx.drawImage(this.canvas, 0, 0);
        ctx.globalCompositeOperation = 'source-over';
      }
    }
    // Слой 2: только то, что перед стеной (у доски таких вещей нет).
    r.setClearColor(0x000000, 0);
    r.clear();
    if (mode !== 1) {
      u.uOut.value = 1;
      this.fin.uniformsNeedUpdate = true;
      r.render(this.finScene, this.cam);
    }
  }

  dispose(): void {
    this.dead = true;
    this.queue = [];
    if (this.cardLight) {
      URL.revokeObjectURL(this.cardLight.on);
      URL.revokeObjectURL(this.cardLight.ratio);
    }
    for (const t of [
      ...Object.values(this.roomTex),
      ...Object.values(this.plateTex),
      ...this.pathTex.on,
      ...this.pathTex.off,
      ...this.flyTex.on,
      ...this.flyTex.off,
    ])
      t?.dispose();
    for (const k of [...this.pathKey, ...this.flyKey]) {
      k?.d.dispose();
      k?.m.dispose();
    }
    this.rtA?.dispose();
    this.rtB?.dispose();
    for (const c of this.composites.values()) c.rt.dispose();
    for (const a of Object.values(this.atlas)) a.rt.dispose();
    for (const t of this.liveTex.values()) t.dispose();
    this.layer?.dispose();
    this.black.dispose();
    this.fin.dispose();
    this.warpMat.dispose();
    this.renderer?.dispose();
    this.renderer = null;
  }

  // ---------- живые части

  /** Описание живых частей и картинки участков кадра стола: сначала нынешняя лампа, потом вторая. */
  private async liveStart(lamp: LampSet): Promise<void> {
    const r = this.renderer;
    const m = this.meta;
    if (!r || !m || r.capabilities.maxTextureSize < LIVE_MIN_TEXTURE) return;
    try {
      const res = await fetch(roomUrl('live.json'));
      if (!res.ok) return;
      const live = (await res.json()) as LiveMeta;
      if (this.dead || !live.chain || !live.tray) return;
      this.liveMeta = live;
      const frame = m.size ?? [5184, 2592];
      this.layer = new LiveLayer(this.black, live, frame);
      // Ячейки — в ряд в одной картинке; где какая — шейдеру итогового кадра.
      let x = 0;
      this.cells = deskCells(live, frame)
        .slice(0, 3)
        .map((c) => {
          const at: [number, number] = [x, 0];
          x += c[2] - c[0];
          return { r: c, at };
        });
      this.atlasSize = [x, Math.max(...this.cells.map((c) => c.r[3] - c.r[1]))];
      const [aw, ah] = this.atlasSize;
      const u = this.fu;
      u.uFS.value.set(frame[0], frame[1]);
      this.cells.forEach((c, i) => {
        // Кадр: u = x / ширину, v = 1 − y / высоту. Картинка ячеек: те же точки со сдвигом.
        const u0 = c.r[0] / frame[0];
        const v0 = 1 - c.r[3] / frame[1];
        u.uLr.value[i]?.set(u0, v0, c.r[2] / frame[0], 1 - c.r[1] / frame[1]);
        u.uLa.value[i]?.set(
          frame[0] / aw,
          frame[1] / ah,
          (c.at[0] - u0 * frame[0]) / aw,
          (c.at[1] - v0 * frame[1]) / ah,
        );
      });
      // Вперёд очереди — то, без чего переход к доске не начать: участки на опорных кадрах пути
      // (T-36k: раньше они шли последними, и ранний переход не дожидался их). Дальше — части стола
      // при нынешней лампе, путь к телефону, вторая лампа.
      for (const n of this.routeLive('wall', lamp).reverse()) this.askLive(n, true);
      for (const n of DESK_LIVE(lamp)) this.askLive(n);
      for (const n of this.routeLive('phone', lamp)) this.askLive(n);
      for (const n of DESK_LIVE(other(lamp))) this.askLive(n);
    } catch {
      // Нет описания — комната без живых частей: кадр как снят.
    }
  }

  /** Картинка участка: грузится один раз; пришла — кадр перерисуется. */
  private askLive(name: string, first = false): void {
    if (this.liveTex.has(name) || this.liveAsked.has(name)) return;
    this.liveAsked.add(name);
    void this.load(liveFile(name), { first }).then(
      (t) => {
        this.liveTex.set(name, t);
        // Собранные кадры без этой картинки устарели.
        for (const c of this.composites.values()) c.key = '';
        for (const a of Object.values(this.atlas)) a.keys = [];
        this.onChange();
      },
      () => undefined,
    );
  }

  /** Имена картинок участков на опорных кадрах пути при нынешнем состоянии частей. */
  private routeLive(route: FrameRoute, lamp: LampSet): string[] {
    const m = this.meta;
    const L = this.liveMeta;
    if (!m || !L || !this.layer) return [];
    const K = route === 'wall' ? m.path.K : m.fly.K;
    const names: string[] = [];
    for (let k = 1; k <= K; k++)
      names.push(
        ...itemTextures(
          route === 'wall' ? pathItems(L, this.live, lamp, k) : flyItems(L, this.live, lamp, k, K),
        ),
      );
    return [...new Set(names)];
  }

  /** Собрать (или взять готовый) кадр `base` с участками `items`. */
  private compose(
    id: string,
    key: string,
    base: Texture,
    items: readonly Item[],
    size: [number, number],
    mips: boolean,
    fresh: boolean,
  ): Texture {
    const r = this.renderer;
    const layer = this.layer;
    if (!r || !layer) return base;
    let c = this.composites.get(id);
    if (!c) {
      if (!fresh) return base;
      c = {
        rt: new WebGLRenderTarget(size[0], size[1], {
          depthBuffer: false,
          minFilter: mips ? LinearMipmapLinearFilter : LinearFilter,
          magFilter: LinearFilter,
          generateMipmaps: mips,
        }),
        key: '',
        box: null,
      };
      this.composites.set(id, c);
    }
    if (fresh && c.key !== key) {
      for (const n of itemTextures(items)) this.askLive(n);
      // Перерисовывается только то место, где участки были и где они теперь.
      const box = itemsBox(items);
      const clip = box && c.box ? unionBox(box, c.box) : undefined;
      layer.blit(r, c.rt, base, items, size[0], size[1], (n) => this.liveTex.get(n), { clip });
      c.key = key;
      c.box = box;
    }
    return c.rt.texture;
  }

  /**
   * Ячейки кадра стола с живыми частями при таком состоянии лампы: картинка ячеек и какие из них
   * заняты; null — все части в покое. `fresh` — кадр сейчас виден: пересобрать ячейки, где что-то
   * сдвинулось (невидимое состояние лампы остаётся прежним).
   */
  private deskAtlas(lamp: LampSet, fresh: boolean): { tex: Texture; on: boolean[] } | null {
    const base = this.roomTex[lamp];
    const L = this.liveMeta;
    const m = this.meta;
    const r = this.renderer;
    const layer = this.layer;
    if (!base || !L || !m || !r || !layer || !this.cells.length) return null;
    if (!deskActive(L, this.live)) return null;
    const rects = this.cells.map((c) => c.r);
    const per: Item[][] = this.cells.map(() => []);
    for (const it of deskItems(L, this.live, lamp)) per[cellOf(rects, it)]?.push(it);
    const on = per.map((p) => p.length > 0);
    if (!on.some(Boolean)) return null;
    let a = this.atlas[lamp];
    if (!a) {
      if (!fresh) return null;
      a = {
        rt: new WebGLRenderTarget(this.atlasSize[0], this.atlasSize[1], {
          depthBuffer: false,
          minFilter: LinearMipmapLinearFilter,
          magFilter: LinearFilter,
          generateMipmaps: true,
        }),
        keys: [],
      };
      // Место под уменьшенные копии заводится сразу (ниже их пересчёт на время выключается).
      r.initRenderTarget(a.rt);
      this.atlas[lamp] = a;
    }
    if (fresh) {
      const size = m.size ?? [5184, 2592];
      const keys = per.map((p) => (p.length ? JSON.stringify(p) : ''));
      const dirty = keys.flatMap((k, i) => (k && a.keys[i] !== k ? [i] : []));
      dirty.forEach((i, n) => {
        const cell = this.cells[i];
        const items = per[i];
        if (!cell || !items) return;
        for (const nm of itemTextures(items)) this.askLive(nm);
        // Уменьшенные копии считаются один раз — после последней ячейки.
        a.rt.texture.generateMipmaps = n === dirty.length - 1;
        layer.blit(r, a.rt, base, items, size[0], size[1], (nm) => this.liveTex.get(nm), {
          view: cell.r,
          at: cell.at,
        });
        a.keys[i] = keys[i] ?? '';
      });
      a.rt.texture.generateMipmaps = true;
    }
    return { tex: a.rt.texture, on };
  }

  /**
   * Кадр стола целиком при таком состоянии лампы — с живыми частями, если они не в покое (нужен
   * переходу камеры: от него отходят опорные кадры пути). `fresh` — пересобрать, если части сдвинулись.
   */
  private deskShot(lamp: LampSet, fresh: boolean): Texture | undefined {
    const base = this.roomTex[lamp];
    const L = this.liveMeta;
    const m = this.meta;
    if (!base || !L || !m || !deskActive(L, this.live)) return base;
    return this.compose(
      `desk:${lamp}`,
      fullKey(L, this.live),
      base,
      deskItems(L, this.live, lamp),
      m.size ?? [5184, 2592],
      true,
      fresh,
    );
  }

  /** Опорный кадр пути номер k — с участками живых частей, какие они сейчас. */
  private keyShot(route: FrameRoute, lamp: LampSet, k: number, fresh = true): Texture | undefined {
    const m = this.meta;
    const wall = route === 'wall';
    const base = (wall ? this.pathTex : this.flyTex)[lamp][k];
    const L = this.liveMeta;
    if (!base || !L || !m) return base;
    const K = wall ? m.path.K : m.fly.K;
    const items = wall ? pathItems(L, this.live, lamp, k) : flyItems(L, this.live, lamp, k, K);
    if (!items.length) return base;
    const last = !wall && k === K;
    const size = last
      ? (m.fly.end ?? [3888, 1944])
      : ((wall ? L.path?.size : m.fly.size) ?? [2592, 1296]);
    return this.compose(
      `${route}:${lamp}:${k}`,
      last ? fullKey(L, this.live) : routeKey(L, this.live),
      base,
      items,
      size,
      false,
      fresh,
    );
  }

  // ---------- загрузка

  private jobs = new Map<string, Promise<Texture>>();

  /** Картинка → текстура; одна и та же не грузится дважды. Числа в картинке — как есть, без поправок цвета. */
  private load(
    name: string,
    o: { nearest?: boolean; mips?: boolean; repeat?: boolean; first?: boolean } = {},
  ): Promise<Texture> {
    const had = this.jobs.get(name);
    if (had) return had;
    const job = new Promise<Texture>((ok, no) => {
      // `first` — без очереди: нужное для ближайшего перехода не ждёт кадры второй лампы.
      this.queue[o.first ? 'unshift' : 'push'](async () => {
        try {
          const res = await fetch(roomUrl(name));
          if (!res.ok) throw new Error(`${name}: ${res.status}`);
          const bmp = await createImageBitmap(await res.blob(), {
            imageOrientation: 'flipY',
            premultiplyAlpha: 'none',
            colorSpaceConversion: 'none',
          });
          if (this.dead) {
            bmp.close();
            throw new Error('disposed');
          }
          const t = new Texture(bmp);
          t.flipY = false;
          t.colorSpace = NoColorSpace;
          t.generateMipmaps = !!o.mips;
          t.minFilter = o.nearest
            ? NearestFilter
            : o.mips
              ? LinearMipmapLinearFilter
              : LinearFilter;
          t.magFilter = o.nearest ? NearestFilter : LinearFilter;
          if (o.repeat) {
            t.wrapS = t.wrapT = RepeatWrapping;
            t.anisotropy = 16;
          }
          t.needsUpdate = true;
          ok(t);
        } catch (e) {
          this.jobs.delete(name);
          no(e);
        }
      });
      this.pump();
    });
    this.jobs.set(name, job);
    return job;
  }

  /** Свет на листах доски: карты света → две картинки для умножения. */
  private async light(paper: [number, number, number]): Promise<void> {
    const m = this.meta;
    if (!m?.wall || !m.states) return;
    const [w, h] = m.wall.light;
    const read = async (name: string) => {
      const res = await fetch(roomUrl(name));
      if (!res.ok) throw new Error(`${name}: ${res.status}`);
      const bmp = await createImageBitmap(await res.blob(), {
        premultiplyAlpha: 'none',
        colorSpaceConversion: 'none',
      });
      const c = document.createElement('canvas');
      c.width = 2 * w;
      c.height = h;
      const g = c.getContext('2d', { willReadFrequently: true });
      if (!g) throw new Error('2d');
      g.drawImage(bmp, 0, 0);
      bmp.close();
      return decodeLight(g.getImageData(0, 0, 2 * w, h).data, w, h);
    };
    try {
      const [on, off] = await Promise.all([read('light_on.png'), read('light_off.png')]);
      const img = lightImages(
        on,
        off,
        w,
        h,
        { on: m.states.on.grade, off: m.states.off.grade },
        paper,
      );
      const url = (px: Uint8ClampedArray) =>
        new Promise<string>((ok, no) => {
          const c = document.createElement('canvas');
          c.width = img.width;
          c.height = img.height;
          const g = c.getContext('2d');
          if (!g) return no(new Error('2d'));
          g.putImageData(new ImageData(new Uint8ClampedArray(px), img.width, img.height), 0, 0);
          c.toBlob((b) => (b ? ok(URL.createObjectURL(b)) : no(new Error('png'))), 'image/png');
        });
      const [a, r] = await Promise.all([url(img.on), url(img.ratio)]);
      if (this.dead) {
        URL.revokeObjectURL(a);
        URL.revokeObjectURL(r);
        return;
      }
      this.cardLight = {
        on: a,
        ratio: r,
        padX: (img.width - w) / 2 / w,
        padY: (img.height - h) / 2 / h,
      };
    } catch {
      // Карты света нет — листы остаются как в разметке.
    }
  }

  private pump(): void {
    while (!this.dead && this.running < PARALLEL) {
      const next = this.queue.shift();
      if (!next) return;
      this.running++;
      void next().finally(() => {
        this.running--;
        this.pump();
      });
    }
  }

  private async room(lamp: LampSet): Promise<void> {
    this.roomTex[lamp] ??= await this.load(`room_${lamp}.webp`, { mips: true });
  }

  /** Резкая фактура пробки поверх плиты — для доски вблизи (как в демо; нет файла — плита как есть). */
  private async cork(): Promise<void> {
    const k = this.meta?.path.plate.ck;
    if (!k) return;
    try {
      const t = await this.load(ROOM_CORK, { mips: true, repeat: true });
      const [x0, x1, y0, y1] = k.bb;
      const W = k.w;
      this.fu.tCk.value = t;
      this.fu.uCkB.value.set((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2);
      this.fu.uCkS.value.set(
        1 / (W * 0.3438),
        1 / (W * 0.4531),
        1 / (W * 1.31 * 0.3438),
        1 / (W * 1.31 * 0.4531),
      );
      this.fu.uCkK.value = k.k;
    } catch {
      // без фактуры пробка мягче вблизи — не ошибка
    }
  }

  private async plate(lamp: LampSet): Promise<void> {
    this.plateTex[lamp] ??= await this.load(`plate_${lamp}.webp`, { mips: true });
  }

  /** Глубина и маска опорного кадра (общие для обоих состояний лампы). */
  private async key(route: 'path' | 'fly', k: number): Promise<void> {
    const m = this.meta;
    const keys = route === 'path' ? this.pathKey : this.flyKey;
    if (!m || keys[k]) return;
    const f = m[route].frames[k];
    if (!f) throw new Error(`${route}: нет кадра ${k}`);
    const pre = route === 'path' ? 'p' : 'f';
    const [d, mask] = await Promise.all([
      this.load(`${pre}d_${k}.png`, { nearest: true }),
      this.load(`${pre}m_${k}.png`),
    ]);
    keys[k] ??= { d, m: mask, W: world(f), SP: lens(f), g: f.g ?? 0 };
  }

  /** Цвет опорного кадра пути при таком состоянии лампы. */
  private async shot(route: FrameRoute, lamp: LampSet, k: number): Promise<void> {
    const set = (route === 'wall' ? this.pathTex : this.flyTex)[lamp];
    if (set[k]) return;
    set[k] ??= await this.load(`${route === 'wall' ? 'path' : 'fly'}_${lamp}_${k}.webp`);
  }
}
