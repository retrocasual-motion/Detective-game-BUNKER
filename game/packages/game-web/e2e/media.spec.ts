import { expect, sheet, siteInPc, takeDevice, test, toWall } from './fixtures.ts';

/**
 * Записи там, где лежат (этап 4d; PL-A, автор 12.11; пересмотр — ART-96, ART-97): ручка-диктофон —
 * назад · play · вперёд; фильм и ролики — файлами в папке компьютера следователя, голосовая почта —
 * вложениями письма (плеер ОС — в `pc.spec.ts`). Звука нет — расшифровка или субтитр по месту.
 */

test('ручка-диктофон: play — расшифровка; вперёд — следующий файл; Esc — снова в руках', async ({
  page,
}) => {
  await takeDevice(page, '49');
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('pen-view')).toBeVisible();
  await expect(page.getByTestId('media-name')).toContainText('1 из 7');
  await page.getByTestId('media-play').click();
  await expect(page.getByTestId('media-time')).not.toHaveText('0:00 / 0:25');
  for (let k = 0; k < 3; k++) await page.getByTestId('media-fwd').click();
  await expect(page.getByTestId('media-name')).toContainText('REC004');
  await expect(page.getByTestId('media-caption')).toContainText('Тоффи');
  // «Назад» в начале файла — предыдущий файл (как на диктофонах).
  await page.getByTestId('media-back').click();
  await expect(page.getByTestId('media-name')).toContainText('REC003');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('pen-view')).toHaveCount(0);
  await expect(page.getByTestId('held')).toBeVisible();
});

test('записи листом не открываются (пересмотр PL-A): фильм и ролики — в папке компьютера, голосовая почта — вложениями письма; из поиска — на найденном месте', async ({
  page,
}) => {
  // На стене и во «Входящих» записей нет.
  await toWall(page);
  for (const id of ['13', '14', '21']) {
    await expect(sheet(page, id)).toHaveCount(0);
    await expect(page.getByTestId(`inbox-${id}`)).toHaveCount(0);
  }
  // Слово из фильма: поиск ведёт к компьютеру — проигрыватель с фильмом на этом месте, не лист.
  await page.getByTestId('search-tab').click();
  await page.getByTestId('search-input').fill('стеклянной стеной');
  await page.getByTestId('search-13').locator('.search-hit').first().click();
  await expect(page.getByTestId('viewer')).toBeHidden();
  const video = page.getByTestId('pc-video');
  await expect(video).toHaveAttribute('data-clip', '13');
  await expect(page.getByTestId('os-time')).not.toHaveText('00:00 / 01:40');
  await expect(video).toContainText('стеклянной стеной');
  await expect(page.getByTestId('media-player')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('computer')).toHaveCount(0);
  // Отошли от компьютера — снова поиск с тем же словом (путь назад).
  await expect(page.getByTestId('search-input')).toHaveValue('стеклянной стеной');
  // Слово из сообщения голосовой почты: почта, письмо Коннора и запись с этим сообщением.
  await page.getByTestId('search-input').fill('из бухгалтерии');
  await page.getByTestId('search-21').locator('.search-hit').first().click();
  await expect(page.getByTestId('pc-letter-21')).toBeVisible();
  await expect(page.getByTestId('pc-audio')).toHaveAttribute('data-att', '1');
  await expect(page.getByTestId('pc-audio-text')).toContainText('из бухгалтерии');
});

test('сайт hexon-bio.com (L163): страница читается, старый фильм — плеером на своём месте', async ({
  page,
}) => {
  // Сайт — в браузере компьютера следователя (A-288 п. 9), фильм — плеером на странице.
  const tab = await siteInPc(page, 'hexon-bio.com');
  const viewer = tab.getByTestId('site');
  await expect(viewer).toContainText('Руководство');
  await expect(viewer).toContainText('Контакты');
  await expect(viewer.getByTestId('media-player')).toBeVisible();
  // 0:10 из 0:24 — строка с человеком в лаборатории (шкала — ниже по странице).
  const bar = tab.getByTestId('media-bar');
  await bar.scrollIntoViewIfNeeded();
  const box = await bar.boundingBox();
  if (!box) throw new Error('нет шкалы');
  await bar.click({ position: { x: (box.width * 10) / 24, y: box.height / 2 } });
  await expect(tab.getByTestId('media-caption')).toContainText('Р. Хейл');
});
