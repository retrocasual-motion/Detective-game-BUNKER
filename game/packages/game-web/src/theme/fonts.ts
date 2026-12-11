/**
 * Шрифты игры (ART-116, F-A) для надписей, которые рисует код (холсты текстур three.js): те же три
 * роли, что переменные CSS `--font-ui`, `--font-os`, `--font-mono` в `tokens.css`. Запасной — общий
 * `sans-serif` / `monospace`, без шрифтов Windows.
 */
export const FONT_UI = '"Roboto Condensed", sans-serif';
export const FONT_OS = '"PT Sans", sans-serif';
export const FONT_MONO = '"PT Mono", monospace';

/** Начертания, которыми пишет игра: их и ждём перед первым кадром. */
const FACES = [
  '300 16px "Roboto Condensed"',
  '400 16px "Roboto Condensed"',
  '700 16px "Roboto Condensed"',
  '400 16px "PT Sans"',
  '700 16px "PT Sans"',
  '400 16px "PT Mono"',
];

/**
 * Загрузить шрифты до первого кадра: надпись на холсте (текстура вещи) рисуется один раз, и если
 * шрифт ещё не пришёл — запасным навсегда. Строка «Aя» заставляет взять оба подмножества (latin и
 * cyrillic). Не дольше `timeoutMs`: без шрифтов игра идёт с запасным, а не стоит.
 */
export function loadFonts(timeoutMs = 2500): Promise<void> {
  if (typeof document === 'undefined' || !document.fonts?.load) return Promise.resolve();
  const all = Promise.all(FACES.map((f) => document.fonts.load(f, 'Aя'))).then(
    () => undefined,
    () => undefined,
  );
  const limit = new Promise<void>((done) => setTimeout(done, timeoutMs));
  return Promise.race([all, limit]);
}
