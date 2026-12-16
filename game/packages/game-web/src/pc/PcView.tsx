import { markLooked, type PcTab, type PcWindow, roomUrl, SERVER_LOG_ID } from '@bunker/shared';
import { type CSSProperties, useEffect, useMemo, useRef, useState } from 'react';
import { ddmmyyyy, gameNow, hhmm } from '../clock.ts';
import { useFindOnScreen, useFreeArea, useSelectionCard } from '../device/deviceView.tsx';
import { useEscLayer } from '../esc.ts';
import { FileIcon } from '../laptop/apps.tsx';
import { DesktopIcon, Window } from '../laptop/Desktop.tsx';
import { PC_GRID } from '../laptop/grid.ts';
import { PIXEL_CURSOR } from '../laptop/pixelIcons.ts';
import '../laptop/laptop.css';
import { useGame } from '../store.ts';
import { DocWindow, PcBrowser } from './apps.tsx';
import { type Clip, clipByKey, clipsOf, clipWith, closeUps, propsRow } from './clips.ts';
import {
  DESK,
  FOLDER_PATH,
  FolderApp,
  type FolderView,
  type PropsFile,
  PropsWindow,
} from './FolderApp.tsx';
import { AudioPlayer, MailApp, TranscriptDoc } from './MailApp.tsx';
import { inbox, type Letter } from './mail.ts';
import { ServerApp } from './ServerApp.tsx';
import { VideoPlayer } from './VideoPlayer.tsx';
import './pc.css';

const { gridAt, settle, snapToGrid } = PC_GRID;

/** Экран монитора, логические px. */
export const SCREEN_W = 1280;
export const SCREEN_H = 800;
const BEZEL = 30;

export type Kind = 'terminal' | 'browser' | 'doc' | 'folder' | 'video' | 'mail' | 'audio' | 'props';
const KNOWN_KINDS: ReadonlySet<string> = new Set<Kind>([
  'terminal',
  'browser',
  'doc',
  'folder',
  'video',
  'mail',
  'audio',
  'props',
]);
export interface Win {
  id: string;
  kind: Kind;
  /**
   * Что открыто: документ (doc) или «21#расшифровка», раздел программы сервера (terminal), ролик
   * (video — «13», «14#3»), письмо (mail), вложение (audio — «21#2»), файл свойств (props — «v:14#3»,
   * «a:21#2»).
   */
  ref?: string;
  /** Только на этот показ (в сохранение не идёт): секунда записи, пуск, кадр ближе, номер показа. */
  at?: number;
  play?: boolean;
  zoom?: boolean;
  n?: number;
}
export interface Placed {
  win: Win;
  x: number;
  y: number;
  w: number;
  h: number;
  z: number;
  min: boolean;
  max: boolean;
}

/** Где и какого размера открывается окно (по образцам S12, S17, S19). */
const BOX: Record<Kind, readonly [number, number, number, number]> = {
  terminal: [112, 34, 1156, 716],
  folder: [202, 72, 878, 617],
  video: [250, 100, 960, 640],
  mail: [152, 44, 1000, 640],
  browser: [170, 46, 1000, 690],
  doc: [240, 60, 780, 600],
  audio: [410, 190, 470, 400],
  props: [450, 210, 380, 330],
};
const VIDEO_ID = 'video';
/** Окно проигрывателя с вводным фильмом — так компьютер встречает новое дело (ART-100). */
export const FILM_KEY = '13';

type Icon = { key: string; name: string; type: string; win: Win };
/**
 * Значки рабочего стола (ART-95). Программа сервера появляется, когда вставлен диск «Прил. 7» (AC-2);
 * вид окна — 'terminal' (как в сохранениях).
 */
const FOLDER: Icon = {
  key: 'folder',
  name: 'Материалы программы',
  type: 'folder',
  win: { id: 'folder', kind: 'folder' },
};
const MAIL: Icon = { key: 'mail', name: 'Почта', type: 'mail', win: { id: 'mail', kind: 'mail' } };
const BROWSER: Icon = {
  key: 'browser',
  name: 'Браузер',
  type: 'browser',
  win: { id: 'browser', kind: 'browser' },
};
const SERVER: Icon = {
  key: 'terminal',
  name: 'Сервер объекта VL-31',
  type: 'server',
  win: { id: 'terminal', kind: 'terminal' },
};
export const PC_ICONS: Icon[] = [FOLDER, MAIL, BROWSER, SERVER];

/**
 * Компьютер следователя (4c-3; вид — ART-92…ART-100): рабочее место специалиста Окружного бюро
 * расследований. Экран с сеткой пикселей (SC-B), ОС OS-A1 с пиксельными значками. На рабочем столе —
 * «Материалы программы» (фильм 13, ролики 14), «Почта» (письма бюро и Б. Коннора с записями 21),
 * «Браузер»; диск «Прил. 7» вставлен — «Сервер объекта VL-31» (A-272). Дисковод — на столе под
 * монитором (`room/drive.ts`). Окна, значки, вид папки и вкладки сохраняются (`state.pc`). Esc или
 * щелчок мимо монитора — отойти от компьютера.
 */
export function PcView() {
  const open = useGame((g) => g.computerOpen);
  const material = useGame((g) => g.pcMaterial);
  const area = useFreeArea();
  // Экран — во всё свободное место (дисковод — на столе под монитором, здесь его нет; автор 19.11).
  const scale = Math.min(
    (area.width - 40) / (SCREEN_W + BEZEL * 2),
    (area.height - 40) / (SCREEN_H + BEZEL * 2 + 18),
  );
  const { onUp, button } = useSelectionCard('pc-to-folder', 'pc');
  useFindOnScreen('.pc-screen', open);

  // Esc — верхний слой (2b-П1): лист из поиска поверх компьютера закрывается первым.
  useEscLayer(open, () => useGame.getState().setComputerOpen(false));

  if (!open) return null;
  return (
    <section className="computer pc-view" data-testid="computer" aria-label="Компьютер следователя">
      <button
        type="button"
        className="laptop-backdrop"
        aria-label="Отойти от компьютера"
        data-testid="computer-close"
        onClick={() => useGame.getState().setComputerOpen(false)}
      />
      <div
        className="pc-monitor"
        style={{
          width: SCREEN_W + BEZEL * 2,
          height: SCREEN_H + BEZEL * 2 + 18,
          left: area.center || undefined,
          transform: `translate(-50%, -50%) scale(${scale})`,
        }}
      >
        {/* biome-ignore lint/a11y/noStaticElementInteractions: выделение текста мышью на экране */}
        <div
          className="lap-screen pc-screen"
          // Сетка пикселей — в точках экрана игрока: на маленьком окне она слабее (ART-92 п. 2).
          data-grid={scale < 0.8 ? 'fine' : 'full'}
          style={
            {
              width: SCREEN_W,
              height: SCREEN_H,
              '--pc-cursor': PIXEL_CURSOR,
              '--pc-px': `${(3 / scale).toFixed(3)}px`,
              // Сила сетки: 1 при экране 1:1 и крупнее, 0,55 при окне 1280 × 720 (экран ≈ 0,77).
              '--pc-grid': Math.min(
                1,
                Math.max(0.55, 0.55 + ((scale - 0.77) / 0.23) * 0.45),
              ).toFixed(2),
            } as CSSProperties
          }
          onMouseUp={onUp}
          onContextMenu={(e) => e.preventDefault()}
        >
          <PcDesktop material={material} />
          {/* SC-B «Матрица»: сетка пикселей, засветка углов, блик стекла — поверх, щелчки сквозь. */}
          <div className="pc-scb" aria-hidden />
        </div>
        {/* Подбородок ЖК-монитора 2000-х: кнопки меню и огонёк питания. */}
        <div className="pc-monitor-chin" aria-hidden>
          <span className="pc-chin-buttons">
            <span />
            <span />
            <span />
            <span />
          </span>
          <span className="pc-power" />
        </div>
      </div>
      {button}
      {/* Видимый ✕, как у вещи в руках (R5-09, R5-10; CORNER/PC-A: «закрыть — ✕, щелчок мимо, Esc»). */}
      <button
        type="button"
        className="tool tool-close held-close"
        data-testid="computer-x"
        aria-label="Отойти"
        title="Отойти (Esc)"
        onClick={() => useGame.getState().setComputerOpen(false)}
      >
        ✕
      </button>
    </section>
  );
}

/** Окно — в сохранение и обратно. */
const toSaved = (p: Placed): PcWindow => ({
  id: p.win.id,
  kind: p.win.kind,
  path: p.win.ref,
  x: p.x,
  y: p.y,
  w: p.w,
  h: p.h,
  z: p.z,
  min: p.min,
  max: p.max,
});
const fromSaved = (w: PcWindow): Placed => ({
  win: { id: w.id, kind: w.kind as Kind, ref: w.path },
  x: w.x,
  y: w.y,
  w: w.w,
  h: w.h,
  z: w.z,
  min: w.min,
  max: w.max,
});

const place = (win: Win, k: number, z: number): Placed => {
  const [x, y, w, h] = BOX[win.kind];
  // Одно на вид окно (папка, почта, проигрыватель) встаёт на своё место, остальные — лесенкой.
  const step = win.kind === 'doc' || win.kind === 'audio' || win.kind === 'props' ? k % 5 : 0;
  return { win, x: x + step * 26, y: y + step * 24, w, h, z, min: false, max: false };
};

/**
 * Окна компьютера из сохранения. Сохранения нет (новое дело, к компьютеру ещё не подходили) — открыт
 * проигрыватель с вводным фильмом на паузе (ART-100). Окна старых сохранений (до A-272: «Поступления»,
 * конверты) не показываются (F10).
 */
export function savedWindows(saved: { windows?: PcWindow[] } | undefined): Placed[] {
  if (!saved?.windows) return [place({ id: VIDEO_ID, kind: 'video', ref: FILM_KEY }, 0, 2)];
  return saved.windows.filter((w) => KNOWN_KINDS.has(w.kind)).map(fromSaved);
}

/** Запись из письма: «21#2» → письмо и вложение. */
const attOf = (letters: readonly Letter[], ref: string | undefined) => {
  const [id, n] = (ref ?? '').split('#');
  const letter = letters.find((l) => l.id === id);
  const a = letter?.attachments.find((x) => String(x.n) === n);
  return letter && a ? { letter, a } : null;
};

/** Файл окна «Свойства»: «v:14#3» — ролик, «a:21#2» — запись из письма. */
function propsOf(
  ref: string | undefined,
  clips: readonly Clip[],
  letters: readonly Letter[],
): PropsFile | null {
  const [type, key] = [ref?.slice(0, 1), ref?.slice(2)];
  if (type === 'v') {
    const c = clipByKey(clips, key ?? '');
    return c
      ? { material: c.material, name: c.name, n: c.n, type: 'video', location: FOLDER_PATH }
      : null;
  }
  const x = attOf(letters, key);
  return x
    ? {
        material: x.letter.id,
        name: x.a.name,
        n: x.a.n,
        type: 'audio',
        location: 'Почта — Входящие',
      }
    : null;
}

const flat = (s: string) => s.toLowerCase().replace(/\s+/g, ' ').trim();

function PcDesktop({ material }: { material: string | null }) {
  const saved = useGame.getState().state?.pc;
  const [wins, setWins] = useState<Placed[]>(() => savedWindows(saved));
  const [iconPos, setIconPos] = useState<Record<string, { x: number; y: number }>>(() =>
    settle(
      PC_ICONS.map((i) => i.key),
      saved?.icons ?? {},
    ),
  );
  const [view, setView] = useState<FolderView>(saved?.view ?? 'tiles');
  const [web, setWeb] = useState<{ tabs?: PcTab[]; tab?: number }>({
    tabs: saved?.tabs,
    tab: saved?.tab,
  });
  const [webTitle, setWebTitle] = useState('');
  /** Вводный фильм уже пускался сам (первый подход к монитору). */
  const [film, setFilm] = useState(saved?.film === true);
  const materials = useGame((g) => g.materials);
  const clips = useMemo(() => clipsOf(materials), [materials]);
  const letters = useMemo(() => inbox(materials), [materials]);
  // Значок программы — когда диск в компьютере и вставка доиграла.
  const inserting = useGame((g) => g.discInserting);
  const disc = materials.some((m) => m.id === SERVER_LOG_ID) && !inserting;
  const icons = useMemo(() => PC_ICONS.filter((i) => i !== SERVER || disc), [disc]);
  // Значки, которые игрок не двигал, — в свободные клетки сетки по порядку. Значок, который сейчас
  // тащат, места не занимает: стоящие значки ему не уступают (прогон, этап 11).
  const [dragging, setDragging] = useState<string | null>(null);
  const auto = useMemo(() => {
    const placed = icons.flatMap((i) =>
      iconPos[i.key] && i.key !== dragging ? [iconPos[i.key] as { x: number; y: number }] : [],
    );
    const out: Record<string, { x: number; y: number }> = {};
    icons.forEach((i, k) => {
      if (iconPos[i.key]) return;
      const p = snapToGrid(gridAt(k), placed);
      out[i.key] = p;
      placed.push(p);
    });
    return out;
  }, [icons, iconPos, dragging]);
  const at = (key: string) => iconPos[key] ?? auto[key] ?? gridAt(0);
  const [selIcon, setSelIcon] = useState<string | null>(null);
  const [startOpen, setStartOpen] = useState(false);
  const z = useRef(wins.reduce((m, p) => Math.max(m, p.z), 1));
  const nonce = useRef(0);
  const title = (id: string) => materials.find((m) => m.id === id)?.title ?? id;
  const started = useGame((g) => g.state?.started);
  const [now, setNow] = useState(() => gameNow(started));
  useEffect(() => {
    const t = setInterval(() => setNow(gameNow(started)), 10_000);
    return () => clearInterval(t);
  }, [started]);
  // Значки, окна, вид папки и вкладки — в сохранение с задержкой (перетаскивание не пишет на каждый
  // сдвиг); отошли от компьютера раньше — дописываем сразу.
  const pending = useRef<(() => void) | null>(null);
  useEffect(() => {
    const save = () => {
      pending.current = null;
      useGame.getState().updateState((st) => ({
        ...st,
        pc: {
          icons: iconPos,
          windows: wins.map(toSaved),
          view,
          ...(web.tabs ? { tabs: web.tabs, tab: web.tab ?? 0 } : {}),
          ...(film ? { film: true } : {}),
        },
      }));
    };
    pending.current = save;
    const t = setTimeout(save, 400);
    return () => clearTimeout(t);
  }, [wins, iconPos, view, web, film]);
  useEffect(() => () => pending.current?.(), []);

  const openWin = (win: Win) => {
    setStartOpen(false);
    nonce.current += 1;
    const next = { ...win, n: nonce.current };
    setWins((list) => {
      z.current += 1;
      const same = list.find((p) => p.win.id === win.id);
      if (same)
        return list.map((p) => (p === same ? { ...p, win: next, z: z.current, min: false } : p));
      return [...list, place(next, list.length, z.current)];
    });
  };
  const looked = (id: string) => useGame.getState().updateState((st) => markLooked(st, id));
  const openClip = (clip: Clip, more: Partial<Win> = {}) => {
    looked(clip.material);
    openWin({ id: VIDEO_ID, kind: 'video', ref: clip.key, ...more });
  };
  const openProps = (ref: string) => openWin({ id: `props:${ref}`, kind: 'props', ref });

  // Первый подход к монитору: вводный фильм идёт сам (ART-100) — один раз за дело.
  // biome-ignore lint/correctness/useExhaustiveDependencies: только при входе
  useEffect(() => {
    if (film || material || useGame.getState().pcSite) return;
    const v = wins.find((p) => p.win.kind === 'video' && p.win.ref === FILM_KEY && !p.min);
    if (!v) return;
    setFilm(true);
    looked('13');
    // Окно открывается заново (новый номер показа): проигрыватель уже стоит и сам пуск не увидит.
    openWin({ ...v.win, play: true });
  }, []);

  // Ссылка на сайт дела (A-288 п. 9) — окно браузера впереди; страницу откроет сам браузер.
  const site = useGame((g) => g.pcSite?.at);
  // biome-ignore lint/correctness/useExhaustiveDependencies: только на новый переход
  useEffect(() => {
    if (site) openWin(BROWSER.win);
  }, [site]);
  // Из поиска и по выписке — сразу туда, где лежит материал.
  // biome-ignore lint/correctness/useExhaustiveDependencies: только при входе с материалом
  useEffect(() => {
    if (!material) return;
    const words = useGame.getState().find?.q ?? '';
    const [id = ''] = material.split('#');
    // «L214#node» — выписка из раздела программы (7.4): ref несёт и раздел.
    if (/^L(21[45]|38[789]|390)(#\w+)?$/.test(material))
      openWin({ id: 'terminal', kind: 'terminal', ref: material });
    else if (/^L73[5678]$/.test(material) || /^L83\d$/.test(material) || material === 'L453')
      openWin({ id: `doc:${material}`, kind: 'doc', ref: material });
    else if (id === '13' || id === '14') {
      // Запись — на том месте, где стоят найденные слова; слов нет — фильм или папка роликов.
      const own = clips.filter((c) => c.material === id);
      const hit = words ? clipWith(own, words) : null;
      if (hit) openClip(hit.clip, { at: hit.at });
      else if (id === '13' && own[0]) openClip(own[0]);
      else openWin(FOLDER.win);
    } else if (id === 'L913' || id === 'L914') {
      // Крупные детали кадров — на кадре своей записи, ближе.
      const own = clips.filter((c) => c.material === (id === 'L913' ? '13' : '14'));
      const body = materials.find((m) => m.id === id)?.body ?? '';
      const hit =
        (words && own.find((c) => closeUps(body, c).some((d) => flat(d).includes(flat(words))))) ||
        own[0];
      if (hit) openClip(hit, { zoom: true });
    } else if (id === 'L970' || id === 'L971') {
      const own = clips.filter((c) => c.material === (id === 'L971' ? '13' : '14'));
      const body = materials.find((m) => m.id === id)?.body ?? '';
      const hit =
        (words &&
          own.find((c) => flat(propsRow(body, c)?.cells.join(' ') ?? '').includes(flat(words)))) ||
        own[0];
      if (hit) openProps(`v:${hit.key}`);
    } else if (id === 'L972') {
      const letter = letters.find((l) => l.id === '21');
      const body = materials.find((m) => m.id === id)?.body ?? '';
      const audio = letter?.attachments.filter((a) => a.kind === 'audio') ?? [];
      const hit =
        (words &&
          audio.find((a) =>
            flat(propsRow(body, { name: a.name, n: a.n })?.cells.join(' ') ?? '').includes(
              flat(words),
            ),
          )) ||
        audio[0];
      if (hit) openProps(`a:21#${hit.n}`);
    } else if (id === '21') {
      openWin({ id: 'mail', kind: 'mail', ref: '21' });
      // Слова из расшифровки сообщения — оно и открыто, со своим текстом.
      const letter = letters.find((l) => l.id === '21');
      const a =
        words &&
        !flat(letter?.body ?? '').includes(flat(words)) &&
        letter?.attachments.find((x) => flat(`${x.head} ${x.text}`).includes(flat(words)));
      if (a) openWin({ id: `audio:21#${a.n}`, kind: 'audio', ref: `21#${a.n}` });
    }
  }, [material]);

  const close = (id: string) => setWins((l) => l.filter((p) => p.win.id !== id));
  const patch = (id: string, d: Partial<Placed>) =>
    setWins((l) => l.map((p) => (p.win.id === id ? { ...p, ...d } : p)));
  const front = (id: string) => {
    z.current += 1;
    patch(id, { z: z.current, min: false });
  };

  /** Что в окне: название, значок, есть ли что показать (файла или диска может уже не быть). */
  const winInfo = (w: Win): { title: string; icon: string } | null => {
    if (w.kind === 'terminal') return disc ? { title: SERVER.name, icon: 'server' } : null;
    if (w.kind === 'browser')
      return { title: webTitle ? `Браузер — ${webTitle}` : 'Браузер', icon: 'browser' };
    if (w.kind === 'folder')
      return { title: `Проводник — ${w.ref === 'desk' ? DESK : FOLDER.name}`, icon: 'folder' };
    if (w.kind === 'mail') return { title: 'Почта — Входящие', icon: 'mail' };
    if (w.kind === 'video') {
      const c = clipByKey(clips, w.ref ?? '');
      return c ? { title: `${c.name} — Проигрыватель`, icon: 'video' } : null;
    }
    if (w.kind === 'audio') {
      const x = attOf(letters, w.ref);
      return x ? { title: `${x.a.name} — Проигрыватель`, icon: 'audio' } : null;
    }
    if (w.kind === 'props') {
      const f = propsOf(w.ref, clips, letters);
      return f ? { title: `Свойства: ${f.name}`, icon: f.type } : null;
    }
    const [id = '', part] = (w.ref ?? '').split('#');
    if (part) {
      const text = letters.find((l) => l.id === id)?.attachments.find((a) => a.kind === 'text');
      return text ? { title: text.name, icon: 'doc' } : null;
    }
    return materials.some((m) => m.id === id) ? { title: title(id), icon: 'doc' } : null;
  };
  const shown = wins.flatMap((p) => {
    const d = winInfo(p.win);
    return d ? [{ p, ...d }] : [];
  });
  const top = shown.reduce((m, { p }) => (!p.min && p.z > m ? p.z : m), 0);

  const body = (w: Win, active: boolean) => {
    const key = `${w.ref ?? ''}|${w.n ?? 0}`;
    if (w.kind === 'terminal') return <ServerApp key={key} start={w.ref} active={active} />;
    if (w.kind === 'browser')
      return <PcBrowser saved={web.tabs} at={web.tab} onSave={setWeb} onTitle={setWebTitle} />;
    if (w.kind === 'folder')
      return (
        <FolderApp
          clips={clips}
          view={view}
          onView={setView}
          onOpen={(c) => openClip(c, { play: true })}
          onProps={(c) => openProps(`v:${c.key}`)}
          place={w.ref === 'desk' ? 'desk' : 'folder'}
          go={(to) =>
            setWins((list) =>
              list.map((p) =>
                p.win.id === w.id
                  ? { ...p, win: { ...p.win, ref: to === 'desk' ? 'desk' : undefined } }
                  : p,
              ),
            )
          }
          desk={icons}
          onItem={(k) => {
            const i = icons.find((o) => o.key === k);
            if (i) openWin(i.win);
          }}
        />
      );
    if (w.kind === 'mail')
      return (
        <MailApp
          key={key}
          letters={letters}
          start={w.ref}
          onAttachment={(l, a) =>
            a.kind === 'audio'
              ? openWin({ id: `audio:${l.id}#${a.n}`, kind: 'audio', ref: `${l.id}#${a.n}` })
              : openWin({ id: `doc:${l.id}#t`, kind: 'doc', ref: `${l.id}#t` })
          }
          onProps={(l, a) => openProps(`a:${l.id}#${a.n}`)}
        />
      );
    if (w.kind === 'video') {
      const c = clipByKey(clips, w.ref ?? '');
      return c ? (
        <VideoPlayer key={key} clip={c} autoplay={w.play} startAt={w.at} zoomed={w.zoom} />
      ) : null;
    }
    if (w.kind === 'audio') {
      const x = attOf(letters, w.ref);
      return x ? <AudioPlayer key={key} letter={x.letter} a={x.a} /> : null;
    }
    if (w.kind === 'props') {
      const f = propsOf(w.ref, clips, letters);
      return f ? <PropsWindow key={key} file={f} onClose={() => close(w.id)} /> : null;
    }
    const [id = '', part] = (w.ref ?? '').split('#');
    const letter = part ? letters.find((l) => l.id === id) : null;
    return letter ? <TranscriptDoc letter={letter} /> : <DocWindow id={id} />;
  };

  return (
    <div className="lap-desktop pc-desktop" data-testid="pc-desktop">
      <div
        className="lap-wall pc-wall"
        onPointerDown={() => {
          setSelIcon(null);
          setStartOpen(false);
        }}
      >
        <BureauMark />
      </div>
      <div className="pc-banner" aria-hidden>
        <span>ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ · ОКРУГ БЛЭКВУД</span>
        <b>ДЛЯ СЛУЖЕБНОГО ПОЛЬЗОВАНИЯ</b>
      </div>
      <div className="lap-icons pc-icons">
        {icons.map((i) => (
          <DesktopIcon
            key={i.key}
            name={i.name}
            type={i.type}
            at={at(i.key)}
            selected={selIcon === i.key}
            onSelect={() => setSelIcon(i.key)}
            onOpen={() => openWin(i.win)}
            onMove={(at) => {
              setDragging(i.key);
              setIconPos((m) => ({ ...m, [i.key]: at }));
            }}
            onDrop={() => {
              setDragging(null);
              setIconPos((m) => {
                const taken = icons
                  .filter((o) => o.key !== i.key)
                  .map((o) => m[o.key] ?? auto[o.key] ?? gridAt(0));
                return { ...m, [i.key]: snapToGrid(m[i.key] ?? at(i.key), taken) };
              });
            }}
          />
        ))}
      </div>

      {shown.map(({ p, title: name, icon }) =>
        p.min ? null : (
          <Window
            key={p.win.id}
            p={p}
            active={p.z === top}
            title={name}
            icon={icon}
            onFront={() => front(p.win.id)}
            onMove={(x, y) => patch(p.win.id, { x, y })}
            onMin={() => patch(p.win.id, { min: true })}
            onMax={() => patch(p.win.id, { max: !p.max })}
            onResize={(w, h) => patch(p.win.id, { w, h })}
            onClose={() => close(p.win.id)}
          >
            {body(p.win, p.z === top)}
          </Window>
        ),
      )}

      {startOpen && (
        <div className="lap-start pc-start" data-testid="pc-start">
          <div className="lap-start-user pc-start-user">Специалист</div>
          <div className="lap-start-cols">
            <div className="lap-start-left">
              {icons.map((i) => (
                <button
                  key={i.key}
                  type="button"
                  data-testid={`pc-start-${i.key}`}
                  onClick={() => openWin(i.win)}
                >
                  <FileIcon type={i.type} size={16} /> {i.name}
                </button>
              ))}
            </div>
          </div>
          <div className="lap-start-foot">
            <button type="button" onClick={() => useGame.getState().setComputerOpen(false)}>
              Отойти от компьютера
            </button>
          </div>
        </div>
      )}

      <div className="lap-taskbar pc-taskbar">
        <button
          type="button"
          className={`lap-startbtn pc-startbtn${startOpen ? ' lap-startbtn-on' : ''}`}
          data-testid="pc-startbtn"
          onClick={() => setStartOpen((o) => !o)}
        >
          <SmallMark /> Бюро
        </button>
        <div className="lap-tasks">
          {shown.map(({ p, title: name, icon }) => (
            <button
              key={p.win.id}
              type="button"
              className={!p.min && p.z === top ? 'lap-task-on' : undefined}
              // Кнопка окна — значком; название — подсказкой (как в образце S12).
              title={name}
              aria-label={name}
              data-testid={`pc-task-${p.win.id}`}
              onClick={() =>
                p.min || p.z !== top ? front(p.win.id) : patch(p.win.id, { min: true })
              }
            >
              <FileIcon type={icon} size={16} />
            </button>
          ))}
        </div>
        <div className="lap-tray" data-testid="pc-clock">
          <span>{hhmm(now)}</span>
          <span className="lap-tray-date">{ddmmyyyy(now)}</span>
        </div>
      </div>
    </div>
  );
}

/**
 * Знак бюро на обоях (ART-95): картинка знака из медиа; нет медиа — рисованный щит со звездой в
 * кольце (своё, без настоящих эмблем).
 */
export function BureauMark() {
  const [missing, setMissing] = useState(false);
  return missing ? (
    <BureauSeal />
  ) : (
    <img
      className="pc-mark"
      src={roomUrl('bureau_mark.png')}
      alt=""
      draggable={false}
      data-testid="pc-mark"
      onError={() => setMissing(true)}
    />
  );
}

/** Маленький знак на кнопке «Бюро»; нет медиа — без знака. */
export function SmallMark() {
  const [missing, setMissing] = useState(false);
  return missing ? null : (
    <img
      className="pc-startmark"
      src={roomUrl('bureau_mark_small.png')}
      alt=""
      draggable={false}
      onError={() => setMissing(true)}
    />
  );
}

function BureauSeal() {
  return (
    <svg className="pc-seal" viewBox="0 0 200 200" aria-hidden data-testid="pc-seal">
      <defs>
        <path id="pc-ring" d="M100 100 m-74 0 a74 74 0 1 1 148 0 a74 74 0 1 1 -148 0" />
      </defs>
      <circle cx="100" cy="100" r="92" fill="none" stroke="currentColor" strokeWidth="4" />
      <circle cx="100" cy="100" r="60" fill="none" stroke="currentColor" strokeWidth="2" />
      <text fontSize="13" fontWeight="700" letterSpacing="2" fill="currentColor">
        <textPath href="#pc-ring" startOffset="0">
          BLACKWOOD BUREAU OF INVESTIGATION ·
        </textPath>
      </text>
      <path
        d="M100 52 L140 66 L136 112 Q130 138 100 152 Q70 138 64 112 L60 66 Z"
        fill="none"
        stroke="currentColor"
        strokeWidth="4"
      />
      <path
        d="M100 76 l7 15 16 2 -12 11 3 16 -14 -8 -14 8 3 -16 -12 -11 16 -2 Z"
        fill="currentColor"
      />
    </svg>
  );
}
