import type { PcTab } from '@bunker/shared';
import { type ReactNode, useEffect, useMemo, useRef, useState } from 'react';
import Markdown from 'react-markdown';
import remarkBreaks from 'remark-breaks';
import remarkGfm from 'remark-gfm';
import { postAction } from '../api.ts';
import { OFFLINE } from '../lock.ts';
import { NO_LINKS, remarkSites } from '../paperLinks.tsx';
import { type Clip, splitSound, subtitleAt, timeOf } from '../pc/clips.ts';
import {
  addBlank,
  closeTab,
  follow,
  fromSaved,
  goBack,
  goFwd,
  openAddress,
  settle,
  type Tab,
  type Tabs,
  toSaved,
} from '../pc/tabs.ts';
import {
  ContextMenu,
  dateNum,
  ExplorerFrame,
  Hint,
  Hints,
  type MenuAt,
  MouseGlyph,
  menuPoint,
  PlayerBar,
  type Sort,
  SortTh,
  sortRows,
  usePlayback,
} from '../pc/widgets.tsx';
import { domainOf, goToSite } from '../site.ts';
import { CaseSite } from '../sites/CaseSite.tsx';
import { useGame } from '../store.ts';
import { findFile, type LapFile, type Laptop } from './files.ts';
import { PIX, pixelIconUrl, pixelSize } from './pixelIcons.ts';

/**
 * Программы ноутбука (4c-1; вид — ART-102, ART-103, прогон, этап 11): проводник с деревом папок,
 * блокнот, документ, таблица, проигрыватель, браузер со вкладками, принтер, свойства. Меню «Файл /
 * Правка / …» нет: всё видимое работает (ART-94). Всё — внутри ноутбука (LW-A); текст выделяется для
 * запроса: у содержимого — материал дела (data-material).
 */

const md = (text: string) => (
  <Markdown remarkPlugins={[remarkGfm, remarkBreaks, remarkSites]} components={NO_LINKS}>
    {text}
  </Markdown>
);

/**
 * Значок файла или папки. Пиксельный (ART-93): сетка 16 × 14 точек, на экране — целое число раз (32 px
 * на рабочем столе, 16 px в списках), без сглаживания; у типа без пиксельного значка — прежний рисованный.
 */
export function FileIcon({ type, size = 32 }: { type: string; size?: number }) {
  const pix = pixelIconUrl(type);
  if (pix) {
    const w = pixelSize(size);
    return (
      <span
        className="lap-ico lap-ico-pix"
        style={{ width: w, height: (w * PIX.h) / PIX.w, backgroundImage: pix }}
        data-icon={type}
        aria-hidden
      />
    );
  }
  return (
    <span className={`lap-ico lap-ico-${type}`} style={{ width: size, height: size }} aria-hidden />
  );
}

const TYPE_NAME: Record<string, string> = {
  folder: 'Папка с файлами',
  txt: 'Текстовый документ',
  doc: 'Документ',
  xls: 'Таблица',
  wav: 'Звук (WAV)',
  htm: 'Веб-страница',
};

/** Корень диска ноутбука в адресах: «C:\Рабочий стол\Тревога». */
const ROOT = 'C:\\Рабочий стол';
/** Папка файла — адресом: «C:\Рабочий стол\Тревога»; файл корзины — «Корзина». */
export const folderAddress = (path: string) => {
  const dir = path.split('/').slice(0, -1);
  if (dir[0] === 'Корзина') return 'Корзина';
  return [ROOT, ...dir].join('\\');
};
/** Сохранённая страница — адресом в браузере: «C:\Рабочий стол\Сохранённое\….htm». */
export const fileAddress = (path: string) => [ROOT, ...path.split('/')].join('\\');
export const pathOfAddress = (address: string) => {
  const a = address.trim();
  if (a.toLowerCase().startsWith(`${ROOT.toLowerCase()}\\`))
    return a
      .slice(ROOT.length + 1)
      .split('\\')
      .join('/');
  // Окна из прежних сохранений: «file:///Сохранённое/…».
  return a.startsWith('file:///') ? a.slice('file:///'.length) : null;
};

const secs = (d = '0:00') => {
  const [m, s] = d.split(':').map(Number);
  return (m ?? 0) * 60 + (s ?? 0);
};

// ── Проводник ────────────────────────────────────────────────────────────────

export const TRASH = 'Корзина';
export const DESK = 'Рабочий стол';

export interface ExplorerProps {
  lap: Laptop;
  /** Путь папки: '' — рабочий стол, «Корзина», «Тревога», «Отчёты»… */
  path: string;
  go: (path: string) => void;
  open: (f: LapFile) => void;
  props: (f: LapFile) => void;
}

type Col = 'name' | 'type' | 'dur' | 'mod' | 'open' | 'origin' | 'del';
const COL_NAME: Record<Col, string> = {
  name: 'Имя',
  type: 'Тип',
  dur: 'Длительность',
  mod: 'Изменён',
  open: 'Открыт',
  origin: 'Исходное расположение',
  del: 'Удалён',
};
const COL_W: Partial<Record<Col, string>> = { name: '46%', dur: '20%' };
/** Корзина: четыре колонки, «Исходное расположение» — в одну строку. */
const TRASH_W: Partial<Record<Col, string>> = { name: '38%', origin: '28%', mod: '17%' };

const cell = (f: LapFile, c: Col): string =>
  c === 'name'
    ? f.name
    : c === 'type'
      ? (TYPE_NAME[f.type] ?? '')
      : c === 'dur'
        ? (f.duration ?? '')
        : c === 'mod'
          ? (f.modified ?? '')
          : c === 'open'
            ? (f.opened ?? '')
            : c === 'origin'
              ? (f.origin ?? '')
              : (f.deleted ?? '');
const sortKey = (f: LapFile, c: Col | ''): string | number =>
  c === ''
    ? 0
    : c === 'dur'
      ? secs(f.duration)
      : c === 'mod' || c === 'open' || c === 'del'
        ? dateNum(cell(f, c))
        : cell(f, c);

/**
 * Проводник ноутбука (ART-103, блок E; образец — `S31_LAP.png`): слева дерево — «Рабочий стол» с
 * папками и «Корзина»; сверху «◀», «▲» и путь «крошками»; справа таблица, щелчок по заголовку
 * сортирует. Колонки — по папке: у записей «Тревоги» — длительность, у «Личных дел» — последнее
 * открытие (L565), у корзины — откуда и когда удалено. Правый щелчок — «Открыть»; «Свойства» — только
 * у медиафайлов (A-251).
 */
export function Explorer({ lap, path, go, open, props }: ExplorerProps) {
  const [sel, setSel] = useState<string | null>(null);
  const [menu, setMenu] = useState<{ f: LapFile; at: MenuAt } | null>(null);
  const [sort, setSort] = useState<Sort<Col | ''>>({ key: '', dir: 1 });
  const host = useRef<HTMLDivElement>(null);
  // История папок окна: «◀» — туда, где были. Папку меняют и снаружи (значок на рабочем столе).
  const [back, setBack] = useState<string[]>([]);
  const last = useRef(path);
  const viaBack = useRef(false);
  useEffect(() => {
    if (last.current === path) return;
    const prev = last.current;
    last.current = path;
    if (viaBack.current) viaBack.current = false;
    else setBack((b) => [...b, prev].slice(-30));
    setSel(null);
    setMenu(null);
    setSort({ key: '', dir: 1 });
  }, [path]);

  const trash = path === TRASH;
  const folder = trash ? null : path ? lap.desktop.find((f) => f.path === path) : null;
  const list: LapFile[] = trash ? lap.trash : path ? (folder?.children ?? []) : lap.desktop;
  const media = list.length > 0 && list.every((f) => f.type === 'wav');
  const cols: Col[] = trash
    ? ['name', 'origin', 'mod', 'del']
    : media
      ? ['name', 'dur', 'mod']
      : list.some((f) => f.opened)
        ? ['name', 'open']
        : ['name', 'type', 'mod'];
  const rows = sortRows(list, sort, sortKey);
  const openHere = (f: LapFile) => (f.type === 'folder' ? go(f.path) : open(f));

  return (
    <div className="lap-explorer" data-testid="lap-explorer" data-path={path} ref={host}>
      <ExplorerFrame
        onBack={
          back.length
            ? () => {
                const prev = back[back.length - 1];
                if (prev === undefined) return;
                viaBack.current = true;
                setBack((b) => b.slice(0, -1));
                go(prev);
              }
            : undefined
        }
        onUp={path ? () => go('') : undefined}
        crumbs={
          trash
            ? [{ name: TRASH }]
            : path
              ? [{ name: DESK, go: () => go('') }, { name: path }]
              : [{ name: DESK }]
        }
        tree={[
          {
            key: DESK,
            name: DESK,
            icon: <FileIcon type="folder" size={16} />,
            depth: 0,
            on: path === '',
            go: () => go(''),
          },
          ...lap.desktop
            .filter((f) => f.type === 'folder')
            .map((f) => ({
              key: f.path,
              name: f.name,
              icon: <FileIcon type="folder" size={16} />,
              depth: 1 as const,
              on: path === f.path,
              go: () => go(f.path),
            })),
          {
            key: TRASH,
            name: TRASH,
            icon: <FileIcon type="trash" size={16} />,
            depth: 0,
            on: trash,
            go: () => go(TRASH),
          },
        ]}
        status={
          <>
            <span data-testid="lap-count">Объектов: {list.length}</span>
            <Hints>
              <Hint>
                <MouseGlyph on="left" />
                <MouseGlyph on="left" /> открыть
              </Hint>
              {media && (
                <Hint>
                  <MouseGlyph on="right" /> свойства
                </Hint>
              )}
            </Hints>
          </>
        }
      >
        <table className="os-table" data-testid="lap-files">
          <thead>
            <tr>
              {cols.map((c) => (
                <SortTh
                  key={c}
                  k={c}
                  sort={sort}
                  onSort={setSort}
                  width={(trash ? TRASH_W : COL_W)[c]}
                >
                  {COL_NAME[c]}
                </SortTh>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((f) => (
              <tr
                key={f.path}
                tabIndex={0}
                data-sel={sel === f.path || undefined}
                data-testid={`lap-file-${f.name}`}
                onClick={() => setSel(f.path)}
                onDoubleClick={() => openHere(f)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') openHere(f);
                }}
                onContextMenu={(e) => {
                  e.preventDefault();
                  setSel(f.path);
                  setMenu({ f, at: menuPoint(e, host.current) });
                }}
              >
                {cols.map((c) => (
                  <td key={c} className={sort.key === c ? 'os-td-on' : undefined}>
                    {c === 'name' && <FileIcon type={f.type} size={16} />}
                    {cell(f, c)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </ExplorerFrame>
      {menu && (
        <ContextMenu
          at={menu.at}
          onClose={() => setMenu(null)}
          items={[
            { label: 'Открыть', testid: 'lap-menu-open', run: () => openHere(menu.f) },
            // Свойства — только у медиафайлов (A-251).
            ...(menu.f.type === 'wav'
              ? [{ label: 'Свойства', testid: 'lap-props', run: () => props(menu.f) }]
              : []),
          ]}
        />
      )}
    </div>
  );
}

// ── Файлы ─────────────────────────────────────────────────────────────────────

/** Блокнот (образец — `S29_W2.png`): текст и строка «Изменён …» внизу. */
export function Notepad({ f }: { f: LapFile }) {
  return (
    <div className="lap-notepad">
      <pre className="lap-text" data-material={f.material} data-testid="lap-notepad">
        {f.body}
      </pre>
      {f.modified && (
        <div className="lap-status" data-testid="lap-notepad-status">
          Изменён {f.modified}
        </div>
      )}
    </div>
  );
}

/** Начало своей строки: заголовок, строка таблицы, пункт списка или номер пункта («2.3.»). */
const OWN_LINE = /^(#|\||>|[-*•–—]\s|\d+[.)])/;
/** Строка текста пакета, дошедшая до края (перенос набора, а не конец абзаца). */
const FULL_LINE = 64;

/**
 * Текст документа в пакете набран строками до ≈88 знаков: перенос посреди фразы — не абзац. На листе
 * такие строки идут подряд, а лист переносит их сам по своей ширине (иначе фраза рвётся дважды:
 * «…компанией. Программа / пребывания длится…»). Пункт, заголовок, строка таблицы и строка после
 * короткой — с новой строки, как в пакете.
 */
export function unwrap(body: string): string {
  const out: string[] = [];
  let full = false;
  for (const line of body.split('\n')) {
    const text = line.trim();
    const own = !text || OWN_LINE.test(text);
    if (full && !own && out.length) out[out.length - 1] += ` ${text}`;
    else out.push(line);
    full = !!text && !/^(#|\|)/.test(text) && line.length >= FULL_LINE;
  }
  return out.join('\n');
}

export function DocView({ f }: { f: LapFile }) {
  return (
    <div className="lap-docview">
      <div className="lap-doc-scroll">
        <div className="lap-page" data-material={f.material} data-testid="lap-doc">
          {md(unwrap(f.body))}
        </div>
      </div>
    </div>
  );
}

const cellsOf = (line: string) =>
  line
    .split('|')
    .slice(1, -1)
    .map((c) => c.trim());

/** Абзацы и таблицы текста по порядку. */
function blocks(body: string): ({ text: string } | { rows: string[][] })[] {
  const out: ({ text: string } | { rows: string[][] })[] = [];
  let para: string[] = [];
  let rows: string[][] | null = null;
  const flush = () => {
    if (para.length)
      out.push({
        text: para
          .join(' ')
          .replace(/^#+\s*/, '')
          .replace(/\*\*/g, ''),
      });
    para = [];
  };
  for (const raw of body.split('\n')) {
    const l = raw.trim();
    if (l.startsWith('|')) {
      flush();
      if (!rows) {
        rows = [];
        out.push({ rows });
      }
      if (!/^\|[\s:|-]+\|$/.test(l)) rows.push(cellsOf(l));
      continue;
    }
    rows = null;
    if (l) para.push(l);
    else flush();
  }
  flush();
  return out;
}

export interface Sheet {
  name: string;
  /** Строки листа: одна ячейка — текст строкой поверх столбцов. */
  rows: string[][];
}

/**
 * Листы таблицы из текста пакета (без новых данных). Отчёт о расходах (L560): таблица — лист
 * «Наличные», второй лист «Перевод» описан одной фразой — она и стоит на нём строкой; «Составил:
 * А. Коул» — в строке состояния. У прочих таблиц (корзина) — один лист с текстом описания.
 */
export function sheetsOf(body: string): { sheets: Sheet[]; foot: string } {
  const parts = blocks(body);
  const foot = /«(Составил:[^»]+)»/.exec(body)?.[1] ?? '';
  const first = /лист «([^»]+)»/.exec(body)?.[1];
  const table = parts.find((p): p is { rows: string[][] } => 'rows' in p);
  if (!first || !table) {
    const rows = parts.flatMap((p) => ('rows' in p ? p.rows : [[p.text]]));
    return { sheets: [{ name: '', rows }], foot };
  }
  const sheets: Sheet[] = [{ name: first, rows: table.rows }];
  for (const p of parts) {
    if (!('text' in p)) continue;
    const m = /^Второй лист таблицы — «([^»]+)»:\s*(.+)$/.exec(p.text);
    if (m) sheets.push({ name: m[1] ?? '', rows: [[(m[2] ?? '').replace(/\.$/, '')]] });
  }
  return { sheets, foot };
}

/**
 * Таблица (образец — `S31_SHEET.png`): буквы столбцов и номера строк, листы вкладками внизу,
 * «Составил: …» — в строке состояния.
 */
export function SheetView({ f }: { f: LapFile }) {
  const { sheets, foot } = useMemo(() => sheetsOf(f.body), [f.body]);
  const [at, setAt] = useState(0);
  const sheet = sheets[at] ?? sheets[0];
  const rows = sheet?.rows ?? [];
  const cols = Math.max(5, ...rows.map((r) => r.length));
  const letter = (k: number) => String.fromCharCode(65 + k);
  const head = rows.length > 1 && rows.every((r) => r.length > 1);
  return (
    <div className="lap-sheetview">
      <div className="lap-sheet-scroll">
        <table className="lap-grid" data-material={f.material} data-testid="lap-sheet">
          <thead>
            <tr>
              <th />
              {Array.from({ length: cols }, (_, k) => (
                <th key={letter(k)}>{letter(k)}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: строки таблицы — по порядку, не меняются
              <tr key={i} className={head && i === 0 ? 'lap-grid-head' : undefined}>
                <th>{i + 1}</th>
                {r.length === 1 ? (
                  // Текст строкой поверх ячеек, как в таблицах того времени.
                  <td colSpan={cols} className="lap-cell-wide">
                    {r[0]}
                  </td>
                ) : (
                  Array.from({ length: cols }, (_, k) => (
                    <td
                      // biome-ignore lint/suspicious/noArrayIndexKey: столбцы — по порядку
                      key={k}
                      className={/^\$?\d[\d\s]*$/.test(r[k] ?? '') ? 'lap-cell-num' : undefined}
                    >
                      {r[k] ?? ''}
                    </td>
                  ))
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {sheets.length > 1 && (
        <div className="lap-sheettabs" role="tablist">
          {sheets.map((s, k) => (
            <button
              key={s.name}
              type="button"
              role="tab"
              aria-selected={k === at}
              className={k === at ? 'lap-sheettab lap-sheettab-on' : 'lap-sheettab'}
              data-testid={`lap-sheettab-${s.name}`}
              onClick={() => setAt(k)}
            >
              {s.name}
            </button>
          ))}
        </div>
      )}
      {foot && (
        <div className="lap-status" data-material={f.material} data-testid="lap-sheet-foot">
          {foot}
        </div>
      )}
    </div>
  );
}

/** Запись «Тревоги» — как запись проигрывателя: то, что звучит, идёт субтитром по ходу записи. */
export const soundClip = (f: LapFile): Clip => ({
  material: f.material,
  key: f.path,
  n: 1,
  name: f.name,
  dur: secs(f.duration),
  cues: [{ start: 0, end: secs(f.duration), frame: '', ...splitSound(f.body) }],
});

/**
 * Проигрыватель записи (ART-103 п. 1; образец — `S29_W1.png`): как на компьютере следователя — шкала во
 * всю ширину и время, «в начало · стоп · пуск / пауза», громкость; вместо кадра — значок записи. Звука
 * в сборке пока нет (K8): то, что звучит, идёт субтитром всегда.
 */
export function Player({
  f,
  words,
  autoplay,
}: {
  f: LapFile;
  words?: string;
  /** Открыта двойным щелчком — идёт сразу. */
  autoplay?: boolean;
}) {
  const clip = useMemo(() => soundClip(f), [f]);
  const p = usePlayback(clip.dur);
  // Открыто из поиска или по выписке — на том месте, где стоят найденные слова.
  // biome-ignore lint/correctness/useExhaustiveDependencies: только при открытии файла
  useEffect(() => {
    const at = words ? timeOf(clip, words) : null;
    if (at) p.seek(at);
    if (autoplay) p.play();
  }, [clip.key]);
  const sub = subtitleAt(clip, p.t);
  return (
    <div className="lap-player" data-testid="lap-player">
      {/* biome-ignore lint/a11y/noStaticElementInteractions: щелчок по полю записи — пуск и пауза, как в проигрывателях */}
      {/* biome-ignore lint/a11y/useKeyWithClickEvents: с клавиатуры — кнопка «Пуск / пауза» ниже */}
      <div
        className="lap-player-screen"
        data-playing={p.playing}
        onClick={(e) => {
          if (window.getSelection()?.toString()) return;
          if ((e.target as Element).closest('[data-material]')) return;
          p.toggle();
        }}
      >
        <span className="lap-player-ico">
          <FileIcon type="wav" size={64} />
        </span>
        {sub && (
          <div className="pc-video-sub" data-material={f.material} data-testid="lap-sub">
            {sub.note && <i>[{sub.note}]</i>}
            {sub.line && <span>{sub.line}</span>}
          </div>
        )}
      </div>
      <PlayerBar p={p} />
    </div>
  );
}

/** Свойства файла (только медиа, A-251; образец — `S31_LAP.png`): данные таблиц канона и «ОК». */
export function Properties({ f, onClose }: { f: LapFile; onClose: () => void }) {
  const rows: [string, string | undefined][] = [
    ['Тип', TYPE_NAME[f.type]],
    ['Расположение', folderAddress(f.path)],
    ['Длительность', f.duration],
    ['Создан', f.created],
    ['Изменён', f.modified],
  ];
  return (
    <div className="lap-props pc-props" data-testid="lap-properties">
      <div className="lap-props-head">
        <FileIcon type={f.type} size={32} /> <b>{f.name}</b>
      </div>
      <dl data-material={f.material}>
        {rows.map(([k, v]) =>
          v ? (
            <div key={k} className="pc-props-pair">
              <dt>{k}</dt>
              <dd>{v}</dd>
            </div>
          ) : null,
        )}
      </dl>
      <div className="pc-props-foot">
        <button type="button" data-testid="lap-props-ok" onClick={onClose}>
          ОК
        </button>
      </div>
    </div>
  );
}

/** Таблица Markdown: заголовки и строки. */
function tableOf(text: string): { head: string[]; rows: string[][] } | null {
  const lines = text
    .split('\n')
    .map((l) => l.trim())
    .filter((l) => l.startsWith('|') && !/^\|[\s:|-]+\|$/.test(l));
  const [head, ...rows] = lines.map(cellsOf);
  return head ? { head, rows } : null;
}
const cellKey = (s: string): string | number =>
  dateNum(s) || (/^\d+$/.test(s) ? Number(s) : s.replace(/^[«"]/, ''));

/** Принтер кабинета руководителя — журнал печати (L562) таблицей с сортировкой. */
export function Printer({ lap }: { lap: Laptop }) {
  const table = useMemo(() => tableOf(lap.printLog), [lap.printLog]);
  const [sort, setSort] = useState<Sort<string>>({ key: '', dir: 1 });
  if (!table)
    return (
      <div className="lap-printer" data-material="L562" data-testid="lap-printer">
        <div className="lap-doc-scroll lap-printlog">{md(lap.printLog)}</div>
      </div>
    );
  const at = table.head.indexOf(sort.key);
  const rows = sortRows(table.rows, sort, (r) => (at < 0 ? 0 : cellKey(r[at] ?? '')));
  return (
    <div className="lap-printer" data-testid="lap-printer">
      <div className="lap-printlog">
        <table className="os-table" data-material="L562">
          <thead>
            <tr>
              {table.head.map((h) => (
                <SortTh key={h} k={h} sort={sort} onSort={setSort}>
                  {h}
                </SortTh>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.join('|')}>
                {r.map((c, k) => (
                  // biome-ignore lint/suspicious/noArrayIndexKey: столбцы — по порядку
                  <td key={k} className={table.head[k] === sort.key ? 'os-td-on' : undefined}>
                    {c}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="lap-status">Заданий: {table.rows.length}</div>
    </div>
  );
}

// ── Браузер ───────────────────────────────────────────────────────────────────

const CHRONICLE = 'blackwood-chronicle.com';
/** Закладка — короткой подписью: название до двоеточия (слова пакета, L560). */
const favLabel = (title: string) => title.split(':')[0]?.trim() ?? title;

/**
 * Браузер ноутбука (ART-103 п. 5; образец — `S31_BR.png`): вкладки как на компьютере следователя
 * (ART-98) — название страницы и «×», «＋» — пустая вкладка; назад и вперёд — у каждой вкладки свои.
 * «Закладки» — четыре закладки Адама (L560) короткими подписями. Сайт дела открывается здесь же
 * (A-288 п. 9) — та же страница, что на компьютере следователя; входов Адама браузер не хранит
 * (A-219). Архив газеты (17) и сохранённая страница (L564) — здесь, без сети. Вкладки сохраняются
 * вместе с окнами (`state.laptop`).
 */
export function Browser({
  lap,
  saved,
  at,
  want,
  onSave,
  onTitle,
}: {
  lap: Laptop;
  saved?: readonly PcTab[];
  at?: number;
  /** Открыть адрес (файл страницы из проводника): `n` — номер просьбы. */
  want?: { address: string; n: number } | null;
  onSave?: (s: { tabs: PcTab[]; tab: number }) => void;
  onTitle?: (title: string) => void;
}) {
  const [s, setS] = useState<Tabs>(() => fromSaved(saved, at, ''));
  /** Вкладки из сохранения: страница показывается, движок заново не спрашивают (RV-65). */
  const restored = useRef<Map<number, string> | null>(null);
  if (!restored.current)
    restored.current = new Map(saved?.length ? s.tabs.map((t) => [t.id, t.url]) : []);
  const [titles, setTitles] = useState<Record<number, string>>({});
  const cur = s.tabs[s.at];
  const [typed, setTyped] = useState(cur?.url ?? '');
  // biome-ignore lint/correctness/useExhaustiveDependencies: адресная строка — по вкладке и её адресу
  useEffect(() => {
    setTyped(cur?.url ?? '');
  }, [cur?.id, cur?.url]);

  const save = useRef(onSave);
  save.current = onSave;
  useEffect(() => {
    save.current?.(toSaved(s));
  }, [s]);

  const open = (address: string) => setS((prev) => openAddress(prev, address));
  // biome-ignore lint/correctness/useExhaustiveDependencies: только на новую просьбу
  useEffect(() => {
    if (want) open(want.address);
  }, [want?.n]);

  const fileOf = (url: string) => {
    const path = pathOfAddress(url);
    return path ? findFile(lap, path) : null;
  };
  const title = (t: Tab) => {
    if (!t.url) return 'Новая вкладка';
    const f = fileOf(t.url);
    if (f) return f.title ?? f.name;
    // Страница из закладок — её короткой подписью (образец S31_BR: вкладка «VAULTLINE»).
    const fav = lap.bookmarks.find((b) => domainOf(b.url) === domainOf(t.url));
    return fav ? favLabel(fav.title) : (titles[t.id] ?? domainOf(t.url));
  };
  const curTitle = cur?.url ? title(cur) : '';
  const say = useRef(onTitle);
  say.current = onTitle;
  useEffect(() => {
    say.current?.(curTitle);
  }, [curTitle]);

  return (
    <div className="lap-browser pc-browser" data-testid="lap-browser">
      <div className="pc-tabs" role="tablist">
        {s.tabs.map((t, k) => (
          <div
            key={t.id}
            className={k === s.at ? 'pc-tab pc-tab-on' : 'pc-tab'}
            data-testid={`lap-tab-${k + 1}`}
            data-on={k === s.at || undefined}
          >
            <button
              type="button"
              role="tab"
              aria-selected={k === s.at}
              className="pc-tab-name"
              title={title(t)}
              onClick={() => setS((p) => ({ ...p, at: k }))}
            >
              {title(t)}
            </button>
            <button
              type="button"
              className="pc-tab-x"
              aria-label={`Закрыть вкладку «${title(t)}»`}
              data-testid={`lap-tab-close-${k + 1}`}
              onClick={() => setS((p) => closeTab(p, k))}
            >
              ×
            </button>
          </div>
        ))}
        <button
          type="button"
          className="pc-tab-add"
          aria-label="Новая вкладка"
          title="Новая вкладка"
          data-testid="lap-tab-add"
          onClick={() => setS(addBlank)}
        >
          ＋
        </button>
      </div>
      <form
        className="lap-toolbar lap-navbar"
        onSubmit={(e) => {
          e.preventDefault();
          if (typed.trim()) open(typed.trim());
        }}
      >
        <button
          type="button"
          className="lap-round"
          aria-label="Назад"
          data-testid="lap-web-back"
          disabled={!cur?.back.length}
          onClick={() => setS(goBack)}
        >
          ◀
        </button>
        <button
          type="button"
          className="lap-round"
          aria-label="Вперёд"
          data-testid="lap-web-forward"
          disabled={!cur?.fwd.length}
          onClick={() => setS(goFwd)}
        >
          ▶
        </button>
        <input
          className="lap-url"
          data-testid="lap-url"
          // Не длиннее, чем примет сохранение окна (RV-36).
          maxLength={300}
          value={typed}
          aria-label="Адрес"
          // Пустая вкладка «＋» — сразу печатать адрес.
          key={cur?.id}
          onChange={(e) => setTyped(e.target.value)}
        />
        <button type="submit">Перейти</button>
      </form>
      <div className="lap-favbar">
        <span className="lap-label">Закладки:</span>
        {lap.bookmarks.map((b) => (
          <button
            key={b.url}
            type="button"
            className={cur?.url === b.url ? 'lap-fav-on' : undefined}
            data-testid={`lap-fav-${b.url.split('/')[0]}`}
            title={`${b.title} — ${b.url}`}
            onClick={() => open(b.url)}
          >
            ☆ {favLabel(b.title)}
          </button>
        ))}
      </div>
      {s.tabs.map((t, k) => (
        <TabPage
          key={t.id}
          tab={t}
          on={k === s.at}
          file={fileOf(t.url)}
          restored={restored.current?.get(t.id) === t.url}
          onFollow={(address) => setS((p) => (p.tabs[p.at]?.id === t.id ? follow(p, address) : p))}
          onSettle={(address) => setS((p) => settle(p, t.id, address))}
          onTitle={(name) => setTitles((m) => (m[t.id] === name ? m : { ...m, [t.id]: name }))}
        />
      ))}
    </div>
  );
}

type Page =
  | { kind: 'blank' }
  | { kind: 'text'; body: string; material: string | null }
  | { kind: 'site'; address: string };

/** Страница вкладки: живёт, пока вкладка открыта. */
function TabPage({
  tab,
  on,
  file,
  restored,
  onFollow,
  onSettle,
  onTitle,
}: {
  tab: Tab;
  on: boolean;
  /** Сохранённая страница с диска ноутбука. */
  file: LapFile | null;
  /** Вкладка из сохранения: показать уже открытое, движок не спрашивать. */
  restored: boolean;
  onFollow: (address: string) => void;
  onSettle: (address: string) => void;
  onTitle: (name: string) => void;
}) {
  const [page, setPage] = useState<Page>({ kind: 'blank' });
  const loaded = useRef<string | null>(null);
  const req = useRef(0);

  // biome-ignore lint/correctness/useExhaustiveDependencies: страница — по адресу вкладки
  useEffect(() => {
    const address = tab.url;
    if (loaded.current === address) return;
    loaded.current = address;
    const id = ++req.current;
    if (!address) {
      setPage({ kind: 'blank' });
      return;
    }
    if (file) {
      setPage({ kind: 'text', body: file.body, material: file.material });
      return;
    }
    const host = domainOf(address);
    /** Страница газеты из дела: сайт по названию или архив номеров (закладка, файл 17). */
    const chronicle = (first?: { id: string; body: string }) => {
      const mats = useGame.getState().materials;
      const m =
        first ?? mats.find((x) => x.title.includes(host)) ?? mats.find((x) => x.id === '17');
      return m ? { kind: 'text' as const, body: m.body, material: m.id } : null;
    };
    if (restored) {
      setPage(host === CHRONICLE ? (chronicle() ?? { kind: 'blank' }) : { kind: 'site', address });
      return;
    }
    setPage({ kind: 'text', body: 'Загрузка…', material: null });
    if (host !== CHRONICLE) {
      void goToSite(address).then((r) => {
        if (req.current !== id) return;
        if ('address' in r) {
          loaded.current = r.address;
          if (r.address !== address) onSettle(r.address);
          setPage({ kind: 'site', address: r.address });
        } else {
          onTitle(host);
          setPage({ kind: 'text', body: r.reply, material: null });
        }
      });
      return;
    }
    void postAction('АДРЕС', 'браузер', address)
      .catch(() => null)
      .then((r) => {
        if (r?.released.length) useGame.getState().addFound(r.released, '47', []);
        if (req.current !== id) return;
        setPage(
          chronicle(r?.released[0]) ?? {
            kind: 'text',
            body: !r
              ? `${OFFLINE}.`
              : r.reply && !r.quiet
                ? r.reply
                : 'Не удаётся открыть страницу.',
            material: null,
          },
        );
      });
  }, [tab.url]);

  let body: ReactNode;
  if (page.kind === 'site')
    body = <CaseSite address={page.address} onGo={onFollow} onTitle={onTitle} />;
  else if (page.kind === 'text') body = md(page.body);
  else body = <p className="lap-blank">Пустая страница</p>;
  return (
    <div
      className="lap-web"
      hidden={!on}
      data-material={page.kind === 'text' ? (page.material ?? undefined) : undefined}
      data-testid={on ? 'lap-web' : undefined}
    >
      {body}
    </div>
  );
}
