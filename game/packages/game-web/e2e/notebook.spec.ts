import type { Page } from '@playwright/test';
import {
  expect,
  must,
  openNotebook,
  roomShown,
  STRIP,
  savedPut,
  sheet,
  takeDevice,
  test,
  toWall,
  units,
} from './fixtures.ts';

/**
 * Блокнот следователя — служебная книжка (правки автора 11.11 и 27.11; DV-A, T-41): файлы
 * устройств на стену не переносятся — что важно, игрок записывает сам. Открывается только кнопкой
 * «Блокнот», в первый раз — обложкой с именем; запись — сплошным текстом на 17 строках страницы,
 * без прокрутки; почерк трёх размеров. Тесты переписаны под T-41 (прежде — язычок с торчащим
 * краем, 15 строк, страницы хранились по отдельности) и под T-60 (правка автора 16.12: книжка
 * меньше и у правого края, уход — своя анимация, листание; прежде — 80 % высоты окна, 5,5 % от
 * края, уход — приход, пущенный назад).
 */

const text = (page: Page) => page.getByTestId('notebook-text');
const count = (page: Page) => page.getByTestId('notebook-count');
const tab = (page: Page) => page.getByTestId('notebook-tab');
const book = (page: Page) => page.getByTestId('notebook');

/** Точка внутри элемента принадлежит ему — он сверху, а не под другим слоем. */
async function isOnTop(page: Page, testId: string) {
  return page.getByTestId(testId).evaluate((el) => {
    const r = el.getBoundingClientRect();
    const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return !!hit && (el === hit || el.contains(hit));
  });
}

/** Окно страницы (17 строк) и шаг строки бумаги на экране. */
async function paper(page: Page) {
  const vp = must(page.viewportSize(), 'окно');
  const line = (Math.min(0.68 * vp.height, 0.5 * vp.width) * 92) / 1952;
  const clip = must(await page.locator('.notebook-clip').boundingBox(), 'окно страницы');
  return { line, clip };
}

async function laptopUp(page: Page) {
  await takeDevice(page, '47');
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('laptop-lock')).toBeVisible();
}

const longNote = (n: number) =>
  Array.from(
    { length: n },
    (_, k) => `${k + 1}. запись подлиннее, чтобы строка перенеслась по словам на следующую`,
  ).join('\n');

test('первое открытие — обложка: имя вписывается и сохраняется; дальше блокнот открывается сразу на странице', async ({
  page,
}) => {
  // Закрыт — книжки на экране нет, торчащего края нет: только кнопка.
  await expect(book(page)).toHaveCount(0);
  await expect(page.getByTestId('notebook-peek')).toHaveCount(0);
  await tab(page).click();
  await expect(page.getByTestId('notebook-cover')).toBeVisible();
  const owner = page.getByTestId('notebook-owner');
  await expect(owner).toBeFocused();
  // Тем же почерком и цветом, что записи.
  const look = await owner.evaluate((el) => {
    const cs = getComputedStyle(el);
    return { family: cs.fontFamily, color: cs.color, max: (el as HTMLInputElement).maxLength };
  });
  expect(look.family).toContain('Marck Script');
  expect(look.color).toBe('rgb(30, 44, 118)');
  expect(look.max).toBe(24);
  await owner.fill('Анна Соколова');
  // Ждём сохранение именно с именем: любое другое (стол сохраняет раскладку вскоре после входа)
  // приходило раньше, и проверка читала состояние ещё без имени (CI, пятый запуск).
  const saved = page.waitForResponse(
    (r) =>
      r.url().endsWith('/api/state') &&
      r.request().method() === 'PUT' &&
      (r.request().postDataJSON() as { notebookOwner?: string } | null)?.notebookOwner ===
        'Анна Соколова',
  );
  await page.keyboard.press('Enter');
  await expect(text(page)).toBeFocused();
  await expect(page.getByTestId('notebook-cover')).toHaveCount(0);
  await saved;
  const state = await (await page.request.get('/api/state')).json();
  expect(state.notebookOwner).toBe('Анна Соколова');
  await page.keyboard.press('Escape');
  await expect(book(page)).toHaveCount(0);
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await roomShown(page);
  await tab(page).click();
  await expect(text(page)).toBeFocused();
  await expect(page.getByTestId('notebook-cover')).toHaveCount(0);
});

test('обложка: щелчок по ней открывает страницу и без имени; Esc на обложке — книжка уходит, в следующий раз снова обложка', async ({
  page,
}) => {
  await tab(page).click();
  await expect(page.getByTestId('notebook-cover')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(book(page)).toHaveCount(0);
  await tab(page).click();
  await expect(page.getByTestId('notebook-cover')).toBeVisible();
  // Щелчок по обложке мимо таблички.
  const b = must(await book(page).boundingBox(), 'книжка');
  await page.mouse.click(b.x + b.width / 2, b.y + b.height * 0.75);
  await expect(text(page)).toBeFocused();
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
});

test('книжка у правого края: высота 68 % окна, низ над строкой «Блокнота»; кнопки игры и счётчик страниц не закрыты', async ({
  page,
}) => {
  const { vp, u } = units(page);
  await expect(tab(page)).toHaveText('Блокнот');
  const t = must(await tab(page).boundingBox(), 'кнопка');
  // Нижняя строка кнопок (60 при 720), у правого края.
  expect(t.y).toBeGreaterThanOrEqual(vp.height - 60 * u - 1);
  expect(vp.width - (t.x + t.width)).toBeLessThan(40 * u);
  await openNotebook(page);
  await expect(tab(page)).toHaveAttribute('aria-expanded', 'true');
  const b = must(await book(page).boundingBox(), 'книжка');
  expect(b.height).toBeCloseTo(Math.min(0.68 * vp.height, 0.5 * vp.width), 0);
  expect(b.width / b.height).toBeCloseTo(1500 / 1952, 2);
  expect(vp.width - (b.x + b.width)).toBeCloseTo(0.012 * vp.width, 0);
  expect(vp.height - (b.y + b.height)).toBeCloseTo(52 * u, 0);
  // Сверху — свободно до верхних кнопок.
  expect(b.y).toBeGreaterThan(60 * u);
  // Номер страницы — на бумаге, красным. Серию книжки код не пишет (P-10, T-41f).
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
  expect(await page.getByTestId('notebook-page').evaluate((el) => getComputedStyle(el).color)).toBe(
    'rgba(160, 36, 36, 0.85)',
  );
  // Счётчик страниц и размер почерка — на нижней строке, левее «Блокнота».
  await expect(count(page)).toHaveText('1 / 1');
  const foot = must(await count(page).boundingBox(), 'счётчик');
  expect(foot.y).toBeGreaterThanOrEqual(b.y + b.height - 1);
  const row = must(await page.getByTestId('notebook-foot').boundingBox(), 'нижняя строка');
  expect(row.x + row.width).toBeLessThanOrEqual(t.x + 1);
  for (const id of [
    'menu-tab',
    'solve-case',
    'nav-up',
    'search-tab',
    'notebook-tab',
    'notebook-prev',
    'notebook-next',
    'notebook-smaller',
    'notebook-larger',
  ])
    expect(await isOnTop(page, id), `${id} не закрыта`).toBe(true);
  // Кнопка «Блокнот» — закрыть.
  await tab(page).click();
  await expect(tab(page)).toHaveAttribute('aria-expanded', 'false');
  await expect(book(page)).toHaveCount(0);
});

test('запись: почерк Marck Script синей ручкой на строках бумаги; сохраняется после перезагрузки; Esc закрывает', async ({
  page,
}) => {
  await openNotebook(page);
  const { line } = await paper(page);
  const look = await text(page).evaluate((el) => {
    const cs = getComputedStyle(el);
    return {
      family: cs.fontFamily,
      color: cs.color,
      caret: cs.caretColor,
      blend: cs.mixBlendMode,
      size: Number.parseFloat(cs.fontSize),
      line: Number.parseFloat(cs.lineHeight),
      loaded: document.fonts.check('16px "Marck Script"', 'Аa'),
    };
  });
  expect(look.family).toContain('Marck Script');
  expect(look.loaded, 'шрифт почерка лежит в игре').toBe(true);
  expect(look.color).toBe('rgb(30, 44, 118)');
  expect(look.caret).toBe('rgb(30, 44, 118)');
  expect(look.blend).toBe('multiply');
  // Шаг строк записи — шаг строк бумаги; обычный почерк: заглавная — 0,40 шага.
  expect(look.line).toBeCloseTo(line, 1);
  expect((look.size * 0.637) / line).toBeCloseTo(0.4, 2);
  await text(page).fill('Спросить про ящик Эммы');
  await page.keyboard.press('Escape');
  await expect(tab(page)).toHaveAttribute('aria-expanded', 'false');
  await page.waitForTimeout(800);
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await roomShown(page);
  await openNotebook(page);
  await expect(text(page)).toHaveValue('Спросить про ящик Эммы');
});

test('пишут на любой строке: щелчок по пятой строке пустой страницы — курсор там', async ({
  page,
}) => {
  await openNotebook(page);
  const { line, clip } = await paper(page);
  await page.mouse.click(clip.x + 120, clip.y + line * 4.5);
  await page.keyboard.type('пятая');
  await expect(text(page)).toHaveValue('\n\n\n\nпятая');
});

test('ниже записи щёлкнули — пишут там, а не в начале первой строки', async ({ page }) => {
  await openNotebook(page);
  await text(page).pressSequentially('Ящик Эммы');
  const { line, clip } = await paper(page);
  await page.mouse.click(clip.x + 100, clip.y + line * 3.4);
  await page.keyboard.type('вопрос');
  await expect(text(page)).toHaveValue('Ящик Эммы\n\n\nвопрос');
});

test('страницы: листают вперёд и назад стрелками и PgUp/PgDn; после перезагрузки — на последней исписанной', async ({
  page,
}) => {
  await openNotebook(page);
  await expect(page.getByTestId('notebook-next')).toBeDisabled();
  await expect(page.getByTestId('notebook-prev')).toBeDisabled();
  await text(page).fill('первая');
  await page.getByTestId('notebook-next').click();
  await expect(page.getByTestId('notebook-page')).toHaveText('2');
  await expect(count(page)).toHaveText('2 / 2');
  // С чистой страницы дальше не листают.
  await expect(page.getByTestId('notebook-next')).toBeDisabled();
  await expect(text(page)).toBeFocused();
  await page.keyboard.type('вторая');
  // Запись — сплошным текстом: вторая страница начинается с восемнадцатой строки.
  await expect(text(page)).toHaveValue(`первая${'\n'.repeat(17)}вторая`);
  await page.getByTestId('notebook-prev').click();
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
  // Курсор — в конце записи этой страницы.
  await page.keyboard.type('!');
  await expect(text(page)).toHaveValue(`первая!${'\n'.repeat(17)}вторая`);
  await page.keyboard.press('PageDown');
  await expect(page.getByTestId('notebook-page')).toHaveText('2');
  await page.keyboard.press('PageUp');
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
  await page.waitForTimeout(800);
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await roomShown(page);
  await openNotebook(page);
  // Открывается на последней исписанной странице.
  await expect(page.getByTestId('notebook-page')).toHaveText('2');
  await expect(count(page)).toHaveText('2 / 2');
});

test('чистая страница: ушли назад, ничего не написав, — пустые строки не остаются', async ({
  page,
}) => {
  await openNotebook(page);
  await text(page).fill('первая');
  await page.getByTestId('notebook-next').click();
  await expect(count(page)).toHaveText('2 / 2');
  await page.getByTestId('notebook-prev').click();
  await expect(count(page)).toHaveText('1 / 1');
  await expect(text(page)).toHaveValue('первая');
});

test('страница кончилась: Enter на последней строке — следующая страница; прокрутки нет', async ({
  page,
}) => {
  await openNotebook(page);
  await text(page).fill(Array.from({ length: 17 }, (_, k) => `строка ${k + 1}`).join('\n'));
  await expect(count(page)).toHaveText('1 / 1');
  await page.keyboard.press('Control+End');
  await page.keyboard.press('Enter');
  await expect(page.getByTestId('notebook-page')).toHaveText('2');
  await page.keyboard.type('дальше');
  await expect(text(page)).toHaveValue(/строка 17\nдальше$/);
  await expect(count(page)).toHaveText('2 / 2');
  // Страница видна целиком: ни окно страницы, ни запись не прокручены; запись сдвинута ровно на страницу.
  const { line, clip } = await paper(page);
  const at = await text(page).evaluate((el) => ({
    scroll: el.scrollTop + (el.parentElement?.scrollTop ?? 0),
    top: el.getBoundingClientRect().top,
    clipFlow: getComputedStyle(el.parentElement as Element).overflowY,
  }));
  expect(at.scroll).toBe(0);
  expect(at.clipFlow).toBe('hidden');
  expect(clip.y - at.top).toBeCloseTo(17 * line, 0);
  expect(clip.height).toBeCloseTo(17 * line, 0);
  // Стрелка вверх с первой строки второй страницы — назад на первую.
  await page.keyboard.press('ArrowUp');
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
});

test('размер почерка «A A»: три размера, запись перетекает по страницам, на краях кнопка не нажимается; размер запоминается', async ({
  page,
}) => {
  await openNotebook(page);
  await text(page).fill(longNote(12));
  const size = () => text(page).evaluate((el) => Number.parseFloat(getComputedStyle(el).fontSize));
  const lines = () => text(page).evaluate((el) => Number(el.getAttribute('data-lines')));
  const mid = await size();
  const midLines = await lines();
  expect(midLines).toBeGreaterThan(17);
  await expect(count(page)).toHaveText(`${Math.ceil(midLines / 17)} / ${Math.ceil(midLines / 17)}`);
  // Крупнее: строк и страниц больше, счётчик пересчитан, остаёмся там, где курсор.
  await page.getByTestId('notebook-larger').click();
  const max = await size();
  expect(max / mid).toBeCloseTo(0.86 / 0.66, 2);
  const maxLines = await lines();
  expect(maxLines).toBeGreaterThan(midLines);
  await expect(count(page)).toHaveText(`${Math.ceil(maxLines / 17)} / ${Math.ceil(maxLines / 17)}`);
  await expect(page.getByTestId('notebook-larger')).toBeDisabled();
  await expect(text(page)).toBeFocused();
  // Строки бумаги не меняются — меняется только почерк.
  const { line } = await paper(page);
  expect(
    await text(page).evaluate((el) => Number.parseFloat(getComputedStyle(el).lineHeight)),
  ).toBeCloseTo(line, 1);
  await page.getByTestId('notebook-smaller').click();
  await page.getByTestId('notebook-smaller').click();
  const min = await size();
  expect(min / mid).toBeCloseTo(0.5 / 0.66, 2);
  expect(await lines()).toBeLessThanOrEqual(midLines);
  await expect(page.getByTestId('notebook-smaller')).toBeDisabled();
  // Запись та же: менялась только раскладка.
  await expect(text(page)).toHaveValue(longNote(12));
  await page.waitForTimeout(800);
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await roomShown(page);
  await openNotebook(page);
  expect(await size()).toBeCloseTo(min, 3);
  await expect(page.getByTestId('notebook-smaller')).toBeDisabled();
});

test('старое сохранение со страницами: записи на месте, подряд; первая же запись сохраняет их сплошным текстом', async ({
  page,
}) => {
  // Сохранение прежнего вида: страницы по отдельности.
  await page.route('**/api/state', async (route) => {
    if (route.request().method() !== 'GET') return route.continue();
    const res = await route.fetch();
    const state = await res.json();
    await route.fulfill({
      response: res,
      json: { ...state, notebook: undefined, notebookPages: ['первая страница', 'вторая'] },
    });
  });
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await roomShown(page);
  await page.unroute('**/api/state');
  await openNotebook(page);
  await expect(text(page)).toHaveValue('первая страница\nвторая');
  const put = savedPut(page);
  await page.keyboard.press('Control+End');
  await page.keyboard.type('!');
  const body = (await put).request().postDataJSON();
  expect(body.notebook).toBe('первая страница\nвторая!');
  expect(body.notebookPages).toBeUndefined();
});

test('поверх листа: лист не закрывается, стрелки и Esc в блокноте до листа не доходят', async ({
  page,
}) => {
  await toWall(page);
  await sheet(page, '01').click(STRIP);
  await expect(page.getByTestId('viewer')).toBeVisible();
  await openNotebook(page);
  expect(await isOnTop(page, 'notebook-text')).toBe(true);
  await text(page).pressSequentially('заметка');
  await page.keyboard.press('ArrowLeft');
  await page.keyboard.press('Escape');
  await expect(tab(page)).toHaveAttribute('aria-expanded', 'false');
  await expect(page.getByTestId('viewer')).toBeVisible();
  await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'wall');
});

test('поверх ноутбука: цифры и Enter в блокноте не трогают ключ; ноутбук уходит в свободное место', async ({
  page,
}) => {
  await laptopUp(page);
  const frame = page.locator('.held-screen');
  const before = await frame.boundingBox();
  await openNotebook(page);
  expect(await isOnTop(page, 'notebook-text')).toBe(true);
  await text(page).pressSequentially('5123');
  await page.keyboard.press('Enter');
  await page.waitForTimeout(400);
  // Строка экрана входа — как в образце ART-101 (прогон, этап 11): «Нарисуйте ключ».
  await expect(page.getByTestId('laptop-lock-msg')).toHaveText('Нарисуйте ключ');
  await expect(page.getByTestId('laptop-view')).toBeVisible();
  const after = await frame.boundingBox();
  const pad = await book(page).boundingBox();
  if (!before || !after || !pad) throw new Error('нет рамки');
  expect(after.width).toBeLessThan(before.width);
  expect(after.x + after.width).toBeLessThanOrEqual(pad.x + 1);
});

test('появление AR-C2: по дуге из-за правого нижнего края с наклоном 9°, 0,45 с; уход — своя анимация по той же дуге, 0,42 с, книжка заметно едет', async ({
  page,
}) => {
  // Движение включено (у тестов по умолчанию — «меньше движения»).
  await page.evaluate(() => delete document.documentElement.dataset.motion);
  // Дуга — в единицах кадра (u0), строка кнопок под книжкой — в единицах интерфейса (u).
  const { vp, u0, u } = units(page);
  const anim = () =>
    page.evaluate(() => {
      const a = document.querySelector('.notebook-book')?.getAnimations()[0];
      if (!a) return null;
      const frames = (a.effect as KeyframeEffect).getKeyframes();
      return {
        duration: Number(a.effect?.getTiming().duration),
        rate: a.playbackRate,
        frames: frames.length,
        first: String(frames[0]?.transform),
        last: String(frames.at(-1)?.transform),
        easing: String(frames[0]?.easing),
      };
    });
  await tab(page).click();
  await expect(book(page)).toBeVisible();
  const arrive = must(await anim(), 'анимация прихода');
  expect(arrive.duration).toBe(450);
  expect(arrive.rate).toBe(1);
  expect(arrive.frames).toBeGreaterThanOrEqual(24);
  expect(arrive.easing).toBe('linear');
  const nums = (t: string) => (t.match(/-?[\d.]+/g) ?? []).map(Number);
  const [x0, y0, r0] = nums(arrive.first);
  expect(x0).toBeCloseTo(560 * u0, 1);
  expect(y0).toBeCloseTo(320 * u0, 1);
  expect(r0).toBe(9);
  expect(nums(arrive.last)).toEqual([0, 0, 0]);
  // В начале дуги книжка целиком за краем окна.
  const start = await page.evaluate(() => {
    const el = document.querySelector('.notebook-book');
    const a = el?.getAnimations()[0];
    if (!el || !a) throw new Error('нет книжки');
    a.pause();
    a.currentTime = 0;
    const r = el.getBoundingClientRect();
    a.play();
    return r.left;
  });
  expect(start).toBeGreaterThanOrEqual(vp.width - 1);
  // Пришла — стоит ровно на месте.
  await expect
    .poll(() =>
      page.evaluate(() => document.querySelector('.notebook-book')?.getAnimations()[0]?.playState),
    )
    .toBe('finished');
  const b = must(await book(page).boundingBox(), 'книжка');
  expect(vp.height - (b.y + b.height)).toBeCloseTo(52 * u, 0);
  // Уход — отдельная анимация по той же дуге (T-60): прежде приход шёл назад в полтора раза
  // быстрее, книжка ~100 мс стояла почти на месте и вылетала за ~100 мс — движения не было видно.
  await page.keyboard.press('Escape');
  const leave = await page.evaluate(() => {
    const el = document.querySelector('.notebook-book');
    const a = el?.getAnimations().find((x) => Number(x.effect?.getTiming().duration) === 420);
    if (!el || !a) return null;
    const frames = (a.effect as KeyframeEffect).getKeyframes();
    a.pause();
    // Где книжка на долях хода: по кадрам, а не по тому, успел ли тест её застать.
    const at = [0, 0.25, 0.5, 0.75].map((k) => {
      a.currentTime = 420 * k;
      return el.getBoundingClientRect().left;
    });
    a.currentTime = 0;
    a.play();
    return {
      rate: a.playbackRate,
      frames: frames.length,
      first: String(frames[0]?.transform),
      last: String(frames.at(-1)?.transform),
      at,
    };
  });
  const out = must(leave, 'анимация ухода');
  expect(out.rate).toBe(1);
  expect(out.frames).toBeGreaterThanOrEqual(24);
  expect(nums(out.first)).toEqual([0, 0, 0]);
  const [x1, y1, r1] = nums(out.last);
  expect(x1).toBeCloseTo(560 * u0, 1);
  expect(y1).toBeCloseTo(320 * u0, 1);
  expect(r1).toBe(9);
  // Едет всё время: к четверти хода уже сдвинулась, к половине — заметно, к трём четвертям — далеко.
  const [l0 = 0, l1 = 0, l2 = 0, l3 = 0] = out.at;
  expect(l1 - l0).toBeGreaterThan(2);
  expect(l2 - l1).toBeGreaterThan(0.04 * vp.width);
  expect(l3 - l2).toBeGreaterThan(0.08 * vp.width);
  await expect(book(page)).toHaveCount(0);
});

test('листание (T-60): лист поворачивается вокруг корешка — вперёд уходит прежняя страница, назад возвращается новая; «меньше движения» — без листа', async ({
  page,
}) => {
  await openNotebook(page);
  const words = Array.from({ length: 150 }, (_, k) => `слово${k + 1}`).join(' ');
  await text(page).fill(words);
  await page.keyboard.press('Control+Home');
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
  const leaf = page.getByTestId('notebook-leaf');
  // «Меньше движения» (у тестов по умолчанию): страница меняется сразу, листа нет.
  await page.getByTestId('notebook-next').click();
  await expect(page.getByTestId('notebook-page')).toHaveText('2');
  await expect(leaf).toHaveCount(0);
  await page.getByTestId('notebook-prev').click();
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
  // Движение включено. Лист живёт 0,3 с — спросить о нём после щелчка тест не успевает: о каждом
  // появившемся листе записывает сама страница.
  await page.evaluate(() => {
    delete document.documentElement.dataset.motion;
    const w = window as unknown as { __leaves: Record<string, unknown>[] };
    w.__leaves = [];
    new MutationObserver((list) => {
      for (const m of list)
        for (const n of m.addedNodes) {
          if (!(n instanceof HTMLElement) || n.dataset.testid !== 'notebook-leaf') continue;
          const cs = getComputedStyle(n);
          w.__leaves.push({
            kind: n.dataset.leaf,
            name: cs.animationName,
            ms: Number.parseFloat(cs.animationDuration) * 1000,
            origin: cs.transformOrigin,
            text: n.textContent ?? '',
          });
        }
    }).observe(document.body, { childList: true, subtree: true });
  });
  type Leaf = { kind: string; name: string; ms: number; origin: string; text: string };
  const leaves = () => page.evaluate(() => (window as unknown as { __leaves: Leaf[] }).__leaves);
  // Вперёд: поверх новой страницы — лист прежней, он уходит к корешку.
  await page.getByTestId('notebook-next').click();
  await expect.poll(async () => (await leaves()).length).toBe(1);
  const next = must((await leaves())[0], 'лист вперёд');
  expect(next.kind).toBe('next');
  expect(next.name).toBe('notebook-leaf-away');
  expect(next.ms).toBeCloseTo(280, 0);
  expect(next.text).toContain('слово1 ');
  await expect(page.getByTestId('notebook-page')).toHaveText('2');
  await expect(leaf).toHaveCount(0);
  // Назад: лист новой (первой) страницы приходит от корешка.
  await page.getByTestId('notebook-prev').click();
  await expect.poll(async () => (await leaves()).length).toBe(2);
  const prev = must((await leaves())[1], 'лист назад');
  expect(prev.kind).toBe('prev');
  expect(prev.name).toBe('notebook-leaf-back');
  expect(prev.text).toContain('слово1 ');
  await expect(leaf).toHaveCount(0);
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
  // Ось поворота — у корешка (левый край бумаги): 6,7 % ширины книжки.
  const bw = must(await book(page).boundingBox(), 'книжка').width;
  expect(Number.parseFloat(next.origin)).toBeCloseTo(0.067 * bw, 0);
  // После листания пишут дальше — запись цела.
  await expect(text(page)).toHaveValue(words);
});

test('«меньше движения»: книжка только проявляется и исчезает, 0,15 с', async ({ page }) => {
  await tab(page).click();
  await expect(book(page)).toBeVisible();
  const a = await page.evaluate(() => {
    const anim = document.querySelector('.notebook-book')?.getAnimations()[0];
    const frames = (anim?.effect as KeyframeEffect | undefined)?.getKeyframes() ?? [];
    return {
      duration: Number(anim?.effect?.getTiming().duration),
      props: frames.map((f) => Object.keys(f).filter((k) => k === 'opacity' || k === 'transform')),
    };
  });
  expect(a.duration).toBe(150);
  expect(a.props).toEqual([['opacity'], ['opacity']]);
});

test('длинная запись без переводов строки: переносится по словам и перетекает на вторую страницу; стрелки ходят через границу страниц', async ({
  page,
}) => {
  await openNotebook(page);
  const words = Array.from({ length: 150 }, (_, k) => `слово${k + 1}`).join(' ');
  await text(page).fill(words);
  const lines = await text(page).evaluate((el) => Number(el.getAttribute('data-lines')));
  expect(lines).toBeGreaterThan(17);
  expect(lines).toBeLessThanOrEqual(34);
  // Курсор в конце записи — открыта вторая страница.
  await page.keyboard.press('Control+End');
  await expect(page.getByTestId('notebook-page')).toHaveText('2');
  await expect(count(page)).toHaveText('2 / 2');
  // Начало записи — первая страница; вниз на 17 строк — снова вторая.
  await page.keyboard.press('Control+Home');
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
  for (let k = 0; k < 17; k++) await page.keyboard.press('ArrowDown');
  await expect(page.getByTestId('notebook-page')).toHaveText('2');
  // Пишут в начале — хвост перетекает дальше, запись цела.
  await page.keyboard.press('Control+Home');
  await page.keyboard.type('начало ');
  await expect(text(page)).toHaveValue(`начало ${words}`);
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
  // Ни слова не разорвано посередине: ширина записи не шире окна страницы.
  const fit = await text(page).evaluate((el) => el.scrollWidth <= el.clientWidth);
  expect(fit).toBe(true);
  // Курсор в начале перенесённой строки — уже на ней (T-53): запись начинается с последней
  // строки первой страницы, стрелка вниз с неё — вторая страница, вверх — снова первая.
  await text(page).fill(`${'\n'.repeat(16)}${words}`);
  await page.keyboard.press('Control+Home');
  for (let k = 0; k < 16; k++) await page.keyboard.press('ArrowDown');
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
  await page.keyboard.press('ArrowDown');
  await expect(page.getByTestId('notebook-page')).toHaveText('2');
  await page.keyboard.press('ArrowUp');
  await expect(page.getByTestId('notebook-page')).toHaveText('1');
});

test('блокнот не длиннее того, что помещает сохранение: лишнее не вставляется', async ({
  page,
}) => {
  await openNotebook(page);
  const max = await text(page).evaluate((el) => (el as HTMLTextAreaElement).maxLength);
  expect(max).toBe(60_000);
});
