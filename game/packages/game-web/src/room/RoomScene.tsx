import { boardCamera, type ContainerId, type View, WALL_BOUNDS } from '@bunker/shared';
import { type ReactNode, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { DeskLayer } from '../desk3d/DeskLayer.tsx';
import { onDeskLight, setDeskLamp, setDeskRoom } from '../desk3d/deskLight.ts';
import { deskTookPress } from '../desk3d/took.ts';
import { useCall } from '../deskphone/call.ts';
import { closePhone } from '../deskphone/DeskPhone.tsx';
import { PhoneFace } from '../deskphone/PhoneFace.tsx';
import { useRingLight } from '../deskphone/useRingLight.ts';
import { usePileLook } from '../hold/casefolder/pileLook.ts';
import { useDiscMaps } from '../hold/disc/useDisc.ts';
import { reducedMotion } from '../motion.ts';
import { PcMiniature } from '../pc/PcMiniature.tsx';
import { useGame } from '../store.ts';
import {
  boardOps,
  type CameraSpot,
  easeCamera,
  flyU,
  lerpPose,
  PHONE_MS,
  type Pose,
  poseOps,
  ROOM_M,
  roomFor,
  TRANSITION_MS,
  thingsPose,
  toCss,
  walkU,
} from './camera.ts';
import { DeskHotspots } from './DeskHotspots.tsx';
import {
  type Bank,
  type DiscOnDesk,
  deskObjects,
  drawObjects,
  drawRoom,
  type Epilogue,
  INBOX_SHOWN,
} from './decor.ts';
import { DRIVE_IDLE, type DriveLook } from './drive.ts';
import type { LiveState } from './frames/live.ts';
import { useHandset, usePress } from './frames/liveMotion.ts';
import { BOARD_UNITS } from './frames/math.ts';
import { RoomFrames } from './frames/RoomFrames.ts';
import { lampLightAt, useLamp } from './lamp.ts';
import { NavArrows } from './NavArrows.tsx';
import { markRoomShown } from './shown.ts';
import { stubShade } from './stubLight.ts';
import { useViewport } from './useViewport.ts';
import { VIEW_LABELS } from './views.ts';
import { onWallCamera, wallCameraShown } from './wallCam.ts';

/** Сколько переход камеры ждёт кадры пути, мс; дольше — идёт без них. */
const PATH_WAIT_MS = 2500;

/** Цвет бумаги листа в разметке (sRGB, 0…1): по нему считается свет на листах доски. */
function paperColor(el: Element): [number, number, number] {
  const hex = getComputedStyle(el).getPropertyValue('--color-paper-sheet').trim();
  const m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(hex);
  const ch = (s: string | undefined, d: number) => (s ? Number.parseInt(s, 16) : d) / 255;
  return [ch(m?.[1], 0xe4), ch(m?.[2], 0xe1), ch(m?.[3], 0xd8)];
}

/**
 * Для проб и автотестов (только разработка): остановить переход камеры на доле пути t (0…1) и снять
 * кадр; null — отпустить, переход идёт дальше. Снимок страницы дольше самого перехода (0,6 с), иначе
 * серию кадров движения не снять.
 */
let holdAt: number | null = null;
/**
 * Проверки (только dev): `__roomLive()` — что сейчас с живыми частями кадра и есть ли они (`on`);
 * `__roomLive({...})` — подменить часть состояния (лоток выдвинут, лампа вызова горит…), `null` — снять.
 */
let liveForce: Partial<LiveState> | null = null;
let liveSeen: (LiveState & { on: boolean }) | null = null;
let liveRedraw: (() => void) | null = null;
/** Проверки (только dev): `__roomLamp(k)` — показать свет лампы на доле k (0…1); `null` — как есть. */
let lampForce: number | null = null;
if (import.meta.env.DEV)
  (window as unknown as { __roomLamp?: (k: number | null) => void }).__roomLamp = (k) => {
    lampForce = k;
    if (k != null) setDeskLamp(k);
    liveRedraw?.();
  };
if (import.meta.env.DEV)
  (
    window as unknown as { __roomLive?: (f?: Partial<LiveState> | null) => typeof liveSeen }
  ).__roomLive = (f) => {
    if (f !== undefined) {
      liveForce = f;
      liveRedraw?.();
    }
    return liveSeen;
  };
if (import.meta.env.DEV)
  (window as unknown as { __roomHold?: (t: number | null) => void }).__roomHold = (t) => {
    holdAt = t;
  };

/** Путь камеры: к доске или к телефону; оба начинаются за столом. */
type Route = 'wall' | 'phone';

interface Phase {
  /** Откуда едет камера — поза, а не вид: новый переход посреди старого начинается с места. */
  from: Pose;
  to: CameraSpot;
  moving: boolean;
  /** Каким путём камера шла в последний раз (с него на другой — только через стол). */
  route: Route;
}

/**
 * Куда вести камеру сейчас, если нужно в `spot`: от телефона к доске (и обратно) — сначала к столу:
 * у каждого пути свои кадры, и оба начинаются за столом (демо: «от телефона — сначала к столу»).
 */
function nextStop(cur: Phase, spot: CameraSpot): CameraSpot {
  if (spot === 'desk' || (!cur.moving && cur.to === 'desk')) return spot;
  return spot === cur.route ? spot : 'desk';
}

/** Путь, которым идут к месту; стол — на обоих (остаётся прежний). */
const routeOf = (to: CameraSpot, prev: Route): Route =>
  to === 'phone' ? 'phone' : to === 'wall' ? 'wall' : prev;

interface RoomSceneProps {
  view: View;
  onGo(view: View): void;
  /** Стрелки по краям прячутся, пока открыт просмотрщик или компьютер. */
  hideNav: boolean;
  /** Содержимое доски (стена). */
  wall: ReactNode;
  /** «Входящие» на столе: что стоит в лотке, свежее — первым. */
  inbox: string[];
  /** Вскрытые конверты архива (A-260). */
  opened: readonly ContainerId[];
  /** Открытые папки, в которых ещё лежат листы (пустая со стола уходит). */
  folders?: readonly ContainerId[];
  /** Короба камеры хранения, которых на столе ещё нет (SD5-A). */
  absent?: readonly ContainerId[];
  /** Эпилог после заключения — конвертом на столе. */
  epilogue?: Epilogue;
  /** Диск сервера на столе (A-272). */
  disc?: DiscOnDesk;
  /** Дисковод под монитором: кадр вставки. */
  drive?: DriveLook;
  /** Коробка из банка (A-272). */
  bank?: Bank;
}

/**
 * Комната (решение «Стена», 08.11): стол от первого лица и доска на стене за ним.
 * Доска — DOM в CSS 3D. Комната — готовые кадры (T-34, `frames/`): весь кадр лежит на заднем холсте
 * под доской, а то, что стоит перед стеной (лампа, монитор), — на холсте WebGL над ней. Вещи, которые
 * кладёт игра (конверты, короба), — на переднем холсте своей проекцией (camera.ts, decor.ts). Камера
 * в движении ведётся кадрами из JS, чтобы холсты и доска не расходились. В покое на виде «Стена»
 * доска лежит плоско (без 3D); пробку за ней даёт плита доски.
 * Без медиа (нет кадров) комната — серая заглушка на тех же двух холстах.
 */
export function RoomScene({
  view,
  onGo,
  hideNav,
  wall,
  inbox,
  opened,
  folders,
  absent,
  epilogue = 'none',
  disc = 'none',
  bank = 'none',
  drive = DRIVE_IDLE,
}: RoomSceneProps) {
  const vp = useViewport();
  const room = useMemo(() => roomFor(vp), [vp]);
  // Телефон на столе крупно (6a-3): камера подлетает к нему — третья поза, не вид комнаты.
  const phoneOpen = useGame((g) => g.deskPhone);
  // Телефон на столе объёмный: снятая трубка и утопленная кнопка рисуются на холсте.
  const offHook = useCall((c) => c.offHook);
  const pressed = useCall((c) => c.pressed);
  // Лампа (автор 25.11): горит ли, насколько потянута цепочка.
  const lampOn = useLamp((l) => l.on);
  const lampPull = useLamp((l) => l.pull);
  const lampTh = useLamp((l) => l.th);
  // Живые части кадра (T-36): трубка и кнопки идут своим ходом; лампа вызова мигает в такт звону,
  // трубка на рычаге при этом мелко дрожит (ART-118, T-40).
  const ringLight = useRingLight(true);
  const pressNo = useCall((c) => c.pressNo);
  const hs = useHandset(offHook);
  const press = usePress(pressed, pressNo);
  const liveNow = useRef<LiveState | null>(null);
  liveNow.current = {
    chain: { pull: lampPull, th: lampTh },
    drive,
    ring: ringLight.level,
    shake: ringLight.shake,
    inbox: Math.min(INBOX_SHOWN, inbox.length),
    hs,
    press,
    ...liveForce,
  };
  const spot: CameraSpot = view === 'desk' && phoneOpen ? 'phone' : view;
  const [ph, setPh] = useState<Phase>({
    from: room.poses[spot],
    to: spot,
    moving: false,
    route: spot === 'phone' ? 'phone' : 'wall',
  });
  const world = useRef<HTMLDivElement>(null);
  const sceneEl = useRef<HTMLDivElement>(null);
  const phoneWorld = useRef<HTMLDivElement>(null);
  const back = useRef<HTMLCanvasElement>(null);
  const front = useRef<HTMLCanvasElement>(null);
  const glEl = useRef<HTMLCanvasElement>(null);
  /** Кадры комнаты: 'wait' — ещё неизвестно, есть ли; 'on' — есть; 'off' — нет (серая заглушка). */
  const frames = useRef<RoomFrames | null>(null);
  const [fs, setFs] = useState<RoomFrames['state']>('wait');
  if (import.meta.env.DEV && liveNow.current)
    liveSeen = { ...liveNow.current, on: frames.current?.liveOn ?? false };
  /** Догрузились кадры — пора проверить, не ждёт ли переход. */
  const [loaded, setLoaded] = useState(0);
  /** Карты диска на столе: есть — диск рисует слой вещей моделью, плоский не нужен (T-38). */
  const discMaps = useDiscMaps(disc === 'out');
  // Закрытые папки дела: моделями на 3D-столе (T-39) или, если моделей нет, нарисованы здесь.
  const pile = usePileLook();
  /** Переход ждёт кадры пути: куда, с какого момента и таймер конца ожидания. */
  const pathWait = useRef<{ to: CameraSpot; at: number; timer: number } | null>(null);
  /** Свет лампы в кадре: 0…1 (разгорается и гаснет плавно). */
  const lampK = useRef(lampOn ? 1 : 0);
  /** Что показано в покое (null — плоская доска): перерисовать, когда сменилось не от камеры. */
  const rest = useRef<Pose | null>(null);
  /** Где камера сейчас (в том числе посреди перехода). */
  const live = useRef<Pose>(room.poses[spot]);
  /** Камера вещей стола: на пути к доске вещи уходят навстречу (`thingsPose`). */
  const things = useRef<Pose>(room.poses[spot]);

  const apply = (pose: Pose | null) => {
    if (pose) {
      live.current = pose;
      // Навстречу камере вещи идут только на пути к доске; к телефону летит одна камера.
      things.current = ph.route === 'wall' ? thingsPose(pose, room) : pose;
    }
    const at = things.current;
    if (world.current)
      world.current.style.transform = pose ? toCss(poseOps(pose, room.p, room.vp.oy)) : 'none';
    if (phoneWorld.current)
      phoneWorld.current.style.transform = pose ? toCss(poseOps(at, room.p, room.vp.oy)) : 'none';
    const f = frames.current;
    if (f?.state === 'on') {
      const cam = pose ?? room.poses.wall;
      if (liveNow.current) f.setLive(liveNow.current);
      f.draw(
        {
          room,
          pose: cam,
          route: ph.route,
          u: !pose ? 1 : ph.route === 'phone' ? flyU(cam, room) : walkU(cam, room),
          lamp: lampForce ?? lampK.current,
          board: wallCameraShown() ?? boardCamera(room.vp),
        },
        back.current,
      );
    } else if (pose && back.current) drawRoom(back.current, pose, room, lampOn, at);
    if (pose && front.current)
      drawObjects(
        front.current,
        at,
        room,
        inbox,
        opened,
        epilogue,
        disc,
        bank,
        drive,
        { offHook, pressed, ring: ringLight.level > 0.5 },
        { on: lampOn, pull: lampPull },
        folders,
        absent,
        f?.state === 'on',
        f?.state === 'on' ? stubShade(room, lampForce ?? lampK.current) : undefined,
        !!discMaps,
        pile !== 'code',
      );
  };
  const applyNow = useRef(apply);
  applyNow.current = apply;

  // Комната показана (или кадров нет) — можно грузить второстепенное: карты вещей на столе. Кадров
  // нет — вещи стола идут ровным светом, как серая комната.
  useEffect(() => {
    if (fs !== 'wait') markRoomShown();
    setDeskRoom(fs !== 'off');
  }, [fs]);

  // Карта света стола загрузилась — болванки на столе перекрасить её светом.
  useEffect(
    () =>
      onDeskLight((what) => {
        if (what === 'map') setLoaded((n) => n + 1);
      }),
    [],
  );

  useEffect(() => {
    liveRedraw = () => setLoaded((n) => n + 1);
    return () => {
      liveRedraw = null;
    };
  }, []);

  // Кадры комнаты: один раз на сцену.
  // biome-ignore lint/correctness/useExhaustiveDependencies: лампа — только начальное состояние
  useEffect(() => {
    if (!glEl.current) return;
    const f = new RoomFrames(glEl.current, () => {
      setFs(f.state);
      setLoaded((n) => n + 1);
    });
    frames.current = f;
    f.start(lampOn ? 'on' : 'off', paperColor(glEl.current));
    return () => {
      frames.current = null;
      f.dispose();
    };
  }, []);

  // Свет на листах доски: картинки для умножения и их место — в мире доски (`.card-light`).
  // biome-ignore lint/correctness/useExhaustiveDependencies: loaded — догрузилась карта света
  useEffect(() => {
    const el = sceneEl.current;
    const l = frames.current?.cardLight;
    if (!el || !l) return;
    const w = 2 * ROOM_M.corkHalfW * BOARD_UNITS;
    const h = WALL_BOUNDS.bottom - WALL_BOUNDS.top;
    const left = (WALL_BOUNDS.left + WALL_BOUNDS.right) / 2 - w / 2;
    el.style.setProperty('--board-light-on', `url(${l.on})`);
    el.style.setProperty('--board-light-ratio', `url(${l.ratio})`);
    el.style.setProperty('--board-light-w', `${w * (1 + 2 * l.padX)}px`);
    el.style.setProperty('--board-light-h', `${h * (1 + 2 * l.padY)}px`);
    el.style.setProperty('--board-light-x', `${left - w * l.padX}px`);
    el.style.setProperty('--board-light-y', `${WALL_BOUNDS.top - h * l.padY}px`);
    el.dataset.cardLight = 'on';
  }, [loaded]);

  // Цвет знаков экранчика телефона — снят с кадра, свой при горящей и погашенной лампе.
  // biome-ignore lint/correctness/useExhaustiveDependencies: loaded — догрузилось описание живых частей
  useEffect(() => {
    const ink = frames.current?.lcdInk;
    if (!ink || !sceneEl.current) return;
    const css = (c: readonly number[]) => `rgb(${c.map((v) => Math.round(v)).join(' ')})`;
    sceneEl.current.style.setProperty('--dp-ink-on', css(ink.on));
    sceneEl.current.style.setProperty('--dp-ink-off', css(ink.off));
  }, [loaded]);

  // Лампа: свет в кадре меняется плавно; кадры второго состояния догружаются.
  useEffect(() => {
    const to = lampOn ? 1 : 0;
    const show = () => {
      sceneEl.current?.style.setProperty('--lamp-k', lampK.current.toFixed(3));
      // У кадра комнаты и у вещей стола свет лампы один (T-38).
      setDeskLamp(lampForce ?? lampK.current);
      if (!moving.current) applyNow.current(rest.current);
    };
    frames.current?.want('wall', lampOn ? 'on' : 'off');
    frames.current?.want('phone', lampOn ? 'on' : 'off');
    setDeskLamp(lampForce ?? lampK.current);
    if (lampK.current === to) return;
    if (reducedMotion()) {
      lampK.current = to;
      show();
      return;
    }
    // Как у нити накаливания: загорается за 110 мс, гаснет за 230 — быстро в начале, с хвостом.
    let raf = 0;
    const from = lampK.current;
    const start = performance.now();
    const frame = (now: number) => {
      lampK.current = lampLightAt(from, lampOn, now - start);
      show();
      if (lampK.current !== to) raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, [lampOn]);

  // Игрок двигает и приближает доску — пробка кадра идёт за листами.
  useEffect(
    () =>
      onWallCamera(() => {
        if (!moving.current && frames.current?.state === 'on') applyNow.current(rest.current);
      }),
    [],
  );

  // Новая цель — и когда кончился промежуточный ход к столу (от телефона к доске — через стол).
  // biome-ignore lint/correctness/useExhaustiveDependencies: ph.moving — конец хода: пора на следующий; loaded — догрузились кадры пути
  useLayoutEffect(() => {
    // Кадры пути ещё грузятся — переход начнётся, когда они будут (оборванного движения нет). Но
    // ждут их недолго: не пришли (медленная сеть, файл не отдался) — камера идёт без них, игрок
    // у стола не застревает (кадр сменится на полпути, T-34l).
    const f = frames.current;
    const next = ph.to === spot ? null : reducedMotion() ? spot : nextStop(ph, spot);
    if (next && next !== ph.to && f?.state === 'on') {
      const route = routeOf(next, ph.route);
      const lamp = lampOn ? 'on' : 'off';
      if (!f.can(route, lamp)) {
        f.want(route, lamp);
        const w = pathWait.current;
        if (w?.to !== next) {
          if (w) window.clearTimeout(w.timer);
          const timer = window.setTimeout(() => setLoaded((n) => n + 1), PATH_WAIT_MS);
          pathWait.current = { to: next, at: performance.now(), timer };
          return;
        }
        if (performance.now() - w.at < PATH_WAIT_MS) return;
      }
    }
    if (pathWait.current) {
      window.clearTimeout(pathWait.current.timer);
      pathWait.current = null;
    }
    setPh((cur) => {
      if (cur.to === spot) return cur;
      const to = reducedMotion() ? spot : nextStop(cur, spot);
      if (to === cur.to) return cur;
      // «Уменьшить движение»: без пути — сразу на месте.
      if (reducedMotion())
        return { from: room.poses[spot], to: spot, moving: false, route: routeOf(spot, cur.route) };
      return {
        from: cur.moving ? live.current : room.poses[cur.to],
        to,
        moving: true,
        route: routeOf(to, cur.route),
      };
    });
  }, [spot, room, ph.moving, loaded, lampOn]);

  const flat = !ph.moving && ph.to === 'wall';
  const moving = useRef(ph.moving);
  moving.current = ph.moving;

  // Покой: плоская доска или стол от первого лица. Ставится после каждой отрисовки.
  useLayoutEffect(() => {
    if (ph.moving) return;
    rest.current = flat ? null : room.poses[ph.to];
    apply(rest.current);
  });

  // Движение: кадры из JS — одна и та же поза для доски и холстов.
  // biome-ignore lint/correctness/useExhaustiveDependencies: перезапуск — только при новом переходе
  useLayoutEffect(() => {
    if (!ph.moving) return;
    const a = ph.from;
    const b = room.poses[ph.to];
    const ms = ph.route === 'phone' ? PHONE_MS : TRANSITION_MS;
    const start = performance.now();
    let raf = 0;
    const frame = (now: number) => {
      const t = holdAt ?? Math.min(1, (now - start) / ms);
      apply(lerpPose(a, b, easeCamera(t)));
      if (t < 1 || holdAt !== null) raf = requestAnimationFrame(frame);
      else setPh((c) => ({ ...c, moving: false }));
    };
    apply(a);
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, [ph.moving, ph.from, ph.to, ph.route]);

  const atDesk = !ph.moving && ph.to === 'desk';
  const atPhone = !ph.moving && ph.to === 'phone';
  // 3D-стол (MG-A): вещи следователя — преграды и заслонки для листов; цвет не нужен.
  const objects = useMemo(
    () =>
      deskObjects(
        room,
        () => '#000000',
        inbox,
        opened,
        epilogue,
        disc,
        bank,
        undefined,
        undefined,
        undefined,
        folders,
        absent,
      ),
    [room, inbox, opened, epilogue, disc, bank, folders, absent],
  );

  return (
    <div
      ref={sceneEl}
      className="scene"
      data-testid="scene"
      data-view={ph.to === 'phone' ? 'desk' : ph.to}
      data-spot={ph.to}
      // «Идёт»: и пока переход ждёт кадры пути (T-34l) — иначе «стоит» читалось бы как «уже на месте».
      data-moving={ph.moving || spot !== ph.to}
      data-fly={ph.moving}
      data-frames={fs}
      data-lamp={lampOn ? 'on' : 'off'}
      style={{
        perspective: `${room.p}px`,
        perspectiveOrigin: `50% calc(50% + ${room.vp.oy}px)`,
      }}
    >
      <canvas ref={back} className="scene-decor" hidden={flat && fs !== 'on'} />
      <div ref={world} className="world">
        <div
          className={`plane face face-wall${flat ? ' face-active' : ''}`}
          style={{
            width: vp.width,
            height: vp.height,
            left: -vp.width / 2,
            top: -vp.height / 2,
            transform: flat ? 'none' : toCss(boardOps(room)),
          }}
        >
          <div className="face-content" inert={!flat}>
            {wall}
          </div>
          {atDesk && (
            <button
              type="button"
              className="face-zone"
              data-testid="zone-wall"
              onClick={(e) => {
                // Вещь стола перед доской (ближе к глазу) — нажатие её, не доски (took.ts).
                if (e.detail > 0 && deskTookPress()) return;
                onGo('wall');
              }}
            >
              {VIEW_LABELS.wall}
            </button>
          )}
        </div>
      </div>
      {/* Кадр комнаты: на этом холсте остаётся то, что стоит перед стеной, — поверх листов доски. */}
      <canvas
        ref={glEl}
        className="scene-decor scene-front scene-frames"
        data-testid="room-frames"
        hidden={fs !== 'on'}
      />
      <canvas ref={front} className="scene-decor scene-front" hidden={flat} />
      {/* Экран монитора: что открыто у игрока (ART-100) — пока камера стоит у стола. */}
      {atDesk && fs === 'on' && <PcMiniature vp={vp} />}
      {atPhone && (
        <button
          type="button"
          className="dp-away"
          data-testid="deskphone-close"
          aria-label="Отойти от телефона"
          onClick={closePhone}
        />
      )}
      {/* Путь назад виден всегда: стрелка «Стол», как между стеной и столом (UX-1, SP-2). */}
      {ph.to === 'phone' && (
        <button
          type="button"
          className="nav-arrow nav-down"
          data-testid="nav-phone-back"
          aria-label={VIEW_LABELS.desk}
          onClick={closePhone}
        >
          <span className="nav-glyph">˅</span>
          <span className="nav-label">{VIEW_LABELS.desk}</span>
        </button>
      )}
      {/* Телефон следователя — в той же 3D-сцене, поверх нарисованного стола (6a-3, DP-A). */}
      <div ref={phoneWorld} className="world" hidden={flat}>
        <PhoneFace room={room} active={atPhone} />
      </div>
      {/* 3D-стол (автор 24.11): листы и изъятое, что лежит свободно; поверх нарисованного. */}
      <DeskLayer
        room={room}
        live={things}
        scene={sceneEl}
        objects={objects}
        active={atDesk && !hideNav}
        visible={!flat}
      />
      {atDesk && (
        <DeskHotspots
          room={room}
          inbox={inbox}
          opened={opened}
          epilogue={epilogue}
          disc={disc}
          bank={bank}
          absent={absent}
        />
      )}
      {/* Стрелки видны и во время перехода: щелчок сразу ведёт к новой цели (MOVE-A). */}
      {!hideNav && <NavArrows view={ph.to === 'phone' ? 'desk' : ph.to} onGo={onGo} />}
    </div>
  );
}
