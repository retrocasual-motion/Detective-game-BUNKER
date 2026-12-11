import {
  boardCamera,
  type Camera,
  JOIN_OFFSET,
  JOIN_SNAP,
  JOINS,
  NOTE_STYLE,
  type Note,
  PERSONS,
  pieceOf,
  type Thread,
  WALL_BOUNDS,
  WALL_SEEN,
  type WallItem,
} from '@bunker/shared';
import {
  type MouseEvent,
  type PointerEvent,
  type ReactNode,
  useCallback,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from 'react';
import { createPortal } from 'react-dom';
import { Canvas, type Marquee } from '../canvas/Canvas.tsx';
import { newId } from '../canvas/geometry.ts';
import { startGhostDrag } from '../canvas/ghostDrag.ts';
import { screenToWorld } from '../canvas/math.ts';
import { useInputMode } from '../input.ts';
import { reducedMotion } from '../motion.ts';
import { useViewport } from '../room/useViewport.ts';
import { showWallCamera } from '../room/wallCam.ts';
import { shownCamera, useGame } from '../store.ts';
import {
  folderFieldAt,
  overFolder,
  quoteCard,
  toVerdict,
  useCardDrop,
  wholeCard,
} from '../verdict/cards.ts';
import { useVerdict, verdictActive } from '../verdict/verdict-store.ts';
import { FOLDER_SHEETS, folderOnWall } from '../viewer/bundles.ts';
import { useCameraTween } from './useCameraTween.ts';
import { isItemCard, type PinHandlers, WallCard } from './WallCard.tsx';
import { type At, pinOf, WallThreads } from './WallThreads.tsx';
import {
  addNote,
  addThread,
  editNote,
  labelThread,
  moveItem,
  moveItems,
  removeNote,
  removeThread,
  restoreNote,
  restoreThread,
  styleNote,
  type TakenNote,
  takeNote,
} from './wall-actions.ts';

/** Двойной щелчок по нити — удалить; одиночный ждёт, не придёт ли второй щелчок. */
const DOUBLE_CLICK_MS = 250;
const UNDO_MS = 5000;
/** Сдвиг мыши, до которого нажатие на кнопку считается щелчком, а не протяжкой. */
const CLICK_SLOP = 4;

type Pt = { x: number; y: number };
type Undo = { text: string; at: Pt; restore(): void };

/**
 * Щелчок, который закончил нить, не должен открыть вещь под ним. Глушитель снимается сам
 * сразу после отпускания кнопки — даже если click не пришёл (отпустили за окном).
 */
function swallowNextClick() {
  const swallow = (e: Event) => {
    e.stopPropagation();
    e.preventDefault();
  };
  const release = () => setTimeout(() => window.removeEventListener('click', swallow, true), 0);
  window.addEventListener('click', swallow, { capture: true, once: true });
  window.addEventListener('pointerup', release, { capture: true, once: true });
}

const NONE: ReadonlySet<string> = new Set();

/** Вещи стены, которых касается рамка выделения (экранные координаты). */
function itemsInFrame(root: HTMLElement | null, m: Marquee): Set<string> {
  const l = Math.min(m.x0, m.x1);
  const r = Math.max(m.x0, m.x1);
  const t = Math.min(m.y0, m.y1);
  const b = Math.max(m.y0, m.y1);
  const hit = new Set<string>();
  for (const el of root?.querySelectorAll<HTMLElement>('[data-wall-item]') ?? []) {
    const box = (el.querySelector('.card') ?? el).getBoundingClientRect();
    const id = el.dataset.wallItem;
    if (id && box.left < r && box.right > l && box.top < b && box.bottom > t) hit.add(id);
  }
  return hit;
}

/** Вещь стены под точкой экрана — сквозь нити и подписи поверх листов. */
const wallItemAt = (x: number, y: number): string | null =>
  document
    .elementsFromPoint(x, y)
    .map((el) => el.closest('[data-wall-item]'))
    .find((el) => el !== null)
    ?.getAttribute('data-wall-item') ?? null;

function toWorld(
  e: { clientX: number; clientY: number; target: EventTarget | null },
  camera: Camera,
): Pt {
  const canvas = e.target instanceof Element ? e.target.closest('.canvas') : null;
  const rect = canvas?.getBoundingClientRect() ?? { left: 0, top: 0 };
  return screenToWorld({ x: e.clientX - rect.left, y: e.clientY - rect.top }, camera);
}

const personById = new Map(PERSONS.map((p) => [p.id, p]));

/** Поле ввода записки или ярлыка: сохраняет при уходе фокуса; Esc — тоже; у ярлыка — Enter. */
function NoteEditor({
  note,
  size,
  onDone,
}: {
  note: Note;
  size: number;
  onDone(text: string): void;
}) {
  return (
    <textarea
      className="note-input"
      style={{ fontSize: size }}
      data-testid={`note-input-${note.id}`}
      aria-label={note.kind === 'label' ? 'Ярлык' : 'Записка'}
      defaultValue={note.text}
      maxLength={500}
      // biome-ignore lint/a11y/noAutofocus: поле появляется по щелчку на записке — фокус ожидаем
      autoFocus
      onPointerDown={(e) => e.stopPropagation()}
      onKeyDown={(e) => {
        if (e.key === 'Escape' || (e.key === 'Enter' && note.kind === 'label')) {
          e.preventDefault();
          e.currentTarget.blur();
        }
      }}
      onBlur={(e) => onDone(e.currentTarget.value.trim())}
    />
  );
}

/**
 * Стена (WALL-C; правки автора 09.11): пробковая доска, всё висит свободно — персонажи,
 * материалы дела, записки и ярлыки игрока. Куда отпустили, там и висит (без «магнита»).
 * Нити — от кнопки к кнопке между любыми вещами; щелчок по нити — подпись, двойной —
 * удалить (с «Вернуть»). Внизу справа — чистые карточки: «Записка» и «Ярлык».
 */
const NO_CAMERA: Camera = { x: 0, y: 0, zoom: 1 };

/** Сколько видно защёлкнутые половины до того, как они станут одним листом, мс. */
const JOIN_PAUSE_MS = 450;

export function WallView() {
  const wall = useGame((g) => g.state?.wall);
  const excerptList = useGame((g) => g.state?.excerpts);
  const trackpad = useInputMode() === 'trackpad';
  // Со стола доска видна целиком (правка автора 09.11); у стены — камера игрока.
  const atDesk = useGame((g) => g.state?.view === 'desk');
  const vp = useViewport();
  const materials = useGame((g) => g.materials);
  const updateState = useGame((g) => g.updateState);
  const openViewer = useGame((g) => g.openViewer);
  // Найдено поиском (SR-D): подсвечено; камера доски плывёт к нему (wallFly).
  const foundId = useGame((g) => g.foundId);
  const wallFly = useGame((g) => g.wallFly);
  // Найденное, пока его читают, на стене не видно (правка автора 10.11): появится — с подсветкой
  // и коротким «прилётом», — когда лист и вещь закрыты.
  const pending = useGame((g) => g.pendingWall);
  const busy = useGame((g) => g.held !== null || g.viewerId !== null);
  const [arriving, setArriving] = useState<ReadonlySet<string>>(NONE);
  useEffect(() => {
    if (busy || pending.length === 0) return;
    setArriving(new Set(pending));
    useGame.getState().showPendingWall();
  }, [busy, pending]);
  useEffect(() => {
    if (arriving.size === 0) return;
    const t = setTimeout(() => setArriving(NONE), 1200);
    return () => clearTimeout(t);
  }, [arriving]);
  const waiting = useMemo(() => new Set(pending), [pending]);
  const freshIds = useGame((g) => g.freshWall);
  const fresh = useMemo(() => new Set(freshIds), [freshIds]);
  const [live, setLive] = useState<{ id: string; dx: number; dy: number } | null>(null);
  // Выделение (MS-D): правая кнопка — рамка и выбор, Shift — то же для тачпада. Не сохраняется.
  const [selected, setSelected] = useState<ReadonlySet<string>>(NONE);
  const selectedRef = useRef(selected);
  selectedRef.current = selected;
  const [frame, setFrame] = useState<{ m: Marquee; hit: ReadonlySet<string> } | null>(null);
  const [pull, setPull] = useState<{ from: string; to: Pt | null; sticky?: boolean } | null>(null);
  const el = useRef<HTMLDivElement>(null);
  const [editing, setEditing] = useState<{ id: string; at: Pt } | null>(null);
  const [editingNote, setEditingNote] = useState<string | null>(null);
  const [undo, setUndo] = useState<Undo | null>(null);
  const clickTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const pinDown = useRef<Pt | null>(null);
  const pullRef = useRef(pull);
  pullRef.current = pull;

  useEffect(() => {
    if (!undo) return;
    const t = setTimeout(() => setUndo(null), UNDO_MS);
    return () => clearTimeout(t);
  }, [undo]);

  useEffect(
    () => () => {
      if (clickTimer.current) clearTimeout(clickTimer.current);
    },
    [],
  );

  // Нить «двумя щелчками» (UX-J1): после щелчка по кнопке нить идёт за курсором; щелчок по
  // другой вещи — привязать, мимо или Esc — отменить. Режим кончается сам при уходе со стены.
  const sticky = pull?.sticky ? pull.from : null;
  const onWallView = useGame(
    (g) => g.state?.view === 'wall' && g.viewerId === null && !g.computerOpen,
  );
  useEffect(() => {
    if (!onWallView) setPull((p) => (p?.sticky ? null : p));
  }, [onWallView]);
  useEffect(() => {
    if (!sticky) return;
    const canvasRect = () =>
      el.current?.querySelector('.canvas')?.getBoundingClientRect() ?? { left: 0, top: 0 };
    const onMove = (e: globalThis.PointerEvent) => {
      const camera = useGame.getState().state?.wall.camera;
      if (!camera) return;
      const r = canvasRect();
      const to = screenToWorld({ x: e.clientX - r.left, y: e.clientY - r.top }, camera);
      setPull((p) => (p ? { ...p, to } : p));
    };
    const onDown = (e: globalThis.PointerEvent) => {
      const top = document.elementFromPoint(e.clientX, e.clientY);
      if (e.button !== 0 || !top || !el.current?.contains(top)) {
        setPull(null);
        return;
      }
      e.stopPropagation();
      e.preventDefault();
      const target = wallItemAt(e.clientX, e.clientY);
      if (target && target !== sticky) updateState(addThread(sticky, target));
      setPull(null);
      swallowNextClick();
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setPull(null);
    };
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerdown', onDown, { capture: true });
    window.addEventListener('keydown', onKey);
    return () => {
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerdown', onDown, { capture: true });
      window.removeEventListener('keydown', onKey);
    };
  }, [sticky, updateState]);

  // Ушли к столу — выделение снято; Esc у стены — тоже.
  useEffect(() => {
    if (atDesk) {
      setSelected(NONE);
      useGame.getState().clearFound();
    }
  }, [atDesk]);
  // Подсветка найденного держится, пока игрок не взялся за стену.
  useEffect(() => {
    const root = el.current;
    if ((!foundId && fresh.size === 0) || !root) return;
    const off = () => useGame.getState().clearFound();
    root.addEventListener('pointerdown', off, { capture: true });
    return () => root.removeEventListener('pointerdown', off, { capture: true });
  }, [foundId, fresh]);
  useEffect(() => {
    if (!onWallView || selected.size === 0) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setSelected(NONE);
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onWallView, selected]);

  const toggleSelected = useCallback((id: string) => {
    setSelected((cur) => {
      const next = new Set(cur);
      if (!next.delete(id)) next.add(id);
      return next;
    });
  }, []);
  const onMarquee = (m: Marquee, phase: 'move' | 'end' | 'click') => {
    if (phase === 'click') {
      setFrame(null);
      const id = wallItemAt(m.x0, m.y0);
      if (id) toggleSelected(id);
      else if (!m.add) setSelected(NONE);
      return;
    }
    const inFrame = itemsInFrame(el.current, m);
    const hit = m.add ? new Set([...selectedRef.current, ...inFrame]) : inFrame;
    if (phase === 'move') setFrame({ m: { ...m }, hit });
    else {
      setFrame(null);
      setSelected(hit);
    }
  };

  const setCamera = useCallback(
    (camera: Camera) => updateState((s) => ({ ...s, wall: { ...s.wall, camera } })),
    [updateState],
  );

  // Половины одного листа (WL-A, JN-A): отпустили одну у рваного края другой — встаёт встык
  // (защёлкнулась), через миг движок складывает их в один лист (MG-A). Чужие края не ловятся.
  const joinedIds = useGame((g) => g.state?.joined);
  const joinedNow = useMemo(() => new Set(joinedIds ?? []), [joinedIds]);
  const snapJoin = useCallback(
    (id: string) => {
      const g = useGame.getState();
      const j = JOINS.find((x) => x.top === id || x.bottom === id);
      if (!j || g.state?.joined?.includes(j.result)) return;
      const items = g.state?.wall.items ?? [];
      const top = items.find((i) => i.id === j.top);
      const bottom = items.find((i) => i.id === j.bottom);
      if (!top || !bottom) return;
      const dx = bottom.x - top.x - JOIN_OFFSET.x;
      const dy = bottom.y - top.y - JOIN_OFFSET.y;
      // Промах — не меньше 16 экранных px, как ни отдалена стена.
      const zoom = g.state ? shownCamera(g.state).zoom : 1;
      const snap = Math.max(JOIN_SNAP, 16 / zoom);
      if (Math.abs(dx) > snap || Math.abs(dy) > snap) return;
      // Встык и ровно: тянутая половина подходит к неподвижной.
      updateState((st) => ({
        ...st,
        wall: {
          ...st.wall,
          items: st.wall.items.map((i) => {
            if (i.id === j.top)
              return id === j.top
                ? { ...i, x: bottom.x - JOIN_OFFSET.x, y: bottom.y - JOIN_OFFSET.y, rot: 0 }
                : { ...i, rot: 0 };
            if (i.id === j.bottom)
              return id === j.bottom
                ? { ...i, x: top.x + JOIN_OFFSET.x, y: top.y + JOIN_OFFSET.y, rot: 0 }
                : { ...i, rot: 0 };
            return i;
          }),
        },
      }));
      setTimeout(() => void useGame.getState().joinOnWall(j), reducedMotion() ? 0 : JOIN_PAUSE_MS);
    },
    [updateState],
  );
  const drop = useCallback(
    (id: string, x: number, y: number, at: { x: number; y: number }) => {
      setLive(null);
      setGhost(null);
      useCardDrop.getState().setOver(false);
      // Тянули выделенную — едут все выделенные (MS-D).
      const group = selectedRef.current;
      if (group.size > 1 && group.has(id)) {
        const was = useGame.getState().state?.wall.items.find((i) => i.id === id);
        if (was) updateState(moveItems([...group], x - was.x, y - was.y));
        return;
      }
      // Лист отпустили на поле открытой формы заключения — карточка «материал целиком» (K-A),
      // лист остаётся на стене, где висел.
      const f = folderFieldAt(at.x, at.y) && verdictActive();
      // Карточку человека отпустили на форму заключения (A-270): ответ «кто», карточка — на стене.
      if (f && id.startsWith('p:') && verdictActive()) {
        useVerdict.getState().addPerson(id);
        return;
      }
      const m = useGame.getState().materials.find((mm) => mm.id === id);
      if (f && m) {
        toVerdict(wholeCard(m));
        return;
      }
      // Выписка — опора в форме заключения (A-272, FM-A: «материал или выдержка»).
      const ex = useGame.getState().state?.excerpts?.find((x) => x.id === id);
      if (f && ex) {
        toVerdict(quoteCard(ex.material, ex.text));
        return;
      }
      updateState(moveItem(id, x, y));
      snapJoin(id);
    },
    [updateState, snapJoin],
  );
  // Лист тянут над открытой формой заключения: над ней идёт его призрак (поверх папки), поле
  // под курсором подсвечено (правка автора 09.11).
  const [ghost, setGhost] = useState<{ id: string; x: number; y: number } | null>(null);
  const onLive = useCallback(
    (id: string, dx: number, dy: number, at?: { x: number; y: number }) => {
      setLive(dx === 0 && dy === 0 ? null : { id, dx, dy });
      const drag = useCardDrop.getState();
      // Над формой заключения тянут и карточку человека (A-270).
      const material =
        !id.includes(':') || id.startsWith('x:') || (id.startsWith('p:') && verdictActive());
      const group = selectedRef.current.size > 1 && selectedRef.current.has(id);
      if (!at || !useGame.getState().folderOpen || !material || group || (dx === 0 && dy === 0)) {
        drag.setOver(false);
        setGhost(null);
        return;
      }
      drag.setOver(folderFieldAt(at.x, at.y));
      setGhost(overFolder(at.x, at.y) ? { id, x: at.x, y: at.y } : null);
    },
    [],
  );
  const activate = useCallback(
    (id: string) => {
      if (id.startsWith('n:')) setEditingNote(id);
      else if (id.startsWith('x:')) useGame.getState().openExcerpt(id);
      else if (id.startsWith('F:')) {
        // Папка из пачки — её листы из описи (RD-A, DS-A до отдельного документа).
        const f = folderOnWall(id, useGame.getState().materials);
        if (f?.doc) openViewer(f.doc);
        else if (f)
          openViewer(f.listing, undefined, {
            title: f.title,
            from: f.n,
            to: f.n + FOLDER_SHEETS - 1,
          });
      } else if (pieceOf(id)) {
        // Обрывок — его раздел в материале, откуда вынут (SRC-A).
        const p = pieceOf(id);
        if (p)
          openViewer(p.from, undefined, { title: p.title, from: 0, to: 0, section: p.section });
      } else if (useGame.getState().materials.find((m) => m.id === id)?.kind === 'bag')
        // Пакет личных вещей — в руки, как у стола (EB-A, OPEN-A).
        useGame.getState().hold({ type: 'bag', id });
      // Лист своей папки — читать её листы на стене подряд (RD-A).
      else useGame.getState().readWall(id);
    },
    [openViewer],
  );

  const pin: PinHandlers = useMemo(
    () => ({
      onPointerDown(e: PointerEvent<HTMLElement>, id: string) {
        if (e.button !== 0) return;
        e.stopPropagation();
        e.currentTarget.setPointerCapture(e.pointerId);
        pinDown.current = { x: e.clientX, y: e.clientY };
        setPull({ from: id, to: null });
      },
      onPointerMove(e: PointerEvent<HTMLElement>) {
        const cam = useGame.getState().state?.wall.camera;
        if (cam && e.currentTarget.hasPointerCapture(e.pointerId)) {
          const to = toWorld(e, cam);
          setPull((p) => (p ? { ...p, to } : p));
        }
      },
      onPointerUp(e: PointerEvent<HTMLElement>) {
        e.stopPropagation();
        const d = pinDown.current;
        pinDown.current = null;
        if (d && Math.abs(e.clientX - d.x) + Math.abs(e.clientY - d.y) <= CLICK_SLOP) {
          setPull((p) => (p ? { ...p, sticky: true } : p));
          return;
        }
        const target = wallItemAt(e.clientX, e.clientY);
        const p = pullRef.current;
        if (p && target && target !== p.from) updateState(addThread(p.from, target));
        setPull(null);
      },
      onPointerCancel() {
        setPull(null);
      },
    }),
    [updateState],
  );

  const showUndo = (text: string, e: MouseEvent, restore: () => void) => {
    const rect = el.current?.getBoundingClientRect();
    setUndo({
      text,
      restore,
      at: { x: e.clientX - (rect?.left ?? 0), y: e.clientY - (rect?.top ?? 0) },
    });
  };

  const unpinExcerpt = useCallback((id: string) => useGame.getState().unpinExcerpt(id), []);
  const deleteNote = useCallback(
    (id: string) => {
      const s = useGame.getState().state;
      const taken: TakenNote | null = s ? takeNote(id, s) : null;
      if (!taken) return;
      updateState(removeNote(id));
      const box = document
        .querySelector(`[data-wall-item="${CSS.escape(id)}"]`)
        ?.getBoundingClientRect();
      const rect = el.current?.getBoundingClientRect();
      setUndo({
        text: 'Записка снята',
        restore: () => updateState(restoreNote(taken)),
        at: { x: (box?.left ?? 0) - (rect?.left ?? 0), y: (box?.top ?? 0) - (rect?.top ?? 0) },
      });
    },
    [updateState],
  );

  // Стол ↔ стена — камера доски перетекает за время полёта камеры комнаты, без скачка; так же
  // плывёт к найденному поиском (новый wallFly).
  const camera = useCameraTween(
    wall ? (atDesk ? boardCamera(vp) : wall.camera) : NO_CAMERA,
    `${atDesk}:${wallFly}`,
    vp,
  );
  // Комната ставит пробку кадра за листами по камере, с которой доска показана сейчас (T-34).
  useLayoutEffect(() => {
    if (wall) showWallCamera(camera);
  });
  if (!wall) return null;

  const byId = new Map(materials.map((m) => [m.id, m]));
  const notes = new Map(wall.notes.map((n) => [n.id, n]));
  const excerpts = new Map((excerptList ?? []).map((x) => [x.id, x]));
  // Нити идут за вещью сразу, пока её тянут; тянут выделенную — за всеми выделенными.
  const shown = frame ? frame.hit : selected;
  const groupDrag = !!live && selected.size > 1 && selected.has(live.id);
  const moving = (id: string) => !!live && (live.id === id || (groupDrag && selected.has(id)));
  const at = new Map<string, At>();
  for (const i of wall.items) {
    const n = notes.get(i.id);
    const w = n ? (n.width ?? NOTE_STYLE[n.kind].width) : undefined;
    at.set(i.id, live && moving(i.id) ? { x: i.x + live.dx, y: i.y + live.dy, w } : { ...i, w });
  }
  const pullFrom = pull ? at.get(pull.from) : undefined;
  const editingThread = editing ? wall.threads.find((t) => t.id === editing.id) : undefined;

  /** Новая записка или ярлык: кнопка вещи — под точкой (x, y) стены; сразу правится. */
  const newNoteAt = (kind: Note['kind'], x: number, y: number) => {
    const id = `n:${newId()}`;
    updateState(addNote(kind, x - NOTE_STYLE[kind].width / 2, y - 12, id));
    setEditingNote(id);
  };
  const newNote = (kind: Note['kind']) => {
    const r = el.current?.getBoundingClientRect();
    const c = screenToWorld({ x: (r?.width ?? 0) / 2, y: (r?.height ?? 0) / 2 }, camera);
    const jitter = (wall.notes.length % 5) * 24;
    newNoteAt(kind, c.x + jitter, c.y - 80 + jitter);
  };
  /** Карточку можно взять и отпустить на доске — как в Miro; щелчок — в середину видимой стены. */
  const overWall = (pt: { x: number; y: number }) => {
    const top = document.elementFromPoint(pt.x, pt.y);
    return !!top?.closest('.wall .canvas');
  };
  const blankDown = (kind: Note['kind']) => (e: PointerEvent<HTMLButtonElement>) => {
    e.preventDefault();
    startGhostDrag(e.nativeEvent, {
      label: kind === 'label' ? 'Ярлык' : 'Записка',
      className: `drag-ghost-${kind}`,
      canDrop: overWall,
      onDrop: (pt) => {
        const r = el.current?.querySelector('.canvas')?.getBoundingClientRect();
        const cam = useGame.getState().state?.wall.camera;
        if (!r || !cam) return;
        const w = screenToWorld({ x: pt.x - r.left, y: pt.y - r.top }, cam);
        newNoteAt(kind, w.x, w.y);
      },
      onClick: () => newNote(kind),
    });
  };

  const render = (item: WallItem) => {
    const m = byId.get(item.id);
    const person = personById.get(item.id);
    const note = notes.get(item.id);
    let kind: string;
    let label: string;
    let content: ReactNode;
    let size: number | undefined;
    let width: number | undefined;
    let toolbar: ReactNode = null;
    const folder = item.id.startsWith('F:') ? folderOnWall(item.id, materials) : null;
    const excerpt = excerpts.get(item.id);
    const piece = pieceOf(item.id);
    if (piece) {
      // Обрывок, вынутый из материала (SRC-A): рваный край сверху — той же линией, что низ
      // половины, к которой он подходит (JN-A); правый край и угол обгорели.
      kind = 'piece';
      label = piece.title;
      content = (
        <>
          <span className="card-id">
            {piece.from} · п. {piece.key.split('/')[1]}
          </span>
          <span className="card-title">Половина листа, обгоревшая</span>
        </>
      );
    } else if (joinedNow.has(item.id) && m) {
      // Две половины, сведённые краями (MG-A): одна карточка, разрыв и обгоревший угол видны.
      kind = 'joined';
      label = `${m.id}. ${m.title}`;
      content = (
        <>
          <span className="joined-top" aria-hidden />
          <span className="joined-bottom" aria-hidden />
          <span className="card-id">{m.id}</span>
          <span className="card-title">{m.title}</span>
        </>
      );
    } else if (folder) {
      // Вынутая из пачки папка висит такой же, какой была в руках: картон, наклейка с кодом.
      kind = 'folder';
      label = folder.title;
      content = (
        <>
          <span className="folder-sticker">{folder.code}</span>
          <span className="card-title">Папка из пачки {folder.bundle}</span>
        </>
      );
    } else if (excerpt) {
      // Выписка (A-272, DB-B): каталожка — слова рукой следователя, внизу мелко источник;
      // щелчок по карточке — источник на этом месте (ссылки «открыть» нет: мелкая и лишняя, UX-13).
      // С бумаги (CMP-C) — полоска, вырезанная из листа: машинопись листа, а не рука следователя.
      kind = excerpt.place.kind === 'paper' ? 'strip' : 'excerpt';
      label = `Выписка: ${excerpt.text}`;
      content = (
        <>
          <span className="excerpt-text">{excerpt.text}</span>
          <span className="excerpt-source">{excerpt.source}</span>
        </>
      );
    } else if (m) {
      const isItem = isItemCard(m);
      kind = isItem ? 'item' : m.kind;
      label = `${m.id}. ${m.title}`;
      content = isItem ? (
        <>
          <span className="card-id">Изъято · {m.id}</span>
          <span className="card-title">{m.title}</span>
          <span className={`item-photo item-photo-${m.id}`} aria-hidden />
        </>
      ) : (
        <>
          <span className="card-id">{m.id}</span>
          <span className="card-title">{m.title}</span>
          {m.kind === 'disc' && <span className="paper-disc-window" aria-hidden />}
        </>
      );
    } else if (person) {
      kind = 'person';
      label = person.name;
      content = (
        <>
          <span className="person-photo" aria-hidden />
          <span className="person-name">{person.name}</span>
          <span className="person-role">{person.role}</span>
        </>
      );
    } else if (note) {
      kind = note.kind;
      size = note.size ?? NOTE_STYLE[note.kind].size;
      width = note.width ?? NOTE_STYLE[note.kind].width;
      if (editingNote === note.id) {
        const id = note.id;
        const step = (d: number) => () => updateState(styleNote(id, { size: (size ?? 16) + d }));
        toolbar = (
          // Кнопки не забирают фокус у поля ввода: правка продолжается.
          <div
            className="note-toolbar"
            role="toolbar"
            aria-label="Шрифт"
            data-testid="note-toolbar"
            style={{ scale: 1 / camera.zoom }}
            onPointerDown={(e) => e.stopPropagation()}
            onMouseDown={(e) => e.preventDefault()}
          >
            <button
              type="button"
              aria-label="Шрифт меньше"
              data-testid="font-down"
              onClick={step(-2)}
            >
              A−
            </button>
            <span className="note-toolbar-size" data-testid="font-size">
              {size}
            </span>
            <button type="button" aria-label="Шрифт больше" data-testid="font-up" onClick={step(2)}>
              A+
            </button>
          </div>
        );
      }
      label = note.kind === 'label' ? `Ярлык: ${note.text}` : `Записка: ${note.text}`;
      content =
        editingNote === note.id ? (
          <NoteEditor
            note={note}
            size={size}
            onDone={(text) => {
              // Пустая записка не висит (RV-22): стёрли текст — записки нет.
              updateState(text ? editNote(note.id, text) : removeNote(note.id));
              setEditingNote(null);
            }}
          />
        ) : (
          <span className="note-text" style={{ fontSize: size }}>
            {note.text}
          </span>
        );
    } else {
      return null;
    }
    return (
      <WallCard
        key={item.id}
        id={item.id}
        place={item}
        zoom={camera.zoom}
        kind={kind}
        label={label}
        onActivate={activate}
        onDrop={drop}
        onLive={onLive}
        pin={pin}
        onDelete={note ? deleteNote : excerpt ? unpinExcerpt : undefined}
        deleteLabel={excerpt ? 'Снять выписку' : undefined}
        hidden={ghost?.id === item.id}
        selected={shown.has(item.id)}
        found={foundId === item.id || fresh.has(item.id)}
        arriving={arriving.has(item.id)}
        follow={
          live && groupDrag && live.id !== item.id && selected.has(item.id)
            ? { x: live.dx, y: live.dy }
            : null
        }
        onSelect={toggleSelected}
        editing={editingNote === item.id}
        width={width}
        onResize={note ? (id, w) => updateState(styleNote(id, { width: w })) : undefined}
        toolbar={toolbar}
      >
        {content}
      </WallCard>
    );
  };

  return (
    <div className="wall" data-testid="view-wall" ref={el}>
      <Canvas
        camera={camera}
        onCameraChange={setCamera}
        className="wall-surface"
        bounds={WALL_BOUNDS}
        seen={WALL_SEEN}
        surface={WALL_BOUNDS}
        onBackgroundClick={() => setSelected(NONE)}
        onMarquee={onMarquee}
      >
        {wall.items.filter((i) => !waiting.has(i.id)).map(render)}
        <WallThreads
          at={at}
          threads={wall.threads}
          pulling={pullFrom && pull?.to ? { from: pinOf(pullFrom), to: pull.to } : null}
          onThreadClick={(id, e) => {
            const p = toWorld(e, camera);
            if (clickTimer.current) clearTimeout(clickTimer.current);
            clickTimer.current = setTimeout(() => setEditing({ id, at: p }), DOUBLE_CLICK_MS);
          }}
          onLabelClick={(id, e) => {
            if (clickTimer.current) clearTimeout(clickTimer.current);
            clickTimer.current = null;
            setEditing({ id, at: toWorld(e, camera) });
          }}
          onThreadDoubleClick={(id, e) => {
            if (clickTimer.current) clearTimeout(clickTimer.current);
            clickTimer.current = null;
            setEditing(null);
            const thread: Thread | undefined = wall.threads.find((t) => t.id === id);
            if (!thread) return;
            updateState(removeThread(id));
            showUndo('Нить удалена', e, () => updateState(restoreThread(thread)));
          }}
        />
        {editing && editingThread && (
          <input
            className="thread-label-input"
            data-testid="thread-label-input"
            aria-label="Подпись нити"
            defaultValue={editingThread.label}
            maxLength={200}
            // biome-ignore lint/a11y/noAutofocus: поле появляется по щелчку на нити — фокус ожидаем
            autoFocus
            style={{ translate: `${editing.at.x}px ${editing.at.y}px` }}
            onPointerDown={(e) => e.stopPropagation()}
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                updateState(labelThread(editingThread.id, e.currentTarget.value.trim()));
                setEditing(null);
              }
              if (e.key === 'Escape') {
                e.preventDefault();
                setEditing(null);
              }
            }}
            onBlur={(e) => {
              updateState(labelThread(editingThread.id, e.currentTarget.value.trim()));
              setEditing(null);
            }}
          />
        )}
      </Canvas>
      {frame && (
        <div
          className="wall-marquee"
          data-testid="wall-marquee"
          style={(() => {
            const r = el.current?.getBoundingClientRect();
            const { x0, y0, x1, y1 } = frame.m;
            return {
              left: Math.min(x0, x1) - (r?.left ?? 0),
              top: Math.min(y0, y1) - (r?.top ?? 0),
              width: Math.abs(x1 - x0),
              height: Math.abs(y1 - y0),
            };
          })()}
        />
      )}
      {/* Чистые карточки — стопкой у края доски: взять записку или ярлык. */}
      <div className="wall-blanks">
        <span className="wall-hint" data-testid="wall-hint">
          {trackpad
            ? 'Shift + протяжка — выделить несколько'
            : 'Правая кнопка — выделить несколько'}
        </span>
        <button
          type="button"
          className="wall-blank wall-blank-note"
          data-testid="new-note"
          onPointerDown={blankDown('note')}
          onClick={(e) => {
            // Мышь — через перетаскивание (щелчок без сдвига — там же); здесь — клавиатура.
            if (e.detail === 0) newNote('note');
          }}
        >
          Записка
        </button>
        <button
          type="button"
          className="wall-blank wall-blank-label"
          data-testid="new-label"
          onPointerDown={blankDown('label')}
          onClick={(e) => {
            if (e.detail === 0) newNote('label');
          }}
        >
          Ярлык
        </button>
      </div>
      {ghost &&
        createPortal(
          <div
            className={`drag-ghost drag-ghost-paper${useCardDrop.getState().over ? ' ghost-ok' : ''}`}
            data-testid="drag-ghost"
            style={{ translate: `${ghost.x}px ${ghost.y}px` }}
          >
            {byId.get(ghost.id)
              ? `${ghost.id} · ${byId.get(ghost.id)?.title}`
              : personById.get(ghost.id)?.name}
          </div>,
          document.body,
        )}
      {undo && (
        <div
          className="undo-toast"
          data-testid="undo-toast"
          style={{ left: undo.at.x, top: undo.at.y }}
        >
          {undo.text}
          <button
            type="button"
            onClick={() => {
              undo.restore();
              setUndo(null);
            }}
          >
            Вернуть
          </button>
        </div>
      )}
    </div>
  );
}
