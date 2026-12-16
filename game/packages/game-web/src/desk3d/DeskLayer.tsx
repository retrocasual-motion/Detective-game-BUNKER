import {
  CARD_H,
  CARD_W,
  CONTAINERS,
  type ContainerId,
  containerContents,
  type DeskItem,
  FOLDER_IDS,
  INVENTORY_ID,
  NEWSPAPER_ID,
  onWall,
  openedOf,
  START_STACK,
} from '@bunker/shared';
import { Canvas, events, invalidate } from '@react-three/fiber';
import { type RefObject, useEffect, useMemo, useRef, useState } from 'react';
import { screenToWorld } from '../canvas/math.ts';
import { watchGl } from '../glLost.tsx';
import { usePileLook } from '../hold/casefolder/pileLook.ts';
import type { Pose, Room } from '../room/camera.ts';
import { type DeskObject, envelopeSpot, folderLayer, stackSpot } from '../room/decor.ts';
import { shownCamera, useGame } from '../store.ts';
import {
  DEVICE_KIND,
  Desk,
  type DeskMaterial,
  FOLDER_PREFIX,
  type FolderOnDesk,
  isFolderPiece,
  type WallFit,
} from './Desk.tsx';
import { DeskDisc } from './DeskDisc.tsx';
import { DeskFolders } from './DeskFolder.tsx';
import { Occluders } from './Occluders.tsx';
import { SoftPace } from './SoftPace.tsx';

const NONE: readonly DeskItem[] = [];
/** Закрытая папка дела среди вещей следователя (`envelope-<папка>`). */
const isPileFolder = (key: string) =>
  key.startsWith('envelope-') && FOLDER_IDS.has(key.slice('envelope-'.length) as ContainerId);

/**
 * Цель щелчка — кнопка или поле страницы (стрелка, меню): 3D-стол её не берёт. Кнопки вещей
 * следователя (`.desk-spot`) и зона доски (`.face-zone`: щелчок по доске со стола — к стене) — не в
 * счёт: вещь перед ними ближе к глазу, решает луч (took.ts). Высокая вещь у стены (приёмник) на
 * экране заходит на доску — без этого щелчок по её верху уводил к стене.
 */
const isControl = (t: EventTarget | null) => {
  if (!(t instanceof Element)) return false;
  const c = t.closest('button, a, input, textarea, select, [role="button"]');
  return !!c && !c.classList.contains('desk-spot') && !c.classList.contains('face-zone');
};

/**
 * 3D-стол в комнате игры (MG-A, автор 24.11): прозрачный холст three.js поверх нарисованного стола,
 * в той же камере (`live` — поза RoomScene). Холст мышь не ловит — события идут через сцену
 * (`eventSource`), и кнопки страницы (предметы стола, стрелки, доска) остаются кнопками.
 */
export function DeskLayer({
  room,
  live,
  scene,
  objects,
  active,
  visible,
}: {
  room: Room;
  live: RefObject<Pose>;
  scene: RefObject<HTMLDivElement | null>;
  /** Вещи следователя на столе — как их рисует игра. */
  objects: DeskObject[];
  /** Стол в покое, ничего не открыто: вещи можно брать. */
  active: boolean;
  /** Стену смотрят плоско — холст скрыт. */
  visible: boolean;
}) {
  const items = useGame((g) => g.state?.desk ?? NONE);
  // Закрытые папки стопкой показывает 3D-стол моделями (T-39) — их нарисованный объём глубину не пишет.
  const pile = usePileLook();
  // Открытые папки, где ещё лежат листы (UNP-A), — вещи стола (автор 27.11): где лежат — `folderAt`,
  // иначе своё место в ряду.
  const foldersKey = useGame((g) => {
    const s = g.state;
    if (!s) return '';
    const onDesk = new Set((s.desk ?? []).map((d) => d.id));
    return CONTAINERS.filter(
      (c) =>
        FOLDER_IDS.has(c.id) && openedOf(s).includes(c.id) && c.files.some((id) => onDesk.has(id)),
    )
      .map((c) => {
        const at = s.folderAt?.[c.id];
        if (at) return `${c.id}@${at.x},${at.z},${at.rot},${at.layer}`;
        // Не двигали — своё место; оно зависит от порядка, в котором папки раскрывали (T-61).
        // Ближняя к игроку «книга» лежит на дальних: слой — по месту (все на одном слое лежали в
        // одной плоскости).
        const spot = stackSpot(c.id, s.opened) ?? [0, 0];
        return `${c.id}@${spot[0]},${spot[1]},0,${folderLayer(spot)}`;
      })
      .join('|');
  });
  const folders = useMemo<FolderOnDesk[]>(
    () =>
      foldersKey
        ? foldersKey.split('|').map((k) => {
            const [id = '', at] = k.split('@');
            const [x = 0, z = 0, rot, layer] = at ? at.split(',').map(Number) : [];
            return {
              id: `${FOLDER_PREFIX}${id}`,
              label: CONTAINERS.find((c) => c.id === id)?.label ?? id,
              x,
              z,
              rot: rot ?? 0,
              layer: layer ?? -1,
            };
          })
        : [],
    [foldersKey],
  );
  const hide = useGame((g) => g.folderReading);
  const list = useGame((g) => g.materials);
  const materials = useMemo(
    () =>
      new Map<string, DeskMaterial>(
        list.map((m) => [
          m.id,
          {
            title: m.title,
            kind: m.id === NEWSPAPER_ID ? 'newspaper' : (DEVICE_KIND[m.id] ?? m.kind),
            body: m.body,
          },
        ]),
      ),
    [list],
  );
  // Стол с клавиатуры (RV-12): у каждой вещи стола — невидимая кнопка; Tab — вещь подсвечена,
  // Enter — то же, что щелчок (лист — читать стопку, устройство — в руки, папка — её стопка).
  const [focusId, setFocusId] = useState<string | null>(null);
  const read = (id: string) =>
    isFolderPiece(id)
      ? useGame.getState().readFolder(id.slice(FOLDER_PREFIX.length) as ContainerId)
      : useGame.getState().readDesk(id);
  const keys = useMemo(
    () => [
      ...folders.map((f) => ({ id: f.id, label: `Папка «${f.label}»` })),
      ...items.map((it) => {
        const m = materials.get(it.id);
        return { id: it.id, label: m ? `${it.id}. ${m.title}` : it.id };
      }),
    ],
    [folders, items, materials],
  );
  const focusLabel = keys.find((k) => k.id === focusId)?.label;
  const pointer = useRef({ x: 0, y: 0 });
  const activeRef = useRef(active);
  activeRef.current = active;

  // Камера комнаты сдвинулась (переход стол ↔ стена) — кадр 3D-слою: он рисует по требованию.
  useEffect(() => {
    let raf = 0;
    let last = '';
    const watch = () => {
      const p = live.current;
      const key = p ? `${p.eye.join(',')}|${p.rx}|${p.ry}` : '';
      if (key !== last) {
        last = key;
        invalidate();
      }
      raf = requestAnimationFrame(watch);
    };
    raf = requestAnimationFrame(watch);
    return () => cancelAnimationFrame(raf);
  }, [live]);

  useEffect(() => {
    const move = (e: PointerEvent) => {
      pointer.current = { x: e.clientX, y: e.clientY };
      // Мышь у стола: кадр — на нажатие, отпускание и пока что-то держат (протяжка). Мышь просто
      // идёт над столом — кадр просит сама вещь, когда наведение на неё сменилось (`Desk`, onOver):
      // стол с моделями устройств не перерисовывается на каждое движение мыши (T-38).
      if (activeRef.current && (e.type !== 'pointermove' || e.buttons !== 0)) invalidate();
    };
    const on = ['pointermove', 'pointerdown', 'pointerup', 'pointercancel'] as const;
    for (const t of on) window.addEventListener(t, move, { capture: true });
    return () => {
      for (const t of on) window.removeEventListener(t, move, { capture: true });
    };
  }, []);

  // Карточка на доске (вид «Стол»: вся доска — boardCamera): размер и место — как у стены игры.
  const wallFit = useRef<WallFit>({ cardW: CARD_W, fit: (x, y) => ({ x, y }) });
  wallFit.current = {
    get cardW() {
      const st = useGame.getState().state;
      return CARD_W * (st ? shownCamera(st).zoom : 1);
    },
    fit: (x, y) => {
      const st = useGame.getState().state;
      if (!st) return { x, y };
      const cam = shownCamera(st);
      const w = screenToWorld({ x, y }, cam);
      const c = onWall(w.x - CARD_W / 2, w.y - CARD_H / 2);
      return { x: cam.x + (c.x + CARD_W / 2) * cam.zoom, y: cam.y + (c.y + CARD_H / 2) * cam.zoom };
    },
  };

  // Где ложится стопка листа (VZ-A, ST-B): на свою открытую папку; стартовые — своё место.
  const stackAt = (id: string) => {
    const c = CONTAINERS.find((cc) => cc.files.includes(id));
    // Папку двигали — стопка ложится на неё там, где она теперь (папка — сама вещь, сдвиг листа — тот
    // же, что от своего места).
    const st = useGame.getState().state;
    const moved = c ? st?.folderAt?.[c.id] : undefined;
    // Листы папки лежат на её задней обложке (сдвиг — свой, `Desk.tsx`).
    const book = !!c && FOLDER_IDS.has(c.id);
    if (moved) return { x: moved.x, z: moved.z, book };
    const at = stackSpot(
      id === INVENTORY_ID ? 'inventory' : START_STACK.includes(id) ? 'start' : (c?.id ?? null),
      st?.opened,
    );
    return at ? { x: at[0], z: at[1], book } : null;
  };
  const spillFrom = (id: string) => {
    const c = CONTAINERS.find((cc) => containerContents(cc).includes(id));
    if (!c) return null;
    const [x, z] = envelopeSpot(c.id, useGame.getState().state?.opened);
    return { x, z };
  };

  return (
    <div className="desk3d" style={{ visibility: visible ? 'visible' : 'hidden' }}>
      <Canvas
        flat
        // По требованию (D3-12): кадр — на ввод у стола, переход камеры, движение вещей; в покое и у
        // стены холст не рисует (в CI с программной графикой непрерывная отрисовка съедала процессор
        // и переход камеры не доигрывал).
        frameloop="demand"
        dpr={[1, 2]}
        gl={{ alpha: true, antialias: true }}
        onCreated={watchGl}
        style={{ pointerEvents: 'none' }}
        eventSource={scene as RefObject<HTMLElement>}
        eventPrefix="client"
        events={(store) => {
          const base = events(store);
          return {
            ...base,
            // Кнопки страницы — их, не стола; стол не в покое — вещи не берут.
            compute: (ev, state) => {
              state.pointer.set(
                (ev.clientX / state.size.width) * 2 - 1,
                -(ev.clientY / state.size.height) * 2 + 1,
              );
              state.raycaster.setFromCamera(state.pointer, state.camera);
              state.raycaster.far =
                activeRef.current && !isControl(ev.target) ? Number.POSITIVE_INFINITY : 0;
            },
          };
        }}
      >
        <SoftPace />
        <Occluders
          room={room}
          objects={objects}
          ghost={pile === 'code' ? undefined : isPileFolder}
        />
        <DeskDisc room={room} objects={objects} />
        <DeskFolders room={room} objects={objects} />
        <Desk
          room={room}
          pose={live}
          objects={objects}
          materials={materials}
          items={items}
          spillFrom={spillFrom}
          stackAt={stackAt}
          wallFit={wallFit}
          onRead={read}
          onSave={(next, placed) =>
            useGame.getState().updateState((s) => ({
              ...s,
              desk: next,
              ...(Object.keys(placed).length ? { folderAt: { ...s.folderAt, ...placed } } : {}),
            }))
          }
          folders={folders}
          hide={hide}
          focusId={active ? focusId : null}
          onHang={(id, at) => {
            const st = useGame.getState().state;
            if (!st) return;
            const w = screenToWorld(at, shownCamera(st));
            useGame.getState().hangFromDesk(id, w.x - CARD_W / 2, w.y - CARD_H / 2);
          }}
          pointer={pointer}
          enabled={activeRef}
          cursorEl={scene}
        />
      </Canvas>
      {active && (
        <fieldset className="desk-keys" aria-label="Вещи на столе">
          {keys.map((k) => (
            <button
              key={k.id}
              type="button"
              data-testid={`desk-key-${k.id}`}
              aria-label={k.label}
              onFocus={() => setFocusId(k.id)}
              onBlur={() => setFocusId((f) => (f === k.id ? null : f))}
              onClick={() => read(k.id)}
            />
          ))}
        </fieldset>
      )}
      {active && focusLabel && (
        <div className="desk-key-hint" aria-hidden>
          {focusLabel} · Enter — открыть
        </div>
      )}
    </div>
  );
}
