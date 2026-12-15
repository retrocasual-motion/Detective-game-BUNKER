import { markLooked } from '@bunker/shared';
import { useRef, useState } from 'react';
import Markdown from 'react-markdown';
import remarkBreaks from 'remark-breaks';
import remarkGfm from 'remark-gfm';
import { FileIcon } from '../laptop/apps.tsx';
import { NO_LINKS, remarkSites } from '../paperLinks.tsx';
import { useGame } from '../store.ts';
import { mss } from './clips.ts';
import { type Attachment, dateKey, type Letter, senderName, unwrap } from './mail.ts';
import {
  ContextMenu,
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
} from './widgets.tsx';

/**
 * Почта специалиста (ART-97, A-290; образец — `S12_ML-A.png`): слева одна папка «Входящие», справа
 * список (От · Тема · Получено) и письмо. Кнопок «Создать / Ответить / Переслать / Печать» нет — они
 * ничего бы не делали (ART-94). Вложения — плашками: запись открывает маленький проигрыватель с
 * расшифровкой оператора этого сообщения, «расшифровка.txt» — документ окном.
 */

const md = (text: string) => (
  <Markdown remarkPlugins={[remarkGfm, remarkBreaks, remarkSites]} components={NO_LINKS}>
    {unwrap(text)}
  </Markdown>
);

type Col = 'from' | 'subject' | 'date';

export function MailApp({
  letters,
  start,
  onAttachment,
  onProps,
}: {
  letters: readonly Letter[];
  /** Письмо, открытое сразу (из поиска, по выписке). */
  start?: string | null;
  onAttachment: (letter: Letter, a: Attachment) => void;
  onProps: (letter: Letter, a: Attachment) => void;
}) {
  const looked = useGame((g) => g.state?.looked);
  const [sel, setSel] = useState<string | null>(start ?? null);
  const [sort, setSort] = useState<Sort<Col>>({ key: 'date', dir: -1 });
  const [menu, setMenu] = useState<{ a: Attachment; at: MenuAt } | null>(null);
  const host = useRef<HTMLDivElement>(null);
  const rows = sortRows(letters, sort, (l, k) =>
    k === 'date' ? dateKey(l.date) : k === 'from' ? senderName(l.from) : l.subject,
  );
  const open = letters.find((l) => l.id === sel) ?? null;
  const pick = (l: Letter) => {
    setSel(l.id);
    // Открывал — галочка в описи (OP-A); письмо больше не «новое».
    useGame.getState().updateState((st) => markLooked(st, l.id));
  };

  return (
    <div className="pc-mail" data-testid="pc-mail" ref={host}>
      <nav className="pc-mail-folders">
        <div className="pc-mail-acc">Специалист</div>
        <button
          type="button"
          className="pc-mail-folder"
          aria-pressed
          data-testid="pc-mail-inbox"
          onClick={() => setSel(null)}
        >
          Входящие
        </button>
      </nav>
      <div className="pc-mail-main">
        <div className="pc-mail-list">
          <table className="os-table">
            <thead>
              <tr>
                <th className="os-th pc-mail-clip" aria-label="Вложения" />
                <SortTh k="from" sort={sort} onSort={setSort} width="30%">
                  От
                </SortTh>
                <SortTh k="subject" sort={sort} onSort={setSort}>
                  Тема
                </SortTh>
                <SortTh k="date" sort={sort} onSort={setSort} width={150}>
                  Получено
                </SortTh>
              </tr>
            </thead>
            <tbody>
              {rows.map((l) => (
                <tr
                  key={l.id}
                  tabIndex={0}
                  className={looked?.includes(l.id) ? undefined : 'pc-mail-new'}
                  data-sel={sel === l.id || undefined}
                  data-testid={`pc-mail-row-${l.id}`}
                  onClick={() => pick(l)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') pick(l);
                  }}
                >
                  <td className="pc-mail-clip">
                    {l.attachments.length > 0 && (
                      <span className="pc-clip" title="С вложениями" aria-hidden />
                    )}
                  </td>
                  <td className={sort.key === 'from' ? 'os-td-on' : undefined}>
                    {senderName(l.from)}
                  </td>
                  <td className={sort.key === 'subject' ? 'os-td-on' : undefined}>{l.subject}</td>
                  <td className={sort.key === 'date' ? 'os-td-on' : undefined}>{l.date}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="pc-mail-read" data-testid="pc-mail-read">
          {open && (
            <article data-material={open.id} data-testid={`pc-letter-${open.id}`}>
              <dl className="pc-mail-head">
                {open.fields.map(([k, v]) => (
                  <div key={k}>
                    <dt>{k}:</dt>
                    <dd>{v}</dd>
                  </div>
                ))}
              </dl>
              {open.attachments.length > 0 && (
                <div className="pc-mail-att">
                  {open.attachments.map((a) => (
                    <button
                      key={a.n}
                      type="button"
                      data-testid={`pc-att-${a.n}`}
                      onClick={() => onAttachment(open, a)}
                      onContextMenu={(e) => {
                        e.preventDefault();
                        if (a.kind === 'audio') setMenu({ a, at: menuPoint(e, host.current) });
                      }}
                    >
                      <FileIcon type={a.kind === 'audio' ? 'audio' : 'doc'} size={16} />
                      {a.name}
                      {a.kind === 'audio' && ` · ${mss(a.dur)}`}
                    </button>
                  ))}
                </div>
              )}
              <div className="pc-mail-body">{md(open.body)}</div>
            </article>
          )}
        </div>
        {open?.attachments.some((a) => a.kind === 'audio') && (
          <Hints>
            <Hint>
              <MouseGlyph on="left" /> открыть вложение
            </Hint>
            <Hint>
              <MouseGlyph on="right" /> свойства записи
            </Hint>
          </Hints>
        )}
      </div>
      {menu && open && (
        <ContextMenu
          at={menu.at}
          onClose={() => setMenu(null)}
          items={[
            { label: 'Открыть', testid: 'pc-menu-open', run: () => onAttachment(open, menu.a) },
            { label: 'Свойства', testid: 'pc-menu-props', run: () => onProps(open, menu.a) },
          ]}
        />
      )}
    </div>
  );
}

/**
 * Маленький проигрыватель записи из письма (ART-97 п. 2): шкала и кнопки, как у видео, без громкости;
 * под шкалой — расшифровка оператора этого сообщения (она пришла вместе с записями).
 */
export function AudioPlayer({ letter, a }: { letter: Letter; a: Attachment }) {
  const p = usePlayback(a.dur);
  return (
    <div className="pc-audio" data-testid="pc-audio" data-att={a.n}>
      <div className="pc-audio-head">
        <FileIcon type="audio" size={32} />
        <span data-testid="pc-audio-name">{a.name}</span>
      </div>
      <PlayerBar p={p} volume={false} />
      <div className="pc-audio-text" data-material={letter.id} data-testid="pc-audio-text">
        <div className="pc-audio-msg">{a.head}</div>
        {md(a.text)}
      </div>
    </div>
  );
}

/** «расшифровка.txt» — документ окном. */
export function TranscriptDoc({ letter }: { letter: Letter }) {
  return (
    <div className="lap-doc-scroll">
      <div className="lap-page pc-transcript" data-material={letter.id} data-testid="pc-transcript">
        {md(letter.transcript)}
      </div>
    </div>
  );
}
