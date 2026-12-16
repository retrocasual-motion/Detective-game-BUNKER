import type { Page } from '@playwright/test';
import { at, expect, lookAtSticker, must, sheet, takeDevice, test, toWall } from './fixtures.ts';

/**
 * Ноутбук руководителя (этап 4c-1; решения автора 10.11 — SCR-C, UI-A, PL-A, CL-D, LW-A, PT-A):
 * экраном к игроку, графический ключ, мини-ОС эпохи; файлы остаются на ноутбуке. Вид экранов —
 * ART-101…ART-104 (прогон, этап 11): экран 1024 × 640, вход с фото за сеткой, обои с арками,
 * проводник с деревом, браузер со вкладками; тесты входа, проводника, сетки значков и браузера
 * переписаны под него.
 */

const KEY = [2, 4, 8, 6]; // A-283

/** Ноутбук со стола — в руки — щелчок по экрану: экран крупно. */
async function laptopUp(page: Page) {
  await takeDevice(page, '47');
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Ноутбук/);
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('laptop-view')).toBeVisible();
}

/**
 * Нарисовать ключ мышью через точки. Места всех точек — одним запросом, мышь — в два шага
 * (R4-10: по запросу на точку и шесть шагов ключ из шести попыток не укладывался в 30 с в CI).
 */
async function draw(page: Page, dots: number[]) {
  const places = await page.evaluate(() =>
    Object.fromEntries(
      [...document.querySelectorAll<SVGElement>('[data-testid^="laptop-dot-"]')].map((el) => {
        const b = el.getBoundingClientRect();
        return [
          el.dataset.testid?.slice('laptop-dot-'.length),
          { x: b.x + b.width / 2, y: b.y + b.height / 2 },
        ];
      }),
    ),
  );
  const at = (n: number) => {
    const p = places[String(n)];
    if (!p) throw new Error(`нет точки ${n}`);
    return p;
  };
  const first = at(dots[0] ?? 1);
  await page.mouse.move(first.x, first.y);
  await page.mouse.down();
  for (const n of dots.slice(1)) {
    const p = at(n);
    await page.mouse.move(p.x, p.y, { steps: 2 });
  }
  await page.mouse.up();
}

async function unlock(page: Page) {
  await draw(page, KEY);
  await expect(page.getByTestId('laptop-desktop')).toBeVisible();
}

const icon = (page: Page, name: string) => page.getByTestId(`lap-icon-${name}`);
/** Окно по началу заголовка. */
const win = (page: Page, title: string) => page.locator(`[data-testid^="lap-win-${title}"]`);
const box = async (page: Page, sel: string) => must(await page.locator(sel).boundingBox(), sel);

// Переписан на этапе 11 прогона (ART-101): подсказка сменяет слово «Подсказка» на том же месте,
// ключ из 2–3 точек молча сбрасывается (строки «не меньше четырёх» больше нет).
test('экран входа (ART-101): a.cole, «Подсказка» ↔ «наш первый знак» без сдвига; короткий ключ сбрасывается молча, неверный — «Неверный ключ»', async ({
  page,
}) => {
  await laptopUp(page);
  const lock = page.getByTestId('laptop-lock');
  await expect(lock).toContainText('a.cole');
  await expect(lock).toContainText('VAULTLINE · рабочее место руководителя программы');
  const msg = page.getByTestId('laptop-lock-msg');
  await expect(msg).toHaveText('Нарисуйте ключ');
  // Подсказка — на месте слова «Подсказка»: ни сетка, ни строка под ней не сдвигаются.
  const hint = page.getByTestId('laptop-hint');
  await expect(hint).toHaveText('Подсказка');
  const before = {
    hint: must(await hint.boundingBox(), 'hint'),
    grid: must(await page.getByTestId('laptop-pattern').boundingBox(), 'grid'),
    foot: await box(page, '.lap-lock-foot'),
  };
  await hint.click();
  await expect(page.getByTestId('laptop-hint-text')).toHaveText('наш первый знак');
  await expect(hint).not.toContainText('Подсказка');
  const after = {
    hint: must(await hint.boundingBox(), 'hint'),
    grid: must(await page.getByTestId('laptop-pattern').boundingBox(), 'grid'),
    foot: await box(page, '.lap-lock-foot'),
  };
  expect(Math.abs(after.hint.y - before.hint.y)).toBeLessThan(0.5);
  expect(Math.abs(after.hint.height - before.hint.height)).toBeLessThan(0.5);
  expect(after.grid).toEqual(before.grid);
  expect(after.foot).toEqual(before.foot);
  // Ещё щелчок — снова слово «Подсказка».
  await hint.click();
  await expect(hint).toHaveText('Подсказка');
  // Две точки — не ключ: сетка очищается, сообщение то же, попытка не тратится.
  await draw(page, [1, 2]);
  await expect(msg).toHaveText('Нарисуйте ключ');
  await expect(page.locator('.lap-pattern [data-on]')).toHaveCount(0);
  await draw(page, [1, 2, 3, 6, 9]);
  await expect(msg).toHaveText('Неверный ключ');
  // Отвёл взгляд — ноутбук снова в руках.
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('laptop-view')).toHaveCount(0);
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Ноутбук/);
});

const has = async (page: Page, id: string) => {
  const r = await page.request.get('/api/materials');
  return ((await r.json()) as { id: string }[]).some((m) => m.id === id);
};

test('картинка учётной записи — обычная (A-283): без знака; двойной щелчок и колесо ничего не открывают', async ({
  page,
}) => {
  await laptopUp(page);
  const avatar = page.getByTestId('laptop-avatar');
  await expect(avatar).toBeVisible();
  // Угла знака (две линии под прямым углом) больше нет — стандартный силуэт.
  await expect(avatar.locator('path[stroke]')).toHaveCount(0);
  await expect(avatar.locator('circle')).toHaveCount(1);
  const before = await avatar.boundingBox();
  await avatar.dblclick();
  await avatar.hover();
  await page.mouse.wheel(0, -300);
  await page.waitForTimeout(800);
  const after = await avatar.boundingBox();
  expect(after?.width).toBe(before?.width);
  expect(await has(page, 'L947')).toBe(false);
});

test('наклейка на дне (A-283, Z-A): перевернуть дном, приблизить колесом — L947 в деле; издалека — нет', async ({
  page,
}) => {
  await takeDevice(page, '47');
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Ноутбук/);
  // Только перевернуть, не приближая, — наклейка мелко: ничего не открыто.
  await page.mouse.move(683, 500);
  await page.mouse.down();
  await page.mouse.move(683, 160, { steps: 15 });
  await page.mouse.up();
  await expect(page.getByTestId('laptop-sticker')).toBeVisible();
  await page.waitForTimeout(600);
  expect(await has(page, 'L947')).toBe(false);
  await page.mouse.click(683, 384, { button: 'right' });
  await lookAtSticker(page);
  await expect.poll(() => has(page, 'L947'), { timeout: 10_000 }).toBe(true);
});

// Переписан на этапе 11 прогона: предел сервера — три неверных ключа (`access.json`), а не пять;
// прежний тест рисовал пять и принимал любую из двух строк.
test('три неверных ключа — поле молчит 2 минуты, отсчёт на экране (LK-A)', async ({ page }) => {
  await laptopUp(page);
  const msg = page.getByTestId('laptop-lock-msg');
  for (let k = 0; k < 2; k++) {
    await draw(page, [1, 2, 3, 6]);
    await expect(msg).toHaveText('Неверный ключ');
    // Сетка очистилась — можно рисовать снова.
    await expect(msg).toHaveText('Нарисуйте ключ');
  }
  await draw(page, [1, 2, 3, 6]);
  await expect(msg).toContainText('Повторите через 1:5');
  // Верный ключ во время паузы не принимается.
  await draw(page, KEY);
  await expect(page.getByTestId('laptop-desktop')).toHaveCount(0);
  await expect(msg).toContainText('Повторите через');
});

test('верный ключ — рабочий стол из канона, часы — время игрока и 16.11.2009; вход сохраняется', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  for (const name of [
    'Отчёты',
    'Тревога',
    'Доклад_Р.txt',
    'Сохранённое',
    'Личные дела VL-31',
    'Корзина',
    'Браузер',
    'Принтер',
  ])
    await expect(page.getByTestId(`lap-icon-${name}`)).toBeVisible();
  const now = new Date();
  const hh = `${String(now.getHours()).padStart(2, '0')}:`;
  await expect(page.getByTestId('lap-clock')).toContainText('16.11.2009');
  await expect(page.getByTestId('lap-clock')).toContainText(hh);
  // Блокнот: «Доклад_Р.txt».
  await page.getByTestId('lap-icon-Доклад_Р.txt').dblclick();
  await expect(page.getByTestId('lap-notepad')).toContainText('e.pierce.uk@mailbridge.net');
  // Файлы — на ноутбуке: на стене и во «Входящих» их нет (LW-A).
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveCount(0);
  await expect(sheet(page, 'L563')).toHaveCount(0);
  await expect(page.getByTestId('inbox-L563')).toHaveCount(0);
  // Снова к ноутбуку — ключ уже введён: экран приветствия, «Войти» — рабочий стол.
  await laptopUp(page);
  await expect(page.getByTestId('laptop-welcome')).toContainText('a.cole');
  // На экране приветствия — та же стандартная картинка, без знака (A-283).
  await expect(page.getByTestId('laptop-welcome-avatar').locator('path[stroke]')).toHaveCount(0);
  await page.getByTestId('laptop-enter').click();
  await expect(page.getByTestId('laptop-desktop')).toBeVisible();
});

// Переписаны на этапе 11 прогона (ART-103): одно окно «Проводник» с деревом и «крошками» вместо окна
// на папку со строкой адреса; проигрыватель — как на компьютере, реплики субтитром.
test('проводник (ART-103): дерево, «крошки», «▲», «◀», сортировка; «Свойства» — только у записи', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  await icon(page, 'Тревога').dblclick();
  const exp = page.getByTestId('lap-explorer');
  await expect(exp).toHaveAttribute('data-path', 'Тревога');
  await expect(win(page, 'Проводник — Тревога')).toBeVisible();
  await expect(page.getByTestId('os-crumbs')).toHaveText('Рабочий стол › Тревога');
  await expect(page.getByTestId('os-tree').locator('button')).toHaveText([
    'Рабочий стол',
    'Отчёты',
    'Тревога',
    'Сохранённое',
    'Личные дела VL-31',
    'Корзина',
  ]);
  await expect(page.getByTestId('os-tree-Тревога')).toHaveAttribute('data-on', 'true');
  await expect(page.getByTestId('lap-count')).toHaveText('Объектов: 3');
  // Колонки папки записей; щелчок по заголовку сортирует.
  const files = page.getByTestId('lap-files');
  await expect(files.locator('thead th')).toHaveText(['Имя', 'Длительность', 'Изменён']);
  const durs = () => files.locator('tbody tr td:nth-child(2)').allTextContents();
  expect(await durs()).toEqual(['0:22', '0:31', '0:26']);
  await page.getByTestId('os-sort-dur').click();
  expect(await durs()).toEqual(['0:22', '0:26', '0:31']);
  await page.getByTestId('os-sort-dur').click();
  expect(await durs()).toEqual(['0:31', '0:26', '0:22']);
  // Правый щелчок по записи → «Открыть / Свойства»; «Свойства» — окно с «ОК».
  const take1 = page.getByTestId('lap-file-vneshnee_take1.wav');
  await take1.click({ button: 'right' });
  await expect(page.getByTestId('lap-menu-open')).toBeVisible();
  await page.getByTestId('lap-props').click();
  const props = page.getByTestId('lap-properties');
  await expect(props).toContainText('Звук (WAV)');
  await expect(props).toContainText('C:\\Рабочий стол\\Тревога');
  await expect(props).toContainText('0:22');
  await expect(props).toContainText('15.09.2009');
  await page.getByTestId('lap-props-ok').click();
  await expect(props).toHaveCount(0);
  // «▲» — на уровень выше: рабочий стол списком; «◀» — назад в «Тревогу»; «крошка» — тоже переход.
  await page.getByTestId('os-up').click();
  await expect(exp).toHaveAttribute('data-path', '');
  await expect(win(page, 'Проводник — Рабочий стол')).toBeVisible();
  await expect(page.getByTestId('os-up')).toBeDisabled();
  await expect(page.getByTestId('lap-file-Доклад_Р.txt')).toBeVisible();
  await page.getByTestId('os-back').click();
  await expect(exp).toHaveAttribute('data-path', 'Тревога');
  await page.getByTestId('os-crumb-Рабочий стол').click();
  await expect(exp).toHaveAttribute('data-path', '');
  // Папка в списке — двойным щелчком внутрь, в том же окне.
  await page.getByTestId('lap-file-Личные дела VL-31').dblclick();
  await expect(exp).toHaveAttribute('data-path', 'Личные дела VL-31');
  await expect(page.locator('[data-testid^="lap-win-Проводник"]')).toHaveCount(1);
  // У документа «Свойств» нет (A-251): в меню — только «Открыть».
  await page.locator('[data-testid^="lap-file-"]').first().click({ button: 'right' });
  await expect(page.getByTestId('lap-menu-open')).toBeVisible();
  await expect(page.getByTestId('lap-props')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('os-menu')).toHaveCount(0);
  await expect(page.getByTestId('laptop-desktop')).toBeVisible();
});

test('проигрыватель записи (ART-103 п. 1): двойной щелчок — запись идёт, реплики субтитром; пауза, стоп, шкала', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  await icon(page, 'Тревога').dblclick();
  await page.getByTestId('lap-file-vneshnee_take1.wav').dblclick();
  await expect(win(page, 'vneshnee_take1.wav — Проигрыватель')).toBeVisible();
  const player = page.getByTestId('lap-player');
  await expect(page.getByTestId('os-state')).toHaveText('Воспроизведение');
  await expect(page.getByTestId('os-time')).toContainText('/ 00:22');
  // Звука в сборке нет (K8): то, что звучит, — субтитром, всегда.
  const sub = page.getByTestId('lap-sub');
  await expect(sub).toHaveAttribute('data-material', 'L561');
  await expect(sub).toContainText('Внимание');
  await expect(page.getByTestId('os-time')).not.toHaveText('00:00 / 00:22');
  // Пауза — кнопкой; щелчок по полю записи — снова пуск; стоп — в начало.
  await page.getByTestId('os-play').click();
  await expect(page.getByTestId('os-state')).toHaveText('Пауза');
  await player.locator('.lap-player-screen').click({ position: { x: 40, y: 40 } });
  await expect(page.getByTestId('os-state')).toHaveText('Воспроизведение');
  await page.getByTestId('os-stop').click();
  await expect(page.getByTestId('os-time')).toHaveText('00:00 / 00:22');
  // Шкала: щелчок дальше — другая фраза той же записи; второй голос — со своей пометкой.
  const seek = must(await page.getByTestId('os-seek').boundingBox(), 'seek');
  await page.mouse.click(seek.x + seek.width * 0.13, seek.y + seek.height / 2);
  await expect(page.getByTestId('os-time')).not.toHaveText('00:00 / 00:22');
  await expect(sub).toContainText('Внешнее сообщение');
  await page.mouse.click(seek.x + seek.width * 0.8, seek.y + seek.height / 2);
  await expect(sub).toContainText('Мужской голос, басовитый: Медленнее.');
  await expect(sub).not.toContainText('Внешнее сообщение');
  await expect(player).toContainText('Женский голос');
});

test('окна (ART-103): блокнот со строкой «Изменён», таблица с листами и «$», корзина с четырьмя колонками; меню без действий нет', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  // Блокнот.
  await icon(page, 'Доклад_Р.txt').dblclick();
  await expect(win(page, 'Доклад_Р.txt — Блокнот')).toBeVisible();
  await expect(page.getByTestId('lap-notepad-status')).toHaveText('Изменён 13.10.2009 08:12');
  // Корзина — из дерева проводника: откуда и когда удалено; двойной щелчок открывает файл.
  await page.getByTestId('lap-pin-explorer').click();
  await page.getByTestId('os-tree-Корзина').click();
  await expect(win(page, 'Проводник — Корзина')).toBeVisible();
  const files = page.getByTestId('lap-files');
  await expect(files.locator('thead th')).toHaveText([
    'Имя',
    'Исходное расположение',
    'Изменён',
    'Удалён',
  ]);
  await expect(files).toContainText('25.09.2009');
  await expect(page.getByTestId('lap-explorer')).not.toContainText('Восстановить');
  await page.getByTestId('lap-file-Хейлу_заявление.doc').dblclick();
  await expect(page.getByTestId('lap-doc')).toContainText('Причина:');
  await win(page, 'Хейлу_заявление.doc').locator('.lap-x').click();
  await expect(page.getByTestId('lap-doc')).toHaveCount(0);
  // Отчёт о расходах — таблицей: буквы столбцов, номера строк, листы вкладками, «Составил».
  await page.getByTestId('os-tree-Отчёты').click();
  await page.getByTestId('lap-file-расходы_объект_2008-2009.xls').dblclick();
  const sheet = page.getByTestId('lap-sheet');
  await expect(sheet).toContainText('Aspen Bank');
  await expect(sheet).toContainText('Сумма, $');
  await expect(sheet).toContainText('$3 000');
  await expect(sheet.locator('thead th')).toHaveText(['', 'A', 'B', 'C', 'D', 'E']);
  await expect(sheet.locator('tbody tr').first().locator('th')).toHaveText('1');
  await expect(page.getByTestId('lap-sheet-foot')).toHaveText('Составил: А. Коул');
  await expect(page.getByTestId('lap-sheettab-Наличные')).toHaveAttribute('aria-selected', 'true');
  await page.getByTestId('lap-sheettab-Перевод').click();
  await expect(sheet).not.toContainText('$3 000');
  await expect(sheet).toContainText('перевод');
  // Ни одного меню без действия (ART-94): строк «Файл / Правка / Вид…» нет ни в одном окне.
  await expect(page.locator('.lap-menubar')).toHaveCount(0);
  await expect(page.getByTestId('laptop-desktop')).not.toContainText('Правка');
});

test('рабочий стол (ART-102): обои с арками, значки двумя столбцами слева, «Корзина» — в правом нижнем углу; панель — «Меню», Проводник, Браузер, окна значками', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  // Обои: шесть тонких арок и три дуги знака — одним рисунком.
  await expect(page.getByTestId('lap-wallpaper').locator('path')).toHaveCount(9);
  // Значки по умолчанию: два столбца слева, корзина — последняя клетка сетки.
  const at = async (name: string) => must(await icon(page, name).boundingBox(), name);
  const col1 = ['Браузер', 'Принтер', 'Отчёты', 'Тревога', 'Сохранённое'];
  const col2 = ['Личные дела VL-31', 'Доклад_Р.txt', 'Регламент_2009.doc', 'Распорядок.doc'];
  const first = await at('Браузер');
  for (const [k, name] of col1.entries()) {
    const b = await at(name);
    expect(Math.abs(b.x - first.x), name).toBeLessThan(1);
    if (k) expect(b.y, name).toBeGreaterThan((await at(col1[k - 1] ?? '')).y);
  }
  for (const [k, name] of col2.entries()) {
    const b = await at(name);
    expect(b.x - first.x, name).toBeGreaterThan(80);
    expect(Math.abs(b.y - (await at(col1[k] ?? '')).y), name).toBeLessThan(1);
  }
  const screen = await box(page, '.lap-screen');
  const bar = await box(page, '.lap-taskbar');
  const trash = await at('Корзина');
  const k = screen.width / 1024;
  // Поля у корзины справа и снизу — те же, что у первого значка слева и сверху.
  expect(
    Math.abs(first.x - screen.x - (screen.x + screen.width - (trash.x + trash.width))),
  ).toBeLessThan(2);
  expect(Math.abs(first.y - screen.y - (bar.y - (trash.y + 76 * k)))).toBeLessThan(2);
  // Панель задач: «Меню» с отступом от края, закреплённые Проводник и Браузер.
  const start = must(await page.getByTestId('lap-startbtn').boundingBox(), 'start');
  expect(start.x - screen.x).toBeGreaterThan(8 * k);
  await page.getByTestId('lap-pin-explorer').click();
  await expect(page.getByTestId('lap-explorer')).toHaveAttribute('data-path', '');
  await page.getByTestId('lap-pin-browser').click();
  await expect(page.getByTestId('lap-browser')).toBeVisible();
  // Открытые окна — значками: названия на кнопке нет, оно в подсказке.
  const task = page.getByTestId('lap-task-explorer');
  await expect(task).toHaveText('');
  await expect(task).toHaveAttribute('title', 'Проводник — Рабочий стол');
  await task.click();
  await expect(win(page, 'Проводник')).toBeVisible();
  // Кнопки окна не касаются линии под заголовком (ART-104 п. 2): заголовок 28, кнопки 17 × 15.
  const title = must(await win(page, 'Проводник').locator('.lap-title').boundingBox(), 'title');
  const x = must(await win(page, 'Проводник').locator('.lap-x').boundingBox(), 'x');
  expect(Math.round(title.height / k)).toBe(28);
  expect(Math.round(x.width / k)).toBe(17);
  expect(Math.round(x.height / k)).toBe(15);
  expect(title.y + title.height - (x.y + x.height)).toBeGreaterThan(4 * k);
  // «Меню» — только работающие пункты; «Завершить сеанс» — экран приветствия.
  await page.getByTestId('lap-startbtn').click();
  await expect(page.getByTestId('lap-start').locator('button')).toHaveText([
    'Браузер',
    'Принтер',
    'Рабочий стол',
    'Корзина',
    'Завершить сеанс',
  ]);
  await page.getByTestId('lap-start-trash').click();
  await expect(page.getByTestId('lap-explorer')).toHaveAttribute('data-path', 'Корзина');
  await page.getByTestId('lap-startbtn').click();
  await page.getByTestId('lap-logout').click();
  await expect(page.getByTestId('laptop-welcome')).toContainText('a.cole');
});

test('неверный ключ и сразу новый — новый не обрывается (правка автора 10.11)', async ({
  page,
}) => {
  await laptopUp(page);
  await draw(page, [1, 2, 3, 6]);
  await expect(page.getByTestId('laptop-lock-msg')).toHaveText('Неверный ключ');
  // Сразу, пока «Неверный ключ» ещё на экране: отложенная очистка не стирает новый ключ.
  await draw(page, KEY);
  await expect(page.getByTestId('laptop-desktop')).toBeVisible();
});

test('значки двигают; окна и места значков — на месте после выхода и перезагрузки', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  const icon = page.getByTestId('lap-icon-Доклад_Р.txt');
  const a = await icon.boundingBox();
  if (!a) throw new Error('нет значка');
  await page.mouse.move(a.x + a.width / 2, a.y + 20);
  await page.mouse.down();
  await page.mouse.move(a.x + a.width / 2 + 300, a.y + 60, { steps: 10 });
  await page.mouse.up();
  const b = must(await icon.boundingBox(), 'b');
  expect(b.x - a.x).toBeGreaterThan(200);
  await icon.dblclick();
  await expect(page.getByTestId('lap-notepad')).toBeVisible();
  await page.waitForTimeout(700);
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await laptopUp(page);
  await page.getByTestId('laptop-enter').click();
  await expect(page.getByTestId('lap-notepad')).toContainText('e.pierce.uk@mailbridge.net');
  const c = must(await page.getByTestId('lap-icon-Доклад_Р.txt').boundingBox(), 'c');
  expect(Math.abs(c.x - b.x)).toBeLessThan(3);
});

test('значки — по невидимой сетке: отпустили на занятое место — встаёт в соседнюю клетку', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  const moving = page.getByTestId('lap-icon-Доклад_Р.txt');
  const target = await page.getByTestId('lap-icon-Отчёты').boundingBox();
  const a = await moving.boundingBox();
  if (!a || !target) throw new Error('нет значков');
  await page.mouse.move(a.x + a.width / 2, a.y + 20);
  await page.mouse.down();
  await page.mouse.move(target.x + target.width / 2 + 7, target.y + 25, { steps: 10 });
  await page.mouse.up();
  const b = await moving.boundingBox();
  if (!b) throw new Error('нет значка');
  // Не на «Отчётах» и ровно в клетке сетки ноутбука (10 × 6 на экране 1024 × 640, поля 12).
  const screen = await page.locator('.lap-screen').boundingBox();
  if (!screen) throw new Error('нет экрана');
  const k = screen.width / 1024;
  const kx = (b.x - target.x) / (((1024 - 24) / 10) * k);
  const ky = (b.y - target.y) / (((606 - 24) / 6) * k);
  expect(Math.abs(kx) + Math.abs(ky)).toBeGreaterThan(0.9);
  expect(Math.abs(kx - Math.round(kx))).toBeLessThan(0.05);
  expect(Math.abs(ky - Math.round(ky))).toBeLessThan(0.05);
});

// Переписан на этапе 11 прогона: правый нижний угол занят «Корзиной» (ART-102) — значок ведут в
// правый верхний; первый значок стола теперь «Браузер».
test('сетка равномерная: в правом верхнем углу значок стоит так же, как в левом верхнем; занятый угол не занять', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  const screen = await page.locator('.lap-screen').boundingBox();
  const bar = await page.locator('.lap-taskbar').boundingBox();
  const first = await page.getByTestId('lap-icon-Браузер').boundingBox();
  const moving = page.getByTestId('lap-icon-Распорядок.doc');
  const a = await moving.boundingBox();
  if (!screen || !bar || !first || !a) throw new Error('нет экрана');
  await page.mouse.move(a.x + a.width / 2, a.y + 20);
  await page.mouse.down();
  await page.mouse.move(screen.x + screen.width - 5, screen.y + 5, { steps: 12 });
  await page.mouse.up();
  const b = must(await moving.boundingBox(), 'b');
  const left = first.x - screen.x;
  const right = screen.x + screen.width - (b.x + b.width);
  expect(Math.abs(left - right)).toBeLessThan(2);
  expect(Math.abs(b.y - first.y)).toBeLessThan(2);
  // В правый нижний угол, где стоит «Корзина», — значок встаёт в соседнюю клетку, не поверх.
  const trash = must(await page.getByTestId('lap-icon-Корзина').boundingBox(), 'trash');
  await page.mouse.move(b.x + b.width / 2, b.y + 20);
  await page.mouse.down();
  await page.mouse.move(screen.x + screen.width - 5, bar.y - 5, { steps: 12 });
  await page.mouse.up();
  const c = must(await moving.boundingBox(), 'c');
  expect(Math.abs(c.x - trash.x) + Math.abs(c.y - trash.y)).toBeGreaterThan(60);
  expect(must(await page.getByTestId('lap-icon-Корзина').boundingBox(), 'trash')).toEqual(trash);
});

test('вплотную — та же вещь (WM-B): правая кнопка на экране — его; мимо ноутбука — снова в руках', async ({
  page,
}) => {
  await laptopUp(page);
  const held = page.getByTestId('held');
  await expect(held).toHaveAttribute('data-focus', 'laptop');
  // Правая кнопка по экрану — меню экрана, не «отойти».
  await page.mouse.click(...at(page, 683, 400), { button: 'right' });
  await expect(page.getByTestId('laptop-view')).toBeVisible();
  // Правая кнопка мимо ноутбука — снова вещь в руках.
  await page.mouse.click(...at(page, 1345, 420), { button: 'right' });
  await expect(held).toHaveAttribute('data-focus', '');
  await expect(page.getByTestId('laptop-view')).toHaveCount(0);
  await expect(held).toBeVisible();
});

test('ноутбук — модель (прогон, этап 5): крышка открыта, кнопка тачпада уходит под указателем, повели — это поворот; щелчок по экрану — вплотную', async ({
  page,
}) => {
  await takeDevice(page, '47');
  const canvas = page.locator('.held canvas');
  await expect(canvas).toHaveAttribute('data-prop', /^laptop-47:/);
  await expect(canvas).toHaveAttribute('data-lid', 'open');
  const at = async (id: string) => {
    const b = must(await page.getByTestId(id).boundingBox(), id);
    return { x: b.x + b.width / 2, y: b.y + b.height / 2 };
  };
  // Кнопка тачпада: нажали — утоплена, отпустили — вернулась; ноутбук при этом не открылся.
  const pad = await at('laptop-pad-l');
  await page.mouse.move(pad.x, pad.y);
  await page.mouse.down();
  await expect(canvas).toHaveAttribute('data-key', 'btn_pad_l');
  await page.mouse.up();
  await expect(canvas).toHaveAttribute('data-key', '');
  await expect(page.getByTestId('laptop-view')).toHaveCount(0);
  // Нажали и повели дальше 7 пикселей — кнопка отпущена, вещь поворачивается: кнопка уехала.
  await page.mouse.move(pad.x, pad.y);
  await page.mouse.down();
  await expect(canvas).toHaveAttribute('data-key', 'btn_pad_l');
  await page.mouse.move(pad.x + 90, pad.y, { steps: 6 });
  await expect(canvas).toHaveAttribute('data-key', '');
  await page.mouse.up();
  await expect.poll(async () => Math.abs((await at('laptop-pad-l')).x - pad.x)).toBeGreaterThan(20);
  // Правая кнопка — «как было».
  await page.mouse.click(120, 700, { button: 'right' });
  // Щелчок мышью по самому экрану — вплотную, экран живой.
  await expect.poll(async () => Math.abs((await at('laptop-pad-l')).x - pad.x)).toBeLessThan(3);
  // (в стороне от невидимой кнопки экрана — по самой модели)
  const scr = await at('device-use');
  await page.mouse.click(scr.x + 90, scr.y - 50);
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'laptop');
  await expect(page.getByTestId('laptop-view')).toBeVisible();
});

test('выписка с ноутбука: по ссылке — сразу файл, без «Войти» (7.5, автор 21.11)', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  await page.getByTestId('lap-icon-Доклад_Р.txt').dblclick();
  const pad = page.getByTestId('lap-notepad');
  await expect(pad).toContainText('e.pierce.uk@mailbridge.net');
  await pad.evaluate((root) => {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const i = (n.textContent ?? '').indexOf('e.pierce.uk@mailbridge.net');
      if (i < 0) continue;
      const r = document.createRange();
      r.setStart(n, i);
      r.setEnd(n, i + 'e.pierce.uk@mailbridge.net'.length);
      window.getSelection()?.removeAllRanges();
      window.getSelection()?.addRange(r);
      n.parentElement?.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
      return;
    }
  });
  await page.getByTestId('laptop-to-wall').click();
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveCount(0);
  await toWall(page);
  await page.locator('.paper-excerpt .excerpt-text').click();
  await expect(page.getByTestId('laptop-desktop')).toBeVisible();
  await expect(page.getByTestId('laptop-welcome')).toHaveCount(0);
  await expect(page.getByTestId('lap-notepad')).toBeVisible();
});

test('RV-32: ключ щелчками по точкам и «Войти» — тоже входит', async ({ page }) => {
  await laptopUp(page);
  for (const n of KEY) await page.getByTestId(`laptop-dot-${n}`).click();
  await expect(page.getByTestId('laptop-lock-msg')).toContainText('«Войти»');
  await page.getByTestId('laptop-enter').click();
  await expect(page.getByTestId('laptop-desktop')).toBeVisible();
});

// Переписан на этапе 11 прогона (ART-103 п. 5): у браузера ноутбука свои вкладки, как на компьютере.
test('браузер ноутбука (A-288 п. 9): четыре закладки — четыре страницы здесь же, новой вкладки обозревателя нет; выписка — сразу на стене', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  await page.getByTestId('lap-icon-Браузер').dblclick();
  const tabs = page.context().pages().length;
  const web = page.getByTestId('lap-web');
  const fav = (domain: string) => page.getByTestId(`lap-fav-${domain}`);
  for (const domain of ['healthway-nutrition.com', 'aspen-bank.com', 'vaultline-program.com']) {
    await fav(domain).click();
    await expect(web.getByTestId('site')).toHaveAttribute('data-domain', domain);
  }
  await fav('blackwood-chronicle.com').click();
  await expect(web.getByTestId('site')).toHaveCount(0);
  await expect(web).not.toBeEmpty();
  expect(page.context().pages().length).toBe(tabs);
  // Каждая закладка — своей вкладкой браузера ноутбука (как на компьютере, ART-98); уже открытая —
  // переход на её вкладку, а не ещё одна.
  const ownTabs = page.getByTestId('lap-browser').locator('.pc-tab');
  await expect(ownTabs).toHaveCount(4);
  await fav('aspen-bank.com').click();
  await expect(ownTabs).toHaveCount(4);
  await expect(page.getByTestId('lap-tab-2')).toHaveAttribute('data-on', 'true');
  // Выписка со страницы сайта на ноутбуке — сразу на стене, источник — сайт.
  await fav('vaultline-program.com').click();
  await web.locator('.site-main').evaluate((root) => {
    const w = 'Месяц тишины';
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const i = (n.textContent ?? '').indexOf(w);
      if (i < 0) continue;
      const r = document.createRange();
      r.setStart(n, i);
      r.setEnd(n, i + w.length);
      window.getSelection()?.removeAllRanges();
      window.getSelection()?.addRange(r);
      n.parentElement?.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
      return;
    }
    throw new Error('нет слов');
  });
  await page.getByTestId('laptop-to-wall').click();
  for (let k = 0; k < 3 && (await page.getByTestId('held').isVisible()); k++) {
    await page.keyboard.press('Escape');
    await page.waitForTimeout(300);
  }
  await expect(page.getByTestId('held')).toBeHidden();
  await toWall(page);
  const card = page.locator('.paper-excerpt');
  await expect(card).toContainText('Месяц тишины');
  await expect(card).toContainText('vaultline-program.com');
  // Щелчок по выписке — сайт в браузере компьютера следователя.
  await card.locator('.excerpt-text').click();
  await expect(page.getByTestId('pc-web').getByTestId('site')).toHaveAttribute(
    'data-domain',
    'vaultline-program.com',
  );
});

// Переписан на этапе 11 прогона (ART-103 п. 5): адрес из строки открывается новой вкладкой, как на
// компьютере; прежняя страница остаётся на своей вкладке, «назад» — у каждой вкладки свой.
test('браузер ноутбука: адрес вручную — сайт дела; чужой адрес — страница не открылась, сайт остался на своей вкладке (RV-84); «назад» — по ссылкам внутри вкладки', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  await page.getByTestId('lap-icon-Браузер').dblclick();
  const browser = page.getByTestId('lap-browser');
  const web = page.getByTestId('lap-web');
  const go = async (address: string) => {
    await page.getByTestId('lap-url').fill(address);
    await page.getByTestId('lap-url').press('Enter');
  };
  await go('vaultline-program.com');
  await expect(web.getByTestId('site')).toHaveAttribute('data-domain', 'vaultline-program.com');
  await expect(browser.locator('.pc-tab')).toHaveCount(1);
  await go('google.com');
  await expect(web.getByTestId('site')).toHaveCount(0);
  await expect(web).not.toBeEmpty();
  // Чужой адрес — новой вкладкой; у неё «назад» некуда, сайт — на первой вкладке, как был.
  await expect(browser.locator('.pc-tab')).toHaveCount(2);
  await expect(page.getByTestId('lap-web-back')).toBeDisabled();
  await page.getByTestId('lap-tab-1').locator('.pc-tab-name').click();
  await expect(web.getByTestId('site')).toHaveAttribute('data-domain', 'vaultline-program.com');
  await expect(page.getByTestId('lap-url')).toHaveValue('vaultline-program.com');
});

test('браузер ноутбука (ART-103 п. 5): вкладки с короткими названиями, короткие закладки, сохранённая страница — вкладкой; вкладки на месте после перезагрузки', async ({
  page,
}) => {
  await laptopUp(page);
  await unlock(page);
  await page.getByTestId('lap-pin-browser').click();
  const browser = page.getByTestId('lap-browser');
  const tab = (n: number) => page.getByTestId(`lap-tab-${n}`);
  // Закладки — короткими подписями; полное название и адрес — в подсказке.
  const fav = page.getByTestId('lap-fav-aspen-bank.com');
  await expect(browser.locator('.lap-favbar')).toContainText('Закладки:');
  expect(((await fav.textContent()) ?? '').length).toBeLessThan(40);
  await expect(fav).toHaveAttribute('title', /aspen-bank\.com/);
  // Первая вкладка — пустая; закладка — в ней; «＋» — новая пустая вкладка.
  await expect(browser.locator('.pc-tab')).toHaveCount(1);
  await page.getByTestId('lap-fav-vaultline-program.com').click();
  await expect(page.getByTestId('lap-web').getByTestId('site')).toHaveAttribute(
    'data-domain',
    'vaultline-program.com',
  );
  await page.getByTestId('lap-tab-add').click();
  await expect(browser.locator('.pc-tab')).toHaveCount(2);
  await expect(tab(2)).toHaveAttribute('data-on', 'true');
  await expect(page.getByTestId('lap-url')).toHaveValue('');
  await fav.click();
  await expect(page.getByTestId('lap-web').getByTestId('site')).toHaveAttribute(
    'data-domain',
    'aspen-bank.com',
  );
  // Название вкладки — коротко, не шире ≈150 px; длинное обрезано многоточием.
  const k = (await box(page, '.lap-screen')).width / 1024;
  for (const n of [1, 2]) {
    const b = must(await tab(n).boundingBox(), `tab ${n}`);
    expect(b.width / k).toBeLessThanOrEqual(151);
  }
  await expect(tab(1).locator('.pc-tab-name')).toHaveText('VAULTLINE');
  // Вкладки независимы: вернулись на первую — там сайт программы, со своим «назад».
  await tab(1).locator('.pc-tab-name').click();
  await expect(page.getByTestId('lap-web').getByTestId('site')).toHaveAttribute(
    'data-domain',
    'vaultline-program.com',
  );
  await expect(page.getByTestId('lap-url')).toHaveValue('vaultline-program.com');
  // Сохранённая страница из папки — новой вкладкой браузера, с шапкой издания (L564).
  await page.getByTestId('lap-pin-explorer').click();
  await page.getByTestId('os-tree-Сохранённое').click();
  await page.locator('[data-testid^="lap-file-"]').first().dblclick();
  await expect(browser.locator('.pc-tab')).toHaveCount(3);
  await expect(tab(3).locator('.pc-tab-name')).toHaveText('The Signal');
  await expect(page.getByTestId('lap-url')).toHaveValue(/^C:\\Рабочий стол\\Сохранённое\\.+\.htm$/);
  const saved = page.getByTestId('lap-web');
  await expect(saved).toHaveAttribute('data-material', 'L564');
  await expect(saved).toContainText('независимые новости');
  await expect(saved).toContainText('Месяц под землёй');
  // «×» закрывает вкладку.
  await page.getByTestId('lap-tab-close-2').click();
  await expect(browser.locator('.pc-tab')).toHaveCount(2);
  // Вкладки сохраняются вместе с окнами: перезагрузка — те же две, открыта сохранённая страница.
  await page.waitForTimeout(700);
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await laptopUp(page);
  await page.getByTestId('laptop-enter').click();
  await expect(page.getByTestId('lap-browser').locator('.pc-tab')).toHaveCount(2);
  await expect(page.getByTestId('lap-tab-2').locator('.pc-tab-name')).toHaveText('The Signal');
  await expect(page.getByTestId('lap-web')).toContainText('Месяц под землёй');
});
