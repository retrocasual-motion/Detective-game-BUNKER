/**
 * Рамка, уголки и подпись вещи — только тому, кто ходит по вещам клавишей Tab (правка автора
 * 16.12, T-60: под мышью вещи ничем не помечены). Одного `:focus-visible` мало: нажали вещь мышью,
 * потом Esc — браузер считает, что дальше идёт клавиатура, и рамка с подписью всплывала у последней
 * нажатой вещи. Флаг `data-keys` на `<html>` ставит Tab и снимает любое движение или нажатие мыши.
 */
export function initKeys(): void {
  const root = document.documentElement;
  const off = () => {
    if (root.dataset.keys) delete root.dataset.keys;
  };
  window.addEventListener(
    'keydown',
    (e) => {
      if (e.key === 'Tab') root.dataset.keys = '1';
    },
    true,
  );
  window.addEventListener('pointerdown', off, true);
  window.addEventListener('pointermove', off, true);
}
