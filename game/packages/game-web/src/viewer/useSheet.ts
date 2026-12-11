import { type RefObject, useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { postAction } from '../api.ts';
import { zoomFactor } from '../input.ts';
import { OFFLINE } from '../lock.ts';
import { reducedMotion } from '../motion.ts';
import { useGame } from '../store.ts';
import { type Geom, placeSheet } from './place.ts';

/**
 * Лист в руках (этап 4b, решения автора 09.11) — без меню, всё руками:
 * - длинный документ — страницами, как бумага (PG-A): за листом стопка, щелчок по ней или по
 *   загнутому уголку — страница (и ←/→);
 * - документ не переворачивается и не вертится (FL-A): он «живой», как игровая карточка — чуть
 *   наклоняется к курсору, по бумаге скользит блик;
 * - масштаб RS-C (ART-83): лист открывается целиком; щелчок по листу или колесо — плавно до ширины
 *   чтения с точкой под курсором на той же высоте; колесо ведёт вниз по листу; правая кнопка — снова
 *   целиком;
 * - Ctrl + колесо или щипок — ближе к точке под курсором (глубоко — запрос «ОСМОТР | увеличить»
 *   движку, T-27); зажатое колесо — сдвинуть приближённое.
 */

/** Зазор между страницами в потоке колонок, px. */
const GAP = 64;
/** Приближение, после которого лист рассматривают «крупным планом». */
export const CLOSEUP_AT = 2.4;
const ZOOM_MAX = 4;
const ZOOM_STEP = 1.2;
/** Наклон «живого» листа к курсору, градусы по каждой оси. */
const TILT = 6;

export interface Zoom {
  s: number;
  tx: number;
  ty: number;
}

/**
 * Как назвать материал движку при крупном плане, если его номер правило не узнаёт (F5): папка
 * A-24, вынутая из пачки П-02 (L991), — правило крупного плана папки (L956) ищет «A-24 / П-02».
 */
const ZOOM_TARGET: Record<string, string> = { L991: 'L991 · папка A-24, пачка П-02' };

export function useSheet(
  materialId: string | null,
  refs: {
    zoom: RefObject<HTMLDivElement | null>;
    pages: RefObject<HTMLDivElement | null>;
    flow: RefObject<HTMLDivElement | null>;
  },
  /** Что открыто рядом с листом (панели): сменилось — место листа пересчитывается. */
  layoutKey = '',
) {
  // ── Страницы ──
  const [pageH, setPageH] = useState<number | null>(null);
  const [pages, setPages] = useState(1);
  const [page, setPage] = useState(0);
  const step = useCallback(() => (refs.pages.current?.clientWidth ?? 0) + GAP, [refs]);

  // Длинный документ — страницами: поток в колонки высотой со страницу.
  useLayoutEffect(() => {
    const flow = refs.flow.current;
    const box = refs.pages.current;
    if (!flow || !box) return;
    const measure = () => {
      const paper = box.closest('.viewer-paper') as HTMLElement | null;
      if (!paper) return;
      const cs = getComputedStyle(paper);
      const pad = Number.parseFloat(cs.paddingTop) + Number.parseFloat(cs.paddingBottom);
      // Страница — лист A4 по ширине листа: от окна не зависит, лист открывается целиком (RS-C).
      const h = Math.floor(paper.clientWidth * Math.SQRT2 - pad);
      flow.style.columnWidth = '';
      flow.style.height = '';
      // Высота текста — вместе с полями первого и последнего абзаца: они выходят за поток (схлопываются
      // наружу), и без них лист чуть длиннее страницы не делился и вылезал за край экрана.
      const natural = Math.max(flow.scrollHeight, box.scrollHeight);
      setPageH(natural > h + 2 ? h : null);
    };
    measure();
    window.addEventListener('resize', measure);
    // Текст вырос после первого замера (догрузились шрифты, перестроилась разметка) — лист без
    // страниц вылез бы за край экрана и встал не по центру (CI, письмо 01 пакета v3.4): пересчитать.
    // Только пока страниц нет: у страниц высота потока задана, его размер не меняется.
    const again = () => {
      if (!flow.style.height) measure();
    };
    const grew = new ResizeObserver(again);
    grew.observe(flow);
    void document.fonts?.ready.then(again);
    return () => {
      window.removeEventListener('resize', measure);
      grew.disconnect();
    };
  }, [refs]);

  useLayoutEffect(() => {
    const flow = refs.flow.current;
    const box = refs.pages.current;
    if (!flow || !box) return;
    if (pageH === null) {
      setPages(1);
      return;
    }
    flow.style.height = `${pageH}px`;
    flow.style.columnWidth = `${box.clientWidth}px`;
    flow.style.columnGap = `${GAP}px`;
    setPages(Math.max(1, Math.round((flow.scrollWidth + GAP) / step())));
  });

  const goTo = useCallback(
    (p: number) => {
      const n = Math.max(0, Math.min(pages - 1, p));
      setPage(n);
      // Новая страница — с её верха.
      setScroll(0);
      refs.pages.current?.scrollTo({ left: n * step(), behavior: 'auto' });
    },
    [pages, refs, step],
  );

  /** Страница, на которой сейчас точка (после поиска: подсветка прокрутила поток). */
  const snapToShown = useCallback(() => {
    const box = refs.pages.current;
    if (!box || pages < 2) return;
    goTo(Math.round(box.scrollLeft / step()));
  }, [goTo, pages, refs, step]);

  /** Лист — на странице, где точка потока с экранной координатой x (найденное поиском). */
  const showX = useCallback(
    (x: number) => {
      const flow = refs.flow.current;
      const box = refs.pages.current;
      if (!flow || !box || pages < 2) return;
      // Лист на экране в масштабе (целиком — мельче): шаг страниц — в его собственных пикселях.
      const k = box.offsetWidth ? box.getBoundingClientRect().width / box.offsetWidth : 1;
      goTo(Math.floor((x - flow.getBoundingClientRect().left) / (k || 1) / step()));
    },
    [goTo, pages, refs, step],
  );

  // Поток сдвинули не мы (Tab, браузер): лист ложится на ближайшую страницу.
  useEffect(() => {
    const box = refs.pages.current;
    if (!box) return;
    const onScroll = () => {
      const n = Math.round(box.scrollLeft / step());
      if (Math.abs(box.scrollLeft - n * step()) > 1) box.scrollLeft = n * step();
      setPage(n);
    };
    box.addEventListener('scroll', onScroll);
    return () => box.removeEventListener('scroll', onScroll);
  }, [refs, step]);

  // ── Живой лист (решение автора 09.11, FL-A + наклон «как карточка») ──
  // Документы не переворачиваются и не вертятся: водишь мышью над листом — он чуть наклоняется
  // к курсору и по бумаге скользит блик, как у игровой карточки. Пока зажата кнопка (выделение),
  // при приближении и при «уменьшить движение» — лист ровный.
  const [tilt, setTilt] = useState({ x: 0, y: 0, gx: 50, gy: 30 });
  const pressed = useRef(false);

  // Ответ движка на действие — один раз на цель; дальше — тот же.
  const answers = useRef(new Map<string, Promise<string>>());

  const ask = useCallback((target: string, value: string): Promise<string> => {
    const key = `${target}|${value}`;
    let got = answers.current.get(key);
    if (!got) {
      got = postAction('ОСМОТР', target, value)
        .then((r) => {
          if (r.released.length) useGame.getState().addReleased(r.released);
          return r.quiet ? '' : r.reply;
        })
        // Сбой сети — не «тут ничего нет» (RV-25): ответ не запоминается, следующее приближение
        // спросит снова; игроку — та же строка, что у замков.
        .catch(() => {
          answers.current.delete(key);
          return OFFLINE;
        });
      answers.current.set(key, got);
    }
    return got;
  }, []);

  // ── Место листа: целиком или в окне чтения (RS-C) ──
  const [mode, setMode] = useState<'whole' | 'read'>('whole');
  const [scroll, setScroll] = useState(0);
  const [geom, setGeom] = useState<Geom | null>(null);
  /** Режим только что сменился — лист едет плавно (остальное — сразу за колесом). */
  const [gliding, setGliding] = useState(false);
  const glideTimer = useRef(0);
  const glide = useCallback(() => {
    if (reducedMotion()) return;
    setGliding(true);
    window.clearTimeout(glideTimer.current);
    glideTimer.current = window.setTimeout(() => setGliding(false), 340);
  }, []);
  useEffect(() => () => window.clearTimeout(glideTimer.current), []);

  // biome-ignore lint/correctness/useExhaustiveDependencies: layoutKey — повод перемерить поля
  useLayoutEffect(() => {
    const el = refs.zoom.current;
    const view = el?.closest('.viewer') as HTMLElement | null;
    if (!el || !view) return;
    const measure = () => {
      const vs = getComputedStyle(view);
      const next: Geom = {
        w: el.offsetWidth,
        h: el.offsetHeight,
        vw: view.clientWidth,
        vh: view.clientHeight,
        padL: Number.parseFloat(vs.paddingLeft) || 0,
        padR: Number.parseFloat(vs.paddingRight) || 0,
      };
      setGeom((g) =>
        g &&
        g.w === next.w &&
        g.h === next.h &&
        g.vw === next.vw &&
        g.vh === next.vh &&
        g.padL === next.padL &&
        g.padR === next.padR
          ? g
          : next,
      );
    };
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    ro.observe(view);
    // Поля под панели (блокнот, поиск, заключение) меняются классом — без изменения размера окна.
    const mo = new MutationObserver(measure);
    mo.observe(view, { attributes: true, attributeFilter: ['class'] });
    return () => {
      ro.disconnect();
      mo.disconnect();
    };
  }, [refs, layoutKey]);

  const place = geom ? placeSheet(geom, mode, scroll) : null;
  const placeNow = useRef(place);
  placeNow.current = place;
  const geomNow = useRef(geom);
  geomNow.current = geom;

  // ── Приближение (Ctrl + колесо, щипок) ──
  const [zoom, setZoom] = useState<Zoom>({ s: 1, tx: 0, ty: 0 });
  const [closeup, setCloseup] = useState<string | null>(null);

  /** К ширине чтения: точка листа под курсором остаётся на той же высоте (RS-C). */
  const toRead = useCallback(
    (clientY: number) => {
      const p = placeNow.current;
      const g = geom;
      const view = refs.zoom.current?.closest('.viewer') as HTMLElement | null;
      if (!p || !g || !view || p.fits || mode === 'read') return;
      const y = clientY - view.getBoundingClientRect().top;
      const onSheet = Math.max(0, Math.min(g.h, (y - p.y) / p.s));
      setMode('read');
      setScroll(onSheet * p.sR - (y - p.readTop));
      // В окне чтения лист ровный.
      setTilt((t) => ({ ...t, x: 0, y: 0 }));
      glide();
    },
    [geom, mode, refs, glide],
  );

  const zoomNow = useRef(zoom);
  zoomNow.current = zoom;
  /**
   * Показать место листа (найденное поиском, строка выписки): окно чтения встаёт так, чтобы точка с
   * экранной высотой `clientY` была в его верхней трети; без плавного хода — лист так открывается.
   */
  const reveal = useCallback(
    (clientY: number) => {
      const p = placeNow.current;
      const g = geomNow.current;
      const z = zoomNow.current;
      const view = refs.zoom.current?.closest('.viewer') as HTMLElement | null;
      if (!p || !g || !view || p.fits) return;
      const y = (clientY - view.getBoundingClientRect().top - z.ty) / z.s;
      const onSheet = Math.max(0, Math.min(g.h, (y - p.y) / p.s));
      setZoom({ s: 1, tx: 0, ty: 0 });
      setMode('read');
      setScroll(onSheet * p.sR - p.readH / 3);
      setTilt((t) => ({ ...t, x: 0, y: 0 }));
    },
    [refs],
  );

  /** Колесо без Ctrl: целиком → к ширине чтения; дальше — вниз и вверх по листу. */
  const onScroll = (clientY: number, dy: number) => {
    const p = placeNow.current;
    if (!p || p.fits) return;
    if (mode === 'whole') {
      toRead(clientY);
      return;
    }
    setScroll(Math.max(0, Math.min(p.max, p.scroll + dy)));
  };

  /** Где приближают — крупный план того, что под курсором (4b-2a). */
  const zoomPoint = useRef<{ x: number; y: number } | null>(null);
  /** `zoom` — сила прокрутки в пикселях (> 0 — отдалить): приближение плавное (TP-C). */
  const onWheel = (clientX: number, clientY: number, zoom: number) => {
    const el = refs.zoom.current;
    const view = el?.closest('.viewer') as HTMLElement | null;
    if (!el || !view) return;
    // Приближают с листа целиком — сначала к ширине чтения, от неё и счёт.
    if (mode === 'whole' && placeNow.current && !placeNow.current.fits) {
      toRead(clientY);
      return;
    }
    zoomPoint.current = { x: clientX, y: clientY };
    const r = view.getBoundingClientRect();
    const cx = clientX - r.left;
    const cy = clientY - r.top;
    setZoom((z) => {
      const s2 = Math.max(1, Math.min(ZOOM_MAX, z.s * zoomFactor(zoom, ZOOM_STEP)));
      if (s2 === 1) return { s: 1, tx: 0, ty: 0 };
      // Точка под курсором остаётся под курсором.
      const k = s2 / z.s;
      return { s: s2, tx: cx - (cx - z.tx) * k, ty: cy - (cy - z.ty) * k };
    });
  };

  /**
   * Нажали колесо (без протяжки) — крупный план в точке под курсором, ещё раз — обратно к ширине
   * чтения. Путь без клавиатуры (UX-1): то же, что Ctrl + колесо до упора. С листа целиком — сразу и
   * к ширине чтения, и ближе: точка листа остаётся под курсором.
   */
  const closer = (clientX: number, clientY: number) => {
    const g = geomNow.current;
    const p = placeNow.current;
    const view = refs.zoom.current?.closest('.viewer') as HTMLElement | null;
    if (!g || !p || !view) return;
    if (zoomNow.current.s > 1) {
      setZoom({ s: 1, tx: 0, ty: 0 });
      return;
    }
    const r = view.getBoundingClientRect();
    const cx = clientX - r.left;
    const cy = clientY - r.top;
    // Где точка окажется при ширине чтения (лист целиком сначала разворачивается в чтение).
    let at = { x: cx, y: cy };
    if (mode === 'whole' && !p.fits) {
      const px = (cx - p.x) / p.s;
      const py = Math.max(0, Math.min(g.h, (cy - p.y) / p.s));
      const want = py * p.sR - (cy - p.readTop);
      const read = placeSheet(g, 'read', want);
      setMode('read');
      setScroll(want);
      at = { x: read.x + px * read.s, y: read.y + py * read.s };
    }
    setTilt((t) => ({ ...t, x: 0, y: 0 }));
    zoomPoint.current = { x: clientX, y: clientY };
    setZoom({ s: CLOSEUP_AT, tx: cx - CLOSEUP_AT * at.x, ty: cy - CLOSEUP_AT * at.y });
    glide();
  };

  const near = zoom.s >= CLOSEUP_AT;
  // Крупный план спрашивает движок о том, что под курсором: у части листа своя цель
  // (`data-osmotr-target`, действие — `data-osmotr-value`, по умолчанию «увеличить»): торец пачки,
  // строка описи пачки (4b-2a). Иначе — весь материал, как раньше.
  const [focus, setFocus] = useState<{ target: string; value: string } | null>(null);
  // biome-ignore lint/correctness/useExhaustiveDependencies: цель — после каждого шага колеса (zoom)
  useEffect(() => {
    if (!near || !materialId) {
      setFocus(null);
      return;
    }
    const p = zoomPoint.current;
    const part = p
      ? document
          .elementsFromPoint(p.x, p.y)
          .map((e) => e.closest<HTMLElement>('[data-osmotr-target]'))
          .find((e) => e !== null)
      : null;
    const next = part?.dataset.osmotrTarget
      ? { target: part.dataset.osmotrTarget, value: part.dataset.osmotrValue ?? 'увеличить' }
      : { target: ZOOM_TARGET[materialId] ?? materialId, value: 'увеличить' };
    setFocus((cur) => (cur && cur.target === next.target && cur.value === next.value ? cur : next));
  }, [near, zoom, materialId]);
  useEffect(() => {
    if (!focus) {
      setCloseup(null);
      return;
    }
    let live = true;
    void ask(focus.target, focus.value).then((t) => {
      if (live) setCloseup(t || null);
    });
    return () => {
      live = false;
    };
  }, [focus, ask]);

  /** Мышь над листом: край под курсором чуть приподнимается к игроку (до TILT°), блик — там, где курсор; уголок под мышью не уезжает. */
  const onHover = (clientX: number, clientY: number, buttons: number) => {
    pressed.current = buttons !== 0;
    const el = refs.zoom.current;
    if (!el || pressed.current) return;
    // Наклон — у листа целиком; в окне чтения и при приближении лист ровный.
    const flat = zoom.s !== 1 || (mode === 'read' && !placeNow.current?.fits);
    if (flat || reducedMotion()) {
      setTilt((t) => (t.x || t.y ? { ...t, x: 0, y: 0 } : t));
      return;
    }
    const r = el.getBoundingClientRect();
    const nx = Math.max(-1, Math.min(1, ((clientX - r.left) / r.width) * 2 - 1));
    const ny = Math.max(-1, Math.min(1, ((clientY - r.top) / r.height) * 2 - 1));
    setTilt({
      x: ny * TILT,
      y: -nx * TILT,
      gx: Math.round(((nx + 1) / 2) * 100),
      gy: Math.round(((ny + 1) / 2) * 100),
    });
  };
  /** Мышь ушла из окна — лист ложится ровно. */
  const onLeave = () => setTilt((t) => ({ ...t, x: 0, y: 0 }));

  // Лист следит за мышью по всему окну, а не только над просмотрщиком: папка запроса и
  // кнопки лежат поверх — над ними лист помнит, где мышь, и не ложится ровно (правка автора 09.11).
  const hover = useRef(onHover);
  hover.current = onHover;
  useEffect(() => {
    const move = (e: globalThis.PointerEvent) => hover.current(e.clientX, e.clientY, e.buttons);
    const out = () => setTilt((t) => ({ ...t, x: 0, y: 0 }));
    window.addEventListener('pointermove', move);
    document.documentElement.addEventListener('mouseleave', out);
    return () => {
      window.removeEventListener('pointermove', move);
      document.documentElement.removeEventListener('mouseleave', out);
    };
  }, []);

  /** Зажатое колесо — сдвинуть приближённый лист (правка автора 10.11). */
  const pan = (dx: number, dy: number) =>
    setZoom((z) => (z.s === 1 ? z : { ...z, tx: z.tx + dx, ty: z.ty + dy }));

  /** Правая кнопка — снова целиком, без приближения (RS-C; правка автора 10.11). */
  const reset = () => {
    setZoom({ s: 1, tx: 0, ty: 0 });
    if (mode !== 'whole') {
      setMode('whole');
      setScroll(0);
      glide();
    }
    onLeave();
  };

  // Лист сменил страницу или размер — прокрутка не дальше конца.
  const reading = mode === 'read' && !!place && !place.fits;
  // Итоговое место: лист (x, y, s) и поверх — приближение от точки курсора.
  const transform = place
    ? `translate(${zoom.tx + zoom.s * place.x}px, ${zoom.ty + zoom.s * place.y}px) scale(${place.s * zoom.s})`
    : 'none';

  return {
    pages,
    page,
    goTo,
    snapToShown,
    showX,
    paged: pageH !== null,
    tilt,
    zoom,
    onWheel,
    onScroll,
    toRead,
    reveal,
    closer,
    pan,
    closeup,
    reset,
    /** Лист в окне чтения (SH-2): обрезан сверху и снизу, колесо ведёт по нему. */
    reading,
    /** Лист виден целиком и ждёт щелчка — «к ширине чтения». */
    whole: mode === 'whole' && !!place && !place.fits,
    place,
    transform,
    gliding,
    ready: place !== null,
  };
}
