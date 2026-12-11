import type { Page } from '@playwright/test';
import { expect, partAt, pressPart, takeDevice, test } from './fixtures.ts';

/**
 * Камера инженера (24; A-268 — изъята сама камера с картой; автор 17.11: «как телефон»): в руках
 * вертят, щелчок по экрану — вплотную, экран живой; кнопки на корпусе модели (прогон, этап 5;
 * ART-74…77) — стрелки (на «вверх» надпись DISP: время — свойства L973), SET, MENU, рычажок W/T
 * (T — крупно, L905; W — таблица по девять), ▶ (слайд-шоу), «домой» (таблица), спуск, питание;
 * 11 кадров (A-269). Кнопки жмёт мышь на самой модели — как игрок.
 */

async function cameraInHands(page: Page) {
  await takeDevice(page, '24');
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Камера/);
  // Модель собрана: с картами, либо красками (без файлов).
  await expect(page.locator('.held canvas')).toHaveAttribute('data-prop', /^camera-24:/, {
    timeout: 60_000,
  });
}

async function cameraUp(page: Page) {
  await cameraInHands(page);
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'camera');
  await expect(page.getByTestId('camera-view')).toBeVisible();
}

const frame = (page: Page) => page.getByTestId('camera-view');
const press = (page: Page, key: string) => pressPart(page, `camera-${key}`);

test('просмотр: последний кадр, ◀ ▶ листают, подпись — что на кадре', async ({ page }) => {
  await cameraUp(page);
  await expect(frame(page)).toHaveAttribute('data-frame', '11');
  await expect(page.getByTestId('camera-count')).toHaveText('11/11');
  await expect(page.getByTestId('camera-caption')).toContainText('Дверь кабинета снаружи');
  await press(page, 'right');
  await expect(frame(page)).toHaveAttribute('data-frame', '1');
  await press(page, 'left');
  await press(page, 'left');
  await expect(frame(page)).toHaveAttribute('data-frame', '10');
  // Стрелки клавиатуры — те же кнопки.
  await page.keyboard.press('ArrowRight');
  await expect(frame(page)).toHaveAttribute('data-frame', '11');
});

test('W — таблица по девять, стрелки выбирают, SET — кадр; T — крупно (L905)', async ({ page }) => {
  await cameraUp(page);
  await press(page, 'w');
  await expect(page.getByTestId('camera-index')).toBeVisible();
  for (let k = 0; k < 3; k++) await press(page, 'up');
  await expect(frame(page)).toHaveAttribute('data-frame', '2');
  await press(page, 'right');
  await press(page, 'set');
  await expect(frame(page)).toHaveAttribute('data-mode', 'single');
  await expect(frame(page)).toHaveAttribute('data-frame', '3');
  await expect(page.getByTestId('camera-caption')).toContainText('Подножие сверху');
  await press(page, 't');
  await expect(page.getByTestId('camera-zoom')).toHaveText('×2');
  await expect(page.getByTestId('camera-detail')).toContainText('МЕДКАБ');
  await press(page, 'w');
  await expect(page.getByTestId('camera-detail')).toHaveCount(0);
});

test('DISP (стрелка «вверх») — время съёмки (свойства L973); в меню — только то, что работает', async ({
  page,
}) => {
  await cameraUp(page);
  for (let k = 0; k < 7; k++) await page.keyboard.press('ArrowLeft');
  await expect(frame(page)).toHaveAttribute('data-frame', '4');
  await press(page, 'up');
  await expect(page.getByTestId('camera-info')).toHaveText('13.10.2009, 08:56:40');
  await press(page, 'up');
  await expect(page.getByTestId('camera-count')).toHaveCount(0);
  await press(page, 'menu');
  await expect(page.getByTestId('camera-menu-screen')).toBeVisible();
  await expect(page.locator('[data-testid^="camera-item-"]')).toHaveCount(1);
  await expect(page.getByTestId('camera-item-Erase')).toHaveCount(0);
  // Отошли и взяли снова — время уже открыто, кадр тот же.
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', '');
  await page.getByTestId('device-use').click();
  await expect(frame(page)).toHaveAttribute('data-frame', '4');
});

test('меню — и мышью: вкладка, пункт; Set up меняется — без звука, яркость, язык', async ({
  page,
}) => {
  await cameraUp(page);
  await press(page, 'menu');
  await page.getByTestId('camera-tab-setup').click();
  const mute = page.getByTestId('camera-item-Mute');
  await expect(mute).toContainText('On');
  await mute.click();
  await expect(mute).toContainText('Off');
  await page.getByTestId('camera-item-Language').click();
  await expect(page.getByTestId('camera-item-Language')).toContainText('Язык');
  await expect(page.getByTestId('camera-item-Language')).toContainText('Русский');
  await page.getByTestId('camera-tab-play').click();
  await expect(page.getByTestId('camera-item-Slideshow')).toContainText('Слайд-шоу');
});

test('▶, «домой», спуск, питание (ART-77): слайд-шоу, таблица, к кадру, экран гаснет — материалов дела не открывают', async ({
  page,
}) => {
  const asked: string[] = [];
  page.on('request', (r) => {
    if (r.method() === 'POST' && r.url().includes('/api/action')) asked.push(r.postData() ?? '');
  });
  await cameraUp(page);
  const canvas = page.locator('.held canvas');
  await expect(canvas).toHaveAttribute('data-power', 'on');

  // «Домой» — таблица кадров: открыть и закрыть.
  await press(page, 'home');
  await expect(page.getByTestId('camera-index')).toBeVisible();
  await press(page, 'home');
  await expect(frame(page)).toHaveAttribute('data-mode', 'single');

  // ▶ — слайд-шоу: пуск (кадр сменится сам) и стоп (кадр остаётся).
  await press(page, 'play');
  await expect(frame(page)).toHaveAttribute('data-slideshow', 'on');
  await expect(frame(page)).toHaveAttribute('data-frame', '1', { timeout: 8000 });
  await press(page, 'play');
  await expect(frame(page)).toHaveAttribute('data-slideshow', 'off');
  await expect(frame(page)).toHaveAttribute('data-frame', '1');

  // Спуск (сверху корпуса — с клавиатуры): из таблицы — к текущему кадру.
  await press(page, 'home');
  await expect(page.getByTestId('camera-index')).toBeVisible();
  await page.getByTestId('camera-shutter').focus();
  await page.keyboard.press('Enter');
  await expect(frame(page)).toHaveAttribute('data-mode', 'single');
  await expect(frame(page)).toHaveAttribute('data-frame', '1');

  // Питание: экран гаснет, кнопки только нажимаются; включили — последний кадр.
  await page.getByTestId('camera-power').focus();
  await page.keyboard.press('Enter');
  await expect(frame(page)).toHaveAttribute('data-power', 'off');
  await expect(canvas).toHaveAttribute('data-power', 'off');
  await expect(page.getByTestId('camera-caption')).toHaveCount(0);
  await press(page, 'right');
  await press(page, 'menu');
  await expect(frame(page)).toHaveAttribute('data-power', 'off');
  await expect(page.getByTestId('camera-menu-screen')).toHaveCount(0);
  // ▶ тоже включает.
  await press(page, 'play');
  await expect(frame(page)).toHaveAttribute('data-power', 'on');
  await expect(frame(page)).toHaveAttribute('data-frame', '11');
  await expect(frame(page)).toHaveAttribute('data-slideshow', 'off');

  // Ни одна из четырёх кнопок не спрашивала движок.
  expect(asked).toEqual([]);
});

test('кнопки на корпусе — и в руках: уходят под указателем; повели — это поворот, не нажатие', async ({
  page,
}) => {
  await cameraInHands(page);
  const held = page.getByTestId('held');
  const canvas = page.locator('.held canvas');
  const at = await partAt(page, 'camera-menu');
  // Зажали кнопку — она утоплена; повели — отпущена без действия, вещь повернулась.
  await page.mouse.move(at.x, at.y);
  await page.mouse.down();
  await expect(canvas).toHaveAttribute('data-key', 'btn_menu');
  await page.mouse.move(at.x + 60, at.y, { steps: 6 });
  await expect(canvas).toHaveAttribute('data-key', '');
  await page.mouse.up();
  await expect(held).toHaveAttribute('data-focus', '');
  await expect(page.getByTestId('camera-view')).toHaveCount(0);
  // «Как было» — и нажали на месте: меню открыто, камера — вплотную.
  await page.mouse.click(60, 300, { button: 'right' });
  await press(page, 'menu');
  await expect(held).toHaveAttribute('data-focus', 'camera');
  await expect(page.getByTestId('camera-menu-screen')).toBeVisible();
});
