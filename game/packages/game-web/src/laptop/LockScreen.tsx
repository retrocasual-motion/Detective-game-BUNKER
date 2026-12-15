import { type PointerEvent, useEffect, useRef, useState } from 'react';
import { postAction } from '../api.ts';
import { formatWait, OFFLINE, useFieldWait } from '../lock.ts';
import { useGame } from '../store.ts';
import { useLockBg } from './lockBg.ts';

/**
 * Экран входа ноутбука (канон 47; 4c-1, PL-A; вид — ART-101, прогон, этап 11): фото гор в сумерках
 * за сеткой, аватар, a.cole, сетка 3×3 — ключ рисуют мышью через точки (как в жизни: прошли над точкой
 * между двумя — она тоже в ключе). «Подсказка» — на том же месте «наш первый знак», повторный щелчок —
 * обратно; строка своей высоты — ничего не сдвигается. Неверно — линия краснеет, ничего не стирается
 * (P-4); две-три точки молча не засчитываются; три неверных подряд — поле молчит 2 минуты, отсчёт —
 * строкой на месте «Нарисуйте ключ» (LK-A, `attempt_limit`). С клавиатуры — цифры 1–9 и Enter.
 */

const FIELD = 'ноутбук';
/** Печатают в поле (адрес в папке запроса): клавиши — не ключу ноутбука. */
const typing = (t: EventTarget | null) =>
  t instanceof HTMLInputElement || t instanceof HTMLTextAreaElement;
const STEP = 100;
const PAD = 50;
const SIZE = PAD * 2 + STEP * 2;
const HIT = 32;

const at = (n: number) => ({
  x: PAD + ((n - 1) % 3) * STEP,
  y: PAD + Math.floor((n - 1) / 3) * STEP,
});

/** Точка между двумя (по прямой через одну) — она тоже в ключе, если ещё не была. */
function between(a: number, b: number): number | null {
  const ra = Math.floor((a - 1) / 3);
  const ca = (a - 1) % 3;
  const rb = Math.floor((b - 1) / 3);
  const cb = (b - 1) % 3;
  if ((ra + rb) % 2 || (ca + cb) % 2) return null;
  const mid = ((ra + rb) / 2) * 3 + (ca + cb) / 2 + 1;
  return mid === a || mid === b ? null : mid;
}

export function LockScreen({ onUnlock }: { onUnlock: () => void }) {
  const [path, setPath] = useState<number[]>([]);
  const [pen, setPen] = useState<{ x: number; y: number } | null>(null);
  const [state, setState] = useState<'idle' | 'wrong' | 'check' | 'offline'>('idle');
  const [hint, setHint] = useState(false);
  /**
   * Ключ щелчками (RV-32): щелчок по точке без протяжки — точка в ключ; дальше — щелчки по точкам и
   * «Войти». Раньше одиночный щелчок сразу проверялся как ключ из одной точки и сбрасывался.
   */
  const [clicks, setClicks] = useState(false);
  const downAt = useRef<{ x: number; y: number } | null>(null);
  const svg = useRef<SVGSVGElement>(null);
  const wait = useFieldWait(FIELD);

  // Отложенная очистка после попытки. Начали рисовать раньше — она отменяется (правка автора
  // 10.11: очистка срабатывала посреди нового ключа — линия «пропадала»).
  const resetTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const reset = (ms: number) => {
    if (resetTimer.current) clearTimeout(resetTimer.current);
    resetTimer.current = setTimeout(() => {
      resetTimer.current = null;
      setPath([]);
      setState('idle');
    }, ms);
  };
  const cancelReset = () => {
    if (resetTimer.current) clearTimeout(resetTimer.current);
    resetTimer.current = null;
  };
  // Ушли с экрана — отложенная очистка не нужна.
  useEffect(
    () => () => {
      if (resetTimer.current) clearTimeout(resetTimer.current);
    },
    [],
  );

  const submit = async (p: number[]) => {
    if (wait > 0) return;
    // Случайный щелчок по точке и две-три точки — не попытка: молча не засчитываются (ART-101).
    if (p.length < 4) {
      setPath([]);
      return;
    }
    setState('check');
    const r = await postAction('ПАРОЛЬ', FIELD, p.join('-')).catch(() => null);
    // Сервер не ответил — ключ не проверен: не «неверно» (R2-01).
    if (!r) {
      setState('offline');
      reset(2500);
      return;
    }
    const g = useGame.getState();
    if (r.released.length) g.addFound(r.released, '47', []);
    // Верный ключ: ответ не «тихий» (успех или повтор), рабочий стол в деле.
    if (!r.quiet && useGame.getState().materials.some((m) => m.id === 'L560')) {
      onUnlock();
      return;
    }
    if (r.wait) g.blockField(FIELD, r.wait);
    setState('wrong');
    reset(900);
  };

  const point = (e: PointerEvent) => {
    const r = svg.current?.getBoundingClientRect();
    if (!r) return null;
    return {
      x: ((e.clientX - r.left) / r.width) * SIZE,
      y: ((e.clientY - r.top) / r.height) * SIZE,
    };
  };
  const dotAt = (p: { x: number; y: number }) => {
    for (let n = 1; n <= 9; n++) {
      const d = at(n);
      if (Math.hypot(d.x - p.x, d.y - p.y) < HIT) return n;
    }
    return null;
  };
  const add = (list: number[], n: number) => {
    if (list.includes(n)) return list;
    const last = list[list.length - 1];
    const mid = last ? between(last, n) : null;
    return [...list, ...(mid && !list.includes(mid) ? [mid] : []), n];
  };

  const down = (e: PointerEvent<SVGSVGElement>) => {
    if (wait > 0 || state === 'check' || e.button !== 0) return;
    const p = point(e);
    if (!p) return;
    // Рисовать можно начать и рядом с точкой: точки цепляются, когда линия проходит по ним.
    const n = dotAt(p);
    cancelReset();
    e.currentTarget.setPointerCapture(e.pointerId);
    setState('idle');
    downAt.current = { x: e.clientX, y: e.clientY };
    // Набирают щелчками — точку добавить, а не начать заново.
    if (clicks) {
      if (n) setPath((list) => add(list, n));
      return;
    }
    setPath(n ? [n] : []);
    setPen(p);
  };
  const move = (e: PointerEvent<SVGSVGElement>) => {
    if (!pen) return;
    const p = point(e);
    if (!p) return;
    setPen(p);
    const n = dotAt(p);
    if (n) setPath((list) => add(list, n));
  };
  const up = (e: PointerEvent<SVGSVGElement>) => {
    const d = downAt.current;
    downAt.current = null;
    if (clicks || !pen) return;
    setPen(null);
    // Щелчок без протяжки — набор щелчками: точка уже в ключе, ждём следующих и «Войти».
    if (d && Math.hypot(e.clientX - d.x, e.clientY - d.y) < 6) {
      if (path.length) setClicks(true);
      return;
    }
    void submit(path);
  };
  const enter = () => {
    setClicks(false);
    void submit(path);
  };
  const clear = () => {
    setClicks(false);
    setPath([]);
  };

  // Клавиатура: цифры 1–9 — точки, Enter — войти, Backspace — назад.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (wait > 0 || state === 'check' || typing(e.target)) return;
      if (/^[1-9]$/.test(e.key)) setPath((list) => add(list, Number(e.key)));
      else if (e.key === 'Backspace') setPath((list) => list.slice(0, -1));
      else if (e.key === 'Enter') enter();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  });

  const line = path.map((n) => at(n));
  const color = state === 'wrong' ? '#e0574f' : '#9fc4ff';
  const bg = useLockBg();

  return (
    <div className="lap-lock" data-testid="laptop-lock" data-bg={bg ? 'photo' : 'plain'}>
      <LockBackdrop />
      <div className="lap-lock-col">
        <UserPicture testId="laptop-avatar" />
        <div className="lap-user">a.cole</div>
        <svg
          ref={svg}
          className={`lap-pattern${state === 'wrong' ? ' lap-pattern-wrong' : ''}`}
          data-testid="laptop-pattern"
          viewBox={`0 0 ${SIZE} ${SIZE}`}
          onPointerDown={down}
          onPointerMove={move}
          onPointerUp={up}
          onPointerCancel={up}
        >
          <title>Сетка графического ключа</title>
          {line.length > 0 && (
            <polyline
              points={[...line, ...(pen ? [pen] : [])].map((p) => `${p.x},${p.y}`).join(' ')}
              fill="none"
              stroke={color}
              strokeWidth="7"
              strokeLinecap="round"
              strokeLinejoin="round"
              opacity="0.8"
            />
          )}
          {[1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => {
            const d = at(n);
            const on = path.includes(n);
            return (
              <g key={n} data-testid={`laptop-dot-${n}`}>
                <circle cx={d.x} cy={d.y} r={HIT} fill="transparent" />
                <circle cx={d.x} cy={d.y} r={on ? 11 : 7} fill={on ? color : '#c9d3df'} />
              </g>
            );
          })}
        </svg>
        <div className="lap-lock-msg" data-testid="laptop-lock-msg" role="status">
          {wait > 0
            ? `Слишком много попыток. Повторите через ${formatWait(wait)}`
            : state === 'offline'
              ? OFFLINE
              : state === 'wrong'
                ? 'Неверный ключ'
                : clicks
                  ? 'Щёлкайте по точкам, затем «Войти»'
                  : 'Нарисуйте ключ'}
        </div>
        {/* «Подсказка» и её текст — на одном месте, строка своей высоты: ничего не сдвигается. */}
        <button
          type="button"
          className="lap-hint"
          data-testid="laptop-hint"
          aria-expanded={hint}
          onClick={() => setHint((h) => !h)}
        >
          {hint ? (
            <i data-testid="laptop-hint-text">наш первый знак</i>
          ) : (
            <span className="lap-hint-link">Подсказка</span>
          )}
        </button>
        {/* Ключ щелчками (RV-32): кнопки — под подсказкой, поверх поля; остальное они не двигают. */}
        {clicks && (
          <div className="lap-lock-row">
            <button type="button" data-testid="laptop-enter" onClick={enter}>
              Войти
            </button>
            <button type="button" data-testid="laptop-clear" onClick={clear}>
              Сбросить
            </button>
          </div>
        )}
      </div>
      <div className="lap-lock-foot">VAULTLINE · рабочее место руководителя программы</div>
    </div>
  );
}

/**
 * Фон экрана входа и приветствия (ART-101 п. 2): фото гор в сумерках и затемнение поверх; нет медиа —
 * тёмный градиент.
 */
function LockBackdrop() {
  const bg = useLockBg();
  return (
    <div
      className="lap-lock-bg"
      style={bg ? { backgroundImage: `url("${bg.src}")` } : undefined}
      aria-hidden
    />
  );
}

/**
 * Картинка учётной записи (A-283): стандартная картинка системы — силуэт человека, без марок и
 * знака; не увеличивается. Подсказка к ключу — наклейка на дне ноутбука (L947), не она.
 */
export function UserPicture({
  testId,
  big = false,
  small = false,
}: {
  testId?: string;
  big?: boolean;
  /** В шапке меню «Меню». */
  small?: boolean;
}) {
  return (
    <span
      className={`lap-avatar${big ? ' lap-avatar-welcome' : ''}${small ? ' lap-avatar-small' : ''}`}
      data-testid={testId}
      role="img"
      aria-label="Картинка учётной записи"
    >
      <svg viewBox="0 0 100 100" aria-hidden>
        <circle cx="50" cy="38" r="17" fill="#8fa3bd" />
        <path d="M14 100 C14 70 30 60 50 60 C70 60 86 70 86 100 Z" fill="#8fa3bd" />
      </svg>
    </span>
  );
}

/**
 * Экран приветствия (правка автора 10.11): ключ уже введён — при следующем открытии ноутбука
 * картинка профиля, a.cole и «Войти», как в системах тех лет. Enter — то же.
 */
export function Welcome({ onEnter }: { onEnter: () => void }) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Enter' && !typing(e.target)) onEnter();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onEnter]);
  return (
    <div className="lap-lock lap-welcome" data-testid="laptop-welcome">
      <LockBackdrop />
      <div className="lap-welcome-card">
        <UserPicture testId="laptop-welcome-avatar" big />
        <div className="lap-user">a.cole</div>
        <button type="button" className="lap-enter" data-testid="laptop-enter" onClick={onEnter}>
          Войти
        </button>
      </div>
      <div className="lap-lock-foot">VAULTLINE · рабочее место руководителя программы</div>
    </div>
  );
}
