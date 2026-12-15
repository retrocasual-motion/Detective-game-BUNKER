import { isStub, mediaUrl } from '@bunker/shared';
import { useEffect, useRef, useState } from 'react';
import { postAction } from '../api.ts';
import { useSubtitles } from '../player/subtitles.ts';
import { useGame } from '../store.ts';
import { type Clip, closeUps, cueAt, subtitleAt } from './clips.ts';
import { Hint, Hints, MouseGlyph, PlayerBar, usePlayback } from './widgets.tsx';

/**
 * Проигрыватель записи на компьютере следователя (ART-96 п. 3; образец — `S12_PL.png`): кадр, под ним
 * шкала и кнопки. Расшифровки нет: что звучит — субтитром внизу кадра (звука в сборке пока нет, K8).
 * Настоящих роликов тоже пока нет: на месте кадра — заглушка Z-B (ART-117) или серый кадр, и то, что
 * в кадре видно, написано на нём сверху — пока кадр не настоящий, иначе содержание записи пропало бы.
 * Колесо над кадром — ближе: это «увеличить» у материала (L913, L914), крупные детали — там же, на кадре.
 */

/** Кадр-заглушка записи; у роликов 02–08 картинки нет — серый кадр. */
/** Кадры записей (пока заглушки): ключ ролика → файл. */
export const FRAMES: Readonly<Record<string, string>> = {
  '13': 'V13_hale_still.stub',
  '14#1': 'V14_cole_meet01.stub',
};
/** Материал с крупными деталями кадров. */
const ZOOM_OF: Readonly<Record<string, string>> = { '13': 'L913', '14': 'L914' };
/** Через сколько без действия на кадре паузы проступает «▶» (ART-100), мс. */
export const IDLE_PLAY_MS = 15_000;

/** Где остановили запись: отошли от компьютера и вернулись — она на том же месте. */
const resume = new Map<string, number>();
/** Только для тестов. */
export const forgetResume = () => resume.clear();

/** Нет действий игрока `ms` миллисекунд (мышь, клавиши, колесо) — true; любое действие — снова false. */
export function useIdle(ms: number): boolean {
  const [idle, setIdle] = useState(false);
  useEffect(() => {
    let t = setTimeout(() => setIdle(true), ms);
    const wake = () => {
      setIdle(false);
      clearTimeout(t);
      t = setTimeout(() => setIdle(true), ms);
    };
    const events = ['pointermove', 'pointerdown', 'keydown', 'wheel'] as const;
    for (const e of events) window.addEventListener(e, wake, { passive: true });
    return () => {
      clearTimeout(t);
      for (const e of events) window.removeEventListener(e, wake);
    };
  }, [ms]);
  return idle;
}

export function VideoPlayer({
  clip,
  autoplay = false,
  startAt,
  zoomed = false,
}: {
  clip: Clip;
  /** Первый подход к монитору: фильм идёт сам (ART-100); двойной щелчок по файлу — тоже. */
  autoplay?: boolean;
  /** Открыто из поиска или по выписке — с этого места, на паузе. */
  startAt?: number;
  /** Открыто по крупной детали кадра — кадр сразу ближе. */
  zoomed?: boolean;
}) {
  const p = usePlayback(clip.dur);
  const subtitles = useSubtitles();
  const idle = useIdle(IDLE_PLAY_MS);
  const [zoom, setZoom] = useState(zoomed ? 2 : 1);
  const [missing, setMissing] = useState(false);
  const zoomMat = ZOOM_OF[clip.material] ?? '';
  const close = useGame((g) => g.materials.find((m) => m.id === zoomMat));
  const asked = useRef(false);
  const frame = FRAMES[clip.key];

  // biome-ignore lint/correctness/useExhaustiveDependencies: только при открытии файла
  useEffect(() => {
    const from = startAt ?? resume.get(clip.key) ?? 0;
    if (from > 0 && from < clip.dur) p.seek(from);
    if (autoplay) p.play();
    if (zoomed) askCloser();
  }, [clip.key]);
  const now = useRef(0);
  now.current = p.t;
  useEffect(() => () => void resume.set(clip.key, now.current), [clip.key]);

  const cue = cueAt(clip, p.t);
  const sub = subtitles ? subtitleAt(clip, p.t) : null;
  const details = zoom > 1 && close ? closeUps(close.body, clip) : [];

  // Первое приближение — «увеличить» у материала: движок открывает крупные детали (как у листа).
  const askCloser = () => {
    if (close || asked.current) return;
    asked.current = true;
    void postAction('ОСМОТР', clip.material, 'увеличить')
      .then((r) => {
        if (r.released.length) useGame.getState().addFound(r.released, 'pc', []);
      })
      .catch(() => {
        asked.current = false;
      });
  };
  const wheel = (e: React.WheelEvent) => {
    e.stopPropagation();
    const next = Math.max(1, Math.min(3, zoom + (e.deltaY < 0 ? 0.5 : -0.5)));
    if (next === zoom) return;
    setZoom(next);
    if (next > 1) askCloser();
  };

  return (
    <div className="pc-video" data-testid="pc-video" data-clip={clip.key} data-zoom={zoom}>
      {/* biome-ignore lint/a11y/noStaticElementInteractions: кадр — щелчок пускает и ставит на паузу, как в проигрывателях */}
      {/* biome-ignore lint/a11y/useKeyWithClickEvents: с клавиатуры — кнопка «Пуск / пауза» ниже */}
      <div
        className="pc-video-screen"
        data-testid="pc-video-screen"
        data-playing={p.playing}
        onClick={(e) => {
          if (window.getSelection()?.toString()) return;
          if ((e.target as Element).closest('[data-material]')) return;
          p.toggle();
        }}
        onWheel={wheel}
      >
        {frame && !missing ? (
          <img
            className="pc-video-frame"
            src={mediaUrl(frame)}
            alt=""
            draggable={false}
            data-testid="pc-video-frame"
            data-stub={isStub(frame) ? '' : undefined}
            style={zoom > 1 ? { scale: String(zoom) } : undefined}
            onError={() => setMissing(true)}
          />
        ) : (
          <div
            className="pc-video-frame pc-video-blank"
            data-testid="pc-video-frame"
            data-missing={frame ? '' : undefined}
          >
            {/* Кадр заявлен, а файла нет (CI, чужая машина) — имя файла, как у `MediaFrame`. */}
            {frame ? `нет файла медиа · ${frame}` : 'кадр'}
          </div>
        )}
        {/* Что видно в кадре — пока кадр не настоящий: текст пакета, выделяется для выписки. */}
        {cue?.frame && (
          <div className="pc-video-seen" data-testid="pc-video-seen" data-material={clip.material}>
            {cue.frame}
            {details.length > 0 && (
              <ul data-material={zoomMat} data-testid="pc-video-close">
                {details.map((d) => (
                  <li key={d}>{d}</li>
                ))}
              </ul>
            )}
          </div>
        )}
        {/* Запись стоит, игрок ничего не делает ~15 с — на кадре проступает бледный «▶» (ART-100). */}
        {!p.playing && idle && (
          <span className="pc-video-play" data-testid="pc-video-idle" aria-hidden />
        )}
        {sub && (
          <div className="pc-video-sub" data-testid="pc-video-sub" data-material={clip.material}>
            {sub.note && <i>[{sub.note}]</i>}
            {sub.line && <span>{sub.line}</span>}
          </div>
        )}
      </div>
      <PlayerBar p={p} />
      <Hints>
        <Hint>
          <MouseGlyph on="left" /> пуск / пауза
        </Hint>
        <Hint>
          <MouseGlyph on="wheel" /> кадр ближе
        </Hint>
      </Hints>
    </div>
  );
}
