import { mediaUrl } from '@bunker/shared';
import { useEffect, useRef, useState } from 'react';
import { postAction } from '../api.ts';
import { FileIcon } from '../laptop/apps.tsx';
import { OFFLINE } from '../lock.ts';
import { useGame } from '../store.ts';
import { type Clip, mss, propsRow } from './clips.ts';
import {
  ContextMenu,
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
 * Папка «Материалы программы» (ART-96; образцы — `S12_VW-tiles.png`, `S12_VW-table.png`, `S17_SO.png`):
 * фильм 13 и ролики 14 файлами. Путь — простой строкой; вид «Плитка | Таблица» (выбор сохраняется);
 * в таблице щелчок по заголовку сортирует. Двойной щелчок — проигрыватель; правый щелчок — «Открыть /
 * Свойства». Колонки «Создан» нет: дата создания — в «Свойствах» (действие движка, L970 и L971).
 */

/** Кадр на плитке; у роликов 02–08 картинки пока нет — серая плитка «кадр». */
const TILE: Readonly<Record<string, string>> = {
  '13': 'V13_hale_still.stub',
  '14#1': 'V14_cole_meet01.stub',
};
export const FOLDER_PATH = 'C:\\Дело 09-1128\\Материалы программы';

export type FolderView = 'tiles' | 'table';
type Col = 'name' | 'dur';

export function FolderApp({
  clips,
  view,
  onView,
  onOpen,
  onProps,
}: {
  clips: readonly Clip[];
  view: FolderView;
  onView: (v: FolderView) => void;
  onOpen: (clip: Clip) => void;
  onProps: (clip: Clip) => void;
}) {
  const [sel, setSel] = useState<string | null>(clips[0]?.key ?? null);
  const [sort, setSort] = useState<Sort<Col>>({ key: 'name', dir: 1 });
  const [menu, setMenu] = useState<{ clip: Clip; at: MenuAt } | null>(null);
  const host = useRef<HTMLDivElement>(null);
  const rows = sortRows(clips, sort, (c, k) => (k === 'dur' ? c.dur : c.name));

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
    <div className="pc-folder" data-testid="pc-folder" data-view={view} ref={host}>
      <div className="pc-folder-bar">
        <span className="pc-folder-path" data-testid="pc-folder-path">
          {FOLDER_PATH}
        </span>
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
      </div>
      <div className="pc-folder-list">
        {view === 'tiles' ? (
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
      </div>
      <div className="lap-status pc-folder-status">
        <span data-testid="pc-folder-count">Объектов: {clips.length}</span>
        <Hints>
          <Hint>
            <MouseGlyph on="left" />
            <MouseGlyph on="left" /> открыть
          </Hint>
          <Hint>
            <MouseGlyph on="right" /> свойства
          </Hint>
        </Hints>
      </div>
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
