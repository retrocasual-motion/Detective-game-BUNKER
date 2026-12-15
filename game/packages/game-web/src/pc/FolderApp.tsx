import { mediaUrl } from '@bunker/shared';
import { useEffect, useRef, useState } from 'react';
import { postAction } from '../api.ts';
import { FileIcon } from '../laptop/apps.tsx';
import { OFFLINE } from '../lock.ts';
import { useGame } from '../store.ts';
import { type Clip, mss, propsRow } from './clips.ts';
import {
  ContextMenu,
  ExplorerFrame,
  Hint,
  Hints,
  type MenuAt,
  MouseGlyph,
  menuPoint,
  type Sort,
  SortTh,
  sortRows,
} from './widgets.tsx';

/**
 * «Проводник» компьютера (ART-103, образец — `S31_PC.png`): слева дерево «Рабочий стол › Материалы
 * программы, Почта» и, когда вставлен диск, «Прил. 7 · Сервер VL-31 (D:)»; сверху «◀», «▲» и путь
 * «крошками». В папке «Материалы программы» (ART-96; `S12_VW-tiles.png`, `S12_VW-table.png`) — фильм 13
 * и ролики 14 файлами: вид «Плитка | Таблица» (выбор сохраняется), в таблице щелчок по заголовку
 * сортирует. Двойной щелчок — проигрыватель; правый щелчок — «Открыть / Свойства». Колонки «Создан»
 * нет: дата создания — в «Свойствах» (действие движка, L970 и L971). «Почта» и «Сервер» в дереве
 * открывают свои окна — папок с файлами за ними нет.
 */

/** Кадр на плитке; у роликов 02–08 картинки пока нет — серая плитка «кадр». */
const TILE: Readonly<Record<string, string>> = {
  '13': 'V13_hale_still.stub',
  '14#1': 'V14_cole_meet01.stub',
};
export const FOLDER_PATH = 'C:\\Дело 09-1128\\Материалы программы';

export const DESK = 'Рабочий стол';
export const FOLDER_NAME = 'Материалы программы';
/** Где стоит проводник: на рабочем столе или в папке. */
export type FolderPlace = 'desk' | 'folder';

export type FolderView = 'tiles' | 'table';
type Col = 'name' | 'dur';
/** Строка рабочего стола в проводнике: значок компьютера. */
export interface DeskItem {
  key: string;
  name: string;
  type: string;
}

export function FolderApp({
  clips,
  view,
  onView,
  onOpen,
  onProps,
  place,
  go,
  desk,
  onItem,
}: {
  clips: readonly Clip[];
  view: FolderView;
  onView: (v: FolderView) => void;
  onOpen: (clip: Clip) => void;
  onProps: (clip: Clip) => void;
  place: FolderPlace;
  go: (place: FolderPlace) => void;
  /** Значки рабочего стола — в том же порядке. */
  desk: readonly DeskItem[];
  /** Открыть значок рабочего стола (почту, браузер, сервер). */
  onItem: (key: string) => void;
}) {
  const [sel, setSel] = useState<string | null>(clips[0]?.key ?? null);
  const [sort, setSort] = useState<Sort<Col>>({ key: 'name', dir: 1 });
  const [menu, setMenu] = useState<{ clip: Clip; at: MenuAt } | null>(null);
  const host = useRef<HTMLDivElement>(null);
  const rows = sortRows(clips, sort, (c, k) => (k === 'dur' ? c.dur : c.name));
  // История проводника: «◀» — туда, где были. Место меняют и снаружи (значок на рабочем столе).
  const [back, setBack] = useState<FolderPlace[]>([]);
  const last = useRef(place);
  const viaBack = useRef(false);
  useEffect(() => {
    if (last.current === place) return;
    const prev = last.current;
    last.current = place;
    if (viaBack.current) viaBack.current = false;
    else setBack((b) => [...b, prev].slice(-30));
    setMenu(null);
  }, [place]);
  const inFolder = place === 'folder';
  const openItem = (i: DeskItem) => (i.key === 'folder' ? go('folder') : onItem(i.key));
  const mail = desk.find((i) => i.key === 'mail');
  const server = desk.find((i) => i.key === 'terminal');

  const file = (c: Clip) => ({
    'data-testid': `pc-file-${c.key}`,
    'data-sel': sel === c.key || undefined,
    onClick: () => setSel(c.key),
    onDoubleClick: () => onOpen(c),
    onContextMenu: (e: React.MouseEvent) => {
      e.preventDefault();
      setSel(c.key);
      setMenu({ clip: c, at: menuPoint(e, host.current) });
    },
    onKeyDown: (e: React.KeyboardEvent) => {
      if (e.key === 'Enter') onOpen(c);
    },
  });

  return (
    <div
      className="pc-folder"
      data-testid="pc-folder"
      data-view={view}
      data-place={place}
      ref={host}
    >
      <ExplorerFrame
        onBack={
          back.length
            ? () => {
                const prev = back[back.length - 1];
                if (!prev) return;
                viaBack.current = true;
                setBack((b) => b.slice(0, -1));
                go(prev);
              }
            : undefined
        }
        onUp={inFolder ? () => go('desk') : undefined}
        crumbs={
          inFolder
            ? [{ name: DESK, go: () => go('desk') }, { name: FOLDER_NAME }]
            : [{ name: DESK }]
        }
        tree={[
          {
            key: 'desk',
            name: DESK,
            icon: <FileIcon type="folder" size={16} />,
            depth: 0,
            on: !inFolder,
            go: () => go('desk'),
          },
          {
            key: 'folder',
            name: FOLDER_NAME,
            icon: <FileIcon type="folder" size={16} />,
            depth: 1,
            on: inFolder,
            go: () => go('folder'),
          },
          ...(mail
            ? [
                {
                  key: 'mail',
                  name: mail.name,
                  icon: <FileIcon type="mail" size={16} />,
                  depth: 1 as const,
                  on: false,
                  go: () => onItem('mail'),
                },
              ]
            : []),
          ...(server
            ? [
                {
                  key: 'terminal',
                  name: 'Прил. 7 · Сервер VL-31 (D:)',
                  icon: <FileIcon type="server" size={16} />,
                  depth: 0 as const,
                  on: false,
                  go: () => onItem('terminal'),
                },
              ]
            : []),
        ]}
        tools={
          inFolder ? (
            <fieldset className="pc-seg" aria-label="Вид">
              <button
                type="button"
                aria-pressed={view === 'tiles'}
                data-testid="pc-view-tiles"
                onClick={() => onView('tiles')}
              >
                ▦ Плитка
              </button>
              <button
                type="button"
                aria-pressed={view === 'table'}
                data-testid="pc-view-table"
                onClick={() => onView('table')}
              >
                ☰ Таблица
              </button>
            </fieldset>
          ) : undefined
        }
        status={
          <>
            <span data-testid="pc-folder-count">
              Объектов: {inFolder ? clips.length : desk.length}
            </span>
            <Hints>
              <Hint>
                <MouseGlyph on="left" />
                <MouseGlyph on="left" /> открыть
              </Hint>
              {inFolder && (
                <Hint>
                  <MouseGlyph on="right" /> свойства
                </Hint>
              )}
            </Hints>
          </>
        }
      >
        {!inFolder ? (
          <table className="os-table" data-testid="pc-desk-list">
            <thead>
              <tr>
                <th style={{ width: '70%' }}>Имя</th>
                <th>Тип</th>
              </tr>
            </thead>
            <tbody>
              {desk.map((i) => (
                <tr
                  key={i.key}
                  tabIndex={0}
                  data-testid={`pc-desk-${i.key}`}
                  data-sel={sel === `desk:${i.key}` || undefined}
                  onClick={() => setSel(`desk:${i.key}`)}
                  onDoubleClick={() => openItem(i)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') openItem(i);
                  }}
                >
                  <td>
                    <FileIcon type={i.type} size={16} /> {i.name}
                  </td>
                  <td>{i.type === 'folder' ? 'Папка' : 'Программа'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : view === 'tiles' ? (
          <div className="pc-tiles">
            {clips.map((c) => (
              <button key={c.key} type="button" className="pc-tile" {...file(c)}>
                <Tile clip={c} />
                <span className="pc-tile-name">{c.name}</span>
                <span className="pc-tile-dur">{mss(c.dur)}</span>
              </button>
            ))}
          </div>
        ) : (
          <table className="os-table">
            <thead>
              <tr>
                <SortTh k="name" sort={sort} onSort={setSort} width="70%">
                  Имя
                </SortTh>
                <SortTh k="dur" sort={sort} onSort={setSort}>
                  Длительность
                </SortTh>
              </tr>
            </thead>
            <tbody>
              {rows.map((c) => (
                <tr key={c.key} tabIndex={0} {...file(c)}>
                  <td className={sort.key === 'name' ? 'os-td-on' : undefined}>
                    <FileIcon type="video" size={16} /> {c.name}
                  </td>
                  <td className={sort.key === 'dur' ? 'os-td-on' : undefined}>{mss(c.dur)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </ExplorerFrame>
      {menu && (
        <ContextMenu
          at={menu.at}
          onClose={() => setMenu(null)}
          items={[
            { label: 'Открыть', testid: 'pc-menu-open', run: () => onOpen(menu.clip) },
            { label: 'Свойства', testid: 'pc-menu-props', run: () => onProps(menu.clip) },
          ]}
        />
      )}
    </div>
  );
}

function Tile({ clip }: { clip: Clip }) {
  const [missing, setMissing] = useState(false);
  const name = TILE[clip.key];
  return name && !missing ? (
    <img
      className="pc-tile-frame"
      src={mediaUrl(name)}
      alt=""
      draggable={false}
      onError={() => setMissing(true)}
    />
  ) : (
    <span className="pc-tile-frame pc-tile-blank">кадр</span>
  );
}

/** Что за файл открыт в «Свойствах»: материал записи, имя файла и его номер в материале. */
export interface PropsFile {
  material: string;
  name: string;
  n: number;
  type: 'video' | 'audio';
  location: string;
}

const TYPE_NAME = { video: 'Видеофайл', audio: 'Звук (WAV)' } as const;

/**
 * Окно «Свойства» файла записи (ART-96 п. 2; A-251: свойства — только у медиафайлов). Первое открытие —
 * действие движка «свойства» над материалом (правила `prop-film`, `prop-clips`, `prop-voicemail`):
 * открывает таблицу свойств (L971, L970, L972); в окне — строка этого файла.
 */
export function PropsWindow({ file, onClose }: { file: PropsFile; onClose: () => void }) {
  const [msg, setMsg] = useState('');
  const props = useGame((g) =>
    g.materials.find(
      (m) => /^Свойства файл/.test(m.title) && m.title.includes(`(файл ${file.material})`),
    ),
  );
  const asked = useRef(false);
  useEffect(() => {
    if (props || asked.current) return;
    asked.current = true;
    void postAction('ОСМОТР', file.material, 'свойства')
      .then((r) => {
        if (r.released.length) useGame.getState().addFound(r.released, 'pc', []);
        else setMsg(r.reply);
      })
      .catch(() => {
        asked.current = false;
        setMsg(`${OFFLINE}.`);
      });
  }, [props, file.material]);
  const row = props ? propsRow(props.body, file) : null;
  return (
    <div className="lap-props pc-props" data-testid="pc-props">
      <div className="lap-props-head">
        <FileIcon type={file.type} size={32} /> {file.name}
      </div>
      <dl>
        <dt>Тип</dt>
        <dd>{TYPE_NAME[file.type]}</dd>
        <dt>Расположение</dt>
        <dd>{file.location}</dd>
      </dl>
      {row ? (
        <dl data-material={props?.id} data-testid="pc-props-row">
          {row.head.map((h, k) => (
            <div key={h} className="pc-props-pair">
              <dt>{h}</dt>
              <dd>{row.cells[k]}</dd>
            </div>
          ))}
        </dl>
      ) : (
        <p className="pc-props-wait" data-testid="pc-props-msg" role="status">
          {msg || '…'}
        </p>
      )}
      <div className="pc-props-foot">
        <button type="button" data-testid="pc-props-ok" onClick={onClose}>
          ОК
        </button>
      </div>
    </div>
  );
}
