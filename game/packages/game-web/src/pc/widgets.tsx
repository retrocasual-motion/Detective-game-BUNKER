import {
  type ReactNode,
  useCallback,
  useEffect,
  useRef,
  useState,
  useSyncExternalStore,
} from 'react';
import { useEscLayer } from '../esc.ts';
import { mmss2 } from './clips.ts';

/**
 * Общие части окон ОС компьютера следователя (ART-94, ART-96; прогон, этап 10): строка подсказок по
 * управлению, сортировка таблиц по заголовкам, шкала и кнопки проигрывателя, меню правого щелчка.
 */

// ── Подсказки по управлению (ART-94, правило 2) ──────────────────────────────

/** Значок мыши: `left` — левая кнопка, `right` — правая, `wheel` — колесо. */
export function MouseGlyph({ on }: { on: 'left' | 'right' | 'wheel' }) {
  return (
    <svg className="os-glyph" viewBox="0 0 10 14" width="10" height="14" aria-hidden>
      <rect x="0.5" y="0.5" width="9" height="13" rx="4" fill="none" stroke="currentColor" />
      <path d="M5 .5v5M.5 5.5h9" fill="none" stroke="currentColor" strokeWidth=".8" />
      {on === 'left' && <path d="M1 5V4.5A4 4 0 0 1 4.6 1v4z" fill="currentColor" />}
      {on === 'right' && <path d="M9 5V4.5A4 4 0 0 0 5.4 1v4z" fill="currentColor" />}
      {on === 'wheel' && <rect x="4" y="2" width="2" height="4" rx="1" fill="currentColor" />}
    </svg>
  );
}

/** Клавиша рамкой: «F5», «Esc», «←». */
export const Key = ({ children }: { children: ReactNode }) => (
  <kbd className="os-key">{children}</kbd>
);

/**
 * Подсказки по управлению — отдельно от текста и улик: мельче, темнее, другим шрифтом, строкой
 * справа внизу окна; значки мыши и клавиш вместо слов (ART-94; образец — `S19_SV-C3.png`).
 */
export function Hints({ children, dark = false }: { children: ReactNode; dark?: boolean }) {
  return (
    <div className={`os-hints${dark ? ' os-hints-dark' : ''}`} data-testid="os-hints">
      {children}
    </div>
  );
}
/** Подсказка; с `onClick` — её же можно нажать мышью (клавиша — не единственный путь, AC-5). */
export const Hint = ({
  children,
  onClick,
  testId,
}: {
  children: ReactNode;
  onClick?: () => void;
  testId?: string;
}) =>
  onClick ? (
    <button type="button" className="os-hint os-hint-btn" data-testid={testId} onClick={onClick}>
      {children}
    </button>
  ) : (
    <span className="os-hint">{children}</span>
  );

// ── Сортировка по заголовку (ART-96 п. 1: «так во всех таблицах ОС») ──────────

export interface Sort<K extends string> {
  key: K;
  dir: 1 | -1;
}

/** Щелчок по заголовку: та же колонка — обратный порядок, другая — по возрастанию. */
export function nextSort<K extends string>(s: Sort<K>, key: K): Sort<K> {
  return s.key === key ? { key, dir: s.dir === 1 ? -1 : 1 } : { key, dir: 1 };
}

export function sortRows<T, K extends string>(
  rows: readonly T[],
  s: Sort<K>,
  value: (row: T, key: K) => string | number,
): T[] {
  return rows
    .map((row, i) => ({ row, i }))
    .sort((a, b) => {
      const va = value(a.row, s.key);
      const vb = value(b.row, s.key);
      const c =
        typeof va === 'number' && typeof vb === 'number'
          ? va - vb
          : String(va).localeCompare(String(vb), 'ru', { numeric: true });
      return c * s.dir || a.i - b.i;
    })
    .map((x) => x.row);
}

/** Заголовок колонки: щелчок — сортировка ▲/▼, колонка подсвечена. */
export function SortTh<K extends string>({
  k,
  sort,
  onSort,
  children,
  width,
}: {
  k: K;
  sort: Sort<K>;
  onSort: (s: Sort<K>) => void;
  children: ReactNode;
  width?: number | string;
}) {
  const on = sort.key === k;
  return (
    <th
      className={on ? 'os-th os-th-on' : 'os-th'}
      style={width ? { width } : undefined}
      aria-sort={on ? (sort.dir === 1 ? 'ascending' : 'descending') : 'none'}
    >
      <button type="button" data-testid={`os-sort-${k}`} onClick={() => onSort(nextSort(sort, k))}>
        {children}
        {on && <span className="os-th-dir">{sort.dir === 1 ? '▲' : '▼'}</span>}
      </button>
    </th>
  );
}

// ── Проигрыватель: время, шкала, кнопки (ART-96 п. 3; образец — `S12_PL.png`) ──

export interface Playback {
  t: number;
  playing: boolean;
  dur: number;
  toggle(): void;
  play(): void;
  /** Стоп: пауза и в начало. */
  stop(): void;
  /** В начало, не меняя «идёт / стоит». */
  toStart(): void;
  seek(t: number): void;
}

/** Ход записи длиной `dur` секунд по настоящему времени; дошла до конца — встала. */
export function usePlayback(dur: number): Playback {
  const [t, setT] = useState(0);
  const [playing, setPlaying] = useState(false);
  useEffect(() => {
    if (!playing) return;
    let last = performance.now();
    const id = setInterval(() => {
      const now = performance.now();
      const d = (now - last) / 1000;
      last = now;
      setT((x) => {
        const n = x + d;
        if (n < dur) return n;
        setPlaying(false);
        return dur;
      });
    }, 100);
    return () => clearInterval(id);
  }, [playing, dur]);
  const play = useCallback(() => {
    setT((x) => (x >= dur ? 0 : x));
    setPlaying(true);
  }, [dur]);
  return {
    t,
    playing,
    dur,
    play,
    toggle: () => (playing ? setPlaying(false) : play()),
    stop: () => {
      setPlaying(false);
      setT(0);
    },
    toStart: () => setT(0),
    seek: (to) => setT(Math.max(0, Math.min(dur, to))),
  };
}

const VOLUME_KEY = 'bunker.volume';
interface Volume {
  v: number;
  muted: boolean;
}
let volume: Volume | null = null;
const volumeSubs = new Set<() => void>();
function readVolume(): Volume {
  if (volume) return volume;
  volume = { v: 60, muted: false };
  try {
    const raw = JSON.parse(localStorage.getItem(VOLUME_KEY) ?? 'null') as Partial<Volume> | null;
    if (raw && typeof raw.v === 'number')
      volume = { v: Math.max(0, Math.min(100, Math.round(raw.v))), muted: raw.muted === true };
  } catch {
    // Хранилище недоступно — громкость по умолчанию.
  }
  return volume;
}
function setVolume(next: Volume) {
  volume = next;
  try {
    localStorage.setItem(VOLUME_KEY, JSON.stringify(next));
  } catch {
    // Действует до перезагрузки.
  }
  for (const f of volumeSubs) f();
}
/** Громкость проигрывателя: общая на все записи, сохраняется у игрока. */
export function useVolume(): [Volume, (v: Volume) => void] {
  const v = useSyncExternalStore(
    (f) => {
      volumeSubs.add(f);
      return () => volumeSubs.delete(f);
    },
    readVolume,
    readVolume,
  );
  return [v, setVolume];
}

const ICON = {
  start: <path d="M2 2h2v8H2zM10 2v8L4.5 6z" />,
  stop: <path d="M2.5 2.5h7v7h-7z" />,
  play: <path d="M3 1.5v9l7.5-4.5z" />,
  pause: <path d="M2.5 2h2.6v8H2.5zM6.9 2h2.6v8H6.9z" />,
};
const Ico = ({ name }: { name: keyof typeof ICON | 'sound' | 'mute' }) => (
  <svg
    viewBox="0 0 12 12"
    width="12"
    height="12"
    aria-hidden
    fill={name === 'sound' || name === 'mute' ? 'none' : 'currentColor'}
    stroke="currentColor"
    strokeWidth={name === 'sound' || name === 'mute' ? 1.2 : 0}
  >
    {name === 'sound' || name === 'mute' ? (
      <>
        <path d="M1 4.2h2.4L6.4 1.6v8.8L3.4 7.8H1z" fill="currentColor" stroke="none" />
        {name === 'sound' ? (
          <path d="M8 3.6c1.3 1.3 1.3 3.5 0 4.8M9.6 2.2c2.1 2.1 2.1 5.5 0 7.6" />
        ) : (
          <path d="M8 4l3 4M11 4L8 8" />
        )}
      </>
    ) : (
      ICON[name]
    )}
  </svg>
);

/** Протяжка по полоске: доля 0…1 под указателем, пока кнопка нажата. */
function useTrack(onShare: (share: number) => void) {
  const held = useRef(false);
  const at = (e: React.PointerEvent<HTMLDivElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    onShare(Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)));
  };
  return {
    onPointerDown: (e: React.PointerEvent<HTMLDivElement>) => {
      if (e.button !== 0) return;
      held.current = true;
      e.currentTarget.setPointerCapture(e.pointerId);
      at(e);
    },
    onPointerMove: (e: React.PointerEvent<HTMLDivElement>) => {
      if (held.current) at(e);
    },
    onPointerUp: () => {
      held.current = false;
    },
    onPointerCancel: () => {
      held.current = false;
    },
  };
}

/**
 * Низ проигрывателя: шкала во всю ширину (щелчок или протяжка — к месту) и время справа; ниже слева
 * строка состояния, по центру «в начало · стоп · пуск / пауза», справа звук и громкость (`volume`).
 */
export function PlayerBar({ p, volume: withVolume = true }: { p: Playback; volume?: boolean }) {
  const [vol, setVol] = useVolume();
  const seek = useTrack((s) => p.seek(s * p.dur));
  const loud = useTrack((s) => setVol({ v: Math.round(s * 100), muted: false }));
  const share = p.dur ? Math.min(1, p.t / p.dur) : 0;
  return (
    <div className="os-player-bar" data-testid="os-player">
      <div className="os-seek-row">
        <div
          className="os-seek"
          data-testid="os-seek"
          role="slider"
          tabIndex={0}
          aria-label="Шкала записи"
          aria-valuemin={0}
          aria-valuemax={Math.round(p.dur)}
          aria-valuenow={Math.round(p.t)}
          onKeyDown={(e) => {
            if (e.key === 'ArrowRight') p.seek(p.t + 5);
            else if (e.key === 'ArrowLeft') p.seek(p.t - 5);
            else return;
            e.stopPropagation();
          }}
          {...seek}
        >
          <div className="os-seek-fill" style={{ width: `${share * 100}%` }} />
          <div className="os-seek-knob" style={{ left: `${share * 100}%` }} />
        </div>
        <span className="os-time" data-testid="os-time">
          {mmss2(p.t)} / {mmss2(p.dur)}
        </span>
      </div>
      <div className="os-ctl-row">
        <span className="os-state" data-testid="os-state">
          {p.playing ? 'Воспроизведение' : 'Пауза'}
        </span>
        <div className="os-ctl">
          <button
            type="button"
            title="В начало"
            aria-label="В начало"
            data-testid="os-to-start"
            onClick={p.toStart}
          >
            <Ico name="start" />
          </button>
          <button
            type="button"
            title="Стоп"
            aria-label="Стоп"
            data-testid="os-stop"
            onClick={p.stop}
          >
            <Ico name="stop" />
          </button>
          <button
            type="button"
            className="os-ctl-play"
            title={p.playing ? 'Пауза' : 'Пуск'}
            aria-label={p.playing ? 'Пауза' : 'Пуск'}
            data-testid="os-play"
            onClick={p.toggle}
          >
            <Ico name={p.playing ? 'pause' : 'play'} />
          </button>
        </div>
        <div className="os-vol">
          {withVolume && (
            <>
              <button
                type="button"
                title={vol.muted ? 'Включить звук' : 'Выключить звук'}
                aria-label={vol.muted ? 'Включить звук' : 'Выключить звук'}
                aria-pressed={vol.muted}
                data-testid="os-mute"
                onClick={() => setVol({ ...vol, muted: !vol.muted })}
              >
                <Ico name={vol.muted ? 'mute' : 'sound'} />
              </button>
              <div
                className="os-vol-bar"
                data-testid="os-volume"
                role="slider"
                tabIndex={0}
                aria-label="Громкость"
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={vol.muted ? 0 : vol.v}
                onKeyDown={(e) => {
                  const d = e.key === 'ArrowRight' ? 10 : e.key === 'ArrowLeft' ? -10 : 0;
                  if (!d) return;
                  e.stopPropagation();
                  setVol({ v: Math.max(0, Math.min(100, vol.v + d)), muted: false });
                }}
                {...loud}
              >
                <div style={{ width: `${vol.muted ? 0 : vol.v}%` }} />
              </div>
              <span className="os-vol-num" data-testid="os-volume-num">
                {vol.muted ? 0 : vol.v}%
              </span>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

// ── Меню правого щелчка ───────────────────────────────────────────────────────

export interface MenuAt {
  x: number;
  y: number;
}

/** Место меню внутри окна: точка щелчка в логических точках экрана ОС (экран увеличен transform). */
export function menuPoint(e: React.MouseEvent, host: HTMLElement | null): MenuAt {
  if (!host) return { x: 0, y: 0 };
  const r = host.getBoundingClientRect();
  const k = r.width / host.offsetWidth || 1;
  return { x: (e.clientX - r.left) / k, y: (e.clientY - r.top) / k };
}

/** Меню «Открыть / Свойства»: щелчок мимо или Esc — закрыть. */
export function ContextMenu({
  at,
  items,
  onClose,
}: {
  at: MenuAt;
  items: { label: string; testid: string; run: () => void }[];
  onClose: () => void;
}) {
  useEffect(() => {
    const away = (e: PointerEvent) => {
      if (!(e.target as Element).closest('.lap-menu')) onClose();
    };
    window.addEventListener('pointerdown', away, true);
    return () => window.removeEventListener('pointerdown', away, true);
  }, [onClose]);
  // Esc — слой поверх компьютера: закрывает меню, а не уводит от экрана.
  useEscLayer(true, onClose);
  return (
    <div className="lap-menu" style={{ left: at.x, top: at.y }} role="menu" data-testid="os-menu">
      {items.map((i) => (
        <button
          key={i.label}
          type="button"
          role="menuitem"
          data-testid={i.testid}
          onClick={() => {
            onClose();
            i.run();
          }}
        >
          {i.label}
        </button>
      ))}
    </div>
  );
}

// ── Лёгкий проводник (ART-103, блок E): дерево, «◀», «▲», путь «крошками» ─────

export interface TreeNode {
  key: string;
  name: string;
  /** Значок (`FileIcon`), рисует хозяин окна. */
  icon: ReactNode;
  /** 0 — корень («Рабочий стол», «Корзина», диск), 1 — папка в нём. */
  depth: 0 | 1;
  on?: boolean;
  go: () => void;
}

export interface Crumb {
  name: string;
  /** Нет перехода — это открытая папка. */
  go?: () => void;
}

/**
 * Каркас окна «Проводник» у обеих машин (образцы — `S31_LAP.png`, `S31_PC.png`): сверху «◀» (назад),
 * «▲» (на уровень выше) и путь, каждая часть которого — переход; слева дерево папок; справа — список
 * (`children`), под ним строка состояния.
 */
export function ExplorerFrame({
  onBack,
  onUp,
  crumbs,
  tree,
  tools,
  status,
  children,
}: {
  /** Нет — кнопка неактивна. */
  onBack?: () => void;
  onUp?: () => void;
  crumbs: Crumb[];
  tree: TreeNode[];
  /** Справа от пути: переключатель вида. */
  tools?: ReactNode;
  status: ReactNode;
  children: ReactNode;
}) {
  return (
    <>
      <div className="os-exp-bar">
        <button
          type="button"
          title="Назад"
          aria-label="Назад"
          data-testid="os-back"
          disabled={!onBack}
          onClick={onBack}
        >
          ◀
        </button>
        <button
          type="button"
          title="На уровень выше"
          aria-label="На уровень выше"
          data-testid="os-up"
          disabled={!onUp}
          onClick={onUp}
        >
          ▲
        </button>
        <div className="os-crumbs" data-testid="os-crumbs">
          {crumbs.map((c, k) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: части пути — по порядку
            <span key={k} className="os-crumb-part">
              {k > 0 && <span className="os-crumb-sep"> › </span>}
              {c.go ? (
                <button type="button" data-testid={`os-crumb-${c.name}`} onClick={c.go}>
                  {c.name}
                </button>
              ) : (
                <span className="os-crumb-on">{c.name}</span>
              )}
            </span>
          ))}
        </div>
        {tools}
      </div>
      <div className="os-exp-main">
        <nav className="os-tree" aria-label="Папки" data-testid="os-tree">
          {tree.map((n) => (
            <button
              key={n.key}
              type="button"
              className={`os-tree-node${n.depth ? ' os-tree-in' : ''}`}
              data-on={n.on || undefined}
              data-testid={`os-tree-${n.key}`}
              onClick={n.go}
            >
              {n.icon}
              <span>{n.name}</span>
            </button>
          ))}
        </nav>
        <div className="os-exp-side">
          <div className="os-exp-list">{children}</div>
          <div className="lap-status os-exp-status">{status}</div>
        </div>
      </div>
    </>
  );
}

/** «15.09.2009» и «13.10.2009 08:12» — числом для сортировки; не дата — 0. */
export function dateNum(s: string | undefined): number {
  const m = /(\d{2})\.(\d{2})\.(\d{4})(?:\s+(\d{1,2}):(\d{2}))?/.exec(s ?? '');
  if (!m) return 0;
  return (
    Number(m[3]) * 1e8 +
    Number(m[2]) * 1e6 +
    Number(m[1]) * 1e4 +
    Number(m[4] ?? 0) * 100 +
    Number(m[5] ?? 0)
  );
}
