/**
 * Программа «Сервер объекта VL-31» (A-272, AC-2; вид — ART-99, терминал): копия следствия с
 * диска «Прил. 7». Всё — из материалов, без новых фактов: журнал событий (L214 §2), состояние на
 * начало суток (§1) и пометка бюро (§4); узел связи за заезд (§3); терминал технической (L215);
 * сеансы пользователей (L387, копии экспортов L388–L390). Здесь — только разбор и счёт: строки
 * журнала, свёртка подтверждений, отметка значения, лента по местам.
 */

type Mat = { id: string; title: string; body: string };

const stripTitle = (body: string) => body.replace(/^#\s[^\n]*\n+/, '').trim();

/** Раздел «## N. …» материала: заголовок без номера и текст. */
export function sections(body: string): { head: string; body: string }[] {
  return body
    .split(/\n(?=## )/)
    .slice(1)
    .map((p) => ({
      head: (/^## ([^\n]+)/.exec(p)?.[1] ?? '').replace(/^\d+\.\s*/, '').trim(),
      body: p.replace(/^##[^\n]*\n+/, '').trim(),
    }));
}

/** Строка журнала событий: время, терминал, учётная запись, событие, результат. */
export interface LogRow {
  /** Номер строки в журнале (порядок выгрузки). */
  n: number;
  time: string;
  terminal: string;
  account: string;
  event: string;
  result: string;
  /** Секунды от начала суток: начало и конец («11:31–11:36» — промежуток); времени нет — null. */
  at: number | null;
  to: number | null;
}

const cells = (line: string) =>
  line
    .trim()
    .replace(/^\||\|$/g, '')
    .split('|')
    .map((c) => c.trim());

const clock = (s: string): number | null => {
  const m = /^(\d{1,2}):(\d{2})(?::(\d{2}))?$/.exec(s.trim());
  return m ? Number(m[1]) * 3600 + Number(m[2]) * 60 + Number(m[3] ?? 0) : null;
};

/** Время строки: «08:43:10» или промежуток «11:31–11:36». */
export function span(time: string): { at: number | null; to: number | null } {
  const [a = '', b] = time.split(/\s*[–—-]\s*/);
  const at = clock(a);
  const to = b === undefined ? at : clock(b);
  return { at, to: to ?? at };
}

/** «08:43» из секунд. */
export const hhmm = (sec: number) =>
  `${String(Math.floor(sec / 3600)).padStart(2, '0')}:${String(Math.floor((sec % 3600) / 60)).padStart(2, '0')}`;

/** Таблица журнала (L214 §2) — строки по порядку. */
export function logRows(table: string): LogRow[] {
  return table
    .split('\n')
    .filter((l) => l.trim().startsWith('|'))
    .slice(2)
    .map(cells)
    .filter((c) => c.length >= 5)
    .map(([time = '', terminal = '', account = '', event = '', result = ''], n) => ({
      n,
      time,
      terminal,
      account,
      event,
      result,
      ...span(time),
    }));
}

/** Значения ячейки: «медкабинет, радиопост» — два терминала; «кухня / склад» — один пост. */
export const parts = (cell: string) =>
  cell
    .split(/,\s*/)
    .map((s) => s.trim())
    .filter((s) => s && s !== '—');

/** Значения колонки — из самой таблицы, по первому появлению. */
export function options(rows: readonly LogRow[], key: 'terminal' | 'account'): string[] {
  const out: string[] = [];
  for (const r of rows) for (const v of parts(r[key])) if (!out.includes(v)) out.push(v);
  return out;
}

export interface ServerData {
  /** Состояние на начало суток (§1): заголовок раздела и текст. */
  stateHead: string;
  state: string;
  /** Заголовок таблицы журнала и строки (§2). */
  logHead: string;
  log: LogRow[];
  /** Текст §2 после таблицы (если есть). */
  logAfter: string;
  /** Узел связи за заезд (§3). */
  nodeHead: string;
  node: string;
  /** Пометка бюро к приложению (§4). */
  noteHead: string;
  note: string;
}

/** Журналы сервера (L214) — по разделам программы. */
export function serverData(l214: string): ServerData {
  const s = sections(l214);
  const find = (re: RegExp) => s.find((x) => re.test(x.head));
  const log = find(/^Журнал событий/);
  const table = (log?.body ?? '')
    .split('\n')
    .filter((l) => l.trim().startsWith('|'))
    .join('\n');
  const after = (log?.body ?? '')
    .split('\n')
    .filter((l) => !l.trim().startsWith('|'))
    .join('\n')
    .trim();
  const state = find(/^Состояние/);
  const node = find(/^Узел связи/);
  const note = find(/^Пометка бюро/);
  return {
    stateHead: state?.head ?? '',
    state: state?.body ?? '',
    logHead: log?.head ?? '',
    log: logRows(table),
    logAfter: after,
    nodeHead: node?.head ?? '',
    node: node?.body ?? '',
    noteHead: note?.head ?? '',
    note: note?.body ?? '',
  };
}

/** Терминал технической (L215): текст без заголовка. */
export function technical(l215: string): string {
  return stripTitle(l215);
}

/** Файл папки «Экспорты» (сеанс 05): копия экспорта. */
export interface ExportFile {
  id: string;
  name: string;
}

export function exportFiles(materials: readonly Mat[]): ExportFile[] {
  return ['L388', 'L389', 'L390'].flatMap((id) => {
    const m = materials.find((x) => x.id === id);
    if (!m) return [];
    return [{ id, name: /exp_\d+/.exec(m.title)?.[0] ?? id }];
  });
}

export const withoutTitle = stripTitle;

// ── Текст материала — блоками терминала ─────────────────────────────────────

/** Блок текста материала: плашка раздела, таблица, абзац, список. */
export type Block =
  | { kind: 'plate'; text: string }
  | { kind: 'table'; head: string[]; rows: string[][] }
  | { kind: 'text'; text: string }
  | { kind: 'list'; items: string[] };

/**
 * Разметка материала — блоками: «## …», «### …» — плашки (номер раздела снят), таблицы, абзацы
 * (перенос строки внутри абзаца — пробел), списки. Слова не меняются.
 */
export function blocks(body: string): Block[] {
  const out: Block[] = [];
  const lines = body.replace(/\r\n?/g, '\n').split('\n');
  let para: string[] = [];
  let list: string[] | null = null;
  let table: string[][] | null = null;
  const flush = () => {
    if (para.length) out.push({ kind: 'text', text: para.join(' ') });
    para = [];
    if (list) out.push({ kind: 'list', items: list });
    list = null;
    if (table) {
      const [head = [], , ...rows] = table;
      out.push({ kind: 'table', head, rows });
    }
    table = null;
  };
  for (const raw of lines) {
    const line = raw.trim();
    if (!line) {
      flush();
      continue;
    }
    const h = /^#{2,4}\s+(.+)$/.exec(line);
    if (h) {
      flush();
      out.push({ kind: 'plate', text: (h[1] ?? '').replace(/^\d+\.\s*/, '') });
      continue;
    }
    if (line.startsWith('|')) {
      if (!table) {
        flush();
        table = [];
      }
      table.push(cells(line));
      continue;
    }
    const li = /^[-*]\s+(.+)$/.exec(line);
    if (li) {
      if (!list) {
        flush();
        list = [];
      }
      list.push(li[1] ?? '');
      continue;
    }
    // Продолжение пункта списка (строка с отступом) или абзаца.
    if (list && /^\s/.test(raw)) list[list.length - 1] = `${list[list.length - 1]} ${line}`;
    else {
      if (list || table) flush();
      para.push(line);
    }
  }
  flush();
  return out;
}

/** Кусок строки: обычный или выделенный в материале (`**…**`). */
export function inline(text: string): { text: string; strong: boolean }[] {
  const out: { text: string; strong: boolean }[] = [];
  let last = 0;
  for (const m of text.matchAll(/\*\*([^*]+)\*\*/g)) {
    const at = m.index ?? 0;
    if (at > last) out.push({ text: text.slice(last, at), strong: false });
    out.push({ text: m[1] ?? '', strong: true });
    last = at + m[0].length;
  }
  if (last < text.length) out.push({ text: text.slice(last), strong: false });
  return out;
}

// ── Журнал: часы, свёртка, сортировка ───────────────────────────────────────

export type LogKey = 'time' | 'terminal' | 'account' | 'event';
export interface LogSort {
  key: LogKey;
  dir: 1 | -1;
}

/** Порядок строк по колонке; равные — как в выгрузке. */
export function sortLog(rows: readonly LogRow[], s: LogSort): LogRow[] {
  const val = (r: LogRow) =>
    s.key === 'time'
      ? ''
      : s.key === 'event'
        ? r.event
        : s.key === 'terminal'
          ? r.terminal
          : r.account;
  return [...rows].sort((a, b) => {
    const d =
      s.key === 'time'
        ? (a.at ?? 0) - (b.at ?? 0)
        : val(a).localeCompare(val(b), 'ru', { numeric: true });
    return (d || a.n - b.n) * s.dir;
  });
}

/** Что показывает журнал: плашка часа, строка, свёрнутые подтверждения. */
export type LogItem =
  | { kind: 'hour'; label: string }
  | { kind: 'row'; row: LogRow }
  | { kind: 'group'; key: string; rows: LogRow[]; time: string; posts: number };

/** Строки одной рассылки подряд: та же учётная запись, то же событие и результат, посты разные. */
const sameRun = (a: LogRow, b: LogRow) =>
  a.account === b.account &&
  a.event === b.event &&
  a.result === b.result &&
  a.terminal !== b.terminal;

/**
 * Журнал по времени — с плашками часов и свёрткой: подряд идущие строки одной рассылки с разных
 * постов (подтверждения сводки) — одной строкой «▸ N»; строка выгрузки, где посты уже перечислены
 * через запятую, — тоже. Что свернуть, решают сами строки выгрузки, не слова в коде.
 */
export function logItems(rows: readonly LogRow[], only?: (r: LogRow) => boolean): LogItem[] {
  const out: LogItem[] = [];
  // Посты строки: сколько мест перечислено в графе терминала («узел связи, телефон» — одно).
  const all = lanes(rows);
  const posts = (r: LogRow) => Math.max(1, lanesOf(r, all).length);
  // Сворачиваются только записи того, кто и в самой выгрузке записан строкой на несколько постов
  // (внутренний канал): два входа администратора подряд на разных терминалах — две строки.
  const many = new Set(rows.filter((r) => posts(r) > 1).map((r) => r.account));
  let hour = '';
  const push = (first: LogRow, item: LogItem) => {
    const h = first.at === null ? '' : `${hhmm(first.at).slice(0, 2)}:00`;
    if (h && h !== hour) {
      hour = h;
      out.push({ kind: 'hour', label: h });
    }
    out.push(item);
  };
  for (let i = 0; i < rows.length; ) {
    const r = rows[i] as LogRow;
    let j = i + 1;
    while (
      j < rows.length &&
      many.has(r.account) &&
      sameRun(rows[j - 1] as LogRow, rows[j] as LogRow)
    )
      j++;
    const run = rows.slice(i, j);
    i = j;
    // Режим «только отмеченные»: свёртки нет — видны сами строки.
    if (only) {
      for (const x of run) if (only(x)) push(x, { kind: 'row', row: x });
      continue;
    }
    const n = run.reduce((s, x) => s + posts(x), 0);
    if (run.length === 1 && posts(r) < 2) {
      push(r, { kind: 'row', row: r });
      continue;
    }
    const last = run[run.length - 1] as LogRow;
    const a = r.at === null ? r.time : hhmm(r.at);
    const b = last.to === null ? '' : hhmm(last.to);
    push(r, {
      kind: 'group',
      key: `g${r.n}`,
      rows: run,
      time: b && b !== a ? `${a}–${b}` : a,
      posts: n,
    });
  }
  return out;
}

/** «3 поста», «5 постов», «21 пост». */
export function postsLabel(n: number): string {
  const d = n % 10;
  const t = n % 100;
  const w =
    d === 1 && t !== 11 ? 'пост' : d >= 2 && d <= 4 && (t < 12 || t > 14) ? 'поста' : 'постов';
  return `${n} ${w}`;
}

// ── Отметка значения ────────────────────────────────────────────────────────

/** Значения, которые можно отметить: терминалы и учётные записи журнала. */
export function knownValues(rows: readonly LogRow[]): string[] {
  return [...options(rows, 'terminal'), ...options(rows, 'account')].filter(
    (v, i, all) => all.indexOf(v) === i,
  );
}

const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&');

/**
 * Где в тексте стоят известные значения — целиком, не частью слова, числа, времени или даты
 * («05» в «08:05:44», «05.10» и «C-05» — не код пользователя; «офиса» — не «офис»). Длинное
 * значение раньше короткого.
 */
export function valueRe(values: readonly string[]): RegExp | null {
  const list = [...values].filter(Boolean).sort((a, b) => b.length - a.length);
  if (!list.length) return null;
  return new RegExp(
    `(?<![\\p{L}\\p{N}_:-]|\\p{N}[.,])(${list.map(esc).join('|')})(?![\\p{L}\\p{N}_:-]|[.,]\\p{N})`,
    'gu',
  );
}

/** Текст — кусками: обычный и значение (его можно отметить). */
export function tokens(text: string, re: RegExp | null): { text: string; value?: string }[] {
  if (!re) return [{ text }];
  const out: { text: string; value?: string }[] = [];
  let last = 0;
  for (const m of text.matchAll(re)) {
    const at = m.index ?? 0;
    if (at > last) out.push({ text: text.slice(last, at) });
    out.push({ text: m[0], value: m[0] });
    last = at + m[0].length;
  }
  if (last < text.length || !out.length) out.push({ text: text.slice(last) });
  return out;
}

/** Есть ли значение в тексте (целиком). */
export const hasValue = (text: string, value: string): boolean =>
  tokens(text, valueRe([value])).some((t) => t.value === value);

/** Строка журнала с отмеченным значением: где, кто, событие или результат. */
export const rowHas = (r: LogRow, value: string): boolean =>
  [r.terminal, r.account, r.event, r.result].some((c) => hasValue(c, value));

// ── Лента ───────────────────────────────────────────────────────────────────

/** Строка без терминала («—») — своя дорожка. */
export const NO_PLACE = '—';

/**
 * Порядок дорожек, если такие места есть в журнале (образец S19_SV-D3); названия — как в журнале,
 * места, которых здесь нет, — следом, по первому появлению.
 */
const LANE_ORDER = [
  'кабинет руководителя',
  'узел связи',
  'координатор',
  'медкабинет',
  'радиопост',
  'кухня / склад',
  'техническая',
  'удалённый терминал офиса',
];

/**
 * Дорожки ленты — места журнала. Место — то, что хоть в одной строке стоит первым в графе
 * терминала; остальное («телефон» у узла связи) — часть терминала, своей дорожки нет.
 */
export function lanes(rows: readonly LogRow[]): string[] {
  const seen: string[] = [];
  let none = false;
  for (const r of rows) {
    const first = parts(r.terminal)[0];
    if (!first) none = true;
    else if (!seen.includes(first)) seen.push(first);
  }
  const rank = (v: string) => {
    const i = LANE_ORDER.indexOf(v);
    return i < 0 ? LANE_ORDER.length + seen.indexOf(v) : i;
  };
  return [...seen.sort((a, b) => rank(a) - rank(b)), ...(none ? [NO_PLACE] : [])];
}

/** На каких дорожках стоит строка. */
export function lanesOf(r: LogRow, all: readonly string[]): string[] {
  const p = parts(r.terminal).filter((v) => all.includes(v));
  return p.length ? p : all.includes(NO_PLACE) && !parts(r.terminal).length ? [NO_PLACE] : [];
}

/** Метка ленты: строка журнала на дорожке. */
export interface Mark {
  row: LogRow;
  lane: string;
  at: number;
  to: number;
}

export function marks(rows: readonly LogRow[], all: readonly string[]): Mark[] {
  return rows.flatMap((r) =>
    r.at === null
      ? []
      : lanesOf(r, all).map((lane) => ({ row: r, lane, at: r.at ?? 0, to: r.to ?? r.at ?? 0 })),
  );
}

/** Полоса сеанса: «вход» → «выход» на одном терминале; выхода в журнале нет — `to: null`. */
export interface Session {
  lane: string;
  account: string;
  from: number;
  to: number | null;
  /** Экран заблокирован: «блокировка экрана…» → «разблокировка экрана…». */
  locks: { from: number; to: number | null }[];
}

const IS_IN = /^вход$/i;
const IS_OUT = /^выход$/i;
const IS_LOCK = /^блокировка экрана/i;
const IS_UNLOCK = /^разблокировка экрана/i;

/**
 * Сеансы — только из строк журнала, без догадок: «вход» открывает полосу, «выход» той же учётной
 * записи на том же терминале закрывает; блокировка и разблокировка экрана — штриховка внутри.
 */
export function sessions(rows: readonly LogRow[], all: readonly string[]): Session[] {
  const out: Session[] = [];
  const open = new Map<string, Session>();
  for (const r of [...rows].sort((a, b) => (a.at ?? 0) - (b.at ?? 0) || a.n - b.n)) {
    if (r.at === null) continue;
    const lane = lanesOf(r, all)[0];
    if (!lane || lane === NO_PLACE) continue;
    const key = `${lane}|${r.account}`;
    const cur = open.get(key);
    if (IS_IN.test(r.event)) {
      const s: Session = { lane, account: r.account, from: r.at, to: null, locks: [] };
      out.push(s);
      open.set(key, s);
    } else if (IS_OUT.test(r.event)) {
      if (cur) cur.to = r.at;
      open.delete(key);
    } else if (cur && IS_UNLOCK.test(r.event)) {
      const l = cur.locks[cur.locks.length - 1];
      if (l && l.to === null) l.to = r.at;
    } else if (cur && IS_LOCK.test(r.event)) cur.locks.push({ from: r.at, to: null });
  }
  return out;
}

/** Границы обзора — целые часы, в которые укладываются все строки журнала. */
export function dayRange(rows: readonly LogRow[]): { from: number; to: number } {
  const times = rows.flatMap((r) => (r.at === null ? [] : [r.at, r.to ?? r.at]));
  if (!times.length) return { from: 0, to: 24 * 3600 };
  const from = Math.floor(Math.min(...times) / 3600) * 3600;
  const to = Math.min(24 * 3600, (Math.floor(Math.max(...times) / 3600) + 1) * 3600);
  return { from, to };
}

export interface View {
  from: number;
  to: number;
}

/** Видимая часть по умолчанию (образец): 06:30–09:30, в границах обзора. */
export function defaultView(range: View): View {
  const from = Math.max(range.from, 6.5 * 3600);
  const to = Math.min(range.to, 9.5 * 3600);
  return to - from >= MIN_SPAN ? { from, to } : range;
}

/** Мельче не приближается: 10 минут на всю ширину. */
export const MIN_SPAN = 600;

const clampView = (v: View, range: View): View => {
  const len = Math.min(range.to - range.from, Math.max(MIN_SPAN, v.to - v.from));
  const from = Math.min(range.to - len, Math.max(range.from, v.from));
  return { from, to: from + len };
};

/** Колесо: масштаб вокруг места под указателем (`at` — 0…1 по ширине). */
export function zoomView(v: View, range: View, factor: number, at: number): View {
  const len = v.to - v.from;
  const next = Math.min(range.to - range.from, Math.max(MIN_SPAN, len * factor));
  const pivot = v.from + len * at;
  return clampView({ from: pivot - next * at, to: pivot + next * (1 - at) }, range);
}

/** ⇧+колесо: сдвиг на долю видимой части. */
export function panView(v: View, range: View, part: number): View {
  const d = (v.to - v.from) * part;
  return clampView({ from: v.from + d, to: v.to + d }, range);
}

/** Видимая часть — вокруг времени (щелчок по обзору, переход к соседней метке). */
export function centreView(v: View, range: View, at: number): View {
  const len = v.to - v.from;
  return clampView({ from: at - len / 2, to: at + len / 2 }, range);
}

/** Время видно? Нет — видимая часть сдвигается так, чтобы оно было в ней. */
export function revealView(v: View, range: View, at: number): View {
  return at >= v.from && at <= v.to ? v : centreView(v, range, at);
}

/** Шаг делений по ширине видимой части. */
export function tickStep(len: number): number {
  const steps = [300, 600, 900, 1800, 3600, 7200, 14400];
  return steps.find((s) => len / s <= 8) ?? 14400;
}

export function ticks(v: View): number[] {
  const step = tickStep(v.to - v.from);
  const out: number[] = [];
  for (let t = Math.ceil(v.from / step) * step; t <= v.to; t += step) out.push(t);
  return out;
}
