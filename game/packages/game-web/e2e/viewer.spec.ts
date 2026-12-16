import type { Page } from '@playwright/test';
import { at, expect, must, STRIP, sheet, test, toWall, units } from './fixtures.ts';

test.beforeEach(async ({ page }) => {
  await toWall(page);
});

const center = async (page: Page, testId: string) => {
  const box = await page.getByTestId(testId).boundingBox();
  if (!box) throw new Error(`нет ${testId}`);
  return { x: box.x + box.width / 2, y: box.y + box.height / 2 };
};

/** Защита от второго щелчка двойного клика — 400 мс после открытия. */
const pastOpenGuard = (page: Page) => page.waitForTimeout(450);

test('один щелчок по листу открывает материал, Esc закрывает', async ({ page }) => {
  await sheet(page, '01').click(STRIP);
  const viewer = page.getByTestId('viewer');
  await expect(viewer).toContainText('Дело № 09-1128 — возобновление');
  await page.keyboard.press('Escape');
  await expect(viewer).toBeHidden();
});

test('лист открывается целиком и по центру (RS-C): короткий — шириной чтения, длинный — во всю высоту между строками кнопок', async ({
  page,
}) => {
  // Строки кнопок и путь — в единицах интерфейса (u), ширина чтения — в единицах кадра (u0); T-60.
  const { vp, u0, u } = units(page);
  const modes = new Set<string>();
  for (const id of ['01', '07', '25', '11']) {
    await sheet(page, id).click(STRIP);
    const zoom = page.locator('.viewer-zoom');
    await expect(zoom).toHaveAttribute('data-mode', /^(whole|fit)$/);
    const mode = must(await zoom.getAttribute('data-mode'), 'режим');
    modes.add(mode);
    const box = must(await page.getByTestId('viewer-paper').boundingBox(), `лист ${id}`);
    expect(Math.abs(box.x + box.width / 2 - vp.width / 2), `${id}: по горизонтали`).toBeLessThan(2);
    expect(Math.abs(box.y + box.height / 2 - vp.height / 2), `${id}: по вертикали`).toBeLessThan(2);
    // Лист не заходит под строки кнопок (60 при 720) — виден весь.
    expect(box.y, `${id}: верх`).toBeGreaterThanOrEqual(60 * u);
    expect(box.y + box.height, `${id}: низ`).toBeLessThanOrEqual(vp.height - 60 * u);
    if (mode === 'fit')
      // Короткий лист виден целиком и при ширине чтения (660 при 1280) — мельче не делается.
      expect(Math.abs(box.width - 660 * u0), `${id}: ширина чтения`).toBeLessThan(2);
    // Длинный — лист A4 во всю высоту между строками (зазор 8 при 720).
    else expect(Math.abs(box.height - (vp.height - 2 * 68 * u)), `${id}: высота`).toBeLessThan(3);
    // Путь слева не заходит на бумагу: длинное имя обрезается у её края.
    const path = must(await page.getByTestId('viewer-close').boundingBox(), 'путь');
    expect(path.x + path.width, `${id}: путь не на листе`).toBeLessThanOrEqual(box.x);
    await page.keyboard.press('Escape');
  }
  // Листы дела почти все длиннее окна; короткий («fit») проверяет модульный тест placeSheet.
  expect(modes.has('whole')).toBe(true);
});

test('RS-C: щелчок по листу — к ширине чтения, точка под курсором на той же высоте; колесо — вниз по листу, шкала справа; правая кнопка — снова целиком', async ({
  page,
}) => {
  // Строки кнопок — в единицах комнаты (u), строка пути — в единицах листа в руках (uv), ширина
  // чтения — в единицах кадра (u0); T-60, выбор US-B.
  const { vp, u0, u, uv } = units(page);
  await sheet(page, '07').click(STRIP);
  await pastOpenGuard(page);
  const zoom = page.locator('.viewer-zoom');
  const paper = page.getByTestId('viewer-paper');
  await expect(zoom).toHaveAttribute('data-mode', 'whole');
  await expect(page.getByTestId('mouse-hints')).toContainText('Читать');
  await expect(page.getByTestId('viewer-scale')).toHaveCount(0);
  const whole = must(await paper.boundingBox(), 'лист целиком');
  // Щёлкаем на 60 % высоты листа: в чтении эта точка листа — под курсором.
  const at = { x: whole.x + whole.width / 2, y: whole.y + whole.height * 0.6 };
  await page.mouse.click(at.x, at.y);
  await expect(zoom).toHaveAttribute('data-mode', 'read');
  const read = must(await paper.boundingBox(), 'лист в чтении');
  expect(Math.abs(read.width - 660 * u0), 'ширина чтения').toBeLessThan(2);
  expect(Math.abs(read.x + read.width / 2 - vp.width / 2), 'по центру').toBeLessThan(2);
  expect(Math.abs((at.y - read.y) / read.height - 0.6), 'точка под курсором').toBeLessThan(0.02);
  // Окно чтения (SH-2): от строки пути (110 при 720) до нижней строки кнопок.
  const stage = must(await page.locator('.viewer-stage').boundingBox(), 'окно');
  const clip = await page.locator('.viewer-stage').evaluate((el) => getComputedStyle(el).clipPath);
  expect(clip).toContain('inset(');
  expect(stage.height).toBe(vp.height);
  await expect(page.locator('.viewer-cut-top')).toHaveCount(1);
  await expect(page.getByTestId('viewer-scale')).toBeVisible();
  await expect(page.getByTestId('mouse-hints')).toContainText('Листать');
  await expect(page.getByTestId('mouse-hints')).toContainText('Целиком');
  // Колесо — вниз по листу: лист едет вверх, ширина та же; до конца — нижняя линия обреза уходит.
  await page.mouse.wheel(0, 120);
  await expect
    .poll(async () => must(await paper.boundingBox(), 'лист').y)
    .toBeLessThan(read.y - 60);
  expect(Math.abs(must(await paper.boundingBox(), 'лист').width - read.width)).toBeLessThan(1);
  for (let i = 0; i < 12; i++) await page.mouse.wheel(0, 240);
  await expect(page.locator('.viewer-cut-bottom')).toHaveCount(0);
  const end = must(await paper.boundingBox(), 'конец листа');
  expect(
    Math.abs(end.y + end.height - (vp.height - 60 * u)),
    'низ листа у нижней строки',
  ).toBeLessThan(2);
  // Вверх до упора — верх листа у строки пути, верхней линии обреза нет.
  for (let i = 0; i < 12; i++) await page.mouse.wheel(0, -240);
  await expect(page.locator('.viewer-cut-top')).toHaveCount(0);
  expect(
    Math.abs(must(await paper.boundingBox(), 'верх листа').y - (60 * u + 50 * uv)),
  ).toBeLessThan(2);
  // Щелчок в чтении лист не закрывает и режим не меняет (отмечает строку).
  await page.mouse.click(at.x, at.y);
  await expect(zoom).toHaveAttribute('data-mode', 'read');
  await expect(page.getByTestId('viewer')).toBeVisible();
  // Правая кнопка — снова целиком.
  await page.mouse.click(at.x, at.y, { button: 'right' });
  await expect(zoom).toHaveAttribute('data-mode', 'whole');
  const again = must(await paper.boundingBox(), 'снова целиком');
  expect(Math.abs(again.height - whole.height)).toBeLessThan(2);
  // Колесо с листа целиком — тоже к ширине чтения.
  await page.mouse.wheel(0, 120);
  await expect(zoom).toHaveAttribute('data-mode', 'read');
});

test('лист чуть длиннее экрана — страницами, по центру (поля абзацев в счёт; CI, A-272)', async ({
  page,
}) => {
  // Как другой шрифт в CI: текст письма 01 становится чуть выше страницы.
  await page.addStyleTag({ content: '.viewer-flow p { line-height: 1.4 !important; }' });
  await sheet(page, '01').click(STRIP);
  await page.waitForTimeout(200);
  const box = await page.getByTestId('viewer-paper').boundingBox();
  if (!box) throw new Error('нет листа');
  const { height } = must(page.viewportSize(), 'окно');
  expect(Math.abs(box.y + box.height / 2 - height / 2)).toBeLessThan(2);
  expect(box.y + box.height).toBeLessThanOrEqual(height);
});

test('щелчок мимо листа закрывает просмотрщик', async ({ page }) => {
  await sheet(page, '01').click(STRIP);
  await pastOpenGuard(page);
  await page.mouse.click(20, 400);
  await expect(page.getByTestId('viewer')).toBeHidden();
});

test('VW-B: «ESC Стена / документ» сверху слева — это и есть закрыть; ✕ у листа нет', async ({
  page,
}) => {
  // Путь — под верхней строкой кнопок (единицы комнаты), сам — в единицах листа в руках (US-B).
  const { u, uv } = units(page);
  await sheet(page, '01').click(STRIP);
  const close = page.getByTestId('viewer-close');
  await expect(close).toHaveText(/^ESC\s*Стена\s*\/\s*Входящее письмо$/);
  await expect(close).toHaveAccessibleName('Закрыть (Esc)');
  const btn = must(await close.boundingBox(), 'путь');
  // Под верхней строкой кнопок, у левого края.
  expect(btn.x).toBeLessThan(40 * u);
  expect(btn.y).toBeGreaterThanOrEqual(60 * u);
  expect(btn.y + btn.height).toBeLessThanOrEqual(60 * u + 52 * uv);
  // Размер букв пути, подсказок мыши и полосы серии — в единицах листа в руках: 17, 14 и 18.
  const size = (sel: string) =>
    page.locator(sel).evaluate((el) => Number.parseFloat(getComputedStyle(el).fontSize));
  expect(Math.abs((await size('.viewer > .h1-path')) - 17 * uv)).toBeLessThan(0.5);
  expect(Math.abs((await size('.viewer > .h1-hints')) - 14 * uv)).toBeLessThan(0.5);
  expect(Math.abs((await size('.viewer .desk-run')) - 18 * uv)).toBeLessThan(0.5);
  // У листа кнопок нет: кроме пути — только полоса серии внизу (лист со стены — из «Начала дела»).
  const buttons = await page
    .getByTestId('viewer')
    .getByRole('button')
    .evaluateAll((all) => all.map((b) => b.getAttribute('data-testid')));
  expect(buttons.sort()).toEqual(['desk-next', 'desk-prev', 'viewer-close']);
  await pastOpenGuard(page);
  await close.click();
  await expect(page.getByTestId('viewer')).toBeHidden();
});

test('двойной клик по листу открывает и не закрывает сразу', async ({ page }) => {
  await sheet(page, '02').dblclick(STRIP);
  await page.waitForTimeout(200);
  await expect(page.getByTestId('viewer')).toBeVisible();
});

test('выделение текста, законченное мимо листа, не закрывает', async ({ page }) => {
  await sheet(page, '01').click(STRIP);
  await pastOpenGuard(page);
  const p = await center(page, 'viewer-paper');
  await page.mouse.move(p.x, p.y);
  await page.mouse.down();
  await page.mouse.move(20, p.y, { steps: 5 });
  await page.mouse.up();
  await expect(page.getByTestId('viewer')).toBeVisible();
});

test('Enter на листе в фокусе открывает материал', async ({ page }) => {
  await sheet(page, '04').getByRole('button', { name: /^04\./ }).focus();
  await page.keyboard.press('Enter');
  await expect(page.getByTestId('viewer')).toBeVisible();
});

test('длинный материал — страницами (PG-A): только уголком листа и PgDn/PgUp; ←/→ — документы серии (ART-83)', async ({
  page,
}) => {
  await sheet(page, '07').click(STRIP);
  const paper = page.getByTestId('viewer-paper');
  await expect(paper).toContainText('План объекта');
  const no = page.getByTestId('page-no');
  await expect(no).toHaveText(/^1 \/ \d+$/);
  const total = Number((await no.textContent())?.split('/')[1]);
  expect(total).toBeGreaterThan(1);
  // На первой странице уголка «назад» нет; стрелок у краёв листа больше нет вовсе.
  await expect(page.getByTestId('page-corner-prev')).toHaveCount(0);
  await expect(page.getByTestId('page-next')).toHaveCount(0);
  await expect(page.getByTestId('page-prev')).toHaveCount(0);
  await page.getByTestId('page-corner').click();
  await expect(no).toHaveText(`2 / ${total}`);
  for (let k = 2; k < total; k++) await page.keyboard.press('PageDown');
  await expect(no).toHaveText(`${total} / ${total}`);
  await expect(page.getByTestId('page-corner')).toHaveCount(0);
  await expect(paper.getByText('служебная лестница и общая лестница')).toBeInViewport();
  await page.keyboard.press('PageUp');
  await expect(no).toHaveText(`${total - 1} / ${total}`);
  // Уголки: внизу слева — назад, внизу справа — вперёд.
  await page.getByTestId('page-corner-prev').click();
  await expect(no).toHaveText(`${total - 2} / ${total}`);
  await page.getByTestId('page-corner').click();
  await expect(no).toHaveText(`${total - 1} / ${total}`);
  // ←/→ — соседний документ серии (07 — последний лист «Начала дела»), страницы не трогают.
  const viewer = page.getByTestId('viewer');
  const count = page.getByTestId('desk-run-count');
  const last = must(await count.textContent(), 'счёт серии');
  expect(last).toMatch(/^Документ (\d+) из \1$/);
  await page.keyboard.press('ArrowLeft');
  await expect(viewer).not.toHaveAttribute('data-material', '07');
  await expect(count).not.toHaveText(last);
  await page.keyboard.press('ArrowRight');
  await expect(viewer).toHaveAttribute('data-material', '07');
  await expect(no).toHaveText(`1 / ${total}`);
});

test('угол листа листает не только по нарисованному уголку: рядом с ним и по торчащей под ним стопке; пустой низ листа строку не отмечает', async ({
  page,
}) => {
  await sheet(page, '07').click(STRIP);
  const no = page.getByTestId('page-no');
  const zoom = page.locator('.viewer-zoom');
  const paper = page.getByTestId('viewer-paper');
  const box = must(await paper.boundingBox(), 'лист');
  const right = box.x + box.width;
  const bottom = box.y + box.height;
  await page.waitForTimeout(450); // щелчок сразу после открытия — второй щелчок двойного
  // Лист виден целиком — в масштабе k от своей ширины (660): размеры уголка — в тех же долях.
  const k = box.width / 660;
  // Угол листа в 45 px от края — мимо нарисованного уголка (34 px), но вперёд.
  await page.mouse.click(right - 45 * k, bottom - 45 * k);
  await expect(no).toHaveText(/^2 \//);
  // Торчащий под углом край стопки (ниже и правее листа) — тоже вперёд, не «закрыть». Ниже листа
  // целиком — только зазор до строки кнопок (8 при 720): щёлкаем в нём.
  await page.mouse.click(right + 12 * k, bottom + 4);
  await expect(no).toHaveText(/^3 \//);
  await expect(page.getByTestId('viewer')).toBeVisible();
  // Слева внизу — так же назад.
  await page.mouse.click(box.x + 45 * k, bottom - 45 * k);
  await expect(no).toHaveText(/^2 \//);
  await page.mouse.click(box.x - 12 * k, bottom + 4);
  await expect(no).toHaveText(/^1 \//);
  expect(await page.evaluate(() => window.getSelection()?.toString() ?? '')).toBe('');
  // Уголок листает, а лист целиком в чтение не разворачивает.
  await expect(zoom).toHaveAttribute('data-mode', 'whole');
  // В чтении, в конце листа: пустое поле внизу — не строка, ничего не отмечено, плашки нет.
  await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
  await expect(zoom).toHaveAttribute('data-mode', 'read');
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  for (let i = 0; i < 12; i++) await page.mouse.wheel(0, 240);
  await expect(page.locator('.viewer-cut-bottom')).toHaveCount(0);
  const read = must(await paper.boundingBox(), 'лист в чтении');
  await page.mouse.click(read.x + read.width / 2 - 80, read.y + read.height - 8);
  await expect(page.getByTestId('viewer')).toBeVisible();
  expect(await page.evaluate(() => window.getSelection()?.toString() ?? '')).toBe('');
  await expect(page.locator('.to-petition')).toHaveCount(0);
});

test.describe('живой лист (движение не уменьшено)', () => {
  test.use({ reducedMotion: 'no-preference' });

  test('системное «уменьшить движение» (Windows) игру не выключает — лист живой (RM-A)', async ({
    page,
  }) => {
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await sheet(page, '07').click(STRIP);
    const box = await page.getByTestId('viewer-paper').boundingBox();
    if (!box) throw new Error('нет листа');
    await page.mouse.move(box.x + box.width - 20, box.y + 20, { steps: 4 });
    await expect
      .poll(async () => (await page.getByTestId('viewer-flip').getAttribute('style')) ?? '')
      .toMatch(/rotateY\(-[1-9]/);
  });

  test('мышь внизу слева от листа — лист помнит, где она: наклон к ней, а не ровно', async ({
    page,
  }) => {
    await sheet(page, '07').click(STRIP);
    const vp = page.viewportSize();
    if (!vp) throw new Error('нет окна');
    await page.mouse.move(40, vp.height - 40, { steps: 6 });
    // Мышь внизу слева от листа — лист наклонён к ней (левый нижний край приподнят).
    await expect
      .poll(async () => (await page.getByTestId('viewer-flip').getAttribute('style')) ?? '')
      .toMatch(/rotateX\([1-9][\d.]*deg\) rotateY\([1-9]/);
  });

  test('лист «живой», как карточка: край под мышью приподнимается; лист не переворачивается; тянуть мимо — ничего, щелчок мимо — закрыть', async ({
    page,
  }) => {
    await sheet(page, '07').click(STRIP);
    const flip = page.getByTestId('viewer-flip');
    const box = await page.getByTestId('viewer-paper').boundingBox();
    if (!box) throw new Error('нет листа');
    // Мышь у правого верхнего угла листа — лист чуть наклоняется (до нескольких градусов).
    await page.mouse.move(box.x + box.width - 20, box.y + 20, { steps: 4 });
    const angles = async (): Promise<[number, number]> => {
      const style = (await flip.getAttribute('style')) ?? '';
      const [, rx, ry] = style.match(/rotateX\(([-\d.]+)deg\) rotateY\(([-\d.]+)deg\)/) ?? [];
      return [Number(rx), Number(ry)];
    };
    // Правый верхний угол под мышью приподнимается к игроку (не уезжает из-под неё).
    await expect.poll(async () => (await angles())[1]).toBeLessThan(-1);
    expect((await angles())[0]).toBeLessThan(0);
    const [rx, ry] = await angles();
    expect(Math.abs(rx)).toBeLessThanOrEqual(6);
    expect(Math.abs(ry)).toBeLessThanOrEqual(6);
    // Тянуть мимо листа — лист не вертится и не закрывается.
    await page.mouse.move(...at(page, 120, 300));
    await page.mouse.down();
    await page.mouse.move(...at(page, 470, 360), { steps: 12 });
    await page.mouse.up();
    await expect(page.getByTestId('viewer')).toBeVisible();
    await expect(page.getByTestId('viewer-back')).toHaveCount(0);
    // Щелчок сразу после открытия — второй щелчок двойного, не «закрыть» (OPEN_GUARD_MS).
    await page.waitForTimeout(450);
    await page.mouse.click(...at(page, 120, 300));
    await expect(page.getByTestId('viewer')).toBeHidden();
  });
});

test('Ctrl + колесо — ближе к точке под курсором: она остаётся под курсором; глубоко — движок отвечает на «увеличить», записки у листа нет (ART-83, T-27a)', async ({
  page,
}) => {
  await sheet(page, '43').click(STRIP);
  await page.getByTestId('bag-open').click();
  const zoom = page.locator('.viewer-zoom');
  const paper = page.getByTestId('viewer-paper');
  await expect(zoom).toHaveAttribute('data-mode', 'whole');
  await expect(page.getByTestId('mouse-hints').locator('li')).toHaveText([
    'Читать',
    'Нажать — ближе',
  ]);
  const word = paper.getByText(/Э. Пирс|Пирс/).first();
  const first = must(await word.boundingBox(), 'слово');
  await page.mouse.move(first.x + first.width / 2, first.y + first.height / 2);
  await page.keyboard.down('Control');
  // Первый шаг с листа целиком — к ширине чтения: слово остаётся на той же высоте.
  await page.mouse.wheel(0, -120);
  await expect(zoom).toHaveAttribute('data-mode', 'read');
  const before = must(await word.boundingBox(), 'слово в чтении');
  expect(Math.abs(before.y + before.height / 2 - (first.y + first.height / 2))).toBeLessThan(6);
  const at = { x: before.x + before.width / 2, y: before.y + before.height / 2 };
  await page.mouse.move(at.x, at.y);
  for (let i = 0; i < 6; i++) await page.mouse.wheel(0, -120);
  await page.keyboard.up('Control');
  await expect
    .poll(async () => must(await word.boundingBox(), 'word').width)
    .toBeGreaterThan(before.width * 2);
  const after = must(await word.boundingBox(), 'after');
  expect(Math.abs(after.x + after.width / 2 - at.x)).toBeLessThan(12);
  expect(Math.abs(after.y + after.height / 2 - at.y)).toBeLessThan(12);
  // Ответ движка игроку не показывается (записки крупного плана нет); в разработке — атрибутом.
  await expect(page.getByTestId('viewer')).toHaveAttribute('data-closeup', /\S/);
  await expect(page.getByTestId('viewer-closeup')).toHaveCount(0);
  await expect(page.locator('.viewer-closeup')).toHaveCount(0);
  // Простое колесо у длинного листа не приближает — листает.
  await page.mouse.click(at.x, at.y, { button: 'right' });
  await expect(zoom).toHaveAttribute('data-mode', 'whole');
});

test('нажать колесо — крупный план в точке под курсором без клавиатуры (UX-1): с листа целиком точка остаётся под курсором; ещё раз — обратно к ширине чтения', async ({
  page,
}) => {
  // Ширина чтения — в единицах кадра (T-60).
  const { u0 } = units(page);
  await sheet(page, '43').click(STRIP);
  await page.getByTestId('bag-open').click();
  await pastOpenGuard(page);
  const zoom = page.locator('.viewer-zoom');
  const paper = page.getByTestId('viewer-paper');
  await expect(zoom).toHaveAttribute('data-mode', 'whole');
  const word = paper.getByText(/Э. Пирс|Пирс/).first();
  const before = must(await word.boundingBox(), 'слово');
  const at = { x: before.x + before.width / 2, y: before.y + before.height / 2 };
  await page.mouse.move(at.x, at.y);
  await page.mouse.click(at.x, at.y, { button: 'middle' });
  // Сразу и ширина чтения, и крупный план ×2,4 от неё.
  await expect(zoom).toHaveAttribute('data-mode', 'read');
  await expect
    .poll(async () => must(await paper.boundingBox(), 'лист').width)
    .toBeCloseTo(660 * u0 * 2.4, 0);
  const after = must(await word.boundingBox(), 'слово вблизи');
  expect(Math.abs(after.x + after.width / 2 - at.x)).toBeLessThan(12);
  expect(Math.abs(after.y + after.height / 2 - at.y)).toBeLessThan(12);
  await expect(page.getByTestId('viewer')).toHaveAttribute('data-closeup', /\S/);
  await expect(page.getByTestId('viewer')).toBeVisible();
  // Подсказка говорит, как вернуться; под ней тёмная плашка — на бумаге светлое не читается.
  const hints = page.getByTestId('mouse-hints');
  await expect(hints).toContainText('Нажать — обратно');
  expect(await hints.evaluate((el) => getComputedStyle(el).backgroundColor)).not.toBe(
    'rgba(0, 0, 0, 0)',
  );
  // Ещё раз — обратно к ширине чтения; лист открыт.
  await page.mouse.click(at.x, at.y, { button: 'middle' });
  await expect
    .poll(async () => must(await paper.boundingBox(), 'лист').width)
    .toBeCloseTo(660 * u0, 0);
  await expect(zoom).toHaveAttribute('data-mode', 'read');
  await expect(page.getByTestId('viewer')).toBeVisible();
});

test('при открытом просмотрщике колесо не масштабирует стену', async ({ page }) => {
  const before = (await sheet(page, '01').boundingBox())?.width;
  await sheet(page, '01').click(STRIP);
  await page.mouse.move(600, 400);
  await page.mouse.wheel(0, -600);
  await page.keyboard.press('Escape');
  await page.mouse.move(1300, 700);
  expect((await sheet(page, '01').boundingBox())?.width).toBe(before);
});

test('стрелки при открытом просмотрщике не переключают вид', async ({ page }) => {
  await sheet(page, '01').click(STRIP);
  await page.keyboard.press('ArrowDown');
  await expect(page.getByTestId('viewer')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'wall');
});

test('строки шапки письма не склеиваются: «Кому:» ниже «От:»', async ({ page }) => {
  await sheet(page, '01').click(STRIP);
  const paper = page.getByTestId('viewer-paper');
  const from = must(await paper.getByText('От:', { exact: true }).boundingBox(), 'from');
  const to = must(await paper.getByText('Кому:', { exact: true }).boundingBox(), 'to');
  expect(to.y).toBeGreaterThan(from.y + 5);
});

/** Знаков в каждой строке абзацев листа — по прямоугольникам символов. */
const lineLengths = (page: Page) =>
  page.getByTestId('viewer-paper').evaluate((paper) => {
    const counts: number[] = [];
    for (const p of paper.querySelectorAll('p, li')) {
      const walker = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
      const tops = new Map<number, number>();
      for (let n = walker.nextNode(); n; n = walker.nextNode()) {
        const text = n.textContent ?? '';
        for (let i = 0; i < text.length; i++) {
          const r = document.createRange();
          r.setStart(n, i);
          r.setEnd(n, i + 1);
          const rect = r.getBoundingClientRect();
          if (rect.width === 0) continue;
          const top = Math.round(rect.top / 4);
          tops.set(top, (tops.get(top) ?? 0) + 1);
        }
      }
      counts.push(...tops.values());
    }
    return counts;
  });

for (const vp of [
  { width: 1366, height: 768 },
  { width: 1920, height: 1080 },
]) {
  test(`строка листа — не длиннее ~75 знаков при ${vp.width}×${vp.height} (UX-C1)`, async ({
    page,
  }) => {
    await page.setViewportSize(vp);
    for (const id of ['03', '07']) {
      await sheet(page, id).click(STRIP);
      const lens = await lineLengths(page);
      expect(Math.max(...lens), id).toBeLessThanOrEqual(80);
      const full = lens.filter((n) => n > 40).sort((a, b) => a - b);
      expect(full[Math.floor(full.length / 2)] ?? 0, id).toBeGreaterThanOrEqual(55);
      await page.keyboard.press('Escape');
    }
  });
}

test('абзац не рвётся переносами из файла: строки склеены (UX-C1)', async ({ page }) => {
  await sheet(page, '03').click(STRIP);
  const p = page.getByTestId('viewer-paper').locator('p', { hasText: 'Следователь Б. Коннор' });
  await expect(p).toContainText('по факту гибели Адама Коула, руководителя программы');
  expect(await p.locator('br').count()).toBe(0);
  // Шапка документа — по строкам, как в файле.
  const head = page.getByTestId('viewer-paper').locator('p', { hasText: 'Дело № 09-1128' }).first();
  expect(await head.locator('br').count()).toBeGreaterThan(0);
});

test('путь «ESC … / документ» неподвижен, куда бы ни ушла мышь и как бы ни стоял лист', async ({
  page,
}) => {
  await sheet(page, '07').click(STRIP);
  await pastOpenGuard(page);
  const paper = must(await page.getByTestId('viewer-paper').boundingBox(), 'paper');
  const close = page.getByTestId('viewer-close');
  const top = must(await close.boundingBox(), 'top');
  await page.mouse.move(paper.x + paper.width / 2, paper.y + paper.height - 40, { steps: 4 });
  await page.waitForTimeout(250);
  expect(await close.boundingBox()).toEqual(top);
  // В чтении путь там же и лист под него не заходит (окно чтения — ниже строки пути).
  await page.mouse.click(paper.x + paper.width / 2, paper.y + paper.height / 2);
  await expect(page.locator('.viewer-zoom')).toHaveAttribute('data-mode', 'read');
  // Место то же. У листа целиком длинное имя переносится у края бумаги на вторую строку, а не
  // обрезается (правка автора 16.12, T-60; прежде — многоточие, T-33); в чтении лист стоит ниже
  // строки пути, поэтому имя идёт одной строкой — на бумагу оно не ложится.
  const read = must(await close.boundingBox(), 'путь в чтении');
  expect({ x: read.x, y: read.y }).toEqual({ x: top.x, y: top.y });
  expect(read.width).toBeGreaterThanOrEqual(top.width);
  expect(read.height).toBeLessThanOrEqual(top.height);
  const name = close.locator('.h1-path-name');
  const lines = await name.evaluate(
    (el) => el.getBoundingClientRect().height / Number.parseFloat(getComputedStyle(el).lineHeight),
  );
  expect(lines, 'имя в чтении — одной строкой').toBeLessThan(1.5);
  expect(await name.evaluate((el) => el.scrollHeight <= el.clientHeight + 1)).toBe(true);
  const clip = await page.locator('.viewer-stage').evaluate((el) => {
    const m = /inset\(([\d.]+)px/.exec(getComputedStyle(el).clipPath);
    return m ? Number(m[1]) : 0;
  });
  expect(clip).toBeGreaterThanOrEqual(read.y + read.height - 1);
});

test('правая кнопка — как было; зажатое колесо — сдвинуть приближённый лист (правка автора 10.11)', async ({
  page,
}) => {
  await sheet(page, '07').click(STRIP);
  const zoom = page.locator('.viewer-zoom');
  const box = await page.getByTestId('viewer-paper').boundingBox();
  if (!box) throw new Error('нет листа');
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  // Длинный лист: колесо листает, приближает Ctrl + колесо (T-27). Первый шаг — к ширине чтения,
  // дальше три шага по 1,2 — в 1,728 раза крупнее ширины чтения.
  await expect(page.getByTestId('mouse-hints')).toContainText('Читать');
  await page.keyboard.down('Control');
  await page.mouse.wheel(0, -120);
  await expect(zoom).toHaveAttribute('data-mode', 'read');
  await expect(page.getByTestId('mouse-hints')).toContainText('Нажать — ближе');
  const scaleOf = async () =>
    Number(/scale\(([\d.]+)\)/.exec((await zoom.getAttribute('style')) ?? '')?.[1] ?? 0);
  const readScale = await scaleOf();
  for (let i = 0; i < 3; i++) await page.mouse.wheel(0, -120);
  await page.keyboard.up('Control');
  await expect.poll(async () => (await scaleOf()) / readScale).toBeCloseTo(1.728, 3);
  const before = await zoom.getAttribute('style');
  // Зажатое колесо — лист едет за мышью, масштаб тот же.
  await page.mouse.down({ button: 'middle' });
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2 - 120, { steps: 6 });
  await page.mouse.up({ button: 'middle' });
  const after = await zoom.getAttribute('style');
  expect(after).not.toBe(before);
  expect(/scale\(([\d.]+)\)/.exec(after ?? '')?.[1]).toBe(
    /scale\(([\d.]+)\)/.exec(before ?? '')?.[1],
  );
  await expect(page.getByTestId('viewer')).toBeVisible();
  // Правая кнопка — как было: без приближения, лист снова целиком, открыт.
  await page.mouse.click(box.x + box.width / 2, box.y + 40, { button: 'right' });
  await expect(zoom).toHaveAttribute('data-mode', 'whole');
  await expect
    .poll(async () => must(await page.getByTestId('viewer-paper').boundingBox(), 'лист').width)
    .toBeCloseTo(box.width, 0);
  await expect(page.getByTestId('viewer')).toBeVisible();
});

test('OP-A: опись дела — галочка у строки того, что открывали; у неоткрытого — нет', async ({
  page,
}) => {
  await sheet(page, '02').click(STRIP);
  await expect(page.getByTestId('viewer')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('viewer')).toBeHidden();
  await pastOpenGuard(page);
  await sheet(page, '04').click(STRIP);
  await expect(page.getByTestId('viewer-paper')).toContainText('Опись материалов дела');
  await expect(page.locator('tr[data-inventory="02"]')).toHaveClass(/inventory-done/);
  // Сама опись открыта — тоже отмечена.
  await expect(page.locator('tr[data-inventory="04"]')).toHaveClass(/inventory-done/);
  await expect(page.locator('tr[data-inventory="03"]')).not.toHaveClass(/inventory-done/);
  // Строка из нескольких файлов — только когда открыты все.
  await expect(page.locator('tr[data-inventory="30,31,32,33,34,35,36"]')).not.toHaveClass(
    /inventory-done/,
  );
});

test('RD-A, ND-A: лист со стены — листы его папки подряд: «‹ Предыдущий · Документ 1 из 7 · Следующий ›» внизу по центру; «▼ На стол» у листа со стены нет', async ({
  page,
}) => {
  const vp = must(page.viewportSize(), 'окно');
  await sheet(page, '30').click(STRIP);
  await expect(page.getByTestId('desk-run-count')).toHaveText('Документ 1 из 7');
  await expect(page.getByTestId('desk-prev')).toHaveText('‹ Предыдущий');
  await expect(page.getByTestId('desk-prev')).toBeDisabled();
  await expect(page.getByTestId('desk-next')).toHaveText('Следующий ›');
  const strip = must(await page.getByTestId('desk-run').boundingBox(), 'полоса');
  expect(Math.abs(strip.x + strip.width / 2 - vp.width / 2), 'полоса по центру').toBeLessThan(2);
  expect(strip.y + strip.height / 2, 'полоса на нижней строке').toBeGreaterThan(vp.height - 64);
  await expect(page.getByTestId('desk-keep')).toHaveCount(0);
  await page.getByTestId('desk-next').click();
  await expect(page.getByTestId('desk-run-count')).toHaveText('Документ 2 из 7');
  await expect(page.getByTestId('viewer-paper')).toContainText('Протокол опроса');
  // → и ← — тоже документы серии.
  await page.keyboard.press('ArrowRight');
  await expect(page.getByTestId('desk-run-count')).toHaveText('Документ 3 из 7');
  await page.keyboard.press('ArrowLeft');
  await expect(page.getByTestId('desk-run-count')).toHaveText('Документ 2 из 7');
  // Со стены листы никуда не уходят.
  await page.keyboard.press('Escape');
  await expect(sheet(page, '31')).toBeAttached();
});

test('RD-A: ↑ при открытом листе со стола — лист закрыт, взгляд на стене', async ({ page }) => {
  await page.keyboard.press('ArrowDown');
  await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'desk');
  const paper = must(
    await page.evaluate(() =>
      (
        window as unknown as { __desk: { grab(id: string): { x: number; y: number } | null } }
      ).__desk.grab('15'),
    ),
    'газета 15',
  );
  await page.mouse.click(paper.x, paper.y);
  await expect(page.getByTestId('viewer')).toBeVisible();
  await page.keyboard.press('ArrowUp');
  await expect(page.getByTestId('viewer')).toBeHidden();
  await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'wall');
});
