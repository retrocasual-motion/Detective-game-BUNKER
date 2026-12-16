import { type PointerEvent as ReactPointerEvent, useMemo } from 'react';
import { createPortal } from 'react-dom';
import { useSelectionCard } from '../device/deviceView.tsx';
import { useGame } from '../store.ts';
import { BRIGHT, MENU, menuValue, say, useCamera, zoomOf } from './camera.ts';
import { FRAME_COUNT, frameDetails, frameTime, parseFrames } from './frames.ts';
import { FLAT_BARS } from './hist.ts';
import { type Shot, useShots } from './images.ts';
import './camera.css';

/** ЖК-экран камеры, логические точки (4:3, ART-108: разметка 320 × 240); на модели — масштабом. */
export const CAMERA_PX: [number, number] = [320, 240];

const body = (id: string) => (g: ReturnType<typeof useGame.getState>) =>
  g.materials.find((m) => m.id === id)?.body ?? '';

/** «Кадры 8–11 (13.10): кабинет руководителя…» → «13.10, кабинет руководителя…». */
const seriesTitle = (series: string) => {
  const m = /^Кадры?\s+[\d–-]+\s*\(([^)]*)\):\s*(.*)$/.exec(series);
  return m ? `${m[1]}, ${m[2]}` : series;
};

/** Номер файла на карте, как у камер того времени: «100-0004». */
export const fileNo = (n: number) => `100-${String(n).padStart(4, '0')}`;

/** Треугольник-стрелка: значки рисуются, а не берутся из шрифта (у ▶ в шрифтах разный вид). */
const Tri = ({ left = false }: { left?: boolean }) => (
  <svg viewBox="0 0 8 8" className="cm-tri" aria-hidden>
    <path d={left ? 'M7 0.6 1 4 7 7.4Z' : 'M1 0.6 7 4 1 7.4Z'} fill="currentColor" />
  </svg>
);

/** Белая плашка «просмотр» перед счётом кадров. */
const PlayMark = () => (
  <span className="cm-play">
    <Tri />
  </span>
);

/** Шестерёнка вкладки «Settings». */
const Gear = () => (
  <svg viewBox="0 0 16 16" className="cm-gear" aria-hidden>
    <path
      fill="currentColor"
      fillRule="evenodd"
      d="M6.9 1h2.2l.3 1.8 1.2.5 1.5-1.1 1.6 1.6-1.1 1.5.5 1.2 1.8.3v2.2l-1.8.3-.5 1.2 1.1 1.5-1.6 1.6-1.5-1.1-1.2.5-.3 1.8H6.9l-.3-1.8-1.2-.5-1.5 1.1-1.6-1.6 1.1-1.5-.5-1.2L1.1 9.1V6.9l1.8-.3.5-1.2-1.1-1.5 1.6-1.6 1.5 1.1 1.2-.5ZM8 5.6a2.4 2.4 0 1 0 0 4.8 2.4 2.4 0 0 0 0-4.8Z"
    />
  </svg>
);

/** Снимок: файл из списка медиа (пока заглушки, ART-117) или серая заглушка с номером. */
function Photo({ n, shot }: { n: number; shot: Shot | undefined }) {
  return shot ? (
    <img className="cm-img" src={shot.img.src} alt="" draggable={false} />
  ) : (
    <span className="cm-blank">{n}</span>
  );
}

/**
 * Экран камеры инженера в режиме просмотра (A-268; ART-108 — как у камеры 2009 года; разметка
 * приклеена к экрану 3D-камеры, Held3D). Тонкие белые значки с тенью поверх кадра: батарея, «12M»,
 * плашка просмотра и «4/11», снизу «◀▶ BACK/NEXT»; подробно (DISP) — номер файла, дата и время
 * съёмки (свойства L973) и гистограмма; увеличение — рамка «где я на снимке» и «Q×4.0»; миниатюры
 * 3 × 3; меню — вкладки слева, строки «название ◀ значение ▶», синяя строка «MENU Exit».
 * Экран нажимается (ART-109): края кадра — листать, середина — DISP, миниатюра — открыть, строка
 * меню — выбрать, «◀ ▶» — менять, рамку — тянуть. Те же действия, что у кнопок корпуса.
 */
export function CameraScreen() {
  const c = useCamera();
  const props973 = useGame(body('L973'));
  const shots = useShots();
  const { onUp, button } = useSelectionCard('camera-to-folder', 'camera');
  const [w, h] = CAMERA_PX;
  const time = props973 ? frameTime(props973, c.frame) : null;
  const page = Math.floor((c.frame - 1) / 9);
  const z = zoomOf(c.zoom);
  const shot = shots.get(c.frame);
  // Экран погашен кнопкой питания: чёрное стекло, кадр и режим — как были.
  if (c.off)
    return (
      <div
        className="cm-lcd"
        data-testid="camera-view"
        data-frame={c.frame}
        data-mode={c.mode}
        data-power="off"
        style={{ width: w, height: h }}
      />
    );
  // Рамку «где я» тянут: середина окна — туда, где указатель на маленьком кадре.
  const drag = (e: ReactPointerEvent<HTMLDivElement>) => {
    if (e.type !== 'pointerdown' && !e.currentTarget.hasPointerCapture(e.pointerId)) return;
    if (e.type === 'pointerdown') {
      e.currentTarget.setPointerCapture(e.pointerId);
      // Пока тянут, снимок идёт за рамкой сразу, без плавного догона.
      e.currentTarget.closest('.cm-lcd')?.classList.add('cm-dragging');
    }
    const r = e.currentTarget.getBoundingClientRect();
    c.panTo((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
  };
  const single = c.mode === 'single';
  const plain = single && z === 1;
  return (
    // biome-ignore lint/a11y/noStaticElementInteractions: выделение времени съёмки в запрос
    <div
      className="cm-lcd"
      data-testid="camera-view"
      data-frame={c.frame}
      data-mode={c.mode}
      data-power="on"
      data-disp={c.disp}
      data-slideshow={c.slideshow ? 'on' : 'off'}
      data-shot={shot ? 'file' : 'blank'}
      style={{ width: w, height: h, filter: `brightness(${BRIGHT[c.bright]?.k ?? 1})` }}
      onMouseUp={onUp}
      onContextMenu={(e) => e.preventDefault()}
    >
      {c.mode === 'index' ? (
        <>
          <div className="cm-index" data-testid="camera-index">
            {Array.from({ length: 9 }, (_, k) => page * 9 + k + 1)
              .filter((n) => n <= FRAME_COUNT)
              .map((n) => (
                <button
                  key={n}
                  type="button"
                  tabIndex={-1}
                  className={n === c.frame ? 'cm-thumb cm-thumb-on' : 'cm-thumb'}
                  data-testid={`camera-thumb-${n}`}
                  aria-label={`${n}/${FRAME_COUNT}`}
                  onClick={() => c.open(n)}
                >
                  <Photo n={n} shot={shots.get(n)} />
                </button>
              ))}
          </div>
          <div className="cm-index-top">
            <PlayMark />
            <span data-testid="camera-count">
              {c.frame}/{FRAME_COUNT}
            </span>
          </div>
        </>
      ) : (
        <div
          className="cm-photo"
          data-testid="camera-photo"
          style={
            z > 1
              ? {
                  transform: `translate(${((0.5 - c.pan[0]) * z * 100).toFixed(2)}%, ${((0.5 - c.pan[1]) * z * 100).toFixed(2)}%) scale(${z})`,
                }
              : undefined
          }
        >
          <Photo n={c.frame} shot={shot} />
        </div>
      )}

      {plain && (
        // Нажатия на кадр: левая и правая трети — листать, середина — DISP (ART-109).
        <div className="cm-taps">
          <button
            type="button"
            tabIndex={-1}
            data-testid="camera-tap-prev"
            aria-label="Back"
            onClick={c.left}
          />
          <button
            type="button"
            tabIndex={-1}
            data-testid="camera-tap-disp"
            aria-label="DISP"
            onClick={c.display}
          />
          <button
            type="button"
            tabIndex={-1}
            data-testid="camera-tap-next"
            aria-label="Next"
            onClick={c.right}
          />
        </div>
      )}

      {plain && c.disp !== 2 && (
        <>
          <div className="cm-top">
            <span className="cm-batt">
              <i />
            </span>
            <span className="cm-size">12M</span>
            <span className="cm-top-right">
              <PlayMark />
              <span data-testid="camera-count">
                {c.frame}/{FRAME_COUNT}
              </span>
            </span>
          </div>
          {c.disp === 1 && (
            <div className="cm-hist" data-testid="camera-hist" aria-hidden>
              {(shot?.bars ?? FLAT_BARS).map((v, k) => (
                // biome-ignore lint/suspicious/noArrayIndexKey: столбики гистограммы — по месту
                <i key={k} style={{ height: v }} />
              ))}
            </div>
          )}
          <div className="cm-bottom">
            {c.disp === 1 && (
              <div className="cm-detail-row">
                <span data-testid="camera-file">{fileNo(c.frame)}</span>
                <span className="cm-time" data-testid="camera-info" data-material="L973">
                  {time ?? ''}
                </span>
              </div>
            )}
            <div className="cm-hint" data-testid="camera-hint">
              {c.slideshow ? (
                <>
                  <Tri /> {say(c.lang, 'Slideshow')}
                </>
              ) : (
                <>
                  <Tri left />
                  <Tri /> {say(c.lang, 'BACK/NEXT')}
                </>
              )}
            </div>
          </div>
        </>
      )}

      {single && z > 1 && (
        <>
          <div
            className="cm-map"
            data-testid="camera-map"
            onPointerDown={drag}
            onPointerMove={drag}
            onLostPointerCapture={(e) =>
              e.currentTarget.closest('.cm-lcd')?.classList.remove('cm-dragging')
            }
          >
            <span
              className="cm-here"
              data-testid="camera-here"
              style={{
                left: `${(c.pan[0] - 0.5 / z) * 100}%`,
                top: `${(c.pan[1] - 0.5 / z) * 100}%`,
                width: `${100 / z}%`,
                height: `${100 / z}%`,
              }}
            />
          </div>
          <div className="cm-zoom">
            <span className="cm-q">Q</span>
            <span data-testid="camera-zoom">×{z.toFixed(1)}</span>
          </div>
        </>
      )}

      {c.mode === 'menu' && (
        <div className="cm-menu" data-testid="camera-menu-screen">
          <div className="cm-tabs">
            <button
              type="button"
              tabIndex={-1}
              className={c.tab === 0 ? 'cm-tab cm-tab-on' : 'cm-tab'}
              data-testid="camera-tab-play"
              aria-label={say(c.lang, MENU[0].title)}
              onClick={() => c.pickTab(0)}
            >
              <Tri />
            </button>
            <button
              type="button"
              tabIndex={-1}
              className={c.tab === 1 ? 'cm-tab cm-tab-on' : 'cm-tab'}
              data-testid="camera-tab-setup"
              aria-label={say(c.lang, MENU[1].title)}
              onClick={() => c.pickTab(1)}
            >
              <Gear />
            </button>
          </div>
          <div className="cm-title" data-testid="camera-menu-title">
            {say(c.lang, MENU[c.tab].title)}
          </div>
          <ul className="cm-rows">
            {MENU[c.tab].items.map((it, k) => (
              <li
                key={it}
                className={k === c.item ? 'cm-row cm-row-on' : 'cm-row'}
                data-testid={`camera-item-${it}`}
              >
                <button
                  type="button"
                  tabIndex={-1}
                  className="cm-name"
                  data-testid={`camera-pick-${it}`}
                  onClick={() => c.pick(k)}
                >
                  {say(c.lang, it)}
                </button>
                {it === 'Start' ? (
                  <button
                    type="button"
                    tabIndex={-1}
                    className="cm-arrow"
                    data-testid="camera-start"
                    aria-label={say(c.lang, it)}
                    onClick={() => c.pick(k)}
                  >
                    <Tri />
                  </button>
                ) : (
                  <span className="cm-val">
                    <button
                      type="button"
                      tabIndex={-1}
                      className="cm-arrow"
                      data-testid={`camera-prev-${it}`}
                      aria-label="◀"
                      onClick={() => c.change(k, -1)}
                    >
                      <Tri left />
                    </button>
                    <span data-testid={`camera-value-${it}`}>{say(c.lang, menuValue(c, it))}</span>
                    <button
                      type="button"
                      tabIndex={-1}
                      className="cm-arrow"
                      data-testid={`camera-next-${it}`}
                      aria-label="▶"
                      onClick={() => c.change(k, 1)}
                    >
                      <Tri />
                    </button>
                  </span>
                )}
              </li>
            ))}
          </ul>
          <button
            type="button"
            tabIndex={-1}
            className="cm-foot"
            data-testid="camera-menu-exit"
            onClick={c.menu}
          >
            {say(c.lang, 'MENU Exit')}
          </button>
        </div>
      )}
      {button && createPortal(button, document.body)}
    </div>
  );
}

/**
 * Лист под камерой вплотную: что на кадре (серый прототип, K8 — снимков нет) и, при увеличении,
 * крупные детали этого кадра (L905). Выделить строку — в запрос.
 */
export function CameraSheet() {
  const frame = useCamera((c) => c.frame);
  const mode = useCamera((c) => c.mode);
  const zoom = useCamera((c) => c.zoom);
  const off = useCamera((c) => c.off);
  const b24 = useGame(body('24'));
  const b905 = useGame(body('L905'));
  const frames = useMemo(() => parseFrames(b24), [b24]);
  const f = frames[frame - 1];
  const details = zoom && b905 ? frameDetails(b905, frame) : [];
  const { onUp, button } = useSelectionCard('camera-sheet-to-folder', 'camera');
  // Экран погашен — описывать нечего.
  if (off) return null;
  return (
    // biome-ignore lint/a11y/noStaticElementInteractions: выделение описания кадра в запрос
    <div
      className="cm-sheet"
      data-testid="camera-sheet"
      onPointerDown={(e) => e.stopPropagation()}
      onMouseUp={onUp}
    >
      <div className="cm-sheet-note">
        {mode === 'menu'
          ? 'Меню камеры.'
          : 'Снимка в сборке пока нет — описание того, что на кадре.'}
      </div>
      {mode !== 'menu' && f && (
        <p data-material="24" data-testid="camera-caption">
          <b>
            Кадр {f.n} из {FRAME_COUNT}
            {seriesTitle(f.series) ? ` · ${seriesTitle(f.series)}` : ''}.
          </b>{' '}
          {f.text || 'Описания кадра нет.'}
        </p>
      )}
      {zoom > 0 && mode === 'single' && (
        <div className="cm-detail" data-material="L905" data-testid="camera-detail">
          <div className="cm-sheet-note">Крупно (×{zoomOf(zoom)}):</div>
          {details.length ? (
            <ul>
              {details.map((d) => (
                <li key={d}>{d}</li>
              ))}
            </ul>
          ) : (
            <p>—</p>
          )}
        </div>
      )}
      {button && createPortal(button, document.body)}
    </div>
  );
}
