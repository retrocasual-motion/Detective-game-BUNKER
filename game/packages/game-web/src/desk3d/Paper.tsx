import { type ThreeEvent, useFrame, useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef, useState } from 'react';
import {
  type CanvasTexture,
  DoubleSide,
  type Group,
  type Material,
  type Mesh,
  type MeshBasicMaterial,
  PlaneGeometry,
  Quaternion,
  Vector3,
} from 'three';
import { folderSection } from '../hold/casefolder/folderLook.ts';
import { paintTexture } from '../hold/texture.ts';
import { reducedMotion } from '../motion.ts';
import { ROOM_M } from '../room/camera.ts';
import { FONT_UI } from '../theme/fonts.ts';
import { FOLDER_BLOB, useDeskFolder } from './DeskFolder.tsx';
import { DeviceBox } from './DeviceBox.tsx';
import { DESK_MODELS, DeviceModel } from './DeviceModel.tsx';
import { blobShadow, deskLampK, deskLight, deskPatch, sceneKey, thingLight } from './deskLight.ts';
import { lampShadow, SHADOW_K, sheetShadowShift } from './deskMap.ts';
import { hasSheetMaps, type SheetLook, sheetLook } from './sheetMaps.ts';
import { softDesk } from './soft.ts';
import { BOOK_BACK, DRAPE_NX, DRAPE_NY, FOLDER_PREFIX, type Piece } from './world.ts';

/**
 * 3D-стол: лист (вещь из конверта) на столе. Куда ему встать, говорит `target`
 * (меняется каждый кадр без перерисовки React); лист догоняет пружиной — в руке туго, при
 * опускании — с маленьким отскоком. Тень на столе растёт и бледнеет с высотой.
 */

export interface PaperTarget {
  pos: Vector3;
  quat: Quaternion;
  scale: number;
  /** Жёсткость пружины: в руке — туго, сам — мягче (отскок). */
  stiff: number;
  /** Высота столешницы (y three.js) — для тени. */
  deskY: number;
  /** Тень красная: сюда класть нельзя. */
  forbidden: boolean;
  /** Тень не нужна (лист на стене). */
  noShadow: boolean;
  /** Подсветка края — наведение. */
  hover: boolean;
  /** Затухание пружины (доля критического): меньше 1 — отскок. */
  damp: number;
  /**
   * Ниже этого вещь не опускается (центр, y three.js): лежит не ниже того, что под ней сейчас, —
   * не врезается в листы и устройства, когда её несут, опускают или вытаскивают (автор 23.11).
   */
  minY: number;
  /** Где вещь сейчас (пишет сам лист каждый кадр) — по нему считают, что под чем. */
  cur: Vector3;
  /** Вещь показана на столе (не на стене и не в полёте к ней). */
  onDesk: boolean;
  /** Верх того, что под вещью (y three.js): на нём лежит её тень. */
  floorY: number;
  /** Прогиб листа (DV-H): подъём вершин сетки, м; null — ровный. */
  drape: Float32Array | null;
  /**
   * Как движется (автор 23.11: «резко прыгает», «стекают», «не кидаю — кладу»): `hand` — в руке,
   * пружиной и плавно по высоте; `rest` — на столе: к месту одним мягким движением с замедлением в
   * конце (кладут, а не роняют); `air` — к стене и на стене, одной пружиной.
   */
  mode: 'hand' | 'rest' | 'air';
  /** В руке: насколько вещь ушла к доске (0 — над столом, 1 — у доски). */
  carry: number;
  /**
   * Лежит: к новому месту — сразу, без движения (окно меняется — стол и вещи вместе; переехала в кадр
   * после смены окна, RS-A).
   */
  snap?: boolean;
  /**
   * Положили вместе (папка с листами, автор 27.11): одно движение на всех — одна длительность и один
   * старт, листы ложатся вместе с папкой, а не догоняют её. Общий объект у всех вещей стопки.
   */
  land?: { dur: number; t0: number };
}

/**
 * Положить: к месту одним движением с сильным замедлением в конце («быстро начать, мягко закончить»
 * — Fluent, web.dev: ease-out 200–500 мс). Длительность — по пути: короткое — 0,22 с, далёкое (из
 * конверта на стол) — до 0,45 с.
 */
const PLACE_MIN = 220;
const PLACE_MAX = 450;
const easePlace = (t: number) => 1 - (1 - t) ** 4;
/** Пружина высоты в руке: подъём на сантиметр — около десятой доли секунды, без рывка. */
const LIFT_K = 500;
/** Самая быстрая смена высоты в руке, м/с. */
const RISE = 0.12;
/** На сколько вещь в руке придвинута к камере (доля расстояния): поверх соседних, на экране — та же. */
const PULL = 0.04;

const PAPER = '#efe9dc';
/** Газетная бумага — серее и темнее листа. */
const NEWSPRINT = '#ddd8ca';
const PX = 5; // м → единицы paintTexture (680 px на единицу)

/** Текст листа без разметки — первые строки (на столе он мелкий: читают крупно, щелчком). */
function plain(body: string): string[] {
  return body
    .split('\n')
    .map((l) =>
      l
        .replace(/^#+\s*/, '')
        .replace(/[*_`>|]/g, ' ')
        .replace(/\s+/g, ' ')
        .trim(),
    )
    .filter((l) => l && !/^-+$/.test(l));
}

/** Картон папки дела — как прежняя нарисованная папка (`--color-case-folder`). */
const FOLDER_CARD = '#d4b77c';
const FOLDER_EDGE = '#b89a5e';

function paintFace(piece: Piece, title: string, body: string): CanvasTexture {
  const disc = piece.kind === 'disc';
  const photo = piece.kind === 'photos';
  const news = piece.kind === 'newspaper';
  const folder = piece.kind === 'folder';
  return paintTexture(
    piece.w * PX,
    piece.d * PX,
    folder ? FOLDER_CARD : disc ? '#e4ddcc' : photo ? '#f6f4ef' : news ? NEWSPRINT : PAPER,
    ({ ctx, w, h, text }) => {
      const m = w * 0.08;
      if (folder) {
        // Раскрытая папка дела без модели (нет карт, нет видеокарты): картон «книгой» — обложка слева,
        // корешок посередине темнее, название у дальнего края правой половины — чья стопка, видно,
        // даже когда листы лежат сверху.
        ctx.fillStyle = FOLDER_EDGE;
        ctx.fillRect(w * 0.485, 0, w * 0.03, h);
        ctx.fillStyle = 'rgb(0 0 0 / 0.55)';
        text(title, w * 0.54, h * 0.012, w * 0.44, `600 26px ${FONT_UI}`, 30);
        return;
      }
      ctx.fillStyle = '#1d1d1d';
      if (news) {
        // Газета: название у дальнего края, черта, заголовок номера и колонки текста.
        const lines = plain(body);
        let y = text(title, m * 0.6, m * 0.4, w - m * 1.2, '700 40px Georgia, serif', 46);
        ctx.fillRect(m * 0.6, y + 4, w - m * 1.2, 5);
        const head = body
          .split('\n')
          .find((l) => /^##\s/.test(l))
          ?.replace(/^#+\s*/, '');
        y = text(
          head ?? lines[1] ?? '',
          m * 0.6,
          y + 22,
          w - m * 1.2,
          '700 34px Georgia, serif',
          40,
        );
        ctx.fillStyle = 'rgb(0 0 0 / 38%)';
        const cols = 3;
        const gap = m * 0.4;
        const cw = (w - m * 1.2 - gap * (cols - 1)) / cols;
        for (let c = 0; c < cols; c++)
          for (let ly = y + 16; ly < h - m * 0.5; ly += 15)
            ctx.fillRect(
              m * 0.6 + c * (cw + gap),
              ly,
              cw * (0.75 + ((ly * 7 + c * 13) % 25) / 100),
              6,
            );
        return;
      }
      if (disc) {
        // Бумажный конверт с окошком: диск виден.
        ctx.fillStyle = '#9da3a8';
        ctx.beginPath();
        ctx.arc(w / 2, h * 0.56, w * 0.3, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#e4ddcc';
        ctx.beginPath();
        ctx.arc(w / 2, h * 0.56, w * 0.05, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#1d1d1d';
        text(`${piece.id} · ${title}`, m, h * 0.06, w - 2 * m, `600 34px ${FONT_UI}`, 40);
        return;
      }
      if (photo) {
        ctx.fillStyle = '#3d3f42';
        ctx.fillRect(m * 0.6, m * 0.6, w - m * 1.2, h - m * 2.4);
        ctx.fillStyle = '#1d1d1d';
        text(piece.id, m, h - m * 1.5, w, `600 40px ${FONT_UI}`, 44);
        return;
      }
      if (piece.kind === 'clipboard') {
        // Планшет с зажимом (OPS-A): картонная доска, на ней лист описи, сверху металлический зажим.
        ctx.fillStyle = '#7b5a3c';
        ctx.fillRect(0, 0, w, h);
        const ix = w * 0.05;
        const iy = h * 0.09;
        ctx.fillStyle = '#efe9dc';
        ctx.fillRect(ix, iy, w - ix * 2, h - iy - h * 0.035);
        ctx.fillStyle = '#9ea3a8';
        ctx.fillRect(w * 0.3, h * 0.02, w * 0.4, h * 0.07);
        ctx.fillStyle = '#6e7378';
        ctx.fillRect(w * 0.38, h * 0.045, w * 0.24, h * 0.025);
        ctx.fillStyle = '#1d1d1d';
        let yy =
          text(
            title,
            ix + m * 0.6,
            iy + m * 0.5,
            w - 2 * (ix + m * 0.6),
            '700 44px Georgia, serif',
            52,
          ) + 12;
        ctx.fillStyle = '#4a4740';
        for (const line of plain(body).slice(1)) {
          if (yy > h - m) break;
          yy = text(line, ix + m * 0.6, yy, w - 2 * (ix + m * 0.6), '24px Georgia, serif', 30);
        }
        return;
      }
      // Заголовок — у верхнего края (он у дальнего края листа: виден и в стопке веером).
      let y = text(piece.id, m, m * 0.7, w, '700 44px Georgia, serif', 52);
      y = text(title, m, y, w - 2 * m, '700 46px Georgia, serif', 54) + 14;
      ctx.fillStyle = '#4a4740';
      for (const line of plain(body).slice(1)) {
        if (y > h - m) break;
        y = text(line, m, y, w - 2 * m, '26px Georgia, serif', 33);
      }
      if (piece.kind === 'stapled') {
        // Скоба в левом верхнем углу.
        ctx.save();
        ctx.translate(m * 0.55, m * 0.55);
        ctx.rotate(-0.7);
        ctx.fillStyle = '#8a8d90';
        ctx.fillRect(-18, -3, 36, 6);
        ctx.restore();
      }
      if (piece.kind === 'half') {
        // Неровный край снизу — оторвано.
        ctx.strokeStyle = 'rgb(0 0 0 / 25%)';
        ctx.lineWidth = 4;
        ctx.beginPath();
        for (let x = 0; x <= w; x += 18) ctx.lineTo(x, h - 6 - ((x * 7) % 11));
        ctx.stroke();
      }
    },
    0.8,
  );
}

/**
 * Тень вещи на столе (демо, `deskInit` и `DEVS`): радиус угла контура, ширина мягкого края (м) и
 * сила пятна касания. Лист — тонкая кайма; устройство и коробка — плотнее и с полосой от лампы.
 */
const BLOB: Record<string, { cr: number; soft: number; touch: number }> = {
  mobile: { cr: 0.008, soft: 0.008, touch: 0.72 },
  pen: { cr: 0.005, soft: 0.005, touch: 0.6 },
  camera: { cr: 0.007, soft: 0.012, touch: 0.7 },
  laptop: { cr: 0.012, soft: 0.014, touch: 0.6 },
  radio: { cr: 0.004, soft: 0.03, touch: 0.62 },
  clipboard: { cr: 0.012, soft: 0.006, touch: 0.42 },
  notebook: { cr: 0.006, soft: 0.008, touch: 0.5 },
  folder: FOLDER_BLOB,
};
const BLOB_FLAT = { cr: 0.003, soft: 0.008, touch: 0.32 };
/** Вещь в руке (приподнята на `LIFT`): тень мягче и заметнее — видно, что взята. */
const HELD_TOUCH = 0.55;
const HELD_SOFT = 0.9;
/** Наведение: вещь чуть светлее (доля света). */
const HOVER_GAIN = 1.12;
/** Над запретным местом: доля красной подкраски вещи и цвет её тени. */
const BAD_TINT = 0.6;
const BAD_SHADOW = [0.55, 0.1, 0.08] as const;

/** Сила тени по форме листа (демо, `pshk`) — до общей плотности теней. */
const SHEET_SHADOW = 0.5;
/** Лист подняли на столько, м, — тень по форме на столе сменилась мягким пятном. */
const SHAPE_LIFT = 0.01;

/** Метка тени: вещь под ней тень не заслоняет (проверки ищут видимую точку вещи лучом). */
const SHADOW = { shadow: true };

const v = new Vector3();
const FLAT = new Quaternion().setFromAxisAngle(new Vector3(1, 0, 0), -Math.PI / 2);

export function Paper({
  piece,
  title,
  body,
  p,
  target,
  start,
  onDown,
  onOver,
  onOut,
  hidden = false,
}: {
  piece: Piece;
  title: string;
  body: string;
  /** Метр в пикселях. */
  p: number;
  target: PaperTarget;
  /** Откуда появляется (из конверта) и когда начать двигаться, мс от performance.now(). */
  start?: { pos: Vector3; at: number };
  onDown: (id: string, e: ThreeEvent<PointerEvent>) => void;
  onOver: (id: string) => void;
  onOut: (id: string) => void;
  /**
   * Не показывать (автор 27.11): листы только что открытой папки лежат на столе под открытым листом —
   * невидимы, пока лист не закрыли; тогда сразу все, в один кадр.
   */
  hidden?: boolean;
}) {
  // Лист перекладывают — объект `piece` новый, а краска та же: перерисовывать не нужно.
  const isDevice = !!DESK_MODELS[piece.id];
  const gl = useThree((st) => st.gl);
  // Нет видеокарты — устройство простой формой: модели там слишком дороги (`soft.ts`).
  const boxed = useMemo(() => isDevice && softDesk(gl), [isDevice, gl]);
  useEffect(() => {
    if (!boxed) return;
    gl.domElement.dataset[`dev${piece.id}`] = 'box';
    return () => {
      delete gl.domElement.dataset[`dev${piece.id}`];
    };
  }, [boxed, gl, piece.id]);
  // Картинка листа (T-38): undefined — ещё грузится (лист пока не показан), null — её нет: текстом.
  const [look, setLook] = useState<SheetLook | null | undefined>(
    !isDevice && hasSheetMaps(piece.id) ? undefined : null,
  );
  useEffect(() => {
    if (isDevice || !hasSheetMaps(piece.id)) return;
    let live = true;
    void sheetLook(piece.id, Math.min(16, gl.capabilities.getMaxAnisotropy())).then((l) => {
      if (!live) return;
      setLook(l);
      // Отметка для проверок: лист лёг картинкой или (нет файла) текстом.
      gl.domElement.dataset[`sheet${piece.id}`] = l ? 'picture' : 'text';
    });
    return () => {
      live = false;
      delete gl.domElement.dataset[`sheet${piece.id}`];
    };
  }, [piece.id, isDevice, gl]);
  const group = useRef<Group>(null);
  const shadow = useRef<Mesh>(null);
  // Свет стола с карты (T-38): числа вещи — общие для её материалов; тень — пятно касания и полоса от лампы.
  const light = useMemo(thingLight, []);
  // Раскрытая папка дела — модель «книгой» (T-39): undefined — строится (папка пока не показана),
  // null — модели не будет: картон рисуется кодом.
  const fold = useDeskFolder(
    piece.kind === 'folder' ? folderSection(piece.id.slice(FOLDER_PREFIX.length)) : null,
    light,
    true,
  );
  useEffect(() => {
    if (piece.kind !== 'folder' || fold === undefined) return;
    // Отметка для проверок: папка легла моделью или (нет карт, нет видеокарты) картоном.
    gl.domElement.dataset[`book${piece.id.slice(FOLDER_PREFIX.length)}`] = fold ? 'model' : 'code';
    return () => {
      delete gl.domElement.dataset[`book${piece.id.slice(FOLDER_PREFIX.length)}`];
    };
  }, [piece.kind, piece.id, fold, gl]);
  const painted = !isDevice && look === null && !fold && fold !== undefined;
  // biome-ignore lint/correctness/useExhaustiveDependencies: зависит только от вида и размера
  const face = useMemo(
    () => (painted ? paintFace(piece, title, body) : null),
    [painted, piece.id, piece.kind, title, body],
  );
  useEffect(() => () => face?.dispose(), [face]);
  const lit = useMemo(
    () => (m: Material | null) => {
      if (m) deskPatch(m, light);
    },
    [light],
  );
  const blob = useMemo(blobShadow, []);
  useEffect(() => () => blob.mat.dispose(), [blob]);
  const vel = useRef(new Vector3());
  const tween = useRef<{
    from: Vector3;
    to: Vector3;
    q0: Quaternion;
    t0: number;
    dur: number;
  } | null>(null);
  const placed = useRef(false);
  /**
   * Лист уже лежит (не в руке, не летит): если под ним что-то вынули или подложили, он сразу на новой
   * высоте и с новым прогибом, без анимации — стопка не «оседает» на глазах (автор 26.11: «вытаскиваю
   * документ снизу — все документы падают… убрать»). Плавно — только когда кладут сам лист.
   */
  const resting = useRef(false);
  /** Когда появилась (без полёта): первые полсекунды видна, только если уже на своём месте. */
  const born = useRef(0);
  const W = piece.w * p;
  const D = piece.d * p;
  const T = piece.t * p;

  // Логическое положение и масштаб (где вещь «на самом деле»); показ — с приближением к камере в руке.
  const lp = useRef(new Vector3());
  // Лист — гнущаяся плоскость (DV-H): прогиб по устройству появляется плавно, когда лист кладут.
  /** Модель устройства построена, карты на ней: до этого вещь и её тень не показываются. */
  const modelReady = useRef(false);
  const shape = useRef<Mesh>(null);
  /** Для каких источников сцены собраны программы материалов «в руке» (`sceneRev`). */
  const warm = useRef(-1);
  // Программы обоих видов модель папки собрала сама, в фоне.
  if (fold && warm.current < 0) warm.current = fold.rev;
  // Бумага картинки может быть короче места листа (оторванная половина): ложится дальним краем к краю.
  const PW = look ? W * (look.w / piece.w) : W;
  const PD = look ? W * (look.d / piece.w) : D;
  const back = (D - PD) / 2;
  const sheetGeo = useMemo(() => new PlaneGeometry(PW, PD, DRAPE_NX, DRAPE_NY), [PW, PD]);
  useEffect(() => () => sheetGeo.dispose(), [sheetGeo]);
  // Показанный подъём вершин, px: плавно к прогибу, но никогда ниже того, что под листом.
  const zs = useRef<Float32Array | null>(null);
  const sc = useRef(1);
  const hold = useRef(0);
  const camera = useThree((st) => st.camera);
  // Показать или спрятать — кадр сразу (холст рисует по требованию).
  const redraw = useThree((st) => st.invalidate);
  // biome-ignore lint/correctness/useExhaustiveDependencies: кадр — именно когда сменилось `hidden`
  useEffect(() => redraw(), [hidden, look, fold, redraw]);
  // В руке — рисуется после всего и поверх (автор 24.11: лист, вытянутый из-под камеры, на подъёме
  // проходил сквозь неё — поднимается он плавно, а сверху оказывается сразу). Перед первой своей
  // частью очищает глубину: соседние вещи её не заслоняют, свои части — по глубине между собой.
  const onTop = useRef(false);
  const layer = useRef(piece.layer);
  layer.current = piece.layer;
  const setOnTop = (g: Group, top: boolean) => {
    onTop.current = top;
    let i = 0;
    g.traverse((o) => {
      const m = o as Mesh;
      if (!m.isMesh) return;
      // Прозрачные рисуются после непрозрачных и после теней — так тень не ложится поверх. У модели
      // частей много: первая (с очисткой глубины) — раньше всех, остальные — по глубине между собой.
      m.userData.order0 ??= m.renderOrder;
      m.renderOrder = top ? 1000 + layer.current * 4 + Math.min(i, 3) : m.userData.order0;
      if (i === 0)
        m.onBeforeRender = (gl) => {
          if (!onTop.current) return;
          gl.state.buffers.depth.setMask(true);
          gl.clearDepth();
        };
      i++;
      for (const mt of Array.isArray(m.material) ? m.material : [m.material]) {
        // Своя прозрачность детали (стекло, ореол) остаётся, когда вещь кладут.
        mt.userData.clear0 ??= mt.transparent;
        const want = top || mt.userData.clear0;
        if (mt.transparent === want) continue;
        mt.transparent = want;
        mt.needsUpdate = true;
      }
    });
  };

  const paper = look ?? null;
  useFrame((state, dtRaw) => {
    const g = group.current;
    if (!g) return;
    const dt = Math.min(dtRaw, 1 / 30);
    let drapeMoving = false;
    const pos = lp.current;
    if (!placed.current) {
      // Место ещё не рассчитано (стол считает цели в своём кадре) — не показывать: иначе лист
      // появлялся в нуле сцены, над лампой, и «падал» на место (автор 26.11, снимок).
      if (!start && target.pos.lengthSq() === 0) {
        g.visible = false;
        state.invalidate();
        return;
      }
      placed.current = true;
      born.current = performance.now();
      pos.copy(start?.pos ?? target.pos);
      g.quaternion.copy(target.quat);
      sc.current = target.scale;
      target.cur.copy(pos);
      // Появился сразу на месте (вскрыли папку, новое дело) — лежит с первого кадра, прогиб готов:
      // ни полёта, ни «оседания» (автор 26.11: «за меньше секунды… я всё равно вижу»).
      if (!start) resting.current = true;
    }
    const waiting = !!start && performance.now() < start.at;
    // «Уменьшить движение» (RV-6): вещь сразу на месте — без полёта, пружин и плавных прогибов.
    const still = reducedMotion();
    /** Доля пути за кадр: при «уменьшить движение» — весь путь. */
    const ease = (rate: number) => (still ? 1 : 1 - Math.exp(-dt * rate));
    // Лежал уже в прошлом кадре (не только что положен).
    const wasResting = resting.current;
    if ((target.mode === 'hand') !== onTop.current) setOnTop(g, target.mode === 'hand');
    // Пружина: a = k·(цель − x) − c·v.
    const k = target.stiff;
    const c = 2 * Math.sqrt(k) * target.damp;
    const vl = vel.current;
    const now = performance.now();
    if (target.mode !== 'rest') {
      tween.current = null;
      resting.current = false;
    }
    if (waiting) {
      // Ещё в конверте — ждёт своей очереди.
    } else if (target.mode === 'rest') {
      // Положить: новое место — новое мягкое движение из того, где вещь сейчас. Лежал и сдвинулся
      // только по высоте (под ним вынули лист) — сразу, без движения.
      const tw = tween.current;
      const onlyHeight =
        resting.current &&
        Math.abs(target.pos.x - pos.x) < 0.5 &&
        Math.abs(target.pos.z - pos.z) < 0.5;
      if (onlyHeight) tween.current = null;
      else if (!tw || tw.to.distanceTo(target.pos) > 0.3) {
        const dist = pos.distanceTo(target.pos);
        const land = target.land;
        if (land && !land.dur) {
          land.dur = Math.min(PLACE_MAX, PLACE_MIN + dist * 0.9);
          land.t0 = now;
        }
        tween.current =
          (dist > 0.3 || (!!land && dist > 0.001)) && !still && !target.snap
            ? {
                from: pos.clone(),
                to: target.pos.clone(),
                q0: g.quaternion.clone(),
                t0: land ? land.t0 : now,
                dur: land ? land.dur : Math.min(PLACE_MAX, PLACE_MIN + dist * 0.9),
              }
            : null;
      }
      const t = tween.current;
      if (t) {
        const u = Math.min(1, (now - t.t0) / t.dur);
        const e = easePlace(u);
        pos.lerpVectors(t.from, t.to, e);
        g.quaternion.slerpQuaternions(t.q0, target.quat, e);
        if (u >= 1) tween.current = null;
      } else {
        pos.copy(target.pos);
        g.quaternion.copy(target.quat);
      }
      vl.set(0, 0, 0);
      if (!tween.current) resting.current = true;
    } else if (target.mode === 'air') {
      if (still) {
        pos.copy(target.pos);
        vl.set(0, 0, 0);
      } else {
        v.copy(target.pos).sub(pos).multiplyScalar(k).addScaledVector(vl, -c);
        vl.addScaledVector(v, dt);
        pos.addScaledVector(vl, dt);
      }
    } else {
      // За мышью — плавным сглаживанием: устойчиво при любой частоте кадров (пружина при длинном
      // кадре «выстреливала» — вещь улетала).
      const follow = ease(28);
      pos.x += (target.pos.x - pos.x) * follow;
      pos.z += (target.pos.z - pos.z) * follow;
      const ty = target.pos.y;
      if (target.carry > 0.001 || still) {
        // К доске и обратно — высота за мышью так же, как остальное (переход уже плавный).
        pos.y += (ty - pos.y) * follow;
        vl.y = 0;
      } else {
        // В руке — плавно (критическое затухание), без рывков вверх; не быстрее RISE.
        vl.y += (LIFT_K * (ty - pos.y) - 2 * Math.sqrt(LIFT_K) * vl.y) * dt;
        vl.y = Math.max(-RISE * p, Math.min(RISE * p, vl.y));
        pos.y += vl.y * dt;
      }
    }
    // Ни во что не врезается: не ниже того, что под ней.
    if (pos.y < target.minY) {
      pos.y = target.minY;
      if (vl.y < 0) vl.y = 0;
    }
    target.cur.copy(pos);
    if (target.mode !== 'rest' && !waiting)
      g.quaternion.slerp(target.quat, ease(k > 600 ? 22 : 12));
    // В руке размер — так же быстро, как движение (к доске — без отставания, «не тянется»).
    sc.current += (target.scale - sc.current) * ease(target.mode === 'hand' ? 28 : 10);
    // В руке вещь рисуется поверх соседних бумаг и устройств: её показ придвинут к камере вдоль
    // луча взгляда (на экране она там же и того же размера) — поднимаясь из-под стопки, она не
    // проходит сквозь неё на глазах (автор 23.11: «взял — всегда сверху»). Положили — плавно назад.
    const want = target.mode === 'hand' ? 1 : 0;
    hold.current += (want - hold.current) * ease(want ? 30 : 7);
    const kd = 1 - PULL * hold.current;
    g.position.copy(camera.position).addScaledVector(v.copy(pos).sub(camera.position), kd);
    // Прогиб: плавно появляется, пока лист кладут, и уходит, когда его берут. Каждая точка листа
    // не ниже того, что под ней, и на лету (автор 23.11: «проходит сквозь, потом выше»): пока лист
    // выше своего места на dy, точке нужен подъём не меньше прогиба минус dy.
    if (!isDevice) {
      const pa = sheetGeo.attributes.position;
      if (pa) {
        if (!zs.current) zs.current = new Float32Array(pa.count);
        const z = zs.current;
        const dr = target.mode === 'rest' ? target.drape : null;
        const dy = target.mode === 'rest' ? pos.y - target.pos.y : 0;
        // Лежащий лист меняет прогиб сразу (под ним вынули или подложили), кладущийся — плавно.
        const k = wasResting && !tween.current ? 1 : ease(14);
        let changed = false;
        for (let i = 0; i < pa.count; i++) {
          const want = dr ? (dr[i] ?? 0) * p : 0;
          const need = dr ? Math.max(0, want - dy) : 0;
          const now = z[i] ?? 0;
          const next = Math.max(need, now + (want - now) * k);
          if (Math.abs(next - now) > 0.005) {
            z[i] = next;
            changed = true;
          } else if (now !== want && Math.abs(want - now) <= 0.005) {
            z[i] = want;
            changed = true;
          }
        }
        if (changed) {
          drapeMoving = true;
          for (let i = 0; i < pa.count; i++) pa.setZ(i, z[i] ?? 0);
          pa.needsUpdate = true;
          sheetGeo.computeVertexNormals();
          sheetGeo.computeBoundingSphere();
        }
      }
    }
    g.scale.setScalar(sc.current * kd);
    // Только что появилась — не показывать, пока не на своём месте: у новой вещи цель в первом кадре
    // ещё не та (высота стола приходит кадром позже) — был виден один кадр в воздухе (автор 26.11).
    g.visible =
      !hidden &&
      (!isDevice || boxed || modelReady.current) &&
      look !== undefined &&
      fold !== undefined &&
      !(!start && performance.now() - born.current < 500 && pos.distanceToSquared(target.pos) > 1);
    // Холст рисует по требованию (D3-12): пока вещь движется — следующий кадр.
    if (
      waiting ||
      drapeMoving ||
      tween.current ||
      target.mode !== 'rest' ||
      Math.abs(target.scale - sc.current) > 1e-3 ||
      Math.abs(want - hold.current) > 1e-3 ||
      pos.distanceToSquared(target.pos) > 1e-4
    )
      state.invalidate();
    // Над запретным местом (вещь следователя, край) — вещь краснеет. Наведение — чуть светлее, и
    // только (автор 23.11: не поднимать, не раскрывать). И то и другое — долей света вещи: в тёмной
    // комнате добавка своим свечением «горела» бы.
    light.uGn.value = target.hover && !target.forbidden ? HOVER_GAIN : 1;
    light.uTn.value.w = target.forbidden ? BAD_TINT : 0;
    const sh = shadow.current;
    if (sh) {
      // Тень — на том, что под вещью (стол, стопка): пятно касания по контуру и полоса от лампы.
      const floor = Math.max(target.deskY, target.floorY);
      const lift = Math.max(0, pos.y - (T / 2) * sc.current - floor) / p;
      // Уходит к доске — тень бледнеет вместе с этим, а не пропадает разом.
      const fade = 1 - target.carry;
      const show = !target.noShadow && fade > 0.02 && g.visible;
      sh.visible = show;
      if (show) {
        const blobLook = BLOB[piece.kind] ?? BLOB_FLAT;
        const k = sc.current;
        const held = Math.min(1, lift / 0.02);
        const hw = (piece.w / 2) * k;
        const hd = (piece.d / 2) * k;
        const soft = blobLook.soft + HELD_SOFT * lift;
        // Место и поворот — в метрах комнаты демо (как свет стола).
        const x = pos.x / p;
        const z = pos.z / p + ROOM_M.deskFarZ;
        v.set(1, 0, 0).applyQuaternion(g.quaternion);
        const ry = Math.atan2(-v.z, v.x);
        const map = deskLight.map;
        const lamp = deskLight.lamp;
        const cast =
          map && lamp ? lampShadow(map, lamp, x, z, piece.t * k + lift) : { lx: 0, lz: 0, k: 0 };
        const u = blob.u;
        u.uBC.value.set(x, z, Math.cos(ry), Math.sin(ry));
        u.uBH.value.set(hw, hd, blobLook.cr, soft);
        // У листа с тенью по форме пятна касания нет: оно появляется, когда лист подняли.
        const rest = paper?.shadow ? 0 : blobLook.touch;
        const touch = rest + (HELD_TOUCH - rest) * held;
        u.uBL.value.set(
          cast.lx,
          cast.lz,
          cast.k * SHADOW_K * deskLampK() * fade,
          (target.forbidden ? Math.max(touch, 0.7) : touch * SHADOW_K) * fade,
        );
        u.uBT.value.fromArray(target.forbidden ? BAD_SHADOW : [0, 0, 0]);
        // Пятно — чуть выше того, что под вещью, и ниже самой вещи (лист — 0,15 мм).
        sh.position.set(pos.x, floor + Math.min(0.35, (T * k) / 2), pos.z);
        const reach = (Math.hypot(hw, hd) + Math.hypot(cast.lx, cast.lz) + soft + 0.03) * 2 * p;
        sh.scale.set(reach, reach, 1);
      }
      // Тень по форме листа (рваный и горелый край): лежит под листом, при горящей лампе сдвинута от
      // лампы на 1,2 мм — в стопке видно, какой лист сверху. Лист подняли — её сменяет мягкое пятно.
      const sp = shape.current;
      if (sp) {
        const on = show && !!paper?.shadow && lift < SHAPE_LIFT;
        sp.visible = on;
        if (on && paper) {
          const k = sc.current;
          const lamp = deskLight.lamp;
          const [sx, sz] = lamp
            ? sheetShadowShift(lamp, pos.x / p, pos.z / p + ROOM_M.deskFarZ)
            : [0, 0];
          const lk = deskLampK();
          v.set(0, 0, -back * k).applyQuaternion(g.quaternion);
          sp.position.set(
            pos.x + v.x + sx * lk * p,
            floor + Math.min(0.35, (T * k) / 2),
            pos.z + v.z + sz * lk * p,
          );
          sp.quaternion.copy(g.quaternion).multiply(FLAT);
          sp.scale.set((paper.w + 2 * paper.pad) * p * k, (paper.d + 2 * paper.pad) * p * k, 1);
          (sp.material as MeshBasicMaterial).opacity =
            SHEET_SHADOW * SHADOW_K * fade * (1 - lift / SHAPE_LIFT);
        }
      }
    }
    // Программы материалов «в руке» собрать заранее (раздел 6, «прогрев»): в руке вещь рисуется
    // прозрачным проходом — это другая программа, и первый подъём задерживался на её сборку. Собираем
    // один раз на каждый состав источников сцены, пока вещь лежит.
    // Окружение сцены (отражения) — тоже часть программы.
    const rev = sceneKey(state.scene);
    if (
      warm.current !== rev &&
      target.mode === 'rest' &&
      !onTop.current &&
      g.visible &&
      !tween.current
    ) {
      warm.current = rev;
      setOnTop(g, true);
      state.gl.compile(g, state.camera, state.scene);
      setOnTop(g, false);
    }
  });

  const handlers = {
    onPointerDown: (e: ThreeEvent<PointerEvent>) => {
      if (e.button !== 0) return;
      e.stopPropagation();
      onDown(piece.id, e);
    },
    onPointerOver: (e: ThreeEvent<PointerEvent>) => {
      e.stopPropagation();
      onOver(piece.id);
    },
    onPointerOut: () => onOut(piece.id),
  };

  return (
    <>
      <group ref={group} name={`paper-${piece.id}`}>
        {boxed ? (
          <DeviceBox piece={piece} size={[W, T, D]} lit={lit} handlers={handlers} />
        ) : isDevice ? (
          <>
            {/* Объём для мыши и первая часть вещи (очистка глубины в руке): сам ничего не рисует. */}
            <mesh {...handlers}>
              <boxGeometry args={[W, T, D]} />
              <meshBasicMaterial colorWrite={false} depthWrite={false} />
            </mesh>
            <DeviceModel
              id={piece.id}
              p={p}
              light={light}
              onReady={(rev) => {
                modelReady.current = true;
                // Программы обоих видов модель уже собрала сама, в фоне.
                warm.current = rev;
              }}
            />
          </>
        ) : fold ? (
          <>
            {/* Объём для мыши и первая часть вещи (очистка глубины в руке): сам ничего не рисует. */}
            {/* Свой ключ (T-49): пока модель строится, на этом месте стоит плоскость листа; без ключа
                её меш остался бы тем же, а снятое свойство `geometry` стёрло бы коробку — папку-модель
                нельзя было бы взять мышью. */}
            <mesh key="grip" {...handlers}>
              <boxGeometry args={[W, T, D]} />
              <meshBasicMaterial colorWrite={false} depthWrite={false} />
            </mesh>
            {/* Модуль отсчитывает от середины задней обложки, низ — на столе. */}
            <primitive object={fold.g} scale={p} position={[BOOK_BACK * p, -T / 2, 0]} />
          </>
        ) : (
          // Лист — одна гнущаяся плоскость (бумага тонкая: торец не нужен).
          <mesh
            key="sheet"
            geometry={sheetGeo}
            position={[0, T / 2, -back]}
            rotation={[-Math.PI / 2, 0, 0]}
            {...handlers}
          >
            {look ? (
              // Картинка листа: край — по прозрачности, рельеф бумаги — картой нормалей (ось y у неё
              // вниз по картинке, отсюда минус).
              <meshStandardMaterial
                key="picture"
                ref={lit}
                map={look.map}
                normalMap={look.normal}
                normalScale={[1, -1]}
                roughness={0.9}
                alphaTest={0.5}
                alphaToCoverage
                side={DoubleSide}
              />
            ) : (
              <meshStandardMaterial
                key="text"
                ref={lit}
                map={face}
                roughness={0.92}
                side={DoubleSide}
              />
            )}
          </mesh>
        )}
      </group>
      {look?.shadow && (
        <mesh ref={shape} visible={false} renderOrder={-1} userData={SHADOW}>
          <planeGeometry args={[1, 1]} />
          <meshBasicMaterial
            map={look.shadow}
            color="#000000"
            transparent
            depthWrite={false}
            opacity={0}
          />
        </mesh>
      )}
      <mesh
        ref={shadow}
        visible={false}
        renderOrder={-1}
        rotation={[-Math.PI / 2, 0, 0]}
        userData={SHADOW}
      >
        <planeGeometry args={[1, 1]} />
        <primitive object={blob.mat} attach="material" />
      </mesh>
    </>
  );
}
