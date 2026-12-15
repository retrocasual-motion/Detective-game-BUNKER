import type { Page } from '@playwright/test';
import { expect, partAt, pressPart, takeDevice, test, toWall } from './fixtures.ts';

/**
 * Камера инженера (24; A-268 — изъята сама камера с картой; автор 17.11: «как телефон»): в руках
 * вертят, щелчок по экрану — вплотную, экран живой; кнопки на корпусе модели (прогон, этап 5;
 * ART-74…77) — стрелки (на «вверх» надпись DISP: время — свойства L973), SET, MENU, рычажок W/T
 * (T — крупно, L905; W — таблица по девять), ▶ (слайд-шоу), «домой» (таблица), спуск, питание;
 * 11 кадров (A-269). Кнопки жмёт мышь на самой модели — как игрок. Экран — как у камеры 2009 года
 * (прогон, этап 13; ART-108): значки поверх кадра, подробно — номер файла, время и гистограмма,
 * рамка «где я», миниатюры, меню со строками «название ◀ значение ▶»; экран нажимается (ART-109).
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
const box = async (page: Page, id: string) => {
  const b = await page.getByTestId(id).boundingBox();
  if (!b) throw new Error(`нет на экране: ${id}`);
  return b;
};

test('просмотр: последний кадр, ◀ ▶ листают, подпись — что на кадре', async ({ page }) => {
  await cameraUp(page);
  await expect(frame(page)).toHaveAttribute('data-frame', '11');
  await expect(page.getByTestId('camera-count')).toHaveText('11/11');
  // Экран — 320 × 240 (ART-108): значки поверх кадра, снизу подсказка листания.
  const lcd = await frame(page).evaluate((el) => [el.clientWidth, el.clientHeight]);
  expect(lcd).toEqual([320, 240]);
  await expect(page.getByTestId('camera-hint')).toHaveText('BACK/NEXT');
  await expect(frame(page)).toContainText('12M');
  // Снимок — файл из списка медиа (пока заглушка) или серая заглушка с номером (без медиа).
  await expect(frame(page)).toHaveAttribute('data-shot', /^(file|blank)$/);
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
  await expect(page.getByTestId('camera-zoom')).toHaveText('×2.0');
  await expect(page.getByTestId('camera-detail')).toContainText('МЕДКАБ');
  // При увеличении сведений поверх кадра нет — только рамка «где я» и кратность.
  await expect(page.getByTestId('camera-count')).toHaveCount(0);
  await expect(page.getByTestId('camera-map')).toBeVisible();
  await press(page, 'w');
  await expect(page.getByTestId('camera-detail')).toHaveCount(0);
  await expect(page.getByTestId('camera-map')).toHaveCount(0);
});

test('увеличение (ART-108): рамка «где я» — её тянут по экрану и двигают стрелками; кадр не листается', async ({
  page,
}) => {
  await cameraUp(page);
  await press(page, 't');
  await press(page, 't');
  await expect(page.getByTestId('camera-zoom')).toHaveText('×4.0');
  const map = await box(page, 'camera-map');
  const here = await box(page, 'camera-here');
  // Рамка — четверть маленького кадра, посередине.
  expect(here.width / map.width).toBeGreaterThan(0.2);
  expect(here.width / map.width).toBeLessThan(0.3);
  expect(Math.abs(here.x + here.width / 2 - (map.x + map.width / 2))).toBeLessThan(1.5);
  // Повели в правый нижний угол — рамка там, дальше края не идёт.
  await page.mouse.move(map.x + map.width / 2, map.y + map.height / 2);
  await page.mouse.down();
  await page.mouse.move(map.x + map.width + 30, map.y + map.height + 30, { steps: 5 });
  await page.mouse.up();
  const moved = await box(page, 'camera-here');
  expect(moved.x).toBeGreaterThan(here.x + map.width * 0.3);
  expect(moved.x + moved.width).toBeLessThanOrEqual(map.x + map.width + 0.5);
  expect(moved.y + moved.height).toBeLessThanOrEqual(map.y + map.height + 0.5);
  // Снимок сдвинулся вместе с рамкой.
  await expect(page.getByTestId('camera-photo')).toHaveAttribute('style', /translate\(-/);
  // Стрелки: влево — рамка влево, кадр тот же.
  await press(page, 'left');
  const back = await box(page, 'camera-here');
  expect(back.x).toBeLessThan(moved.x - 2);
  await expect(frame(page)).toHaveAttribute('data-frame', '11');
  // Вышли из увеличения — следующий раз рамка снова посередине.
  await press(page, 'shutter');
  await press(page, 't');
  const again = await box(page, 'camera-here');
  expect(Math.abs(again.x + again.width / 2 - (map.x + map.width / 2))).toBeLessThan(1.5);
});

test('экран нажимается (ART-109): края кадра — листать, середина — DISP, миниатюра — открыть', async ({
  page,
}) => {
  await cameraUp(page);
  await page.getByTestId('camera-tap-next').click();
  await expect(frame(page)).toHaveAttribute('data-frame', '1');
  await page.getByTestId('camera-tap-prev').click();
  await page.getByTestId('camera-tap-prev').click();
  await expect(frame(page)).toHaveAttribute('data-frame', '10');
  // Трети кадра: левая, средняя, правая — во всю высоту.
  const lcd = await box(page, 'camera-view');
  const prev = await box(page, 'camera-tap-prev');
  const disp = await box(page, 'camera-tap-disp');
  expect(prev.width / lcd.width).toBeCloseTo(1 / 3, 1);
  expect(disp.x).toBeGreaterThan(prev.x + prev.width - 1);
  expect(prev.height / lcd.height).toBeCloseTo(1, 1);
  // Середина — DISP: подробно → без сведений → просто.
  await page.getByTestId('camera-tap-disp').click();
  await expect(frame(page)).toHaveAttribute('data-disp', '1');
  await expect(page.getByTestId('camera-info')).not.toHaveText('');
  await page.getByTestId('camera-tap-disp').click();
  await expect(page.getByTestId('camera-count')).toHaveCount(0);
  await expect(page.getByTestId('camera-hint')).toHaveCount(0);
  await page.getByTestId('camera-tap-disp').click();
  await expect(page.getByTestId('camera-count')).toHaveText('10/11');
  // Миниатюры: нажали на кадр — он открыт.
  await press(page, 'home');
  // Кадр 10 — на второй странице: там два кадра, выбранный — в оранжевой рамке.
  await expect(page.locator('[data-testid^="camera-thumb-"]')).toHaveCount(2);
  await expect(page.getByTestId('camera-thumb-10')).toHaveCSS(
    'border-top-color',
    'rgb(243, 154, 30)',
  );
  await expect(page.getByTestId('camera-thumb-11')).toHaveCSS(
    'border-top-color',
    'rgba(0, 0, 0, 0)',
  );
  await page.getByTestId('camera-thumb-11').click();
  await expect(frame(page)).toHaveAttribute('data-mode', 'single');
  await expect(frame(page)).toHaveAttribute('data-frame', '11');
  // Первая страница — девять кадров; нажали на четвёртый.
  await press(page, 'home');
  await press(page, 'left');
  await press(page, 'left');
  await expect(page.locator('[data-testid^="camera-thumb-"]')).toHaveCount(9);
  await expect(page.getByTestId('camera-count')).toHaveText('9/11');
  await page.getByTestId('camera-thumb-4').click();
  await expect(frame(page)).toHaveAttribute('data-mode', 'single');
  await expect(frame(page)).toHaveAttribute('data-frame', '4');
  await expect(page.getByTestId('camera-caption')).toContainText('Кадр 4 из 11');
});

test('DISP (стрелка «вверх»): просто → подробно (номер файла, время из L973, гистограмма) → без сведений; ISO и выдержки нет', async ({
  page,
}) => {
  await cameraUp(page);
  for (let k = 0; k < 7; k++) await page.keyboard.press('ArrowLeft');
  await expect(frame(page)).toHaveAttribute('data-frame', '4');
  await expect(page.getByTestId('camera-info')).toHaveCount(0);
  await press(page, 'up');
  await expect(page.getByTestId('camera-info')).toHaveText('13.10.2009, 08:56:40');
  await expect(page.getByTestId('camera-file')).toHaveText('100-0004');
  await expect(page.locator('[data-testid="camera-hist"] i')).toHaveCount(18);
  // Номер файла слева, время справа, одной строкой; гистограмма — справа над ними.
  const file = await box(page, 'camera-file');
  const time = await box(page, 'camera-info');
  const hist = await box(page, 'camera-hist');
  const lcd = await box(page, 'camera-view');
  expect(Math.abs(file.y - time.y)).toBeLessThan(1);
  expect(time.x).toBeGreaterThan(file.x + file.width);
  expect(hist.y + hist.height).toBeLessThan(time.y);
  expect(hist.x + hist.width).toBeGreaterThan(lcd.x + lcd.width * 0.9);
  // Сведений о съёмке, которых нет в деле, экран не показывает.
  await expect(frame(page)).not.toContainText(/ISO|F\d|1\/\d{2,}/);
  await press(page, 'up');
  await expect(page.getByTestId('camera-count')).toHaveCount(0);
  await expect(page.getByTestId('camera-info')).toHaveCount(0);
  await press(page, 'up');
  await expect(page.getByTestId('camera-count')).toHaveText('4/11');
  await expect(page.getByTestId('camera-info')).toHaveCount(0);
  await press(page, 'up');
  // Вниз при одном кадре — только нажимается.
  await press(page, 'down');
  await expect(frame(page)).toHaveAttribute('data-frame', '4');
  await expect(frame(page)).toHaveAttribute('data-disp', '1');
  // Отошли и взяли снова — время уже открыто, кадр тот же.
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', '');
  await page.getByTestId('device-use').click();
  await expect(frame(page)).toHaveAttribute('data-frame', '4');
  await expect(page.getByTestId('camera-info')).toHaveText('13.10.2009, 08:56:40');
});

test('время съёмки выделяют мышью прямо на экране — «На стену»; нажатие на кадр при этом не срабатывает', async ({
  page,
}) => {
  await cameraUp(page);
  for (let k = 0; k < 7; k++) await page.keyboard.press('ArrowLeft');
  await press(page, 'up');
  await expect(page.getByTestId('camera-info')).toHaveText('13.10.2009, 08:56:40');
  const t = await box(page, 'camera-info');
  await page.mouse.move(t.x + 1, t.y + t.height / 2);
  await page.mouse.down();
  await page.mouse.move(t.x + t.width - 1, t.y + t.height / 2, { steps: 6 });
  await page.mouse.up();
  expect(await page.evaluate(() => window.getSelection()?.toString())).toContain('08:56:40');
  await expect(page.getByTestId('camera-to-wall')).toBeVisible();
  // Кадр и сведения — как были: это выделение, не нажатие на экран.
  await expect(frame(page)).toHaveAttribute('data-frame', '4');
  await expect(frame(page)).toHaveAttribute('data-disp', '1');
  await page.getByTestId('camera-to-wall').click();
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveCount(0);
  await toWall(page);
  await expect(page.locator('.paper-excerpt .excerpt-text')).toContainText('08:56:40');
});

test('меню кнопками (ART-108, ART-109): вкладки слева, «вверх / вниз» — по строкам, «влево / вправо» — значение; только то, что работает', async ({
  page,
}) => {
  await cameraUp(page);
  await press(page, 'menu');
  await expect(page.getByTestId('camera-menu-screen')).toBeVisible();
  await expect(page.getByTestId('camera-menu-title')).toHaveText('Slideshow');
  await expect(page.locator('[data-testid^="camera-item-"]')).toHaveCount(1);
  await expect(page.getByTestId('camera-item-Start')).toHaveCSS(
    'border-top-color',
    'rgb(243, 154, 30)',
  );
  await expect(page.getByTestId('camera-menu-exit')).toHaveCSS(
    'background-color',
    'rgb(31, 63, 138)',
  );
  // Вкладки — колонкой слева от строк.
  const tab = await box(page, 'camera-tab-setup');
  const row = await box(page, 'camera-item-Start');
  expect(tab.x + tab.width).toBeLessThan(row.x);
  expect(tab.y).toBeGreaterThan((await box(page, 'camera-tab-play')).y);
  // Вниз — в «Settings»: три строки, не больше.
  await press(page, 'down');
  await expect(page.getByTestId('camera-menu-title')).toHaveText('Settings');
  await expect(page.locator('[data-testid^="camera-item-"]')).toHaveCount(3);
  await expect(page.getByTestId('camera-item-Erase')).toHaveCount(0);
  await expect(page.getByTestId('camera-value-Mute')).toHaveText('On');
  await expect(page.getByTestId('camera-value-LCD Brightness')).toHaveText('Normal');
  await expect(page.getByTestId('camera-value-Language')).toHaveText('English');
  // Mute: Off — кнопки пищат; On — молчат.
  const beeps = () =>
    page.evaluate(() => Number(document.documentElement.dataset.cameraBeeps ?? 0));
  expect(await beeps()).toBe(0);
  await press(page, 'right');
  await expect(page.getByTestId('camera-value-Mute')).toHaveText('Off');
  await press(page, 'down');
  expect(await beeps()).toBe(1);
  // Яркость: вправо — ярче (до края), экран светлеет.
  const filter = () => frame(page).evaluate((el) => getComputedStyle(el).filter);
  expect(await filter()).toBe('brightness(1)');
  await press(page, 'right');
  await press(page, 'right');
  await expect(page.getByTestId('camera-value-LCD Brightness')).toHaveText('Bright');
  expect(await filter()).toBe('brightness(1.2)');
  await press(page, 'left');
  await press(page, 'left');
  await expect(page.getByTestId('camera-value-LCD Brightness')).toHaveText('Dark');
  await press(page, 'right');
  // Язык — SET: надписи экрана по-русски.
  await press(page, 'down');
  await press(page, 'set');
  await expect(page.getByTestId('camera-value-Language')).toHaveText('Русский');
  await expect(page.getByTestId('camera-menu-title')).toHaveText('Настройки');
  await expect(page.getByTestId('camera-menu-exit')).toHaveText('MENU Выход');
  // Дальше вниз — снова «Слайд-шоу»; SET — пуск.
  await press(page, 'down');
  await expect(page.getByTestId('camera-menu-title')).toHaveText('Слайд-шоу');
  await press(page, 'set');
  await expect(frame(page)).toHaveAttribute('data-mode', 'single');
  await expect(frame(page)).toHaveAttribute('data-slideshow', 'on');
  await expect(page.getByTestId('camera-hint')).toHaveText('Слайд-шоу');
  await press(page, 'play');
  await expect(page.getByTestId('camera-hint')).toHaveText('НАЗАД/ДАЛЕЕ');
});

test('меню нажатиями на экран (ART-109): вкладка, строка, «◀ ▶» у значения, «MENU Exit»', async ({
  page,
}) => {
  await cameraUp(page);
  await press(page, 'menu');
  await page.getByTestId('camera-tab-setup').click();
  await expect(page.getByTestId('camera-menu-title')).toHaveText('Settings');
  // Строку выбрали — рамка на ней, значение не изменилось.
  await page.getByTestId('camera-pick-Language').click();
  await expect(page.getByTestId('camera-item-Language')).toHaveCSS(
    'border-top-color',
    'rgb(243, 154, 30)',
  );
  await expect(page.getByTestId('camera-value-Language')).toHaveText('English');
  // «▶» у значения — меняет и выбирает строку.
  await page.getByTestId('camera-next-Mute').click();
  await expect(page.getByTestId('camera-value-Mute')).toHaveText('Off');
  await expect(page.getByTestId('camera-item-Mute')).toHaveCSS(
    'border-top-color',
    'rgb(243, 154, 30)',
  );
  await page.getByTestId('camera-prev-LCD Brightness').click();
  await expect(page.getByTestId('camera-value-LCD Brightness')).toHaveText('Dark');
  await page.getByTestId('camera-prev-LCD Brightness').click();
  await expect(page.getByTestId('camera-value-LCD Brightness')).toHaveText('Dark');
  await page.getByTestId('camera-next-Language').click();
  await expect(page.getByTestId('camera-pick-Language')).toHaveText('Язык');
  await expect(page.getByTestId('camera-value-Language')).toHaveText('Русский');
  await expect(page.getByTestId('camera-pick-Mute')).toHaveText('Без звука');
  // «MENU Выход» — меню закрыто, кадр на месте.
  await page.getByTestId('camera-menu-exit').click();
  await expect(page.getByTestId('camera-menu-screen')).toHaveCount(0);
  await expect(frame(page)).toHaveAttribute('data-mode', 'single');
  // Слайд-шоу — нажатием на строку «Пуск».
  await press(page, 'menu');
  await page.getByTestId('camera-tab-play').click();
  await page.getByTestId('camera-start').click();
  await expect(frame(page)).toHaveAttribute('data-slideshow', 'on');
  // Нажатие на край кадра останавливает показ и листает.
  await page.getByTestId('camera-tap-prev').click();
  await expect(frame(page)).toHaveAttribute('data-slideshow', 'off');
  await expect(frame(page)).toHaveAttribute('data-frame', '10');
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
