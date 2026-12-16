import { useEffect, useMemo, useRef, useState } from 'react';
import { type CanvasTexture, DoubleSide, type Group, Shape } from 'three';
import { FONT_UI } from '../theme/fonts.ts';
import { onClickPart, setPartCursor, useSpot } from './Held3D.tsx';
import { usePull } from './pull.tsx';
import { type Painter, paintTexture } from './texture.ts';

/**
 * Серые формы вещей в руках (этап 4a, M0): размеры примерно как в жизни, без шкур — шкуры и
 * модели glTF придут на этапе M2 в тот же каркас. Активная часть у вещи одна и видна: печать
 * конверта, пломба коробки, экран ноутбука и телефона, кнопка диктофона, окошко карты, панель
 * радиопоста (стойка — radioStand.tsx). Надписи — краской на гранях (texture.ts).
 */

const KRAFT = '#b58f5a';
const BOX = '#8a7656';
const INK = '#1d1d1d';
const SEAL = '#8e2b25';
/** Клапан — та же бумага, чуть светлее: край виден на свету. */
const FLAP = '#bf9862';
const LID = '#9a8462';

export interface Item {
  id: string;
  title: string;
}

export function useTexture(make: () => CanvasTexture, deps: unknown[]) {
  // biome-ignore lint/correctness/useExhaustiveDependencies: текстура пересоздаётся по deps
  const tex = useMemo(make, deps);
  useEffect(() => () => tex.dispose(), [tex]);
  return tex;
}

/** Плоскость с краской: лицо (к +z) или оборот (повёрнута к −z). */
export function Plate({
  w,
  h,
  z,
  back,
  map,
}: {
  w: number;
  h: number;
  z: number;
  back?: boolean;
  map: CanvasTexture;
}) {
  return (
    <mesh position={[0, 0, z]} rotation={[0, back ? Math.PI : 0, 0]}>
      <planeGeometry args={[w, h]} />
      <meshStandardMaterial map={map} roughness={0.9} />
    </mesh>
  );
}

/** Опись в две колонки (оборот конверта, крышка коробки). */
function paintList(p: Painter, items: Item[], top: number) {
  const { ctx, w, text } = p;
  ctx.fillStyle = INK;
  text('Внутри (по описи):', w * 0.06, top, w * 0.9, `700 54px ${FONT_UI}`, 64);
  const half = Math.ceil(items.length / 2);
  const colW = w * 0.43;
  items.forEach((it, k) => {
    const col = k < half ? 0 : 1;
    const row = col ? k - half : k;
    text(
      `${it.id}  ${it.title}`,
      w * 0.06 + col * (colW + w * 0.04),
      top + 90 + row * 66,
      colW,
      `44px ${FONT_UI}`,
      52,
    );
  });
}

/** Активная часть: щелчок мышью по ней и невидимая кнопка поверх (клавиатура, тесты). */
export function useActive(
  id: string,
  label: string,
  testId: string,
  action: () => void,
  /**
   * Тесная часть среди соседних (ярлыки в коробке): мышь до невидимой кнопки не доходит — её
   * ловит сама часть, и ближняя заслоняет дальние (правка автора 10.11: наведение шло насквозь).
   */
  tight = false,
) {
  const anchor = useRef<Group>(null);
  const [hover, setHover] = useState(false);
  useSpot(anchor, { id, label, testId, onClick: action, onHover: setHover, passive: tight });
  const handlers = {
    onClick: onClickPart(action),
    onPointerOver: (e?: { stopPropagation(): void }) => {
      if (tight) e?.stopPropagation();
      setHover(true);
      setPartCursor('pointer');
    },
    ...(tight ? { onPointerMove: (e: { stopPropagation(): void }) => e.stopPropagation() } : {}),
    onPointerOut: () => {
      setHover(false);
      setPartCursor('');
    },
  };
  useEffect(() => () => setPartCursor(''), []);
  return { anchor, hover, handlers };
}

/** Часть, которую луч мыши не ловит (видимая, но не для захвата). */
const noHit = () => {};

/** Тень под краями клапана — краской на лицевой стороне (клапан той же бумаги, край иначе не виден). */
export function paintFlapShadow(ctx: CanvasRenderingContext2D, w: number, d: number) {
  ctx.save();
  ctx.strokeStyle = 'rgb(0 0 0 / 24%)';
  ctx.lineWidth = 12;
  ctx.beginPath();
  ctx.moveTo(0, 8);
  ctx.lineTo(w / 2, d + 8);
  ctx.lineTo(w, 8);
  ctx.stroke();
  ctx.restore();
}

/**
 * Клапан конверта на петле у верхнего края (OG-B, автор 23.11): треугольник, печать — на его
 * кончике, половина на клапане, половина на конверте. Навели — клапан чуть приподнялся; потянули
 * вверх — открывается за мышью, печать ломается пополам; щелчок — тоже вскрыть (`usePull`).
 * `z` — лицевая плоскость конверта; `seal: false` — конверт заклеен без печати.
 */
export function EnvelopeFlap({
  w,
  h,
  depth,
  z,
  seal,
  label,
  testId,
  onOpen,
}: {
  w: number;
  h: number;
  depth: number;
  z: number;
  seal: boolean;
  label: string;
  testId: string;
  onOpen: () => void;
}) {
  const hinge = useRef<Group>(null);
  const shape = useMemo(() => {
    const s = new Shape();
    s.moveTo(-w / 2, 0);
    s.lineTo(w / 2, 0);
    s.lineTo(0, -depth);
    s.closePath();
    return s;
  }, [w, depth]);
  const pull = usePull({
    id: 'seal',
    label,
    testId,
    onOpen,
    apply: (t) => {
      if (hinge.current) hinge.current.rotation.x = -t * Math.PI * 0.92;
    },
  });
  const glow = pull.hover ? 0.45 : 0.1;
  const R = 0.2;
  return (
    <group>
      {/* Горло конверта — тёмная щель под клапаном: видна, когда клапан подняли. */}
      <mesh position={[0, h / 2 - 0.025, z + 0.001]}>
        <planeGeometry args={[w * 0.8, 0.035]} />
        <meshBasicMaterial color="#4a3820" />
      </mesh>
      {/* Зона захвата — на месте закрытого клапана и неподвижна: приподнятый при наведении клапан
          не уходит из-под мыши (иначе наведение мигает и нажатие попадает мимо — малый конверт на
          столе). */}
      <mesh position={[0, h / 2, z + 0.03]} {...pull.handlers}>
        <shapeGeometry args={[shape]} />
        <meshBasicMaterial transparent opacity={0} depthWrite={false} side={DoubleSide} />
      </mesh>
      {/* Сам клапан и верхняя половина печати лучом не ловятся: поднятый клапан не должен
          заслонять зону захвата (у вещи в руках луч идёт по всем частям вещи). */}
      <group ref={hinge} position={[0, h / 2, z + 0.004]}>
        <mesh raycast={noHit}>
          <shapeGeometry args={[shape]} />
          <meshStandardMaterial
            color={FLAP}
            roughness={0.9}
            side={DoubleSide}
            emissive={FLAP}
            emissiveIntensity={pull.hover ? 0.12 : 0}
          />
        </mesh>
        {seal && (
          <mesh position={[0, -depth, 0.012]} rotation={[Math.PI / 2, 0, 0]} raycast={noHit}>
            <cylinderGeometry args={[R, R, 0.024, 32, 1, false, Math.PI / 2, Math.PI]} />
            <meshStandardMaterial
              color={SEAL}
              roughness={0.5}
              emissive={SEAL}
              emissiveIntensity={glow}
            />
          </mesh>
        )}
      </group>
      {seal && (
        <mesh
          position={[0, h / 2 - depth, z + 0.016]}
          rotation={[Math.PI / 2, 0, 0]}
          {...pull.handlers}
        >
          <cylinderGeometry args={[R, R, 0.024, 32, 1, false, -Math.PI / 2, Math.PI]} />
          <meshStandardMaterial
            color={SEAL}
            roughness={0.5}
            emissive={SEAL}
            emissiveIntensity={glow}
          />
        </mesh>
      )}
      <group ref={pull.anchor} position={[0, h / 2 - depth, z + 0.03]} />
    </group>
  );
}

const ENV_W = 3;
const ENV_H = 2.1;
const ENV_FLAP = 0.8;

export function Envelope({
  title,
  items,
  onOpen,
}: {
  title: string;
  items: Item[];
  onOpen: () => void;
}) {
  const front = useTexture(
    () =>
      paintTexture(ENV_W, ENV_H, KRAFT, ({ ctx, w, h, text }) => {
        paintFlapShadow(ctx, w, (ENV_FLAP / ENV_H) * h);
        ctx.fillStyle = INK;
        // Надписи — под клапаном, не на нём.
        text('Дело № 09-1128', w * 0.07, h * 0.42, w * 0.8, '58px Georgia, serif', 70);
        const y = text(title, w * 0.07, h * 0.5, w * 0.62, '700 108px Georgia, serif', 118);
        text(
          'Материалы дела · передано специалисту',
          w * 0.07,
          y + 16,
          w * 0.6,
          '54px Georgia, serif',
          66,
        );
        text(
          '16.11.2009 · подпись следователя',
          w * 0.07,
          h * 0.88,
          w * 0.6,
          'italic 50px Georgia, serif',
          60,
        );
      }),
    [title],
  );
  const back = useTexture(
    () => paintTexture(ENV_W, ENV_H, KRAFT, (p) => paintList(p, items, p.h * 0.08)),
    [items],
  );
  return (
    <group>
      <mesh>
        <boxGeometry args={[ENV_W, ENV_H, 0.03]} />
        <meshStandardMaterial color={KRAFT} roughness={0.9} />
      </mesh>
      <Plate w={ENV_W} h={ENV_H} z={0.0155} map={front} />
      <Plate w={ENV_W} h={ENV_H} z={-0.0155} back map={back} />
      <EnvelopeFlap
        w={ENV_W}
        h={ENV_H}
        depth={ENV_FLAP}
        z={0.0155}
        seal
        label="Сломать печать и вскрыть конверт"
        testId="envelope-open"
        onOpen={onOpen}
      />
    </group>
  );
}

/** Папка дела в руках (FM-B): 30 × 23,5 см, как папка на столе; в единицах сцены. */
const FOLDER_W = 3;
const FOLDER_H = 2.35;
const MANILA = '#d4b77c';
const MANILA_IN = '#ccae72';

/**
 * Папка дела в руках (FM-B, автор 25.11, вторая правка: «нажать, чтобы мог крутить, и потом
 * открыть»): манильский картон, закладка с названием, на обложке — номер дела и раздел. Обложку
 * тянут вверх или щёлкают (OG-B, как клапан): она откидывается влево, под ней — перечень листов
 * (как лист-перечень внутри обложки настоящей папки). Открыли — листы стопкой на столе (DC-B).
 */
export function CaseFolder({
  title,
  items,
  onOpen,
}: {
  title: string;
  items: Item[];
  onOpen: () => void;
}) {
  const cover = useTexture(
    () =>
      paintTexture(FOLDER_W, FOLDER_H, MANILA, ({ ctx, w, h, text }) => {
        ctx.fillStyle = INK;
        text('Дело № 09-1128', w * 0.08, h * 0.12, w * 0.8, '58px Georgia, serif', 70);
        text(title, w * 0.08, h * 0.24, w * 0.8, '700 104px Georgia, serif', 114);
        text(
          'Материалы дела · передано специалисту 16.11.2009',
          w * 0.08,
          h * 0.82,
          w * 0.84,
          '48px Georgia, serif',
          58,
        );
      }),
    [title],
  );
  const inside = useTexture(
    () => paintTexture(FOLDER_W, FOLDER_H, MANILA_IN, (p) => paintList(p, items, p.h * 0.08)),
    [items],
  );
  const tab = useTexture(
    () =>
      paintTexture(1.1, 0.26, MANILA, ({ ctx, w, h, text }) => {
        ctx.fillStyle = INK;
        text(title, w * 0.06, h * 0.18, w * 0.9, '600 40px Georgia, serif', 46);
      }),
    [title],
  );
  const hinge = useRef<Group>(null);
  const pull = usePull({
    id: 'cover',
    label: 'Открыть папку',
    testId: 'envelope-open',
    onOpen,
    // Обложка откидывается влево вокруг корешка (левый край).
    apply: (t) => {
      if (hinge.current) hinge.current.rotation.y = -t * Math.PI * 0.85;
    },
  });
  return (
    <group>
      {/* Задняя стенка папки и стопка листов внутри. */}
      <mesh position={[0, 0, -0.02]}>
        <boxGeometry args={[FOLDER_W, FOLDER_H, 0.02]} />
        <meshStandardMaterial color={MANILA} roughness={0.9} />
      </mesh>
      <mesh position={[0.04, -0.04, 0]}>
        <boxGeometry args={[FOLDER_W - 0.16, FOLDER_H - 0.14, 0.02]} />
        <meshStandardMaterial color="#efe9dc" roughness={0.95} />
      </mesh>
      {/* Закладка с названием — над верхним краем задней стенки. */}
      <mesh position={[-FOLDER_W / 2 + 0.75, FOLDER_H / 2 + 0.12, -0.02]}>
        <planeGeometry args={[1.1, 0.26]} />
        <meshStandardMaterial map={tab} roughness={0.9} side={DoubleSide} />
      </mesh>
      {/* Щелчок по обложке — открыть (RV-1, UN-A: как конверт и пломба); протяжка по ней, как
          прежде, крутит папку — щелчок отличается от протяжки сдвигом меньше 5 px. */}
      {/* biome-ignore lint/a11y/noStaticElementInteractions: mesh three.js, не элемент DOM */}
      <mesh
        position={[0, 0, 0.026]}
        onClick={(e) => {
          if (e.delta < 5) pull.open();
        }}
      >
        <planeGeometry args={[FOLDER_W, FOLDER_H]} />
        <meshBasicMaterial transparent opacity={0} depthWrite={false} />
      </mesh>
      {/* Зона захвата — правый край обложки (за него тянут), неподвижна (как у клапана конверта). */}
      <mesh position={[FOLDER_W / 2 - 0.35, 0, 0.03]} {...pull.handlers}>
        <planeGeometry args={[0.7, FOLDER_H]} />
        <meshBasicMaterial transparent opacity={0} depthWrite={false} />
      </mesh>
      {/* Обложка: петля — у левого края; лицо — название, изнанка — перечень. */}
      <group ref={hinge} position={[-FOLDER_W / 2, 0, 0.018]}>
        <group position={[FOLDER_W / 2, 0, 0]}>
          <mesh raycast={noHit}>
            <boxGeometry args={[FOLDER_W, FOLDER_H, 0.012]} />
            <meshStandardMaterial
              color={MANILA}
              roughness={0.9}
              emissive={MANILA}
              emissiveIntensity={pull.hover ? 0.12 : 0}
            />
          </mesh>
          <mesh position={[0, 0, 0.0065]} raycast={noHit}>
            <planeGeometry args={[FOLDER_W, FOLDER_H]} />
            <meshStandardMaterial map={cover} roughness={0.9} />
          </mesh>
          <mesh position={[0, 0, -0.0065]} rotation={[0, Math.PI, 0]} raycast={noHit}>
            <planeGeometry args={[FOLDER_W, FOLDER_H]} />
            <meshStandardMaterial map={inside} roughness={0.9} />
          </mesh>
        </group>
      </group>
      <group ref={pull.anchor} position={[FOLDER_W / 2 - 0.35, 0, 0.04]} />
    </group>
  );
}

/**
 * Коробка с пломбой: «Личные вещи» (A-260) или коробка вещдоков из банка (A-272, AC-4) — надпись
 * на передней стенке, опись на крышке. Крышку тянут вверх (OG-B): пломба через её край рвётся —
 * нижняя половина на стенке, верхняя уходит с крышкой.
 */
export function Box({
  items,
  onOpen,
  title = 'Личные вещи',
  note = 'Изъято с объекта · 7 пакетов',
}: {
  items: Item[];
  onOpen: () => void;
  title?: string;
  note?: string;
}) {
  const front = useTexture(
    () =>
      paintTexture(2.6, 1.3, BOX, ({ ctx, w, h, text }) => {
        ctx.fillStyle = INK;
        // Надписи — левее пломбы (она у правого края стенки), не под ней.
        text('Дело № 09-1128', w * 0.06, h * 0.1, w * 0.76, '56px Georgia, serif', 66);
        const y = text(title, w * 0.06, h * 0.3, w * 0.76, '700 110px Georgia, serif', 120);
        text(note, w * 0.06, Math.max(y + 10, h * 0.62), w * 0.76, '54px Georgia, serif', 64);
      }),
    [title, note],
  );
  const lid = useTexture(
    () => paintTexture(2.5, 1.7, LID, (p) => paintList(p, items, p.h * 0.08)),
    [items],
  );
  const hinge = useRef<Group>(null);
  const pull = usePull({
    id: 'tape',
    label: 'Сорвать пломбу и открыть коробку',
    testId: 'envelope-open',
    onOpen,
    apply: (t) => {
      if (hinge.current) hinge.current.rotation.x = -t * 1.9;
    },
  });
  const glow = pull.hover ? 0.45 : 0.1;
  const seal = <meshStandardMaterial color={SEAL} emissive={SEAL} emissiveIntensity={glow} />;
  return (
    <group rotation={[0.35, -0.5, 0]} scale={0.72}>
      <mesh>
        <boxGeometry args={[2.6, 1.3, 1.8]} />
        <meshStandardMaterial color={BOX} roughness={0.95} />
      </mesh>
      {/* Нутро — тёмное, видно под поднятой крышкой. */}
      <mesh position={[0, 0.652, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[2.44, 1.64]} />
        <meshBasicMaterial color="#2b2419" />
      </mesh>
      <Plate w={2.6} h={1.3} z={0.901} map={front} />
      {/* Пломба у правого края стенки (не на надписи) — нижняя половина. */}
      <mesh position={[1.08, 0.41, 0.92]} {...pull.handlers}>
        <boxGeometry args={[0.22, 0.47, 0.02]} />
        {seal}
      </mesh>
      {/* Крышка на петле у заднего края. */}
      <group ref={hinge} position={[0, 0.65, -0.93]}>
        <mesh position={[0, 0.04, 0.93]} {...pull.handlers}>
          <boxGeometry args={[2.66, 0.08, 1.86]} />
          <meshStandardMaterial
            color={LID}
            roughness={0.95}
            emissive={LID}
            emissiveIntensity={pull.hover ? 0.12 : 0}
          />
        </mesh>
        <group position={[0, 0.085, 0.93]} rotation={[-Math.PI / 2, 0, 0]}>
          <Plate w={2.5} h={1.7} z={0} map={lid} />
        </group>
        {/* Пломба через край крышки — верхняя половина. */}
        <mesh position={[1.08, 0.04, 1.872]} {...pull.handlers}>
          <boxGeometry args={[0.22, 0.1, 0.02]} />
          {seal}
        </mesh>
        <mesh position={[1.08, 0.089, 1.72]} {...pull.handlers}>
          <boxGeometry args={[0.22, 0.01, 0.3]} />
          {seal}
        </mesh>
      </group>
      <group ref={pull.anchor} position={[1.08, 0.5, 0.95]} />
    </group>
  );
}
