import type { LapWindow, PcTab } from '@bunker/shared';
import { type PointerEvent, type ReactNode, useEffect, useMemo, useRef, useState } from 'react';
import { ddmmyyyy, gameNow, hhmm } from '../clock.ts';
import { useGame } from '../store.ts';
import {
  Browser,
  DESK,
  DocView,
  Explorer,
  FileIcon,
  fileAddress,
  Notepad,
  Player,
  Printer,
  Properties,
  SheetView,
  TRASH,
} from './apps.tsx';
import { fileOfMaterial, fileOfQuote, findFile, type LapFile, type Laptop } from './files.ts';
import { type DeskArea, type Grid, LAP_GRID, PC_GRID, type Point } from './grid.ts';
import { UserPicture } from './LockScreen.tsx';

/**
 * Рабочий стол ноутбука (4c-1; вид — ART-102, прогон, этап 11): обои — знак VAULTLINE в арках, значки
 * двумя столбцами слева и «Корзина» в правом нижнем углу (только из канона), окна с заголовком и тремя
 * кнопками, панель задач: «Меню», закреплённые «Проводник» и «Браузер», открытые окна значками, часы
 * (CL-D: время игрока, дата игры). Значки двигают куда угодно; окна, места значков и вкладки браузера
 * сохраняются в деле (правка автора 10.11): вышел из ноутбука, вернулся — всё как было.
 */

type Win =
  | { id: string; kind: 'folder'; path: string }
  /**
   * `words` — слова из поиска или выписки, только на этот показ; `play` — запись открыта двойным
   * щелчком: идёт сразу, как на компьютере (ART-96 п. 3).
   */
  | { id: string; kind: 'file'; file: LapFile; words?: string; play?: boolean }
  | { id: string; kind: 'props'; file: LapFile }
  | { id: string; kind: 'browser' }
  | { id: string; kind: 'printer' };

interface Placed {
  win: Win;
  x: number;
  y: number;
  w: number;
  h: number;
  z: number;
  min: boolean;
  max: boolean;
}

const EXPLORER = 'explorer';
const BROWSER = 'browser';

const APP: Record<string, string> = {
  txt: 'Блокнот',
  doc: 'Документ',
  wav: 'Проигрыватель',
};

const titleOf = (w: Win) =>
  w.kind === 'folder'
    ? `Проводник — ${w.path || DESK}`
    : w.kind === 'file'
      ? APP[w.file.type]
        ? `${w.file.name} — ${APP[w.file.type]}`
        : w.file.name
      : w.kind === 'props'
        ? `Свойства: ${w.file.name}`
        : w.kind === 'browser'
          ? 'Браузер'
          : 'Принтер кабинета руководителя';

const iconOf = (w: Win) =>
  w.kind === 'folder'
    ? w.path === TRASH
      ? 'trash'
      : 'folder'
    : w.kind === 'file' || w.kind === 'props'
      ? w.file.type
      : w.kind;

/** Где и какого размера открывается окно (по образцам S29, S31; экран 1024 × 640). */
const boxOf = (w: Win): readonly [number, number, number, number] => {
  if (w.kind === 'folder') return [90, 40, 760, 420];
  if (w.kind === 'props') return [560, 230, 360, 300];
  if (w.kind === 'browser') return [60, 30, 920, 520];
  if (w.kind === 'printer') return [150, 70, 700, 330];
  const t = w.file.type;
  if (t === 'txt') return [220, 70, 620, 330];
  if (t === 'xls') return [60, 40, 920, 500];
  if (t === 'wav') return [330, 190, 640, 370];
  return [150, 24, 720, 540];
};

/** Окно — в сохранение: вид и путь, место и размер. */
const toSaved = (p: Placed): LapWindow => {
  const { win } = p;
  const base = {
    id: win.id,
    kind: win.kind,
    x: p.x,
    y: p.y,
    w: p.w,
    h: p.h,
    z: p.z,
    min: p.min,
    max: p.max,
  };
  if (win.kind === 'folder') return { ...base, path: win.path };
  if (win.kind === 'file' || win.kind === 'props') return { ...base, path: win.file.path };
  return base;
};

/**
 * Окна из сохранения; файла больше нет — окна нет. Прежние сохранения (экран 1280 × 800, по окну на
 * папку и на сохранённую страницу): окна — в размер нынешнего экрана, проводник и браузер — по одному.
 */
function fromSaved(list: readonly LapWindow[], lap: Laptop): Placed[] {
  const { w: aw, h: ah } = LAP_GRID.area;
  const out: Placed[] = [];
  for (const s of [...list].sort((a, b) => b.z - a.z)) {
    const w = Math.min(aw, s.w);
    const h = Math.min(ah, s.h);
    const at = {
      x: Math.max(0, Math.min(aw - w, s.x)),
      y: Math.max(0, Math.min(ah - h, s.y)),
      w,
      h,
      z: s.z,
      min: s.min,
      max: s.max,
    };
    if (s.kind === 'folder') {
      if (!out.some((p) => p.win.kind === 'folder'))
        out.push({ ...at, win: { id: EXPLORER, kind: 'folder', path: s.path ?? '' } });
    } else if (s.kind === 'browser') {
      if (!out.some((p) => p.win.kind === 'browser'))
        out.push({ ...at, win: { id: BROWSER, kind: 'browser' } });
    } else if (s.kind === 'printer') out.push({ ...at, win: { id: s.id, kind: 'printer' } });
    else {
      const file = s.path ? findFile(lap, s.path) : null;
      if (file) out.push({ ...at, win: { id: s.id, kind: s.kind, file } });
    }
  }
  return out.reverse();
}

/** Вкладки браузера из сохранения; у прежних сохранений — из окон браузера (адрес или файл страницы). */
function savedTabs(
  saved: { windows?: LapWindow[]; tabs?: PcTab[] } | undefined,
): PcTab[] | undefined {
  if (saved?.tabs) return saved.tabs;
  const old = (saved?.windows ?? [])
    .filter((w) => w.kind === 'browser' && (w.url || w.path))
    .map((w) => ({ url: w.path ? fileAddress(w.path) : (w.url ?? '') }));
  return old.length ? old : undefined;
}

/**
 * Места значков по умолчанию (ART-102, образец `S28_IC-C2.png`): слева два столбца — программы и папки,
 * файлы; «Корзина» — в правом нижнем углу. Клетка — столбец и строка сетки.
 */
const HOME: Readonly<Record<string, readonly [number, number]>> = {
  Браузер: [0, 0],
  Принтер: [0, 1],
  Отчёты: [0, 2],
  Тревога: [0, 3],
  Сохранённое: [0, 4],
  'Личные дела VL-31': [1, 0],
  'Доклад_Р.txt': [1, 1],
  'Регламент_2009.doc': [1, 2],
  'Распорядок.doc': [1, 3],
  [TRASH]: [LAP_GRID.area.cols - 1, LAP_GRID.area.rows - 1],
};

export function Desktop({
  lap,
  material,
  onLogout,
}: {
  lap: Laptop;
  /** Открыть файл из этого материала сразу (поиск). */
  material: string | null;
  onLogout: () => void;
}) {
  const grid = LAP_GRID;
  const saved = useGame.getState().state?.laptop;
  const [wins, setWins] = useState<Placed[]>(() => fromSaved(saved?.windows ?? [], lap));
  const [web, setWeb] = useState<{ tabs?: PcTab[]; tab?: number }>(() => ({
    tabs: savedTabs(saved),
    tab: saved?.tab,
  }));
  const [webWant, setWebWant] = useState<{ address: string; n: number } | null>(null);
  // Места, куда игрок сам поставил значки; прежние места — в клетки нынешней сетки.
  const [iconPos, setIconPos] = useState<Record<string, Point>>(() => {
    const out: Record<string, Point> = {};
    const placed: Point[] = [];
    for (const [key, at] of Object.entries(saved?.icons ?? {})) {
      const p = grid.snapToGrid(grid.clamp(at), placed);
      out[key] = p;
      placed.push(p);
    }
    return out;
  });
  const [selIcon, setSelIcon] = useState<string | null>(null);
  /** Значок, который сейчас тащат. */
  const [dragging, setDragging] = useState<string | null>(null);
  const [startOpen, setStartOpen] = useState(false);
  const z = useRef(wins.reduce((m, p) => Math.max(m, p.z), 1));
  // В сохранение — не на каждом шаге перетаскивания, а когда всё замерло; отошли от ноутбука
  // раньше — дописываем сразу (как у компьютера, R2-06).
  const pending = useRef<(() => void) | null>(null);
  useEffect(() => {
    const save = () => {
      pending.current = null;
      useGame.getState().updateState((st) => ({
        ...st,
        laptop: {
          icons: iconPos,
          windows: wins.map(toSaved),
          ...(web.tabs ? { tabs: web.tabs, tab: web.tab ?? 0 } : {}),
        },
      }));
    };
    pending.current = save;
    const t = setTimeout(save, 400);
    return () => clearTimeout(t);
  }, [wins, iconPos, web]);
  useEffect(() => () => pending.current?.(), []);
  const started = useGame((g) => g.state?.started);
  const [now, setNow] = useState(() => gameNow(started));
  useEffect(() => {
    const t = setInterval(() => setNow(gameNow(started)), 10_000);
    return () => clearInterval(t);
  }, [started]);

  const open = (win: Win) => {
    setStartOpen(false);
    setWins((list) => {
      const same = list.find((p) => p.win.id === win.id);
      z.current += 1;
      if (same) return list.map((p) => (p === same ? { ...p, win, z: z.current, min: false } : p));
      const [x, y, w, h] = boxOf(win);
      // Проводник и браузер встают на своё место, окна файлов — лесенкой.
      const k =
        win.kind === 'file' || win.kind === 'props'
          ? list.filter((p) => p.win.kind === win.kind).length % 5
          : 0;
      return [
        ...list,
        {
          win,
          x: Math.min(x + k * 26, grid.area.w - w),
          y: Math.min(y + k * 24, grid.area.h - h),
          w,
          h,
          z: z.current,
          min: false,
          max: false,
        },
      ];
    });
  };
  const openFolder = (path: string) => open({ id: EXPLORER, kind: 'folder', path });
  /** Проводник с панели задач: где был открыт — там и остаётся. */
  const openExplorer = () => {
    const now = wins.find((p) => p.win.kind === 'folder');
    openFolder(now?.win.kind === 'folder' ? now.win.path : '');
  };
  const openBrowser = (address?: string) => {
    if (address) setWebWant((w) => ({ address, n: (w?.n ?? 0) + 1 }));
    open({ id: BROWSER, kind: 'browser' });
  };
  /** Открыть файл; без слов из поиска — это двойной щелчок игрока: запись идёт сразу. */
  const openFile = (f: LapFile, words?: string) => {
    if (f.type === 'folder') openFolder(f.path);
    else if (f.type === 'htm') openBrowser(fileAddress(f.path));
    else open({ id: `file:${f.path}`, kind: 'file', file: f, words, play: words === undefined });
  };
  const close = (id: string) => setWins((l) => l.filter((p) => p.win.id !== id));
  const patch = (id: string, d: Partial<Placed>) =>
    setWins((l) => l.map((p) => (p.win.id === id ? { ...p, ...d } : p)));
  const front = (id: string) => {
    z.current += 1;
    patch(id, { z: z.current, min: false });
  };

  // Из поиска и по выписке — сразу нужный файл: тот, где стоят найденные слова.
  // biome-ignore lint/correctness/useExhaustiveDependencies: только при входе с материалом
  useEffect(() => {
    if (!material) return;
    const words = useGame.getState().find?.q ?? '';
    const f = (words && fileOfQuote(lap, material, words)) || fileOfMaterial(lap, material);
    if (f) openFile(f, words);
  }, [material]);

  const icons: { key: string; name: string; type: string; act: () => void }[] = [
    { key: 'Браузер', name: 'Браузер', type: 'browser', act: () => openBrowser() },
    {
      key: 'Принтер',
      name: 'Принтер',
      type: 'printer',
      act: () => open({ id: 'printer', kind: 'printer' }),
    },
    ...lap.desktop.map((f) => ({
      key: f.path,
      name: f.name,
      type: f.type,
      act: () => openFile(f),
    })),
    { key: TRASH, name: TRASH, type: 'trash', act: () => openFolder(TRASH) },
  ];
  // Значки, которые игрок не двигал, — на своих местах по умолчанию; место занято — в соседнюю клетку.
  // Значок, который сейчас тащат, места не занимает: стоящие значки ему не уступают.
  // biome-ignore lint/correctness/useExhaustiveDependencies: состав значков — по файлам ноутбука
  const auto = useMemo(() => {
    const placed = icons.flatMap((i) =>
      iconPos[i.key] && i.key !== dragging ? [iconPos[i.key] as Point] : [],
    );
    const out: Record<string, Point> = {};
    let k = 0;
    for (const i of icons) {
      if (iconPos[i.key]) continue;
      const home = HOME[i.key];
      const p = grid.snapToGrid(home ? grid.cellAt(home[0], home[1]) : grid.gridAt(k++), placed);
      out[i.key] = p;
      placed.push(p);
    }
    return out;
  }, [lap, iconPos, dragging]);
  const at = (key: string) => iconPos[key] ?? auto[key] ?? grid.gridAt(0);

  const top = wins.reduce((m, p) => (!p.min && p.z > m ? p.z : m), 0);

  return (
    <div className="lap-desktop" data-testid="laptop-desktop">
      <div
        className="lap-wall"
        onPointerDown={() => {
          setSelIcon(null);
          setStartOpen(false);
        }}
      >
        <Wallpaper />
      </div>
      <div className="lap-icons">
        {icons.map((i) => (
          <DesktopIcon
            key={i.key}
            name={i.name}
            type={i.type}
            at={at(i.key)}
            grid={grid}
            whole
            selected={selIcon === i.key}
            onSelect={() => setSelIcon(i.key)}
            onOpen={i.act}
            onMove={(p) => {
              setDragging(i.key);
              setIconPos((m) => ({ ...m, [i.key]: p }));
            }}
            onDrop={() => {
              setDragging(null);
              setIconPos((m) => {
                const taken = icons
                  .filter((o) => o.key !== i.key)
                  .map((o) => m[o.key] ?? auto[o.key] ?? grid.gridAt(0));
                return { ...m, [i.key]: grid.snapToGrid(m[i.key] ?? at(i.key), taken) };
              });
            }}
          />
        ))}
      </div>

      {wins.map((p) =>
        p.min ? null : (
          <Window
            key={p.win.id}
            p={p}
            area={grid.area}
            active={p.z === top}
            title={titleOf(p.win)}
            icon={iconOf(p.win)}
            onFront={() => front(p.win.id)}
            onMove={(x, y) => patch(p.win.id, { x, y })}
            onMin={() => patch(p.win.id, { min: true })}
            onMax={() => patch(p.win.id, { max: !p.max })}
            onResize={(w, h) => patch(p.win.id, { w, h })}
            onClose={() => close(p.win.id)}
          >
            {p.win.kind === 'folder' ? (
              <Explorer
                lap={lap}
                path={p.win.path}
                go={openFolder}
                open={openFile}
                props={(f) => open({ id: `props:${f.path}`, kind: 'props', file: f })}
              />
            ) : p.win.kind === 'file' ? (
              p.win.file.type === 'txt' ? (
                <Notepad f={p.win.file} />
              ) : p.win.file.type === 'xls' ? (
                <SheetView f={p.win.file} />
              ) : p.win.file.type === 'wav' ? (
                <Player f={p.win.file} words={p.win.words} autoplay={p.win.play} />
              ) : (
                <DocView f={p.win.file} />
              )
            ) : p.win.kind === 'props' ? (
              <Properties f={p.win.file} onClose={() => close(p.win.id)} />
            ) : p.win.kind === 'browser' ? (
              <Browser lap={lap} saved={web.tabs} at={web.tab} want={webWant} onSave={setWeb} />
            ) : (
              <Printer lap={lap} />
            )}
          </Window>
        ),
      )}

      {startOpen && (
        // Меню: сверху — картинка и имя учётной записи, слева — программы, справа — места, внизу —
        // «Завершить сеанс». Только работающие пункты (ART-94).
        <div className="lap-start" data-testid="lap-start">
          <div className="lap-start-user">
            <UserPicture small />
            a.cole
          </div>
          <div className="lap-start-cols">
            <div className="lap-start-left">
              <button type="button" data-testid="lap-start-browser" onClick={() => openBrowser()}>
                <FileIcon type="browser" size={16} /> Браузер
              </button>
              <button
                type="button"
                data-testid="lap-start-printer"
                onClick={() => open({ id: 'printer', kind: 'printer' })}
              >
                <FileIcon type="printer" size={16} /> Принтер
              </button>
            </div>
            <div className="lap-start-right">
              <button type="button" data-testid="lap-start-desk" onClick={() => openFolder('')}>
                <FileIcon type="folder" size={16} /> {DESK}
              </button>
              <button type="button" data-testid="lap-start-trash" onClick={() => openFolder(TRASH)}>
                <FileIcon type="trash" size={16} /> {TRASH}
              </button>
            </div>
          </div>
          <div className="lap-start-foot">
            <button type="button" data-testid="lap-logout" onClick={onLogout}>
              Завершить сеанс
            </button>
          </div>
        </div>
      )}

      <div className="lap-taskbar">
        <button
          type="button"
          className={`lap-startbtn${startOpen ? ' lap-startbtn-on' : ''}`}
          data-testid="lap-startbtn"
          onClick={() => setStartOpen((o) => !o)}
        >
          Меню
        </button>
        {/* Закреплённые программы: проводник и браузер — одним щелчком. */}
        <div className="lap-pins">
          <button
            type="button"
            title="Проводник"
            aria-label="Проводник"
            data-testid="lap-pin-explorer"
            onClick={openExplorer}
          >
            <FileIcon type="folder" size={16} />
          </button>
          <button
            type="button"
            title="Браузер"
            aria-label="Браузер"
            data-testid="lap-pin-browser"
            onClick={() => openBrowser()}
          >
            <FileIcon type="browser" size={16} />
          </button>
        </div>
        <div className="lap-tasks">
          {wins.map((p) => (
            <button
              key={p.win.id}
              type="button"
              className={!p.min && p.z === top ? 'lap-task-on' : undefined}
              // Кнопка окна — значком; название — подсказкой (ART-102 п. 3).
              title={titleOf(p.win)}
              aria-label={titleOf(p.win)}
              data-testid={`lap-task-${p.win.id}`}
              onClick={() =>
                p.min || p.z !== top ? front(p.win.id) : patch(p.win.id, { min: true })
              }
            >
              <FileIcon type={iconOf(p.win)} size={16} />
            </button>
          ))}
        </div>
        <div className="lap-tray" data-testid="lap-clock" title={ddmmyyyy(now)}>
          <span>{hhmm(now)}</span>
          <span className="lap-tray-date">{ddmmyyyy(now)}</span>
        </div>
      </div>
    </div>
  );
}

/** Радиусы тонких арок вокруг знака, px экрана 1024 × 640 (`_src/s26_wall2.py`, вариант WIDE). */
const ARCS = [172, 214, 263, 318, 370, 418];
/** Дуги знака VAULTLINE: радиус по средней линии и толщина (знак 1200 px в масштабе 0,25). */
const MARK = [103.8, 63.5, 23];
const CX = 600;
const CY = 300;
const arch = (r: number, foot: number) =>
  `M${CX - r} ${foot} V${CY} A${r} ${r} 0 0 1 ${CX + r} ${CY} V${foot}`;

/**
 * Обои (ART-102 п. 1; образец — `S27_C-1-wide.png`): знак VAULTLINE — три арки одна в другой,
 * приглушён; вокруг — шесть тонких арок с тем же центром, ножки до низа, прозрачность падает наружу.
 */
export function Wallpaper() {
  const n = ARCS.length;
  return (
    <svg
      className="lap-wall-art"
      viewBox={`0 0 ${LAP_GRID.area.w} ${LAP_GRID.area.h}`}
      aria-hidden
      data-testid="lap-wallpaper"
    >
      <g fill="none" stroke="#c9a026">
        {ARCS.map((r, i) => (
          <path
            key={r}
            d={arch(r, 640)}
            strokeWidth="1.3"
            opacity={(0.34 * (1 - i / (n + 0.6)) ** 1.3).toFixed(3)}
          />
        ))}
        {MARK.map((r) => (
          <path key={r} d={arch(r, 405)} strokeWidth="25.5" opacity="0.55" />
        ))}
      </g>
    </svg>
  );
}

/** Масштаб экрана на окне игрока (экран вписан в окно или приклеен к модели). */
const screenScale = (el: Element) => {
  const screen = el.closest('.lap-screen') as HTMLElement | null;
  return screen ? screen.getBoundingClientRect().width / screen.offsetWidth : 1;
};

/** Значок на рабочем столе: щелчок — выделить, двойной — открыть, протянуть — переставить. */
export function DesktopIcon({
  name,
  type,
  at,
  grid = PC_GRID,
  whole,
  selected,
  onSelect,
  onOpen,
  onMove,
  onDrop,
}: {
  name: string;
  type: string;
  at: Point;
  /** Сетка стола этой машины: за её края значок не уходит. */
  grid?: Grid;
  /** Имя файла не рвётся: переносы — только по пробелам (ноутбук, образец `S28_IC-C2`). */
  whole?: boolean;
  selected: boolean;
  onSelect: () => void;
  onOpen: () => void;
  onMove: (at: Point) => void;
  onDrop: () => void;
}) {
  const drag = useRef<{
    sx: number;
    sy: number;
    x: number;
    y: number;
    scale: number;
    moved: boolean;
  } | null>(null);
  return (
    <button
      type="button"
      className={`lap-icon${selected ? ' lap-icon-sel' : ''}`}
      style={{ left: at.x, top: at.y }}
      data-testid={`lap-icon-${name}`}
      onPointerDown={(e) => {
        if (e.button !== 0) return;
        onSelect();
        drag.current = {
          sx: e.clientX,
          sy: e.clientY,
          x: at.x,
          y: at.y,
          scale: screenScale(e.currentTarget),
          moved: false,
        };
        e.currentTarget.setPointerCapture(e.pointerId);
      }}
      onPointerMove={(e) => {
        const d = drag.current;
        if (!d) return;
        const dx = (e.clientX - d.sx) / d.scale;
        const dy = (e.clientY - d.sy) / d.scale;
        if (!d.moved && Math.hypot(dx, dy) < 5) return;
        d.moved = true;
        onMove(grid.clamp({ x: d.x + dx, y: d.y + dy }));
      }}
      onPointerUp={() => {
        // Отпустили — значок встаёт в клетку невидимой сетки (как в системах тех лет).
        if (drag.current?.moved) onDrop();
        drag.current = null;
      }}
      // Протяжку оборвали (Alt+Tab, система забрала касание) — значок встаёт, не прилипает (RV-91).
      onPointerCancel={() => {
        if (drag.current?.moved) onDrop();
        drag.current = null;
      }}
      onDoubleClick={onOpen}
      onKeyDown={(e) => {
        if (e.key === 'Enter') onOpen();
      }}
    >
      <FileIcon type={type} size={36} />
      <span>{whole ? name : breakable(name)}</span>
    </button>
  );
}

/**
 * Подпись значка переносится по словам, после «_» и перед расширением, а не посреди слова
 * (RV-89: «Распорядок.do / c», «Регламент_200 / 9.doc»).
 */
export const breakable = (name: string) =>
  name.replace(/_/g, '_​').replace(/\.(?=[^.\s]{1,5}$)/, '​.');

/** Окно не меньше этого — текст читается (правка автора 11.11); не больше рабочего стола. */
export const WIN_MIN = { w: 460, h: 300 };

export function Window({
  p,
  area = PC_GRID.area,
  active,
  title,
  icon,
  children,
  onFront,
  onMove,
  onMin,
  onMax,
  onClose,
  onResize,
}: {
  /** Где и какого размера окно (у ноутбука и компьютера — свои виды окон). */
  p: Pick<Placed, 'x' | 'y' | 'w' | 'h' | 'z' | 'max'>;
  /** Место рабочего стола этой машины: окно не уходит и не растёт за него. */
  area?: Pick<DeskArea, 'w' | 'h'>;
  active: boolean;
  title: string;
  icon: string;
  children: ReactNode;
  onFront: () => void;
  onMove: (x: number, y: number) => void;
  onMin: () => void;
  onMax: () => void;
  onClose: () => void;
  /** Тянуть за правый, нижний край или угол — новый размер (правка автора 11.11). */
  onResize?: (w: number, h: number) => void;
}) {
  const drag = useRef<{ dx: number; dy: number; scale: number } | null>(null);
  const size = useRef<{
    x: number;
    y: number;
    w: number;
    h: number;
    scale: number;
    dir: string;
  } | null>(null);
  const startSize = (dir: string) => (e: PointerEvent<HTMLDivElement>) => {
    if (e.button !== 0 || p.max) return;
    e.stopPropagation();
    size.current = {
      x: e.clientX,
      y: e.clientY,
      w: p.w,
      h: p.h,
      scale: screenScale(e.currentTarget),
      dir,
    };
    e.currentTarget.setPointerCapture(e.pointerId);
  };
  const moveSize = (e: PointerEvent<HTMLDivElement>) => {
    const r = size.current;
    if (!r || !onResize) return;
    const w = r.dir.includes('e') ? r.w + (e.clientX - r.x) / r.scale : r.w;
    const h = r.dir.includes('s') ? r.h + (e.clientY - r.y) / r.scale : r.h;
    // Окно меньше наименьшего (свойства) остаётся своим размером, пока его не тянут шире.
    onResize(
      Math.round(Math.min(area.w - p.x, Math.max(Math.min(WIN_MIN.w, r.w), w))),
      Math.round(Math.min(area.h - p.y, Math.max(Math.min(WIN_MIN.h, r.h), h))),
    );
  };
  const grip = (dir: 'e' | 's' | 'se') => (
    <div
      className={`lap-rs lap-rs-${dir}`}
      data-testid={`lap-resize-${dir}`}
      onPointerDown={startSize(dir)}
      onPointerMove={moveSize}
      onPointerUp={() => {
        size.current = null;
      }}
      onPointerCancel={() => {
        size.current = null;
      }}
    />
  );
  const down = (e: PointerEvent<HTMLDivElement>) => {
    if (e.button !== 0 || p.max || (e.target as Element).closest('button')) return;
    const scale = screenScale(e.currentTarget);
    drag.current = { dx: e.clientX / scale - p.x, dy: e.clientY / scale - p.y, scale };
    e.currentTarget.setPointerCapture(e.pointerId);
  };
  const move = (e: PointerEvent<HTMLDivElement>) => {
    const d = drag.current;
    if (!d) return;
    // За край уходит не дальше, чем чтобы заголовок остался под рукой.
    onMove(
      Math.min(area.w - 100, Math.max(-p.w + 120, e.clientX / d.scale - d.dx)),
      Math.min(area.h - 46, Math.max(0, e.clientY / d.scale - d.dy)),
    );
  };
  return (
    <section
      className={`lap-win${active ? ' lap-win-active' : ''}${p.max ? ' lap-win-max' : ''}`}
      style={
        p.max ? { zIndex: p.z } : { left: p.x, top: p.y, width: p.w, height: p.h, zIndex: p.z }
      }
      data-testid={`lap-win-${title}`}
      aria-label={title}
      onPointerDown={onFront}
    >
      {/* biome-ignore lint/a11y/noStaticElementInteractions: окно тянут за заголовок (как в ОС) */}
      <div
        className="lap-title"
        onPointerDown={down}
        onPointerMove={move}
        onPointerUp={() => {
          drag.current = null;
        }}
        onPointerCancel={() => {
          drag.current = null;
        }}
        onDoubleClick={onMax}
      >
        <FileIcon type={icon} size={16} />
        <span className="lap-title-text">{title}</span>
        <button type="button" aria-label="Свернуть" onClick={onMin}>
          _
        </button>
        <button type="button" aria-label="Развернуть" onClick={onMax}>
          □
        </button>
        <button
          type="button"
          className="lap-x"
          aria-label="Закрыть"
          data-testid="lap-close"
          onClick={onClose}
        >
          ×
        </button>
      </div>
      <div className="lap-win-body">{children}</div>
      {onResize && !p.max && (
        <>
          {grip('e')}
          {grip('s')}
          {grip('se')}
        </>
      )}
    </section>
  );
}
