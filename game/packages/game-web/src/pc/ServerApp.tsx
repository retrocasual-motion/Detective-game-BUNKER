import {
  createContext,
  type FormEvent,
  Fragment,
  type ReactNode,
  useContext,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from 'react';
import { useEscLayer } from '../esc.ts';
import { formatWait, OFFLINE, useFieldWait } from '../lock.ts';
import { useGame } from '../store.ts';
import { enter } from './apps.tsx';
import {
  type Block,
  blocks,
  centreView,
  dayRange,
  defaultView,
  exportFiles,
  hhmm,
  inline,
  knownValues,
  type LogKey,
  type LogRow,
  type LogSort,
  lanes,
  logItems,
  marks,
  panView,
  postsLabel,
  revealView,
  rowHas,
  type ServerData,
  serverData,
  sessions,
  sortLog,
  span,
  technical,
  ticks,
  tokens,
  type View,
  valueRe,
  withoutTitle,
  zoomView,
} from './server.ts';
import { Hint, Hints, Key, MouseGlyph } from './widgets.tsx';

/**
 * «Сервер объекта VL-31» (A-272, AC-2; вид — ART-99): копия следствия с диска «Прил. 7», только
 * чтение. Терминал: тёмный фон, моноширинный шрифт; вкладки-клавиши F1 Журнал · F2 Узел связи ·
 * F3 Техническая · F4 Сеансы · F6 Лента — мышью и клавишами. Щелчок по значению (терминал, учётная
 * запись) отмечает его во всей программе; F5 — только отмеченные строки журнала; Esc — снять.
 * Сеансы — по коду пользователя (поле ввода — ПАРОЛЬ движка, лимит — как у всех полей отправки).
 */

const SESSIONS = 'сервер объекта: сеансы пользователей';

type Section = 'log' | 'node' | 'tech' | 'sessions' | 'tape';
/** Вкладки: клавиша, подпись, строка программы и подпись источника у выписки. */
const TABS: { key: Section; f: string; label: string; head: string; source: string }[] = [
  {
    key: 'log',
    f: 'F1',
    label: 'Журнал',
    head: 'Журнал событий 13.10.2009',
    source: 'Журнал событий 13.10',
  },
  {
    key: 'node',
    f: 'F2',
    label: 'Узел связи',
    head: 'Узел связи за заезд',
    source: 'Узел связи за заезд',
  },
  {
    key: 'tech',
    f: 'F3',
    label: 'Техническая',
    head: 'Терминал технической · отметки 13.10.2009',
    source: 'Терминал технической',
  },
  {
    key: 'sessions',
    f: 'F4',
    label: 'Сеансы',
    head: 'Сеансы пользователей',
    source: 'Сеансы пользователей',
  },
  { key: 'tape', f: 'F6', label: 'Лента', head: 'Лента 13.10.2009', source: 'Лента 13.10' },
];

/**
 * С какого раздела открыть программу по материалу (из поиска); у выписки — раздел, где выписали:
 * «L214#node» (7.4, автор 21.11).
 */
export const sectionOf = (start?: string | null): Section => {
  const [material, sec] = (start ?? '').split('#');
  if (TABS.some((m) => m.key === sec)) return sec as Section;
  return material === 'L215'
    ? 'tech'
    : material && /^L(38[789]|390)$/.test(material)
      ? 'sessions'
      : 'log';
};

// ── Отметка значения ────────────────────────────────────────────────────────

const MarkCtx = createContext<{
  re: RegExp | null;
  marked: string | null;
  mark: (v: string) => void;
}>({ re: null, marked: null, mark: () => {} });

/** Текст с известными значениями: щелчок по значению отмечает его во всей программе. */
function Val({ text }: { text: string }) {
  const { re, marked, mark } = useContext(MarkCtx);
  return (
    <>
      {inline(text).map((part, i) => {
        const body = tokens(part.text, re).map((t, k) =>
          t.value ? (
            // biome-ignore lint/a11y/useKeyWithClickEvents lint/a11y/noStaticElementInteractions: отметка — необязательный ярлык; значение остаётся текстом (его выделяют для выписки)
            <span
              // biome-ignore lint/suspicious/noArrayIndexKey: куски одной строки, порядок постоянный
              key={k}
              className={t.value === marked ? 'srv-val srv-val-on' : 'srv-val'}
              data-value={t.value}
              onClick={() => {
                // Выделяли текст для выписки — это не щелчок по значению.
                if (window.getSelection()?.toString()) return;
                mark(t.value as string);
              }}
            >
              {t.text}
            </span>
          ) : (
            t.text
          ),
        );
        return part.strong ? (
          // biome-ignore lint/suspicious/noArrayIndexKey: куски одной строки, порядок постоянный
          <b key={i} className="srv-strong">
            {body}
          </b>
        ) : (
          // biome-ignore lint/suspicious/noArrayIndexKey: куски одной строки, порядок постоянный
          <Fragment key={i}>{body}</Fragment>
        );
      })}
    </>
  );
}

// ── Окно программы ──────────────────────────────────────────────────────────

export function ServerApp({ start: ref, active = true }: { start?: string; active?: boolean }) {
  const start = ref?.split('#')[0];
  const materials = useGame((g) => g.materials);
  const get = (id: string) => materials.find((m) => m.id === id);
  const l214 = get('L214')?.body ?? '';
  const l215 = get('L215')?.body ?? '';
  const data = useMemo(() => serverData(l214), [l214]);
  const [sec, setSec] = useState<Section>(() => sectionOf(ref));
  const [marked, setMarked] = useState<string | null>(null);
  const [only, setOnly] = useState(false);
  /** Строка журнала, к которой пришли с ленты (Enter). */
  const [focus, setFocus] = useState<number | null>(null);
  /** Сеанс открыт на вкладке F4 — Esc возвращает к полю кода. */
  const [session, setSession] = useState(false);
  const sessionsRef = useRef<{ reset: () => void } | null>(null);
  const re = useMemo(() => valueRe(knownValues(data.log)), [data.log]);
  const ctx = useMemo(
    () => ({
      re,
      marked,
      mark: (v: string) => {
        setMarked((m) => (m === v ? null : v));
        setOnly(false);
      },
    }),
    [re, marked],
  );
  const clear = () => {
    setMarked(null);
    setOnly(false);
  };
  // Выписка или найденное поиском может стоять в свёрнутом месте — раскрыть всё.
  const find = useGame((g) => g.find);
  const [unfold, setUnfold] = useState(() => !!useGame.getState().find);
  useEffect(() => {
    if (find) setUnfold(true);
  }, [find]);

  const onlyMarked = () => {
    if (!marked) return;
    setOnly((o) => !o);
    setSec('log');
  };
  // Клавиши программы — пока её окно впереди. F5 и F1 браузера игрока не срабатывают.
  // biome-ignore lint/correctness/useExhaustiveDependencies: onlyMarked читает только marked
  useEffect(() => {
    if (!active) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      const tab = TABS.find((t) => t.f === e.key);
      if (tab) {
        e.preventDefault();
        setSec(tab.key);
        setFocus(null);
      } else if (e.key === 'F5') {
        e.preventDefault();
        onlyMarked();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [active, marked]);
  // Esc — сначала программа (сеанс → поле кода, отметка → снять), потом компьютер.
  useEscLayer(active && sec === 'sessions' && session, () => sessionsRef.current?.reset());
  useEscLayer(active && marked !== null, clear);

  const tab = TABS.find((t) => t.key === sec) ?? (TABS[0] as (typeof TABS)[number]);
  const hits = marked ? data.log.filter((r) => rowHas(r, marked)).length : 0;

  return (
    <MarkCtx.Provider value={ctx}>
      <div className="srv" data-testid="srv">
        <header className="srv-head">
          <span>
            СЕРВЕР ОБЪЕКТА VL-31 · <span data-testid="srv-title">{tab.head}</span>
          </span>
          <span>только чтение</span>
        </header>
        <nav className="srv-tabs">
          {TABS.map((m) => (
            <button
              key={m.key}
              type="button"
              aria-pressed={sec === m.key}
              className={sec === m.key ? 'srv-tab srv-tab-on' : 'srv-tab'}
              data-testid={`srv-menu-${m.key}`}
              onClick={() => {
                setSec(m.key);
                setFocus(null);
              }}
            >
              {m.f} {m.label}
            </button>
          ))}
        </nav>
        {marked && (
          <div className="srv-marked">
            Отмечено:{' '}
            <button
              type="button"
              className="srv-mark"
              data-testid="srv-mark"
              aria-label={`Снять отметку: ${marked}`}
              onClick={clear}
            >
              {marked} ×
            </button>{' '}
            {(sec === 'log' || sec === 'tape') && (
              <span className="srv-dim" data-testid="srv-mark-count">
                {hits} {plural(hits, 'строка', 'строки', 'строк')}
                {only && sec === 'log' ? ' · только отмеченные' : ''}
              </span>
            )}
          </div>
        )}
        <section
          className="srv-page"
          data-testid="srv-page"
          data-screen={sec}
          data-source={`Сервер объекта VL-31 · ${tab.source}`}
        >
          {sec === 'log' ? (
            <Log data={data} only={only && !!marked} focus={focus} unfold={unfold} />
          ) : sec === 'node' ? (
            <div className="srv-text" data-material="L214">
              <TermDoc text={data.node} />
            </div>
          ) : sec === 'tech' ? (
            <div className="srv-text" data-material="L215">
              <TermDoc text={technical(l215)} hours />
            </div>
          ) : sec === 'sessions' ? (
            <Sessions start={start} onShown={setSession} api={sessionsRef} />
          ) : (
            <Tape
              rows={data.log}
              active={active}
              onJournal={(n) => {
                setFocus(n);
                setOnly(false);
                setSec('log');
              }}
            />
          )}
        </section>
        <Hints dark>
          {sec === 'tape' ? (
            <>
              <Hint>
                <MouseGlyph on="left" /> событие
              </Hint>
              <Hint>
                <Key>←</Key>
                <Key>→</Key> соседнее
              </Hint>
              <Hint>
                <MouseGlyph on="left" />
                <MouseGlyph on="left" />
                <Key>Enter</Key> в журнал
              </Hint>
              <Hint>
                <MouseGlyph on="wheel" /> масштаб
              </Hint>
              <Hint>
                <Key>⇧</Key>
                <MouseGlyph on="wheel" /> сдвиг
              </Hint>
            </>
          ) : sec === 'sessions' ? (
            session && (
              <>
                <Hint>
                  <MouseGlyph on="left" /> открыть файл
                </Hint>
                <Hint>
                  <Key>Esc</Key> другой код
                </Hint>
              </>
            )
          ) : (
            <>
              <Hint>
                <MouseGlyph on="left" /> отметить значение
              </Hint>
              {sec === 'log' && (
                <Hint onClick={onlyMarked} testId="srv-only">
                  <Key>F5</Key> только отмеченные
                </Hint>
              )}
              <Hint>
                <Key>Esc</Key> снять
              </Hint>
            </>
          )}
        </Hints>
      </div>
    </MarkCtx.Provider>
  );
}

const plural = (n: number, one: string, few: string, many: string) => {
  const d = n % 10;
  const t = n % 100;
  return d === 1 && t !== 11 ? one : d >= 2 && d <= 4 && (t < 12 || t > 14) ? few : many;
};

// ── Текст материала — видом терминала ───────────────────────────────────────

/** Плашка раздела: подпись на тёмно-зелёном и линия до края. */
const Plate = ({ children }: { children: ReactNode }) => (
  <div className="srv-plate">
    <span>{children}</span>
    <i />
  </div>
);

/** Блоки материала: плашки, таблицы (заголовок — сортировка), абзацы, списки. */
function TermDoc({ text, hours = false }: { text: string; hours?: boolean }) {
  const list = useMemo(() => blocks(text), [text]);
  return (
    <>
      {list.map((b, i) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: блоки одного текста, порядок постоянный
        <TermBlock key={i} b={b} hours={hours} />
      ))}
    </>
  );
}

function TermBlock({ b, hours }: { b: Block; hours: boolean }) {
  if (b.kind === 'plate') return <Plate>{b.text}</Plate>;
  if (b.kind === 'text')
    return (
      <p className="srv-p">
        <Val text={b.text} />
      </p>
    );
  if (b.kind === 'list')
    return (
      <ul className="srv-list">
        {b.items.map((t) => (
          <li key={t}>
            <Val text={t} />
          </li>
        ))}
      </ul>
    );
  // «Поле | Значение» — карточка без заголовка.
  if (b.head.length === 2 && b.head[0] === 'Поле' && b.head[1] === 'Значение')
    return (
      <dl className="srv-kv">
        {b.rows.map(([k = '', v = '']) => (
          <Fragment key={k}>
            <dt>{k}</dt>
            <dd>
              <Val text={v} />
            </dd>
          </Fragment>
        ))}
      </dl>
    );
  return <TermTable head={b.head} rows={b.rows} hours={hours} />;
}

/** Таблица материала: щелчок по заголовку — сортировка ▲/▼; у отметок по времени — плашки часов. */
function TermTable({ head, rows, hours }: { head: string[]; rows: string[][]; hours: boolean }) {
  const { marked, re } = useContext(MarkCtx);
  const [sort, setSort] = useState<{ col: number; dir: 1 | -1 } | null>(
    hours ? { col: 0, dir: 1 } : null,
  );
  const sorted = useMemo(() => {
    if (!sort) return rows;
    return rows
      .map((row, i) => ({ row, i }))
      .sort(
        (a, b) =>
          ((a.row[sort.col] ?? '').localeCompare(b.row[sort.col] ?? '', 'ru', { numeric: true }) ||
            a.i - b.i) * sort.dir,
      )
      .map((x) => x.row);
  }, [rows, sort]);
  const plates = hours && sort?.col === 0;
  let hour = '';
  return (
    <table className="srv-table">
      <thead>
        <tr>
          {head.map((h, c) => (
            <th
              key={h}
              className={sort?.col === c ? 'srv-th-on' : undefined}
              aria-sort={sort?.col === c ? (sort.dir === 1 ? 'ascending' : 'descending') : 'none'}
            >
              <button
                type="button"
                onClick={() =>
                  setSort((s) =>
                    s?.col === c ? { col: c, dir: s.dir === 1 ? -1 : 1 } : { col: c, dir: 1 },
                  )
                }
              >
                {h}
                {sort?.col === c && <span> {sort.dir === 1 ? '▲' : '▼'}</span>}
              </button>
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {sorted.map((row) => {
          const at = plates ? span(row[0] ?? '').at : null;
          const h = at === null ? '' : `${hhmm(at).slice(0, 2)}:00`;
          const plate = h && h !== hour ? h : '';
          if (plate) hour = plate;
          const hit = !!marked && row.some((c) => tokens(c, re).some((t) => t.value === marked));
          return (
            <Fragment key={row.join('|')}>
              {plate && (
                <tr className="srv-hour">
                  <td colSpan={head.length}>
                    <Plate>{plate}</Plate>
                  </td>
                </tr>
              )}
              <tr className={hit ? 'srv-row-hit' : undefined}>
                {row.map((c, k) => (
                  // biome-ignore lint/suspicious/noArrayIndexKey: ячейки строки, порядок постоянный
                  <td key={k}>
                    <Val text={c} />
                  </td>
                ))}
              </tr>
            </Fragment>
          );
        })}
      </tbody>
    </table>
  );
}

/** Свёрнутая строка: «▸ подпись»; щелчок раскрывает текст материала. */
function Fold({
  label,
  text,
  testid,
  unfold,
}: {
  label: string;
  text: string;
  testid: string;
  unfold: boolean;
}) {
  const [open, setOpen] = useState(unfold);
  useEffect(() => {
    if (unfold) setOpen(true);
  }, [unfold]);
  return (
    <div className="srv-fold">
      <button
        type="button"
        className="srv-fold-btn"
        aria-expanded={open}
        data-testid={testid}
        onClick={() => setOpen((o) => !o)}
      >
        {open ? '▾' : '▸'} {label}
      </button>
      {open && (
        <div className="srv-fold-body">
          <TermDoc text={text} />
        </div>
      )}
    </div>
  );
}

// ── F1 Журнал ───────────────────────────────────────────────────────────────

const LOG_COLS: { key: LogKey; label: string }[] = [
  { key: 'time', label: 'Время' },
  { key: 'terminal', label: 'Где' },
  { key: 'account', label: 'Кто' },
  { key: 'event', label: 'Событие → результат' },
];

function Log({
  data,
  only,
  focus,
  unfold,
}: {
  data: ServerData;
  only: boolean;
  focus: number | null;
  unfold: boolean;
}) {
  const { marked } = useContext(MarkCtx);
  const [sort, setSort] = useState<LogSort>({ key: 'time', dir: 1 });
  const [opened, setOpened] = useState<ReadonlySet<string>>(new Set());
  const items = useMemo(() => {
    const sorted = sortLog(data.log, sort);
    const pick = only && marked ? (r: LogRow) => rowHas(r, marked) : undefined;
    // Плашки часов и свёртка — только в порядке времени.
    if (sort.key === 'time') return logItems(sorted, pick);
    return sorted.filter((r) => !pick || pick(r)).map((row) => ({ kind: 'row' as const, row }));
  }, [data.log, sort, only, marked]);
  const focusRef = useRef<HTMLTableRowElement | null>(null);
  // biome-ignore lint/correctness/useExhaustiveDependencies: прокрутка — когда пришли к строке
  useLayoutEffect(() => {
    focusRef.current?.scrollIntoView({ block: 'center' });
  }, [focus]);

  const line = (r: LogRow, inGroup = false) => {
    const hit = !!marked && rowHas(r, marked);
    const cls = [
      'srv-row',
      hit ? 'srv-row-hit' : marked ? 'srv-row-dim' : '',
      r.n === focus ? 'srv-row-focus' : '',
      inGroup ? 'srv-row-in' : '',
    ]
      .filter(Boolean)
      .join(' ');
    return (
      <tr
        key={r.n}
        className={cls}
        data-n={r.n}
        data-testid={`srv-row-${r.n}`}
        ref={r.n === focus ? focusRef : undefined}
      >
        <td>{r.time}</td>
        <td>
          <Val text={r.terminal} />
        </td>
        <td>
          <Val text={r.account} />
        </td>
        <td>
          <Val text={r.event} />
          {r.result && r.result !== '—' && (
            <span className="srv-res">
              {' → '}
              <Val text={r.result} />
            </span>
          )}
        </td>
      </tr>
    );
  };

  return (
    <div className="srv-text srv-logwrap" data-material="L214">
      <Fold label={data.stateHead} text={data.state} testid="srv-state" unfold={unfold} />
      <table className="srv-log" data-testid="srv-log">
        <thead>
          <tr>
            {LOG_COLS.map((c) => (
              <th
                key={c.key}
                className={sort.key === c.key ? 'srv-th-on' : undefined}
                aria-sort={
                  sort.key === c.key ? (sort.dir === 1 ? 'ascending' : 'descending') : 'none'
                }
              >
                <button
                  type="button"
                  data-testid={`srv-sort-${c.key}`}
                  onClick={() =>
                    setSort((s) =>
                      s.key === c.key
                        ? { key: c.key, dir: s.dir === 1 ? -1 : 1 }
                        : { key: c.key, dir: 1 },
                    )
                  }
                >
                  {c.label}
                  {sort.key === c.key && <span> {sort.dir === 1 ? '▲' : '▼'}</span>}
                </button>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {items.map((it) => {
            if (it.kind === 'hour')
              return (
                <tr key={`h${it.label}`} className="srv-hour">
                  <td colSpan={4}>
                    <Plate>{it.label}</Plate>
                  </td>
                </tr>
              );
            if (it.kind === 'row') return line(it.row);
            const first = it.rows[0] as LogRow;
            const hit = !!marked && it.rows.some((r) => rowHas(r, marked));
            // Раскрыто: щелчком, отмеченным значением внутри, строкой с ленты, поиском.
            const open = opened.has(it.key) || hit || unfold || it.rows.some((r) => r.n === focus);
            return (
              <Fragment key={it.key}>
                <tr
                  className={`srv-row srv-group${marked ? (hit ? ' srv-row-hit' : ' srv-row-dim') : ''}`}
                >
                  <td>{it.time}</td>
                  <td>
                    <button
                      type="button"
                      className="srv-group-btn"
                      aria-expanded={open}
                      data-testid={`srv-group-${it.key}`}
                      onClick={() =>
                        setOpened((s) => {
                          const next = new Set(s);
                          if (next.has(it.key)) next.delete(it.key);
                          else next.add(it.key);
                          return next;
                        })
                      }
                    >
                      {open ? '▾' : '▸'} {postsLabel(it.posts)}
                    </button>
                  </td>
                  <td>
                    <Val text={first.account} />
                  </td>
                  <td>
                    <Val text={first.event} />
                  </td>
                </tr>
                {open && it.rows.map((r) => line(r, true))}
              </Fragment>
            );
          })}
        </tbody>
      </table>
      {data.logAfter && <TermDoc text={data.logAfter} />}
      <Fold label={data.noteHead} text={data.note} testid="srv-note" unfold={unfold} />
    </div>
  );
}

// ── F6 Лента ────────────────────────────────────────────────────────────────

const LABEL_W = 200;
const LANE_H = 40;

function Tape({
  rows,
  active,
  onJournal,
}: {
  rows: readonly LogRow[];
  active: boolean;
  onJournal: (n: number) => void;
}) {
  const { marked } = useContext(MarkCtx);
  const all = useMemo(() => lanes(rows), [rows]);
  const allMarks = useMemo(() => marks(rows, all), [rows, all]);
  const bars = useMemo(() => sessions(rows, all), [rows, all]);
  const range = useMemo(() => dayRange(rows), [rows]);
  const [view, setView] = useState<View>(() => defaultView(range));
  const [sel, setSel] = useState<number | null>(null);
  const host = useRef<HTMLDivElement | null>(null);
  const [width, setWidth] = useState(900);
  useLayoutEffect(() => {
    const el = host.current;
    if (!el) return;
    const measure = () => setWidth(Math.max(200, el.clientWidth));
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  const trackW = width - LABEL_W;
  /** Место времени на дорожке (px от её начала) и в обзоре. */
  const x = (t: number) => ((t - view.from) / (view.to - view.from)) * trackW;
  const ox = (t: number) => ((t - range.from) / (range.to - range.from)) * width;
  /** Экран ОС увеличен transform — пиксели указателя в логические. */
  const local = (clientX: number, el: HTMLElement) => {
    const r = el.getBoundingClientRect();
    const k = r.width / el.offsetWidth || 1;
    return (clientX - r.left) / k;
  };
  const ordered = useMemo(
    () => rows.filter((r) => r.at !== null).sort((a, b) => (a.at ?? 0) - (b.at ?? 0) || a.n - b.n),
    [rows],
  );
  const selRow = sel === null ? null : (rows.find((r) => r.n === sel) ?? null);
  const pick = (r: LogRow) => {
    setSel(r.n);
    if (r.at !== null) setView((v) => revealView(v, range, r.at ?? 0));
  };

  // ←/→ — соседняя строка журнала по времени; Enter — она в журнале.
  // biome-ignore lint/correctness/useExhaustiveDependencies: обработчик читает текущее выделение
  useEffect(() => {
    if (!active) return;
    const onKey = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement | null)?.closest?.('input, textarea')) return;
      if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
        e.preventDefault();
        const i = ordered.findIndex((r) => r.n === sel);
        const next =
          i < 0
            ? ordered.find((r) => (r.at ?? 0) >= view.from)
            : ordered[i + (e.key === 'ArrowRight' ? 1 : -1)];
        if (next) pick(next);
      } else if (e.key === 'Enter' && sel !== null) {
        e.preventDefault();
        onJournal(sel);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [active, sel, ordered, view, range]);

  const hit = (r: LogRow) => !!marked && rowHas(r, marked);
  const barOn = (lane: string, account: string) =>
    !!marked && (marked === lane || tokens(account, valueRe([marked])).some((t) => t.value));
  const overviewStep = range.to - range.from <= 8 * 3600 ? 3600 : 7200;
  const hoursAt: number[] = [];
  for (let t = range.from; t <= range.to; t += overviewStep) hoursAt.push(t);
  const drag = useRef(false);
  const toOverview = (clientX: number, el: HTMLElement) => {
    const at = range.from + (local(clientX, el) / width) * (range.to - range.from);
    setView((v) => centreView(v, range, at));
  };

  return (
    <div
      className="srv-tape"
      data-testid="srv-tape"
      data-from={hhmm(view.from)}
      data-to={hhmm(view.to)}
      ref={host}
      onWheel={(e) => {
        e.stopPropagation();
        if (e.shiftKey) {
          const d = e.deltaY || e.deltaX;
          setView((v) => panView(v, range, d > 0 ? 0.15 : -0.15));
          return;
        }
        const el = e.currentTarget;
        const at = Math.min(1, Math.max(0, (local(e.clientX, el) - LABEL_W) / trackW));
        setView((v) => zoomView(v, range, e.deltaY > 0 ? 1.25 : 0.8, at));
      }}
    >
      {/* Обзор суток журнала: метки строк и рамка видимой части; щелчок или протяжка — туда. */}
      <div
        className="srv-over"
        data-testid="srv-tape-over"
        onPointerDown={(e) => {
          if (e.button !== 0) return;
          drag.current = true;
          e.currentTarget.setPointerCapture(e.pointerId);
          toOverview(e.clientX, e.currentTarget);
        }}
        onPointerMove={(e) => {
          if (drag.current) toOverview(e.clientX, e.currentTarget);
        }}
        onPointerUp={() => {
          drag.current = false;
        }}
        onPointerCancel={() => {
          drag.current = false;
        }}
      >
        {allMarks.map((m) => (
          <i
            key={`${m.row.n}|${m.lane}`}
            className={hit(m.row) ? 'srv-over-mark srv-on' : 'srv-over-mark'}
            style={{ left: ox(m.at) }}
          />
        ))}
        <div
          className="srv-over-frame"
          data-testid="srv-tape-frame"
          style={{ left: ox(view.from), width: Math.max(4, ox(view.to) - ox(view.from)) }}
        />
        {hoursAt.map((t) => (
          <span
            key={t}
            className="srv-over-hour"
            style={t === range.to ? { right: 0 } : { left: ox(t) }}
          >
            {hhmm(t).slice(0, 2)}
          </span>
        ))}
      </div>

      <div className="srv-lanes" style={{ height: all.length * LANE_H + 24 }}>
        {all.map((lane, i) => (
          <div key={lane} className="srv-lane-name" style={{ top: 24 + i * LANE_H }}>
            <Val text={lane} />
          </div>
        ))}
        <div className="srv-track" style={{ left: LABEL_W, width: trackW }}>
          {ticks(view).map((t) => (
            <div key={t} className="srv-tick" style={{ left: x(t) }}>
              <span>{hhmm(t)}</span>
            </div>
          ))}
          {bars.map((s) => {
            const lane = all.indexOf(s.lane);
            const end = s.to ?? view.to;
            if (end < view.from || s.from > view.to) return null;
            const on = barOn(s.lane, s.account);
            return (
              <Fragment key={`${s.lane}|${s.from}`}>
                <div
                  className={`srv-bar${on ? ' srv-on' : ''}${s.to === null ? ' srv-bar-open' : ''}`}
                  data-testid={`srv-bar-${lane}-${s.from}`}
                  data-open={s.to === null ? 'yes' : 'no'}
                  style={{
                    left: x(s.from),
                    width: Math.max(2, x(end) - x(s.from)),
                    top: 24 + lane * LANE_H + 6,
                  }}
                />
                {s.locks.map((l) => (
                  <div
                    key={l.from}
                    className={`srv-lock${on ? ' srv-on' : ''}`}
                    data-testid={`srv-lock-${lane}-${l.from}`}
                    style={{
                      left: x(l.from),
                      width: Math.max(2, x(l.to ?? end) - x(l.from)),
                      top: 24 + lane * LANE_H + 6,
                    }}
                  />
                ))}
              </Fragment>
            );
          })}
          {allMarks.map((m) => {
            if (m.to < view.from || m.at > view.to) return null;
            const lane = all.indexOf(m.lane);
            return (
              <button
                key={`${m.row.n}|${m.lane}`}
                type="button"
                className={`srv-mk${hit(m.row) ? ' srv-on' : ''}${m.row.n === sel ? ' srv-mk-sel' : ''}`}
                data-testid={`srv-mk-${m.row.n}-${lane}`}
                aria-label={`${m.row.time} · ${m.lane} · ${m.row.event}`}
                aria-pressed={m.row.n === sel}
                style={{
                  left: x(m.at) - 4,
                  width: Math.max(8, x(m.to) - x(m.at) + 8),
                  top: 24 + lane * LANE_H + 2,
                }}
                onClick={() => pick(m.row)}
                onDoubleClick={() => onJournal(m.row.n)}
              />
            );
          })}
        </div>
      </div>

      <div className="srv-tape-row" data-material="L214" data-testid="srv-tape-row">
        {selRow && <TapeRow r={selRow} />}
      </div>
      <div className="srv-legend" aria-hidden>
        <span>
          <i className="srv-legend-bar" /> сеанс: вход — выход
        </span>
        <span>
          <i className="srv-legend-lock" /> экран заблокирован
        </span>
        <span>
          <i className="srv-legend-open" /> выхода в журнале нет
        </span>
      </div>
    </div>
  );
}

/** Строка журнала под лентой: время · где · кто; событие → результат. */
function TapeRow({ r }: { r: LogRow }) {
  return (
    <>
      <div>
        {r.time} · <Val text={r.terminal} /> · <Val text={r.account} />
      </div>
      <div>
        <Val text={r.event} />
        {r.result && r.result !== '—' && (
          <span className="srv-res">
            {' → '}
            <Val text={r.result} />
          </span>
        )}
      </div>
    </>
  );
}

// ── F4 Сеансы ───────────────────────────────────────────────────────────────

function Sessions({
  start,
  onShown,
  api,
}: {
  start?: string;
  onShown: (shown: boolean) => void;
  api: { current: { reset: () => void } | null };
}) {
  const materials = useGame((g) => g.materials);
  const has05 = materials.some((m) => m.id === 'L387');
  const [code, setCode] = useState('');
  const [shown, setShown] = useState<string | null>(has05 ? '05' : null);
  const [file, setFile] = useState<string | null>(
    start && /^L(38[89]|390)$/.test(start) ? start : null,
  );
  const [msg, setMsg] = useState('');
  const wait = useFieldWait(SESSIONS);
  const files = exportFiles(materials);
  const l387 = materials.find((m) => m.id === 'L387');
  const doc = file ? materials.find((m) => m.id === file) : null;
  const open = shown === '05' && !!l387;
  useEffect(() => {
    onShown(open);
    return () => onShown(false);
  }, [open, onShown]);
  const reset = () => {
    setShown(null);
    setFile(null);
    setCode('');
    setMsg('');
  };
  useEffect(() => {
    api.current = { reset };
    return () => {
      api.current = null;
    };
  });

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    const v = code.trim();
    if (!v || wait > 0) return;
    const r = await enter(SESSIONS, v);
    if (!r) {
      setMsg(`${OFFLINE}.`);
      return;
    }
    const opened = r.released.some((m) => m.id === 'L387') || (has05 && /^\D*0?5\D*$/.test(v));
    if (opened) {
      setShown('05');
      setFile(null);
      setMsg('');
    } else {
      setShown(null);
      setMsg(r.reply || 'Такого кода нет.');
    }
  };

  return (
    <div className="srv-text">
      {open ? (
        <div className="srv-code">
          <span>Код пользователя</span>
          <span className="srv-code-box">{shown}</span>
          <span className="srv-dim">— открыт</span>
          <button type="button" className="srv-btn" data-testid="srv-code-other" onClick={reset}>
            другой код
          </button>
        </div>
      ) : (
        <form className="srv-code" onSubmit={(e) => void submit(e)}>
          <label>
            <span>Код пользователя</span>
            <input
              data-testid="srv-code"
              className="srv-code-box"
              value={code}
              maxLength={20}
              disabled={wait > 0}
              autoComplete="off"
              onChange={(e) => {
                setCode(e.target.value);
                setMsg('');
              }}
            />
          </label>
          <button type="submit" className="srv-btn" data-testid="srv-code-open" disabled={wait > 0}>
            Открыть
          </button>
        </form>
      )}
      <div className="srv-msg" data-testid="srv-msg" role="status">
        {wait > 0 ? `Поле не принимает значение. Повторите через ${formatWait(wait)}` : msg}
      </div>
      {open && l387 && (
        <div className="srv-session" data-testid="srv-session">
          {doc ? (
            <div data-material={doc.id} data-testid="srv-export">
              <button
                type="button"
                className="srv-btn"
                data-testid="srv-export-back"
                onClick={() => setFile(null)}
              >
                ← Сеанс 05
              </button>
              <Plate>{files.find((f) => f.id === doc.id)?.name ?? doc.id}</Plate>
              <TermDoc text={withoutTitle(doc.body)} />
            </div>
          ) : (
            <>
              <div data-material="L387">
                <TermDoc text={withoutTitle(l387.body)} />
              </div>
              <Plate>Папка «Экспорты»</Plate>
              <div className="srv-folder" data-testid="srv-exports">
                {files.map((f) => (
                  <button
                    key={f.id}
                    type="button"
                    className="srv-btn srv-file"
                    data-testid={`srv-file-${f.id}`}
                    onClick={() => setFile(f.id)}
                  >
                    ▤ {f.name}
                  </button>
                ))}
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}
