import { NOTEBOOK_MAX, NOTEBOOK_OWNER_MAX, roomUrl } from '@bunker/shared';
import {
  type CSSProperties,
  type MouseEvent,
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  useSyncExternalStore,
} from 'react';
import { createPortal } from 'react-dom';
import { useEscLayer } from '../esc.ts';
import { reducedMotion } from '../motion.ts';
import { useGame } from '../store.ts';
import {
  ARRIVE_MS,
  arcFrames,
  arriveAway,
  arriveTimeAt,
  bookBox,
  canNext,
  FADE_MS,
  FLIP_MS,
  firstAtLine,
  LEAVE_MS,
  LOW_H,
  lastAtLine,
  lastWrittenPage,
  leaveAway,
  leaveFrames,
  leaveTimeAt,
  notebookText,
  PAGE_LINES,
  padTo,
  pageCount,
  SIZES,
  shiftOf,
  trimTail,
} from './notebookPages.ts';
import { setNotebookSize, useNotebookSize } from './notebookSize.ts';

/**
 * Блокнот следователя — служебная книжка (правки автора 11.11 и 27.11; DV-A, T-41): файлы устройств
 * на стену не переносятся — что важно, игрок записывает сам. Открывается только кнопкой «Блокнот»:
 * книжка приходит по дуге из-за правого нижнего края (AR-C2) и ложится поверх всего — листа, вещи
 * в руках, ноутбука. В самый первый раз приходит закрытой: на табличке обложки пишут имя. Пишут на
 * строках бумаги, на любой (щёлкнул ниже записи — курсор на этой строке); страница видна целиком,
 * прокрутки нет — листают, как настоящую книжку; почерк трёх размеров, запись перетекает по
 * страницам. Игра записи не читает (P-1). Клавиши остаются в блокноте: цифры не рисуют ключ
 * ноутбука, стрелки не листают лист; Esc закрывает только блокнот; PageUp / PageDown — страницы.
 */
export function Notebook() {
  const open = useGame((g) => g.notebookOpen);
  const hasState = useGame((g) => g.state !== null);
  // Имя на обложке: значения ещё нет — книжку не открывали, она приходит закрытой.
  const owner = useGame((g) => g.state?.notebookOwner);
  const size = useNotebookSize();
  const box = useBookBox();
  // Книжка на экране, пока открыта и пока уходит.
  const [shown, setShown] = useState(false);
  if (open && !shown) setShown(true);
  const [name, setName] = useState('');
  // Страница пришла на смену обложке — проявляется, а не прилетает заново.
  const [turned, setTurned] = useState(false);
  const [foot, setFoot] = useState<HTMLDivElement | null>(null);
  const book = useRef<HTMLElement>(null);
  const anim = useRef<Animation | null>(null);
  /** Уход — своя анимация поверх прихода: книжка трогается сразу и разгоняется (T-60). */
  const leave = useRef<Animation | null>(null);
  const cover = owner === undefined;
  // Фото ещё грузится (блокнот открыли в первые секунды) — книжка ждёт его за краем экрана.
  const pending = useShotState(shotName(cover ? 'cover' : 'page', box.h)) === 'wait';

  const close = () => {
    const g = useGame.getState();
    // Пустые строки в конце не копятся.
    const t = notebookText(g.state);
    if (t !== trimTail(t)) saveText(trimTail(t));
    // Книжка ещё уходит, а клавиши уже принадлежат игре: курсор из записи убирается сразу.
    const at = document.activeElement;
    if (at instanceof HTMLElement && book.current?.contains(at)) at.blur();
    g.setNotebookOpen(false);
  };
  useEscLayer(open, close);

  // Фото книжки и почерк — заранее, чтобы первый приход был таким же, как второй.
  useEffect(() => {
    if (!hasState) return;
    const t = window.setTimeout(() => {
      loadShot(shotName('page', box.h));
      if (cover) loadShot(shotName('cover', box.h));
      loadHand();
    }, 300);
    return () => clearTimeout(t);
  }, [hasState, cover, box.h]);

  // Приход — 0,45 с по дуге; уход — той же дугой своим ходом (ниже). «Меньше движения» — одно
  // проявление, обратно оно же задом наперёд.
  // biome-ignore lint/correctness/useExhaustiveDependencies: дуга строится один раз, когда книжка появилась
  useLayoutEffect(() => {
    const el = book.current;
    if (!shown || !el) return;
    const still = reducedMotion();
    const a = el.animate(still ? [{ opacity: 0 }, { opacity: 1 }] : arcFrames(box.u), {
      duration: still ? FADE_MS : ARRIVE_MS,
      easing: 'linear',
      fill: 'both',
    });
    anim.current = a;
    a.onfinish = () => {
      if (a.playbackRate < 0) {
        setShown(false);
        setTurned(false);
        setName('');
      }
    };
    return () => {
      a.cancel();
      anim.current = null;
      leave.current?.cancel();
      leave.current = null;
    };
  }, [shown]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: ход меняется только при открытии, закрытии и приходе фото
  useEffect(() => {
    const a = anim.current;
    const el = book.current;
    if (!a || !el) return;
    if (reducedMotion()) {
      if (open && pending) {
        a.pause();
        a.currentTime = 0;
        return;
      }
      a.playbackRate = open ? 1 : -1;
      a.play();
      return;
    }
    const out = leave.current;
    if (open) {
      // Вернули посреди ухода — приход продолжается с того места дуги, где книжка сейчас.
      let from: number | null = null;
      if (out) {
        from = arriveTimeAt(leaveAway(Number(out.currentTime ?? 0) / LEAVE_MS));
        out.cancel();
        leave.current = null;
      }
      if (pending) {
        a.pause();
        a.currentTime = 0;
        return;
      }
      if (from !== null) {
        if (from >= 1) {
          a.finish();
          return;
        }
        a.currentTime = from * ARRIVE_MS;
      }
      // Уже лежит на месте — заново не прилетает.
      if (a.playState !== 'finished') a.play();
      return;
    }
    if (out) return;
    // Уходит с того места, где была (закрыли посреди прихода — не с начала).
    const away = arriveAway(Number(a.currentTime ?? 0) / ARRIVE_MS);
    a.pause();
    const l = el.animate(leaveFrames(box.u), {
      duration: LEAVE_MS,
      easing: 'linear',
      fill: 'forwards',
    });
    l.currentTime = leaveTimeAt(away) * LEAVE_MS;
    l.onfinish = () => {
      setShown(false);
      setTurned(false);
      setName('');
    };
    leave.current = l;
  }, [open, pending]);

  if (!hasState) return null;
  const openPage = () => {
    setTurned(true);
    useGame
      .getState()
      .updateState((s) => ({ ...s, notebookOwner: name.trim().slice(0, NOTEBOOK_OWNER_MAX) }));
  };
  const vars = {
    '--nb-k': SIZES[size],
    '--nb-shift': shiftOf(SIZES[size] ?? 0),
  } as CSSProperties;

  return (
    <div className={`notebook${open ? ' notebook-open' : ''}`} style={vars}>
      <button
        type="button"
        className="h1-btn h1-bracket notebook-tab"
        data-testid="notebook-tab"
        aria-expanded={open}
        onClick={() => (open ? close() : useGame.getState().setNotebookOpen(true))}
      >
        Блокнот
      </button>
      {/* Левый край открытой страницы: по нему лист и устройства встают в свободное место. */}
      <div className="notebook-anchor" aria-hidden />
      {/* Счётчик страниц и размер почерка — на нижней строке, пока книжка открыта. */}
      <div className="notebook-foot-row" ref={setFoot} />
      {shown && (
        <section
          ref={book}
          className={`notebook-book${cover ? ' notebook-closed' : ''}${turned ? ' notebook-turned' : ''}`}
          data-testid="notebook"
          aria-label="Блокнот следователя"
          inert={!open}
          onKeyDown={(e) => {
            if (!open) return;
            e.stopPropagation();
            if (e.key === 'Escape') close();
          }}
        >
          {cover ? (
            <Cover box={box} name={name} setName={setName} onOpen={openPage} />
          ) : (
            <Sheet box={box} size={size} open={open} foot={foot} />
          )}
        </section>
      )}
    </div>
  );
}

type Box = ReturnType<typeof bookBox>;

const saveText = (t: string) =>
  useGame.getState().updateState((s) => ({ ...s, notebook: t, notebookPages: undefined }));

/** Закрытая книжка: на табличке пишут имя; щелчок по обложке или Enter — открыть. */
function Cover({
  box,
  name,
  setName,
  onOpen,
}: {
  box: Box;
  name: string;
  setName: (v: string) => void;
  onOpen: () => void;
}) {
  const shot = useShot('cover', box.h);
  const field = useRef<HTMLInputElement>(null);
  useEffect(() => {
    field.current?.focus({ preventScroll: true });
  }, []);
  return (
    <div className="notebook-cover" data-testid="notebook-cover">
      {shot ? (
        <img className="notebook-shot" src={shot} alt="" draggable={false} decoding="sync" />
      ) : (
        // Фото нет (CI, чужая машина) — обложка и табличка кодом.
        <div className="notebook-stub notebook-stub-cover" aria-hidden>
          <div className="notebook-stub-label">
            <b>Служебная книжка</b>
            <span>Имя</span>
            <span>№</span>
          </div>
        </div>
      )}
      <button
        type="button"
        className="notebook-cover-open"
        data-testid="notebook-cover-open"
        aria-label="Открыть блокнот"
        onClick={onOpen}
      />
      <input
        ref={field}
        className="notebook-owner"
        data-testid="notebook-owner"
        aria-label="Имя на обложке"
        maxLength={NOTEBOOK_OWNER_MAX}
        spellCheck={false}
        autoComplete="off"
        value={name}
        onChange={(e) => setName(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter') {
            e.preventDefault();
            onOpen();
          }
        }}
      />
    </div>
  );
}

/** Раскрытая страница: запись на строках бумаги, номер страницы, листание. */
function Sheet({
  box,
  size,
  open,
  foot,
}: {
  box: Box;
  size: number;
  open: boolean;
  foot: HTMLDivElement | null;
}) {
  // Только записи блокнота: подписка на всё состояние перерисовывала блокнот на каждый сдвиг
  // стены и каждое сохранение (R2-09, R3-07).
  const text = useGame((g) => notebookText(g.state));
  const shot = useShot('page', box.h);
  const hand = useHand();
  // Сколько строк занимает запись целиком и до последнего знака (без пустых строк в конце).
  const [lines, setLines] = useState({ all: 1, written: 0 });
  // Открыли — на последней странице с записью; до первого замера страницы нет.
  const [page, setPage] = useState<number | null>(null);
  const area = useRef<HTMLTextAreaElement>(null);
  const mirror = useRef<HTMLDivElement>(null);
  const clip = useRef<HTMLDivElement>(null);
  /** Курсор поставила игра (перелистнули) — страница за ним не пересчитывается. */
  const pinned = useRef<number | null>(null);
  const started = useRef(false);
  const dragging = useRef(false);
  // Лист, который сейчас переворачивается (правка автора 16.12, T-60).
  const [flip, setFlip] = useState<Flip | null>(null);
  const flipNo = useRef(0);
  const { line } = box;
  const at = page ?? 0;
  const pages = Math.max(pageCount(lines.all), at + 1);

  /** Сколько строк займёт текст на бумаге (с переносом по словам) — меряет невидимая копия. */
  const linesOf = (t: string) => {
    const m = mirror.current;
    if (!m) return Math.max(1, t.split('\n').length);
    m.textContent = `${t}​`;
    return Math.max(1, Math.round(m.offsetHeight / line));
  };
  /**
   * Строка, на которой стоит курсор после k знаков, — строка знака, перед которым он стоит
   * (T-53). Мерить высоту текста до курсора нельзя: слово в начале перенесённой строки целиком
   * уходит вниз, а его начало или пробел перед ним ещё помещаются строкой выше — страница
   * отставала от курсора на строку. Знак обёрнут в невидимой копии, строку даёт его место в
   * разметке (поворот книжки при появлении на него не влияет).
   */
  const lineAt = (t: string) => (k: number) => {
    const m = mirror.current;
    const at = Math.min(Math.max(k, 0), t.length);
    if (!m) return t.slice(0, at).split('\n').length - 1;
    const mark = document.createElement('span');
    const code = t.codePointAt(at);
    mark.textContent = code === undefined ? '​' : String.fromCodePoint(code);
    const rest = at < t.length ? `${t.slice(at + mark.textContent.length)}​` : '';
    m.replaceChildren(t.slice(0, at), mark, rest);
    return Math.max(0, Math.floor((mark.offsetTop + mark.offsetHeight / 2) / line));
  };

  // biome-ignore lint/correctness/useExhaustiveDependencies: перемер — при смене текста, почерка, окна и шрифта
  useLayoutEffect(() => {
    const all = linesOf(text);
    const cut = trimTail(text);
    const written = cut ? (cut.length === text.length ? all : linesOf(cut)) : 0;
    setLines((v) => (v.all === all && v.written === written ? v : { all, written }));
    const a = area.current;
    if (a) a.scrollTop = 0;
    if (!started.current) {
      // Открыли — на последней странице с записью, курсор в её конце (у нового поля он в начале
      // и увёл бы на первую страницу).
      started.current = true;
      a?.setSelectionRange(cut.length, cut.length);
      pinned.current = cut.length;
      setPage(lastWrittenPage(written));
    }
  }, [text, size, line, hand]);

  /**
   * Перелистнуть: вперёд — лист с прежней страницей уходит к корешку и открывает новую; назад —
   * прежний лист возвращается от корешка и ложится поверх. `was` — запись, какой она была на
   * прежней странице. «Меньше движения» — страница меняется сразу.
   */
  const turn = (to: number, was: string, now: string) => {
    if (page !== null && to !== page && !reducedMotion()) {
      flipNo.current += 1;
      setFlip({ id: flipNo.current, from: page, to, was, now });
    }
    setPage(to);
  };
  useEffect(() => {
    if (!flip) return;
    const t = window.setTimeout(() => setFlip(null), FLIP_MS + 40);
    return () => clearTimeout(t);
  }, [flip]);

  /** Страница — та, где курсор: дописали строку до конца страницы — открылась следующая. */
  const follow = (turning = true) => {
    const a = area.current;
    if (!a || dragging.current) return;
    const k = a.selectionDirection === 'backward' ? a.selectionStart : a.selectionEnd;
    if (pinned.current === k) return;
    pinned.current = null;
    if (clip.current) clip.current.scrollTop = 0;
    const to = Math.floor(lineAt(a.value)(k) / PAGE_LINES);
    if (turning) turn(to, a.value, a.value);
    else setPage(to);
  };
  // Сменили почерк или окно — запись перетекла; остаёмся там, где курсор.
  const laid = useRef(false);
  // biome-ignore lint/correctness/useExhaustiveDependencies: только при смене почерка, окна и шрифта
  useLayoutEffect(() => {
    if (!laid.current) {
      laid.current = true;
      return;
    }
    pinned.current = null;
    // Запись перетекла сама — лист не переворачивается.
    follow(false);
  }, [size, line, hand]);

  useEffect(() => {
    if (open) area.current?.focus({ preventScroll: true });
  }, [open]);
  useEffect(() => {
    const up = () => {
      if (!dragging.current) return;
      dragging.current = false;
      follow();
    };
    window.addEventListener('mouseup', up);
    return () => window.removeEventListener('mouseup', up);
  });

  const go = (i: number) => {
    const a = area.current;
    if (!a || page === null || i < 0 || i === at) return;
    if (i > at && !canNext(at, lines.all, lines.written)) return;
    const was = a.value;
    let t = was;
    // Ушли назад с чистой страницы — её пустые строки не остаются.
    if (i < at && t !== trimTail(t)) t = trimTail(t);
    const all = linesOf(t);
    let caret: number;
    if (i * PAGE_LINES > all - 1) {
      // Чистая страница за записью: курсор — на её первой строке.
      const padded = padTo(t, all, i * PAGE_LINES);
      if (padded === null) return;
      t = padded;
      caret = t.length;
    } else {
      // Курсор — в конце записи на этой странице.
      const of = lineAt(t);
      const start = i === 0 ? 0 : firstAtLine(t.length, of, i * PAGE_LINES);
      caret = lastAtLine(t.length, of, i * PAGE_LINES + PAGE_LINES - 1);
      while (caret > start && /\s/.test(t[caret - 1] ?? '')) caret--;
    }
    if (t !== a.value) {
      a.value = t;
      saveText(t);
    }
    a.focus({ preventScroll: true });
    a.setSelectionRange(caret, caret);
    pinned.current = caret;
    turn(i, was, t);
  };

  // Щелчок ниже записи — курсор на той строке, куда щёлкнули (как ручкой по бумаге). Браузер,
  // щёлкни ниже записи, ставит курсор в её конец — такой щелчок разбирает блокнот сам.
  const onDown = (e: MouseEvent<HTMLTextAreaElement>) => {
    if (e.button !== 0) return;
    dragging.current = true;
    if (e.shiftKey) return;
    const a = e.currentTarget;
    const row = Math.floor((e.clientY - a.getBoundingClientRect().top) / line);
    const all = linesOf(a.value);
    if (row <= all - 1) return;
    e.preventDefault();
    dragging.current = false;
    const next = padTo(a.value, all, row);
    if (next === null) return;
    a.focus({ preventScroll: true });
    // Сразу в поле и курсор в конце — следующая буква ляжет на эту строку.
    a.value = next;
    a.setSelectionRange(next.length, next.length);
    pinned.current = null;
    saveText(next);
  };

  const steady = (e: MouseEvent) => e.preventDefault();
  return (
    // biome-ignore lint/a11y/noStaticElementInteractions: щелчок по полям бумаги возвращает курсор в запись
    <div
      className="notebook-page"
      onMouseDown={(e) => {
        if (e.target === area.current) return;
        e.preventDefault();
        area.current?.focus({ preventScroll: true });
      }}
      onKeyDown={(e) => {
        if (e.key === 'PageDown') {
          e.preventDefault();
          go(at + 1);
        } else if (e.key === 'PageUp') {
          e.preventDefault();
          go(at - 1);
        }
      }}
    >
      {shot ? (
        <img className="notebook-shot" src={shot} alt="" draggable={false} decoding="sync" />
      ) : (
        // Фото нет (CI, чужая машина) — лист в линейку кодом, строки на тех же местах.
        <div className="notebook-stub notebook-stub-page" aria-hidden />
      )}
      {/* Серию книжки под номером страницы код не пишет: число с обложки совпадает с одним из
          ответов дела, а ответов в коде страницы нет (P-10; вопрос автору NS, T-41f). */}
      <span className="notebook-no" data-testid="notebook-page">
        {at + 1}
      </span>
      <div
        ref={clip}
        className="notebook-clip"
        onScroll={(e) => {
          // Браузер подвигает страницу за курсором — страницы листает блокнот.
          e.currentTarget.scrollTop = 0;
          e.currentTarget.scrollLeft = 0;
        }}
      >
        <textarea
          ref={area}
          className="notebook-text"
          data-testid="notebook-text"
          data-lines={lines.all}
          aria-label={`Записи, страница ${at + 1} из ${pages}`}
          spellCheck={false}
          maxLength={NOTEBOOK_MAX}
          value={text}
          style={{
            height: `calc(var(--nb-line) * ${PAGE_LINES * pages})`,
            translate: `0 calc(var(--nb-line) * ${-PAGE_LINES * at})`,
          }}
          onMouseDown={onDown}
          onSelect={() => follow()}
          onChange={(e) => {
            pinned.current = null;
            saveText(e.target.value);
            follow();
          }}
        />
        <div ref={mirror} className="notebook-text notebook-mirror" aria-hidden />
      </div>
      {flip &&
        (flip.to > flip.from ? (
          <Leaf key={flip.id} kind="next" shot={shot} page={flip.from} text={flip.was} />
        ) : (
          // Назад: прежняя страница лежит, пока на неё не ляжет вернувшийся лист.
          <>
            <Leaf key={`held${flip.id}`} kind="held" shot={shot} page={flip.from} text={flip.was} />
            <Leaf key={flip.id} kind="prev" shot={shot} page={flip.to} text={flip.now} />
          </>
        ))}
      {foot &&
        open &&
        createPortal(
          <div className="notebook-foot" data-testid="notebook-foot">
            <button
              type="button"
              className="notebook-turn"
              data-testid="notebook-prev"
              aria-label="Предыдущая страница"
              disabled={at === 0}
              onMouseDown={steady}
              onClick={() => go(at - 1)}
            >
              ‹
            </button>
            <span className="notebook-count" data-testid="notebook-count">
              {at + 1} / {pages}
            </span>
            <button
              type="button"
              className="notebook-turn"
              data-testid="notebook-next"
              aria-label="Следующая страница"
              disabled={!canNext(at, lines.all, lines.written)}
              onMouseDown={steady}
              onClick={() => go(at + 1)}
            >
              ›
            </button>
            <span className="notebook-rule" aria-hidden />
            <button
              type="button"
              className="notebook-size notebook-size-less"
              data-testid="notebook-smaller"
              aria-label="Почерк мельче"
              disabled={size === 0}
              onMouseDown={steady}
              onClick={() => setNotebookSize(size - 1)}
            >
              A
            </button>
            <button
              type="button"
              className="notebook-size notebook-size-more"
              data-testid="notebook-larger"
              aria-label="Почерк крупнее"
              disabled={size === SIZES.length - 1}
              onMouseDown={steady}
              onClick={() => setNotebookSize(size + 1)}
            >
              A
            </button>
          </div>,
          foot,
        )}
    </div>
  );
}

/** Лист на перевороте: `from` — прежняя страница, `to` — новая; запись до и после. */
type Flip = { id: number; from: number; to: number; was: string; now: string };

/**
 * Лист бумаги со своей записью поверх страницы: `next` — уходит к корешку, `prev` — возвращается
 * от корешка, `held` — лежит на месте. Сквозь него не щёлкают и не пишут: курсор остаётся в записи.
 */
function Leaf({
  kind,
  shot,
  page,
  text,
}: {
  kind: 'next' | 'prev' | 'held';
  shot: string | null;
  page: number;
  text: string;
}) {
  return (
    <div
      className={`notebook-leaf notebook-leaf-${kind}`}
      data-testid={kind === 'held' ? undefined : 'notebook-leaf'}
      data-leaf={kind}
      style={{ animationDuration: `${FLIP_MS}ms` }}
      aria-hidden
    >
      {shot ? (
        <img className="notebook-leaf-shot" src={shot} alt="" draggable={false} decoding="sync" />
      ) : (
        <div className="notebook-stub notebook-stub-page" />
      )}
      <span className="notebook-no">{page + 1}</span>
      <div className="notebook-clip">
        <div
          className="notebook-text notebook-leaf-text"
          style={{ translate: `0 calc(var(--nb-line) * ${-PAGE_LINES * page})` }}
        >
          {text}
        </div>
      </div>
    </div>
  );
}

// ── Размер книжки по окну ──

function useBookBox(): Box {
  const [box, setBox] = useState(() => bookBox(window.innerWidth, window.innerHeight));
  useEffect(() => {
    const fit = () => setBox(bookBox(window.innerWidth, window.innerHeight));
    window.addEventListener('resize', fit);
    return () => window.removeEventListener('resize', fit);
  }, []);
  return box;
}

// ── Фото книжки: грузятся заранее; нет файла — книжка рисуется кодом ──

type Shot = 'cover' | 'page';
/** wait — грузится; slow — грузится дольше, чем ждёт приход книжки; ok — есть; none — файла нет. */
type ShotState = 'wait' | 'slow' | 'ok' | 'none';
const shots = new Map<string, ShotState>();
/** Сколько приход книжки ждёт фото, мс; дольше — книжка приходит нарисованной, фото встанет позже. */
const SHOT_WAIT_MS = 2500;
const kept: HTMLImageElement[] = [];
const waiting = new Set<() => void>();
const wake = () => {
  for (const f of waiting) f();
};
const listen = (f: () => void) => {
  waiting.add(f);
  return () => waiting.delete(f);
};

/** Какой файл нужен: полный — когда книжка на экране выше меньшего файла. */
const shotName = (kind: Shot, h: number) =>
  `notebook_${kind}${h * (window.devicePixelRatio || 1) > LOW_H * 1.03 ? '' : '_low'}.png`;

function loadShot(name: string): void {
  if (shots.has(name)) return;
  shots.set(name, 'wait');
  window.setTimeout(() => {
    if (shots.get(name) !== 'wait') return;
    shots.set(name, 'slow');
    wake();
  }, SHOT_WAIT_MS);
  const im = new Image();
  im.src = roomUrl(name);
  im.decode().then(
    () => {
      // Картинка остаётся в памяти — приход книжки её не ждёт.
      kept.push(im);
      shots.set(name, 'ok');
      wake();
    },
    () => {
      shots.set(name, 'none');
      wake();
    },
  );
}

function useShotState(name: string): ShotState {
  useEffect(() => loadShot(name), [name]);
  return useSyncExternalStore(listen, () => shots.get(name) ?? 'wait');
}

/** Адрес фото, когда оно загружено; иначе null — рисуется заглушка. */
function useShot(kind: Shot, h: number): string | null {
  const name = shotName(kind, h);
  return useShotState(name) === 'ok' ? roomUrl(name) : null;
}

// ── Почерк: шрифт грузится заранее; пришёл — строки перемеряются ──

let hand: 'wait' | 'ready' | null = null;
function loadHand(): void {
  if (hand) return;
  hand = 'wait';
  const done = () => {
    hand = 'ready';
    wake();
  };
  // Кириллица и латиница лежат в разных файлах — нужны оба.
  if (!document.fonts?.load) done();
  else document.fonts.load('16px "Marck Script"', 'Аa').then(done, done);
}
function useHand(): boolean {
  useEffect(loadHand, []);
  return useSyncExternalStore(listen, () => hand === 'ready');
}
