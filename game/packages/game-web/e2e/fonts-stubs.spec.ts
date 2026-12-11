import { expect, STRIP, sheet, test, toWall } from './fixtures.ts';

/**
 * Шрифты F-A и заглушки Z-B (ART-116, ART-117; `vscode-tasks/FONTS_STUBS_TASK.md`): три своих шрифта
 * вместо шрифтов Windows, кадр-заглушка на месте видео без файла.
 */

const WINDOWS_FONTS = /Tahoma|Segoe UI|Verdana|Consolas|Bahnschrift|Arial|Lucida|Courier/;

test('шрифты игры — свои: интерфейс Roboto Condensed, файлы с сервера игры, шрифтов Windows нет', async ({
  page,
}) => {
  const fontRequests: string[] = [];
  page.on('request', (r) => {
    if (r.resourceType() === 'font') fontRequests.push(r.url());
  });
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  // Три роли загружены до первого кадра (надписи на вещах рисуются в текстуру один раз).
  const loaded = await page.evaluate(() =>
    [
      '300 16px "Roboto Condensed"',
      '700 16px "Roboto Condensed"',
      '400 16px "PT Sans"',
      '400 16px "PT Mono"',
    ].map((f) => document.fonts.check(f, 'Aя')),
  );
  expect(loaded).toEqual([true, true, true, true]);
  expect(fontRequests.length).toBeGreaterThan(0);
  for (const url of fontRequests) expect(new URL(url).host, url).toBe(new URL(page.url()).host);
  // Интерфейс — узкий гротеск; ни у одного элемента страницы нет шрифта Windows в списке.
  const families = await page.evaluate(() => {
    const seen = new Set<string>();
    for (const el of document.querySelectorAll<HTMLElement>('body, body *'))
      seen.add(getComputedStyle(el).fontFamily);
    return [...seen];
  });
  expect(await page.evaluate(() => getComputedStyle(document.body).fontFamily)).toContain(
    'Roboto Condensed',
  );
  for (const f of families) expect(f).not.toMatch(WINDOWS_FONTS);
});

test('компьютер следователя — шрифт ОС PT Sans', async ({ page }) => {
  await page.getByTestId('computer-monitor').click();
  await expect(page.getByTestId('pc-desktop')).toBeVisible();
  const family = await page
    .getByTestId('pc-desktop')
    .evaluate((el) => getComputedStyle(el).fontFamily);
  expect(family).toContain('PT Sans');
  expect(family).not.toMatch(WINDOWS_FONTS);
});

test('фильм 13: на месте кадра — заглушка своего размера; без файла медиа — пустая рамка той же формы', async ({
  page,
}) => {
  await toWall(page);
  await sheet(page, '13').click({ position: STRIP.position });
  const frame = page.getByTestId('media-frame');
  await expect(frame).toBeVisible();
  // С медиа — картинка-заглушка 1344 × 756; без папки медиа (CI) — рамка «нет файла» тех же пропорций.
  await expect
    .poll(() =>
      frame.evaluate(
        (el) => el.hasAttribute('data-missing') || (el as HTMLImageElement).naturalWidth > 0,
      ),
    )
    .toBe(true);
  const ratio = async () => {
    const b = await frame.boundingBox();
    if (!b) throw new Error('нет кадра');
    return b.width / b.height;
  };
  expect(await ratio()).toBeCloseTo(1344 / 756, 1);
  if (!(await frame.evaluate((el) => el.hasAttribute('data-missing')))) {
    await expect(frame).toHaveAttribute('data-stub', '');
    expect(await frame.evaluate((el) => (el as HTMLImageElement).naturalWidth)).toBe(1344);
  }
  // Заглушка не нажимается и ничего не запускает: шкала на месте, описание — по шкале, как раньше.
  await frame.click();
  await expect(page.getByTestId('media-time')).toHaveText(/^0:00 \//);
  const bar = await page.getByTestId('media-bar').boundingBox();
  if (!bar) throw new Error('нет шкалы');
  await page.mouse.click(bar.x + bar.width * 0.1, bar.y + bar.height / 2);
  await expect(page.getByTestId('media-caption')).toContainText('Р. Хейл');

  // Файла нет совсем — рамка того же размера с именем файла.
  await page.keyboard.press('Escape');
  await page.route('**/api/media/**', (r) => r.fulfill({ status: 404, body: '' }));
  await sheet(page, '13').click({ position: STRIP.position });
  await expect(frame).toHaveAttribute('data-missing', '');
  await expect(frame).toContainText('V13_hale_still.stub');
  expect(await ratio()).toBeCloseTo(1344 / 756, 1);
});

test('в разработке консоль предупреждает о заглушках медиа списком', async ({ page }) => {
  const warnings: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'warning') warnings.push(m.text());
  });
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  const w = warnings.find((x) => x.startsWith('Заглушки медиа'));
  expect(w, 'предупреждение о заглушках').toBeTruthy();
  expect(w).toContain('V13_hale_still.stub');
  expect(w).toContain('CAM_frame11.stub');
});
