/**
 * Общие части интерфейса H1 (ART-79…ART-83): путь «ESC Стол / …» и мелкие подсказки с иконками
 * мыши. Вид — theme/h1.css.
 */

/** Иконка мыши: какая кнопка или колесо работает. */
function MouseIcon({ button }: { button: 'left' | 'right' | 'wheel' }) {
  return (
    <svg className="h1-mouse" viewBox="0 0 14 20" aria-hidden="true">
      <rect x="1" y="1" width="12" height="18" rx="6" fill="none" stroke="currentColor" />
      <path d="M1 8h12M7 1v7" fill="none" stroke="currentColor" />
      {button === 'left' && <path d="M1.5 7.5V7a5.5 5.5 0 0 1 5-5.5v6z" fill="currentColor" />}
      {button === 'right' && <path d="M12.5 7.5V7a5.5 5.5 0 0 0-5-5.5v6z" fill="currentColor" />}
      {button === 'wheel' && (
        <rect x="5.5" y="2.5" width="3" height="5" rx="1.5" fill="currentColor" />
      )}
    </svg>
  );
}

export interface Hint {
  button: 'left' | 'right' | 'wheel';
  text: string;
}

/** Подсказки внизу справа: мелко, по зонам, с иконками мыши (IN-E). Не кнопки — только чтение. */
export function MouseHints({ items }: { items: Hint[] }) {
  return (
    <ul className="h1-hints" data-testid="mouse-hints">
      {items.map((h) => (
        <li key={h.text}>
          <MouseIcon button={h.button} />
          {h.text}
        </li>
      ))}
    </ul>
  );
}

/**
 * Путь сверху слева под верхней строкой: «ESC Стол / <имя>». Вся строка — кнопка «назад»
 * (VW-B: это и есть закрыть, ✕ у листа и вещи нет).
 */
export function PathBack({
  name,
  label,
  testId,
  from = 'Стол',
  onBack,
}: {
  name: string;
  /** Что делает кнопка — для чтения с экрана. */
  label: string;
  testId?: string;
  from?: string;
  onBack(): void;
}) {
  return (
    <button
      type="button"
      className="h1-path"
      data-testid={testId}
      aria-label={`${label} (Esc)`}
      onPointerDown={(e) => e.stopPropagation()}
      onClick={onBack}
    >
      <span className="h1-path-key">ESC</span>
      <span className="h1-path-back">{from}</span>
      <span className="h1-path-sep">/</span>
      <span className="h1-path-name">{name}</span>
    </button>
  );
}
