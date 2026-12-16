import { useEffect, useRef, useState } from 'react';
import { useGame } from '../store.ts';

/**
 * Строка сохранения (ART-81, ST-3) — внизу слева на линии «Блокнота», без подложки. Обычное
 * сохранение: дуга и «Сохранено», гаснет за секунду. Сбой: красная черта, «Не сохранено — нет связи
 * [Повторить]», держится, пока не сохранится. Подписана на статус сама: комната на каждое
 * «сохраняю → сохранено» не перерисовывается (R3-06).
 */
export function SaveStatus() {
  const status = useGame((g) => g.saveStatus);
  const elsewhere = useGame((g) => g.elsewhere);
  const flushSave = useGame((g) => g.flushSave);
  // Номер удачного сохранения: 0 — ещё не было (при загрузке «Сохранено» не показываем).
  const [savedNo, setSavedNo] = useState(0);
  const [shown, setShown] = useState(false);
  const prev = useRef(status);
  useEffect(() => {
    if (prev.current !== 'saved' && status === 'saved') {
      setSavedNo((n) => n + 1);
      setShown(true);
    }
    prev.current = status;
  }, [status]);

  if (status === 'error') {
    return (
      <div className="h1-status h1-status-fail" data-testid="save-error" role="status">
        Не сохранено — нет связи
        <button type="button" data-testid="save-retry" onClick={() => void flushSave()}>
          Повторить
        </button>
      </div>
    );
  }
  if (status === 'rejected' && !elsewhere) {
    return (
      <div
        className="h1-status h1-status-fail h1-status-hard"
        data-testid="save-rejected"
        role="alert"
      >
        <span>
          Сервер не принял последнее сохранение. Следующее изменение сохранится снова; если надпись
          не уходит — обновите страницу.
        </span>
        <button type="button" onClick={() => window.location.reload()}>
          Обновить
        </button>
      </div>
    );
  }
  if (status === 'saved' && shown && savedNo > 0) {
    return (
      <div
        key={savedNo}
        className="h1-status h1-status-saved"
        data-testid="save-ok"
        aria-hidden="true"
        onAnimationEnd={() => setShown(false)}
      >
        <span className="h1-status-arc" />
        Сохранено
      </div>
    );
  }
  return null;
}
