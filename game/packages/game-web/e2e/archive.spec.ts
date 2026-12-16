import type { Page } from '@playwright/test';
import {
  at,
  deskSettled,
  expect,
  must,
  START,
  savedPut,
  sheet,
  spotTag,
  test,
  toWall,
} from './fixtures.ts';

// Новое дело, как у игрока: папки дела и пакет вещдоков на столе не открыты (A-260, FM-B).
test.use({ sealed: true });

type Pt = { x: number; y: number };
/** Что на 3D-столе, кроме стартовой стопки (ST-B) и описи на планшете (OPS-A). */
const pieces = async (page: Page) =>
  (
    await page.evaluate(() =>
      (
        (window as unknown as { __desk?: { pieces(): { id: string }[] } }).__desk?.pieces() ?? []
      ).map((q) => q.id),
    )
  ).filter((id) => !START.includes(id) && id !== '04');
const allPieces = (page: Page) =>
  page.evaluate(() =>
    ((window as unknown as { __desk?: { pieces(): { id: string }[] } }).__desk?.pieces() ?? []).map(
      (q) => q.id,
    ),
  );
const grab = (page: Page, id: string) =>
  page.evaluate(
    (i) => (window as unknown as { __desk: { grab(id: string): Pt | null } }).__desk.grab(i),
    id,
  );

/**
 * Папка дела (FM-B; автор 25.11 — в руки, покрутить, открыть): листы стопкой на столе (DC-B); открыл —
 * сразу верхний лист в чтении (автор 27.11). Закрыть лист (`close`) — прочитанный уходит на стену.
 */
async function openFolder(page: Page, id: string, close = true) {
  const saved = savedPut(page);
  await spotTag(page, id).click();
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /^Папка «/);
  await page.getByTestId('envelope-open').dispatchEvent('click');
  await saved;
  await expect(page.getByTestId('viewer')).toBeVisible();
  if (!close) return;
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('viewer')).toBeHidden();
  await expect(page.getByTestId('held')).toBeHidden();
  await expect(page.getByTestId(`container-${id}`)).toHaveCount(0);
}

/** Короб вещдоков или коробку — в руки и вскрыть: короб уходит из рук, коробка остаётся вскрытой. */
async function openSealed(page: Page, id: string) {
  // За верх: перед коробом может лежать стопка листов — щелчок в середину взял бы лист (took.ts).
  const box = must(await page.getByTestId(`container-${id}`).boundingBox(), 'box');
  await page.mouse.click(box.x + box.width / 2, box.y + box.height * 0.15);
  await page.getByTestId('envelope-open').dispatchEvent('click');
  if (id === 'seized') await expect(page.getByTestId('held')).toBeHidden();
  else {
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /» · вскрыт/);
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toBeHidden();
  }
}

/** Протянуть мышью по вещи в руках (вращать). */
async function drag(page: Page, dx: number, dy = 0) {
  await page.mouse.move(683, 384);
  await page.mouse.down();
  await page.mouse.move(683 + dx, 384 + dy, { steps: 10 });
  await page.mouse.up();
}

test('старт (ST-B): на стене только персонажи; на столе стопка 01–07, папки, короб вещдоков, коробка, газета; устройств нет', async ({
  page,
}) => {
  await expect(sheet(page, '07')).toHaveCount(0);
  await expect(sheet(page, '01')).toHaveCount(0);
  await expect
    .poll(async () => (await allPieces(page)).filter((id) => START.includes(id)).sort())
    .toEqual(START);
  await expect(sheet(page, '25')).toHaveCount(0);
  await expect(sheet(page, '15')).toHaveCount(0);
  for (const [id, label] of [
    ['protocols', 'Протоколы опроса'],
    ['scene', 'Осмотр места происшествия'],
    ['seized', 'Изъятое при осмотре места'],
    ['bunker', 'Документация объекта и программы'],
    ['personal', 'Личные вещи'],
  ] as const)
    await expect(page.getByTestId(`container-${id}`)).toHaveText(label);
  // На 3D-столе — только газета (автор 25.11).
  await expect.poll(() => pieces(page)).toEqual([]);
});

test('щелчок по папке — она в руках: протянуть — перевернуть; обложку открывают только спереди; Esc — положить, ничего не открыто', async ({
  page,
}) => {
  await spotTag(page, 'protocols').click();
  const held = page.getByTestId('held');
  await expect(held).toHaveAttribute('aria-label', 'Папка «Протоколы опроса»');
  await expect(held).toHaveAttribute('data-side', 'front');
  await expect(page.getByTestId('envelope-open')).toBeVisible();
  // Папка — модель (прогон, этап 7; T-39): вертится свободно, как устройства, — видны корешок и
  // торцы. Нет карт (CI) — прежняя нарисованная: ложится лицом или оборотом. Полоборота — оборот у обеих
  // (тест переписан: прежний тянул на 260 px и ждал, что папка сама доляжет оборотом).
  const maps = (await page.request.get('/api/prop/casefolder/low/back_a.webp')).status() === 200;
  const prop = page.locator('.held canvas');
  if (maps) await expect(prop).toHaveAttribute('data-prop', /^casefolder:/, { timeout: 60_000 });
  else await expect(prop).not.toHaveAttribute('data-prop', /casefolder/);
  await drag(page, 349);
  await expect(held).toHaveAttribute('data-side', 'back');
  // Обложка — на лице: с оборота её не открыть.
  await expect(page.getByTestId('envelope-open')).toBeHidden();
  // Немного протянуть и отпустить — папка остаётся оборотом (нарисованная — ложится обратно, не боком).
  await drag(page, 60);
  await expect(held).toHaveAttribute('data-side', 'back');
  await expect(page.getByTestId('envelope-open')).toBeHidden();
  // Правая кнопка — как было (лицом), вещь остаётся в руках (правка автора 10.11).
  await page.mouse.click(683, 384, { button: 'right' });
  await expect(held).toHaveAttribute('data-side', 'front');
  await expect(held).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(held).toBeHidden();
  await expect(page.getByTestId('container-protocols')).toBeVisible();
  await expect.poll(() => pieces(page)).toEqual([]);
});

test('RV-1: папку открывают щелчком в любом месте обложки — как конверт и пломбу', async ({
  page,
}) => {
  await spotTag(page, 'scene').click();
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /^Папка «/);
  // Папка долетела до рук — щелчок по ней, а не мимо (мимо — положить).
  await page.waitForTimeout(600);
  const saved = savedPut(page);
  // Середина обложки, левее полосы, за которую тянут.
  await page.mouse.click(...at(page, 600, 384));
  await saved;
  // Открыта — сразу верхний лист в чтении (автор 27.11); под ним листы уже на столе.
  await expect(page.getByTestId('viewer')).toHaveAttribute('data-material', '22');
  await expect.poll(async () => (await pieces(page)).includes('23')).toBe(true);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toBeHidden();
});

/** Зажать в точке и протянуть настоящей мышью. */
async function pull(page: Page, x: number, y: number, dx: number, dy: number) {
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x + dx, y + dy, { steps: 12 });
  await page.mouse.up();
  // Не дотянутый клапан ложится обратно не мгновенно — следующая протяжка после него, как у человека.
  await page.waitForTimeout(500);
}

test('OG-B: обложку папки тянут мышью — открыта; за обложку папка не крутится, не дотянули — закрыта; крышку коробки — так же', async ({
  page,
}) => {
  await spotTag(page, 'protocols').click();
  const held = page.getByTestId('held');
  const sealed = 'Папка «Протоколы опроса»';
  await expect(held).toHaveAttribute('aria-label', sealed);
  const seal = await page.getByTestId('envelope-open').boundingBox();
  if (!seal) throw new Error('обложки не видно');
  // Точка на обложке.
  const x = seal.x + seal.width / 2;
  const y = seal.y + seal.height / 2 - 40;
  // Вбок за обложку: папка не повернулась, обложка не дотянута — легла обратно.
  await pull(page, x, y, 260, 0);
  await expect(held).toHaveAttribute('data-side', 'front');
  await expect(held).toHaveAttribute('aria-label', sealed);
  // Вверх чуть-чуть — тоже не вскрыт.
  await pull(page, x, y, 0, -40);
  await expect(held).toHaveAttribute('aria-label', sealed);
  // Дотянули — открыта: листы — стопкой на столе (DC-B, FM-B), верхний — в чтении (автор 27.11);
  // закрыли лист — папки в руках нет.
  const saved = savedPut(page);
  await pull(page, x, y, 10, -220);
  await saved;
  await expect(page.getByTestId('viewer')).toHaveAttribute('data-material', '30');
  await expect.poll(async () => (await pieces(page)).includes('31')).toBe(true);
  await page.keyboard.press('Escape');
  await expect(held).toBeHidden();

  // Коробка: тянут пломбу с крышкой вверх.
  await page.getByTestId('container-personal').click();
  await expect(held).toHaveAttribute('aria-label', 'Коробка «Личные вещи»');
  const tape = await page.getByTestId('envelope-open').boundingBox();
  if (!tape) throw new Error('пломбы не видно');
  await pull(page, tape.x + tape.width / 2, tape.y + tape.height / 2, 0, -220);
  await expect(held).toHaveAttribute('aria-label', /Коробка «Личные вещи» · вскрыт/);
});

test('папка — в руки и открыть: сразу верхний лист в чтении, стопка на столе под ним (FM-B, DC-B, автор 27.11); прочитали и закрыли — группа на стене светится; после перезагрузки так же', async ({
  page,
}) => {
  await openFolder(page, 'protocols', false);
  const viewer = page.getByTestId('viewer');
  await expect(viewer).toHaveAttribute('data-material', '30');
  await expect(viewer).toContainText('Протокол опроса');
  await expect(page.getByTestId('desk-run-count')).toHaveText(/1 из 7/);
  // Папка — в руках под листом; листы уже на столе.
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /^Папка «/);
  await expect.poll(async () => (await pieces(page)).length).toBe(7);
  await page.getByTestId('desk-next').click();
  await page.getByTestId('desk-next').click();
  await page.keyboard.press('Escape');
  await expect(viewer).toBeHidden();
  // Закрыли лист — папки в руках нет, на столе — непрочитанное.
  await expect(page.getByTestId('held')).toBeHidden();
  await expect.poll(async () => (await pieces(page)).length).toBe(4);
  await toWall(page);
  for (const id of ['30', '31', '32']) await expect(sheet(page, id)).toBeVisible();
  await expect(sheet(page, '33')).toHaveCount(0);
  await expect(page.getByTestId('wall-n:archive-protocols')).toContainText('Протоколы опроса');
  // Всё, что пришло со стола, светится (правка автора 10.11) — пока не взялись за стену.
  for (const id of ['30', '31', '32'])
    await expect(sheet(page, id)).toHaveAttribute('data-found', 'true');
  await page.mouse.click(40, 700);
  await expect(sheet(page, '30')).not.toHaveAttribute('data-found', 'true');
  await page.reload();
  await expect(sheet(page, '30')).toBeAttached();
  await page.keyboard.press('ArrowDown');
  await expect(page.getByTestId('container-protocols')).toHaveCount(0);
});

test('«Осмотр места» — листы; короб «Изъятое» — устройства на столе; коробка вскрывается', async ({
  page,
}) => {
  await openFolder(page, 'scene', false);
  await expect.poll(async () => (await pieces(page)).includes('25')).toBe(true);
  await expect.poll(async () => (await pieces(page)).includes('47')).toBe(false);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toBeHidden();
  await openSealed(page, 'seized');
  for (const id of ['24', '47', '48', '49', '50'])
    await expect.poll(async () => (await pieces(page)).includes(id)).toBe(true);
  await openSealed(page, 'personal');
  // Вскрытая коробка остаётся на столе открытой, пакеты — в ней, не на стене (BOX-B, автор 26.11).
  await expect(page.getByTestId('container-personal')).toHaveCount(1);
  await toWall(page);
  await expect(sheet(page, '45')).toHaveCount(0);
  // Устройства на стене не висят (DEVICES_ON_WALL).
  await expect(sheet(page, '48')).toHaveCount(0);
});

test('«Личные вещи» — семь пакетов (EB-A): пакет в руках, ярлык «чьи»; щелчок — опись листом, закрыли — пакет, положили — коробка; со стены — пакет в руки', async ({
  page,
}) => {
  await page.getByTestId('container-personal').click();
  await page.getByTestId('envelope-open').dispatchEvent('click');
  const held = page.getByTestId('held');
  await expect(held).toHaveAttribute('aria-label', 'Коробка «Личные вещи» · вскрыта');
  for (let n = 40; n <= 46; n++) await expect(page.getByTestId(`unpack-${n}`)).toHaveCount(1);
  await expect(page.getByTestId('unpack-40')).toHaveAttribute('aria-label', /Взять пакет/);
  // Мышью — по ярлыку пакета: он поднимается и выходит из коробки.
  const tab = await page.getByTestId('unpack-40').boundingBox();
  if (!tab) throw new Error('нет ярлыка');
  // Сразу на ярлык (без пути над соседними пакетами — они приподнимаются при наведении).
  await page.mouse.move(tab.x + tab.width / 2, tab.y + tab.height / 2);
  await page.waitForTimeout(400);
  await page.mouse.click(tab.x + tab.width / 2, tab.y + tab.height / 2);
  await expect(held).toHaveAttribute('aria-label', 'Пакет · Личные вещи Л. Моро');
  await page.getByTestId('bag-open').click();
  await expect(page.getByTestId('viewer')).toContainText('Блокнот для эскизов');
  await page.keyboard.press('Escape');
  await expect(held).toHaveAttribute('aria-label', 'Пакет · Личные вещи Л. Моро');
  await page.keyboard.press('Escape');
  await expect(held).toHaveAttribute('aria-label', 'Коробка «Личные вещи» · вскрыта');
  await page.keyboard.press('Escape');
  await expect(held).toBeHidden();
  // BOX-B: коробка лежит на столе открытой, пакеты — в ней; на стене их нет. Щелчок — снова в руках.
  await toWall(page);
  await expect(sheet(page, '42')).toHaveCount(0);
  await page.keyboard.press('ArrowDown');
  await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'desk');
  await page.getByTestId('container-personal').dispatchEvent('click');
  await expect(held).toHaveAttribute('aria-label', 'Коробка «Личные вещи» · вскрыта');
  await expect(page.getByTestId('unpack-42')).toHaveCount(1);
  await page.keyboard.press('Escape');
  await expect(held).toBeHidden();
  await expect(page.getByTestId('viewer')).toBeHidden();
});

test('поиск не видит неоткрытого; после открытия папки — находит', async ({ page }) => {
  await page.getByTestId('search-tab').click();
  await page.getByTestId('search-input').fill('DO NOT DUPLICATE');
  await expect(page.getByTestId('search-count')).toHaveText(
    'В открытых материалах ничего не найдено.',
  );
  await page.getByTestId('search-panel').getByRole('button', { name: 'Закрыть поиск' }).click();
  await openFolder(page, 'scene');
  await page.getByTestId('search-tab').click();
  await page.getByTestId('search-input').fill('DO NOT DUPLICATE');
  await expect(page.getByTestId('search-25')).toBeVisible();
});

test('газета — во «Входящих» (автор 26.11): бумажный номер; сайт газеты — закладки на компьютере', async ({
  page,
}) => {
  // Середина стола свободна: газета не на столе, а в лотке.
  await expect.poll(() => pieces(page)).toEqual([]);
  await expect(page.getByTestId('inbox-tray')).toHaveText('Входящие · 1');
  await page.getByTestId('inbox-15').click();
  await expect(page.getByTestId('viewer')).toContainText('номер от 16 ноября 2009');
  // Колонка «Помним» (A-262): Том — одна из трёх записей.
  await expect(page.getByTestId('viewer')).toContainText('Гарольд Финч');
  await expect(page.getByTestId('viewer')).toContainText('Вчера, 15 ноября, ему исполнилось бы 35');
  await page.keyboard.press('Escape');
  await page.getByTestId('computer-monitor').click();
  await page.getByTestId('lap-icon-Браузер').dblclick();
  await page.getByTestId('pc-fav-17').click();
  await expect(page.getByTestId('pc-web')).toContainText('Выпуск открывается по дате');
});

test('OPS-A: опись — на планшете на столе отдельно; прочитали — осталась на столе, на стене её нет', async ({
  page,
}) => {
  await expect.poll(async () => (await allPieces(page)).includes('04')).toBe(true);
  await deskSettled(page);
  await page.waitForTimeout(800);
  const at = must(await grab(page, '04'), 'at');
  await page.mouse.click(at.x, at.y);
  await expect(page.getByTestId('viewer-paper')).toContainText('Опись материалов дела');
  // Читается одна, не вместе со стартовой стопкой: полосы серии нет; опись и так остаётся на
  // столе — «▼ На стол» у неё нет.
  await expect(page.getByTestId('desk-run')).toHaveCount(0);
  await expect(page.getByTestId('desk-keep')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('viewer')).toBeHidden();
  await page.waitForTimeout(600);
  expect(await allPieces(page)).toContain('04');
  await toWall(page);
  await expect(sheet(page, '04')).toHaveCount(0);
});

test('RD-A: пакеты из коробки — «следующий пакет» стрелкой; закрыли — в руках тот, что читали', async ({
  page,
}) => {
  await page.getByTestId('container-personal').click();
  await page.getByTestId('envelope-open').dispatchEvent('click');
  const held = page.getByTestId('held');
  await expect(held).toHaveAttribute('aria-label', 'Коробка «Личные вещи» · вскрыта');
  await page.getByTestId('unpack-40').dispatchEvent('click');
  await page.getByTestId('bag-open').click();
  await expect(page.getByTestId('desk-run-count')).toHaveText('Документ 1 из 7');
  await page.getByTestId('desk-next').click();
  await expect(page.getByTestId('desk-run-count')).toHaveText('Документ 2 из 7');
  // Пакет из коробки возвращается в руки — «▼ На стол» у него нет.
  await expect(page.getByTestId('desk-keep')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(held).toHaveAttribute('aria-label', /Пакет · Личные вещи/);
});
