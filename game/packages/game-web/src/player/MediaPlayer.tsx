import { useEffect, useMemo, useState } from 'react';
import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { MediaFrame } from '../media/MediaFrame.tsx';
import { NO_LINKS } from '../paperLinks.tsx';
import { FileProps } from './FileProps.tsx';
import { type Media, mmss, parseMedia, rowAt } from './media.ts';
import './player.css';

/**
 * Плеер записи (этап 4d; PL-A — там, где запись лежит). Назад · play · вперёд (автор 12.11:
 * «вперёд-назад, play»), шкала текущего файла, щелчок по шкале — перемотка. Звука в сборке пока
 * нет (K8): для файлов — расшифровка текущего файла, для таблиц по времени — строка той точки,
 * где стоит перемотка. `pen` — ручка-диктофон без дисплея: имени файла на ней не видно.
 */
/** Записи дела со свойствами файла (A-251, F3); фильм на сайте HEXON — без свойств. */
const PROPS_FILES = new Set(['13', '14', '21', '49']);

/**
 * Кадр видеозаписи (ART-117): настоящих роликов ещё нет — на месте кадра заглушка Z-B того же
 * размера (1344 × 756). Шкала и описание по месту работают как раньше: в них содержание записи (T-24).
 */
const FRAMES: Readonly<Record<string, { name: string; alt: string }>> = {
  '13': { name: 'V13_hale_still.stub', alt: 'Кадр фильма' },
  '14': { name: 'V14_cole_meet01.stub', alt: 'Кадр ролика' },
};

/** Плеер записи: что играет и кнопки. Общий для разметки и для вещи (кнопки на ручке-диктофоне). */
export interface Player {
  media: Media | null;
  file: number;
  t: number;
  playing: boolean;
  dur: number;
  count: number;
  go(k: number): void;
  back(): void;
  fwd(): void;
  toggle(): void;
  seek(t: number): void;
}

export function usePlayer(body: string): Player {
  const media = useMemo<Media | null>(() => parseMedia(body), [body]);
  const [file, setFile] = useState(0);
  const [t, setT] = useState(0);
  const [playing, setPlaying] = useState(false);
  const dur = media?.kind === 'files' ? (media.files[file]?.dur ?? 0) : (media?.dur ?? 0);
  const count = media?.kind === 'files' ? media.files.length : 1;

  useEffect(() => {
    if (!playing) return;
    const id = setInterval(() => {
      setT((x) => {
        const n = x + 0.25;
        if (n < dur) return n;
        // Конец файла — следующий файл, как на настоящем плеере; последний — стоп.
        if (media?.kind === 'files' && file + 1 < count) {
          setFile(file + 1);
          return 0;
        }
        setPlaying(false);
        return dur;
      });
    }, 250);
    return () => clearInterval(id);
  }, [playing, dur, file, count, media]);

  const go = (k: number) => {
    setFile(Math.max(0, Math.min(count - 1, k)));
    setT(0);
  };
  return {
    media,
    file,
    t,
    playing,
    dur,
    count,
    go,
    // «Назад»: в начале файла — предыдущий файл, иначе — к началу этого (как на диктофонах).
    back: () => (t > 2 || file === 0 ? setT(0) : go(file - 1)),
    fwd: () => (file + 1 < count ? go(file + 1) : setT(dur)),
    toggle: () => {
      if (!playing && t >= dur) setT(0);
      setPlaying((p) => !p);
    },
    seek: (to) => setT(Math.max(0, Math.min(dur, to))),
  };
}

export function MediaPlayer({
  materialId,
  body,
  pen = false,
  player,
}: {
  materialId: string;
  body: string;
  pen?: boolean;
  /** Плеер ведёт вещь (ручка-диктофон: те же кнопки — на её корпусе); нет — свой. */
  player?: Player;
}) {
  const own = usePlayer(body);
  const { media, file, t, playing, dur, count, go, back, fwd, toggle, seek } = player ?? own;

  if (!media) return null;
  const row = media.kind === 'timed' ? rowAt(media.rows, t) : null;
  // Переносы строк исходника — не переносы фразы: абзацы текут по ширине.
  const md = (s: string) => (
    <Markdown remarkPlugins={[remarkGfm]} components={NO_LINKS}>
      {s}
    </Markdown>
  );

  return (
    <div className={`mp${pen ? ' mp-pen' : ''}`} data-testid="media-player">
      {!pen && media.intro && <div className="mp-intro">{md(media.intro)}</div>}
      {!pen && media.kind === 'files' && (
        <ol className="mp-files">
          {media.files.map((f, k) => (
            <li key={f.name}>
              <button
                type="button"
                className={k === file ? 'mp-file-on' : undefined}
                data-testid={`media-file-${k + 1}`}
                onClick={() => go(k)}
              >
                {f.name} · {mmss(f.dur)}
              </button>
            </li>
          ))}
        </ol>
      )}
      {!pen && FRAMES[materialId] && (
        <MediaFrame
          className="mp-frame"
          name={FRAMES[materialId].name}
          alt={FRAMES[materialId].alt}
          width={1344}
          height={756}
        />
      )}
      <div className="mp-ctl">
        <button type="button" aria-label="Назад" data-testid="media-back" onClick={back}>
          ⏮
        </button>
        <button
          type="button"
          className="mp-play"
          aria-label={playing ? 'Пауза' : 'Воспроизведение'}
          data-testid="media-play"
          onClick={toggle}
        >
          {playing ? '❚❚' : '▶'}
        </button>
        <button type="button" aria-label="Вперёд" data-testid="media-fwd" onClick={fwd}>
          ⏭
        </button>
        {/* biome-ignore lint/a11y/useKeyWithClickEvents: шкала — щелчок ставит перемотку; с клавиатуры — «назад», «вперёд» */}
        {/* biome-ignore lint/a11y/noStaticElementInteractions: шкала записи */}
        <div
          className="mp-bar"
          data-testid="media-bar"
          onClick={(e) => {
            const r = e.currentTarget.getBoundingClientRect();
            seek(((e.clientX - r.left) / r.width) * dur);
          }}
        >
          <span className="mp-bar-fill" style={{ width: `${dur ? (t / dur) * 100 : 0}%` }} />
        </div>
        <span className="mp-time" data-testid="media-time">
          {mmss(t)} / {mmss(dur)}
        </span>
      </div>
      {PROPS_FILES.has(materialId) && <FileProps id={materialId} />}
      <div className="mp-caption" data-testid="media-caption" data-material={materialId}>
        <div className="mp-note">
          Звука в сборке пока нет —{' '}
          {media.kind === 'files' ? 'расшифровка этой записи.' : 'описание того, что в этой точке.'}
        </div>
        {media.kind === 'files' ? (
          <>
            <div className="mp-caption-head" data-testid="media-name">
              {media.files[file]?.name}
              {pen ? ` · ${file + 1} из ${count}` : ''}
            </div>
            {md(media.files[file]?.text ?? '')}
          </>
        ) : row ? (
          <dl className="mp-row">
            {media.head.map((h, k) => (
              <div key={h}>
                <dt>{h}</dt>
                <dd>{row.cells[k]}</dd>
              </div>
            ))}
          </dl>
        ) : (
          <p>—</p>
        )}
      </div>
    </div>
  );
}
