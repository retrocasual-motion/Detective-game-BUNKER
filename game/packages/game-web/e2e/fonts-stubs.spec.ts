import { expect, test } from './fixtures.ts';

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

// Переписан на этапе 10 прогона: фильм 13 больше не лист с плеером, а файл на компьютере следователя
// (ART-96) — заглушка кадра стоит в его проигрывателе.
test('фильм 13 в проигрывателе компьютера: на месте кадра — заглушка своего размера; без файла медиа — рамка с именем файла', async ({
  page,
}) => {
  await page.getByTestId('computer-monitor').click();
  await expect(page.getByTestId('pc-video')).toHaveAttribute('data-clip', '13');
  const frame = page.getByTestId('pc-video-frame');
  const screen = page.getByTestId('pc-video-screen');
  await expect(frame).toBeVisible();
  // С медиа — картинка-заглушка 1344 × 756; без папки медиа (CI) — рамка «нет файла» на том же месте.
  await expect
    .poll(() =>
      frame.evaluate(
        (el) => el.hasAttribute('data-missing') || (el as HTMLImageElement).naturalWidth > 0,
      ),
    )
    .toBe(true);
  const size = async () => {
    const b = await screen.boundingBox();
    if (!b) throw new Error('нет кадра');
    return [Math.round(b.width), Math.round(b.height)];
  };
  const before = await size();
  if (!(await frame.evaluate((el) => el.hasAttribute('data-missing')))) {
    await expect(frame).toHaveAttribute('data-stub', '');
    expect(
      await frame.evaluate((el) => [
        (el as HTMLImageElement).naturalWidth,
        (el as HTMLImageElement).naturalHeight,
      ]),
    ).toEqual([1344, 756]);
  }
  // Заглушка ничего не меняет в механике: шкала на месте, то, что в кадре, — по шкале, как раньше.
  await page.getByTestId('os-stop').click();
  await expect(page.getByTestId('os-time')).toHaveText(/^00:00 \//);
  const bar = await page.getByTestId('os-seek').boundingBox();
  if (!bar) throw new Error('нет шкалы');
  await page.mouse.click(bar.x + bar.width * 0.1, bar.y + bar.height / 2);
  await expect(page.getByTestId('pc-video-seen')).toContainText('Р. Хейл');

  // Файла нет совсем — рамка на том же месте с именем файла.
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('computer')).toHaveCount(0);
  await page.route('**/api/media/**', (r) => r.fulfill({ status: 404, body: '' }));
  await page.getByTestId('computer-monitor').click();
  await expect(frame).toHaveAttribute('data-missing', '');
  await expect(frame).toContainText('V13_hale_still.stub');
  expect(await size()).toEqual(before);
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
