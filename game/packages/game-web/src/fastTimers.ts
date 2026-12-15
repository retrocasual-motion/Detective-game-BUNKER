/**
 * Ускорение сроков ожидания — только для автотестов (CALL_SIGNAL_TASK, блок D; T-40d).
 *
 * Раньше сроки телефона и доставки вещдоков сокращались по «Уменьшить движение»: тесты идут с этой
 * настройкой и не ждут полминуты. Но настройка — для игроков: с ней звонок звенел 4 секунды вместо
 * 30. Теперь у ускорения свой флаг: `localStorage['bunker.fastTimers'] = '1'`, его ставит фикстура
 * тестов. Работает только в версии разработки — в выпуске флага нет.
 */
const KEY = 'bunker.fastTimers';

export function fastTimers(): boolean {
  if (!import.meta.env.DEV) return false;
  try {
    return typeof localStorage !== 'undefined' && localStorage.getItem(KEY) === '1';
  } catch {
    return false;
  }
}
