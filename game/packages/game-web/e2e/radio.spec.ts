import type { Page } from '@playwright/test';
import { expect, at as onScreen, partAt, takeDevice, test } from './fixtures.ts';

/**
 * Стойка радиопоста (этап 4d-1; решения автора 12.11 — PL-A, ST-A, NV-A с правками, PM-A, K8,
 * A-267, «работать прямо на модели»): щелчок по регистратору — вплотную; живой экран — отрезок с
 * тревоги, полосы звука, масштаб и сдвиг шкалы; клавиши на корпусе — «звук ⏮ / ⏭» по видимым
 * полосам; приёмник — ручка со стрелкой и переключатель. Стойка — модель `radiopost50` (прогон,
 * этап 5): клавиши, ручку и переключатель мышь берёт на самой модели — кнопки поверх них только
 * отмечают место (и работают с клавиатуры).
 */

/** Секунды записи для времени регистратора: запись началась 12.10 21:43:12. */
const at = (day: number, h: number, m: number, s = 0) =>
  (day - 12) * 86400 + h * 3600 + m * 60 + s - (21 * 3600 + 43 * 60 + 12);

async function radioUp(page: Page) {
  await takeDevice(page, '50');
  await expect(page.getByTestId('held')).toBeVisible();
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'recorder');
  await expect(page.getByTestId('radio-strip')).toBeVisible();
}

/*
 * Середина детали на экране — `partAt` из общих помощников: по её невидимой кнопке (мышь та не ловит:
 * щелчок идёт в модель), когда кнопка перестала двигаться. Место кнопке ставит кадр сцены: сразу
 * после перехода «вплотную» она ещё на прежнем месте (в CI ручку настройки вели вокруг точки в
 * 55 px от ручки — шестой запуск).
 */

/** Нажать клавишу на корпусе мышью. */
async function pressKey(page: Page, id: string) {
  const at = await partAt(page, id);
  await page.mouse.click(at.x, at.y);
}

const range = async (page: Page) => {
  const strip = page.getByTestId('radio-strip');
  const from = Number(await strip.getAttribute('data-view-from'));
  const to = Number(await strip.getAttribute('data-view-to'));
  return { from, to, span: to - from };
};

/** Щелчок по шкале в точке t (по видимой части — data-view-from / -to). */
async function clickAt(page: Page, t: number) {
  const { from, span } = await range(page);
  const box = await page.getByTestId('radio-strip').boundingBox();
  if (!box) throw new Error('нет шкалы');
  await page.mouse.click(box.x + ((t - from) / span) * box.width, box.y + box.height / 2);
}

/** Приблизить шкалу колесом у точки t, пока видно не больше полутора минут. */
async function zoomTo(page: Page, t: number) {
  for (let k = 0; k < 30; k++) {
    const { from, span } = await range(page);
    if (span <= 90) return;
    const box = await page.getByTestId('radio-strip').boundingBox();
    if (!box) throw new Error('нет шкалы');
    await page.mouse.move(box.x + ((t - from) / span) * box.width, box.y + box.height / 2);
    await page.mouse.wheel(0, -200);
    await page.waitForTimeout(30);
  }
}

test('отрезок с тревоги; полосы звука; щелчок по шкале — перемотка; дней и «перейти» нет', async ({
  page,
}) => {
  await radioUp(page);
  expect(await page.locator('.rl2-bar').count()).toBeGreaterThan(10);
  await expect(page.getByTestId('radio-overview')).toBeVisible();
  await expect(page.locator('[data-testid^="radio-win-"]')).toHaveCount(0);
  await expect(page.getByTestId('radio-goto-btn')).toHaveCount(0);
  await clickAt(page, at(13, 9, 0));
  await expect(page.getByTestId('radio-counter')).toHaveText(/^13\.10 0[89]:/);
});

test('пауза — «прослушать» эту точку: около 09:00 в эфире всё ещё дикторский голос', async ({
  page,
}) => {
  await radioUp(page);
  await clickAt(page, at(13, 9, 5));
  await expect(page.getByTestId('radio-heard')).toContainText('дикторский');
});

test('колесо — масштаб у курсора, зажать — сдвиг, двойной щелчок — весь отрезок', async ({
  page,
}) => {
  await radioUp(page);
  const full = (await range(page)).span;
  await zoomTo(page, at(13, 8, 45));
  const z = await range(page);
  expect(z.span).toBeLessThan(full / 100);
  const box = await page.getByTestId('radio-strip').boundingBox();
  if (!box) throw new Error('нет шкалы');
  await page.mouse.move(box.x + box.width * 0.6, box.y + box.height / 2);
  await page.mouse.down();
  await page.mouse.move(box.x + box.width * 0.3, box.y + box.height / 2, { steps: 6 });
  await page.mouse.up();
  expect((await range(page)).from).toBeGreaterThan(z.from);
  await page.getByTestId('radio-strip').dblclick();
  expect((await range(page)).span).toBe(full);
});

test('«звук ⏭ / ⏮» — по видимым полосам: крупно в минуте удара — шаги, возня', async ({ page }) => {
  await radioUp(page);
  await zoomTo(page, at(13, 8, 44, 45));
  await clickAt(page, at(13, 8, 44, 40));
  await pressKey(page, 'radio-next');
  await expect(page.getByTestId('radio-counter')).toHaveText('13.10 08:44:46');
  await expect(page.getByTestId('radio-caption')).toContainText('шаги');
  await pressKey(page, 'radio-next');
  await expect(page.getByTestId('radio-counter')).toHaveText('13.10 08:44:52');
  await pressKey(page, 'radio-prev');
  await expect(page.getByTestId('radio-counter')).toHaveText('13.10 08:44:46');
});

test('пуск идёт по записи; метка сохраняется; снимки стойки; Esc — снова в руках', async ({
  page,
}) => {
  // Перезагрузка и стойка-модель в руках дважды: на программной графике (CI, автотесты) — 25–31 с,
  // впритык к 30 (прогон, этапы 5–6); как у теста стола с перезагрузкой (`desk3d.spec`).
  test.slow();
  await radioUp(page);
  const before = (await page.getByTestId('radio-counter').textContent()) ?? '';
  await pressKey(page, 'radio-play');
  await expect(page.getByTestId('radio-counter')).not.toHaveText(before);
  await pressKey(page, 'radio-play');
  await pressKey(page, 'radio-mark-add');
  await page.getByTestId('radio-mark-label').fill('шаги?');
  await page.getByTestId('radio-mark-save').click();
  await expect(page.getByTestId('radio-mark-0')).toContainText('шаги?');
  await page.getByTestId('radio-photo-1').click();
  await expect(page.getByTestId('radio-photo-text')).toContainText('приёмник');
  await page.waitForTimeout(700);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', '');
  await expect(page.getByTestId('radio-strip')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveCount(0);
  await page.reload();
  await radioUp(page);
  await expect(page.getByTestId('radio-mark-0')).toContainText('шаги?');
});

test('приёмник вплотную: ручка ведёт стрелку, переключатель щёлкается; отложили — как при изъятии', async ({
  page,
}) => {
  await takeDevice(page, '50');
  await page.getByTestId('radio-receiver').click();
  const held = page.getByTestId('held');
  await expect(held).toHaveAttribute('data-focus', 'receiver');
  const hint = page.getByTestId('radio-receiver-hint');
  await expect(hint).toHaveAttribute('data-needle', '0.380');
  await expect(hint).toHaveAttribute('data-mode', 'ПОИСК');
  // Ручка: с клавиатуры — стрелки и кнопка поверх ручки (шаг вправо).
  await page.keyboard.press('ArrowRight');
  await expect(hint).toHaveAttribute('data-needle', '0.384');
  await page.getByTestId('radio-knob').dispatchEvent('click');
  await expect(hint).toHaveAttribute('data-needle', '0.394');
  // Колесо над ручкой — тоже поворот.
  const knob = await partAt(page, 'radio-knob');
  await page.mouse.move(knob.x, knob.y);
  await page.mouse.wheel(0, -100);
  await expect(hint).toHaveAttribute('data-needle', '0.404');
  await page.getByTestId('radio-switch').dispatchEvent('click');
  await expect(hint).toHaveAttribute('data-mode', 'РУЧН.');
  // Esc — снова стойка в руках; оттуда — к регистратору.
  await page.keyboard.press('Escape');
  await expect(held).toHaveAttribute('data-focus', '');
  await page.getByTestId('device-use').click();
  await expect(held).toHaveAttribute('data-focus', 'recorder');
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await expect(held).toHaveCount(0);
  await takeDevice(page, '50');
  await page.getByTestId('radio-receiver').click();
  await expect(hint).toHaveAttribute('data-needle', '0.380');
  await expect(hint).toHaveAttribute('data-mode', 'ПОИСК');
});

test('щелчок мимо стойки вплотную — снова стойка в руках, не положить', async ({ page }) => {
  // Вплотную к регистратору стойка занимает всю ширину кадра; у приёмника по бокам остаётся место.
  await takeDevice(page, '50');
  await page.getByTestId('radio-receiver').click();
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'receiver');
  await page.mouse.click(30, 300);
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', '');
  await expect(page.getByTestId('held')).toBeVisible();
});

test('вплотную: щелчок по панели регистратора — на месте; по стойке ниже или правой кнопкой — снова в руках', async ({
  page,
}) => {
  const held = page.getByTestId('held');
  await radioUp(page);
  const play = await partAt(page, 'radio-play');
  // Панель регистратора под клавишей — камера остаётся.
  await page.mouse.click(play.x, play.y + 65);
  await expect(held).toHaveAttribute('data-focus', 'recorder');
  // Блок питания под регистратором — мимо панели: назад.
  await page.mouse.click(...onScreen(page, 100, 500));
  await expect(held).toHaveAttribute('data-focus', '');
  await page.getByTestId('device-use').click();
  await expect(held).toHaveAttribute('data-focus', 'recorder');
  // Правая кнопка — назад, даже поверх экрана.
  await page.mouse.click(...onScreen(page, 683, 300), { button: 'right' });
  await expect(held).toHaveAttribute('data-focus', '');
  await expect(held).toBeVisible();
  // Правая кнопка по сцене мимо панели — тоже назад, а не «положить».
  await page.getByTestId('device-use').click();
  await expect(held).toHaveAttribute('data-focus', 'recorder');
  await page.mouse.click(...onScreen(page, 100, 500), { button: 'right' });
  await expect(held).toHaveAttribute('data-focus', '');
  await page.waitForTimeout(300);
  await expect(held).toBeVisible();
});

test('переключатель: щелчок — в другое положение, зажать и потянуть — туда (вверх «РУЧН.», вниз «ПОИСК»)', async ({
  page,
}) => {
  await takeDevice(page, '50');
  await page.getByTestId('radio-receiver').click();
  const hint = page.getByTestId('radio-receiver-hint');
  await expect(hint).toHaveAttribute('data-mode', 'ПОИСК');
  const { x, y } = await partAt(page, 'radio-switch');
  await page.mouse.click(x, y);
  await expect(hint).toHaveAttribute('data-mode', 'РУЧН.');
  // Рычажок на модели ходит вверх-вниз (у прежней сборки — вбок).
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x, y + 30, { steps: 5 });
  await page.mouse.up();
  await expect(hint).toHaveAttribute('data-mode', 'ПОИСК');
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x, y - 30, { steps: 5 });
  await page.mouse.up();
  await expect(hint).toHaveAttribute('data-mode', 'РУЧН.');
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'receiver');
});

test('ручку настройки ведут по кругу: стрелка идёт за указателем, стойка стоит', async ({
  page,
}) => {
  await takeDevice(page, '50');
  await page.getByTestId('radio-receiver').click();
  const hint = page.getByTestId('radio-receiver-hint');
  await expect(hint).toHaveAttribute('data-needle', '0.380');
  const { x, y } = await partAt(page, 'radio-knob');
  // Четверть оборота по часовой: с «трёх часов» на «шесть». Пять оборотов — вся шкала (0,86).
  const r = 22;
  await page.mouse.move(x + r, y);
  await page.mouse.down();
  for (let k = 1; k <= 9; k++) {
    const a = (k / 9) * (Math.PI / 2);
    await page.mouse.move(x + r * Math.cos(a), y + r * Math.sin(a));
  }
  await page.mouse.up();
  const turned = Number(await hint.getAttribute('data-needle'));
  expect(turned).toBeGreaterThan(0.415);
  expect(turned).toBeLessThan(0.43);
  // Обратно — против часовой.
  await page.mouse.move(x, y + r);
  await page.mouse.down();
  for (let k = 8; k >= 0; k--) {
    const a = (k / 9) * (Math.PI / 2);
    await page.mouse.move(x + r * Math.cos(a), y + r * Math.sin(a));
  }
  await page.mouse.up();
  const back = Number(await hint.getAttribute('data-needle'));
  expect(Math.abs(back - 0.38)).toBeLessThan(0.004);
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'receiver');
});

test('в руках: антенна складывается, колесо масштаба меняет шкалу записи, табличка и ярлык — вплотную', async ({
  page,
}) => {
  await takeDevice(page, '50');
  const held = page.getByTestId('held');
  const scene = page.locator('.held canvas');
  await expect(scene).toHaveAttribute('data-antenna', 'open');
  // Кнопки поверх деталей — для клавиатуры.
  await page.getByTestId('radio-antenna').press('Enter');
  await expect(scene).toHaveAttribute('data-antenna', 'folded');
  await page.getByTestId('radio-antenna').press('Enter');
  await expect(scene).toHaveAttribute('data-antenna', 'open');
  // Колесо масштаба: колесо мыши над ним крутит его — шкала записи крупнее, стойка не приближается.
  await expect(scene).toHaveAttribute('data-jog', '0.00');
  const jog = await partAt(page, 'radio-jog');
  await page.mouse.move(jog.x, jog.y);
  await page.mouse.wheel(0, -100);
  await expect(scene).toHaveAttribute('data-jog', '0.42');
  await page.getByTestId('device-use').click();
  await expect(held).toHaveAttribute('data-focus', 'recorder');
  const full = at(13, 11, 0);
  expect((await range(page)).span).toBeLessThan(full * 0.9);
  await page.keyboard.press('Escape');
  await expect(held).toHaveAttribute('data-focus', '');
  await page.getByTestId('radio-plate').press('Enter');
  await expect(held).toHaveAttribute('data-focus', 'plate');
  await page.keyboard.press('Escape');
  await page.getByTestId('radio-label').press('Enter');
  await expect(held).toHaveAttribute('data-focus', 'label');
  await page.keyboard.press('Escape');
  await expect(held).toHaveAttribute('data-focus', '');
  await expect(held).toBeVisible();
});
