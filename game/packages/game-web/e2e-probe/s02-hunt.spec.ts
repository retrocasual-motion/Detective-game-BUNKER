import { expect, must, STRIP, sheet, takeDevice, test, toWall } from '../e2e/fixtures.ts';

/**
 * Этап 2, поиск багов (VISUAL_RUN, раздел 3, п. 7): робот проходит изменённые места — вещь в руках,
 * экран вплотную, лист (целиком, чтение, крупный план, серия), «Решить дело», поиск, блокнот — и
 * повторяет вход. Ошибки страницы и console.error роняет общая заготовка; предупреждения печатаются.
 */
test('поиск багов: вещь, экран, лист, заключение, поиск, блокнот — туда и обратно дважды', async ({
  page,
}) => {
  test.setTimeout(240_000);
  page.setDefaultTimeout(15_000);
  const warnings = new Set<string>();
  page.on('console', (m) => {
    if (m.type() === 'warning') warnings.add(m.text().slice(0, 160));
  });
  const vp = must(page.viewportSize(), 'окно');
  const mid = { x: vp.width / 2, y: vp.height / 2 };

  for (let round = 0; round < 2; round++) {
    // Вещь в руках: покрутить, приблизить, как было, положить (Esc), снова взять и положить путём.
    await takeDevice(page, '47');
    await expect(page.getByTestId('held')).toBeVisible();
    await page.mouse.move(mid.x, mid.y);
    await page.mouse.down();
    await page.mouse.move(mid.x + 160, mid.y + 40, { steps: 6 });
    await page.mouse.up();
    await page.mouse.wheel(0, -240);
    await page.mouse.click(mid.x, mid.y, { button: 'right' });
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toBeHidden();
    await takeDevice(page, '47');
    await page.getByTestId('held-close').click();
    await expect(page.getByTestId('held')).toBeHidden();

    // Лист со стены: целиком → чтение → колесо → строка → целиком → крупный план и обратно → Esc.
    await toWall(page);
    await sheet(page, '07').click(STRIP);
    const zoom = page.locator('.viewer-zoom');
    await expect(zoom).toHaveAttribute('data-mode', 'whole');
    await page.waitForTimeout(450);
    const paper = must(await page.getByTestId('viewer-paper').boundingBox(), 'лист');
    const at = { x: paper.x + paper.width / 2, y: paper.y + paper.height * 0.4 };
    await page.mouse.click(at.x, at.y);
    await expect(zoom).toHaveAttribute('data-mode', 'read');
    for (let i = 0; i < 6; i++) await page.mouse.wheel(0, 200);
    for (let i = 0; i < 9; i++) await page.mouse.wheel(0, -200);
    await page.mouse.click(at.x, at.y);
    await page.mouse.click(at.x, at.y, { button: 'right' });
    await expect(zoom).toHaveAttribute('data-mode', 'whole');
    await page.mouse.click(at.x, at.y, { button: 'middle' });
    await expect(zoom).toHaveAttribute('data-mode', 'read');
    await page.mouse.wheel(0, 300);
    // Зажатое колесо — сдвиг, не «обратно».
    await page.mouse.move(at.x, at.y);
    await page.mouse.down({ button: 'middle' });
    await page.mouse.move(at.x - 120, at.y - 60, { steps: 5 });
    await page.mouse.up({ button: 'middle' });
    await page.mouse.click(at.x, at.y, { button: 'middle' });
    await page.keyboard.press('PageDown');
    await page.keyboard.press('PageUp');
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('ArrowLeft');
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('viewer')).toBeHidden();

    // «Решить дело»: предупреждение → панель → свернуть → развернуть → лист при панели → закрыть.
    // Во втором круге заключение уже начато: вместо кнопки — свёрнутая карточка.
    if (round === 0) {
      await page.getByTestId('solve-case').click();
      await page.getByTestId('solve-continue').click();
      await expect(page.getByTestId('verdict-corner')).toHaveAttribute('aria-expanded', 'true');
      await page.getByTestId('verdict-corner').click();
    }
    const mini = page.getByTestId('verdict-card-mini');
    await expect(mini).toBeVisible();
    // Развернуть — щелчком по карточке (по вопросу, не по стрелке); свернуть — «‹».
    const q = must(await mini.locator('.verdict-card-q').boundingBox(), 'вопрос на карточке');
    await page.mouse.click(q.x + q.width / 2, q.y + q.height / 2);
    await expect(page.getByTestId('verdict-corner')).toHaveAttribute('aria-expanded', 'true');
    await page.getByTestId('verdict-corner').click();
    await expect(mini).toBeVisible();
    await sheet(page, '22').click(STRIP);
    await expect(page.getByTestId('viewer')).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('viewer')).toBeHidden();

    // Поиск: слово → строка → лист на найденном → Esc.
    await page.getByTestId('search-tab').click();
    await page.getByTestId('search-input').fill('Миллер');
    await page.locator('.search-hit').first().click();
    await expect(page.getByTestId('viewer')).toBeVisible();
    await page.keyboard.press('Escape');
    await page.keyboard.press('Escape');

    // Блокнот: открыть и закрыть.
    await page.getByTestId('notebook-tab').click();
    await page.waitForTimeout(300);
    await page.getByTestId('notebook-tab').click();

    // Вниз к столу — и повторный вход (перезагрузка): всё на месте.
    await page.keyboard.press('ArrowDown');
    await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'desk');
    await page.reload();
    await expect(page.getByTestId('room')).toBeVisible();
    if (
      await page
        .getByTestId('menu-continue')
        .isVisible()
        .catch(() => false)
    )
      await page.getByTestId('menu-continue').click();
    await expect(page.getByTestId('scene')).toHaveAttribute('data-moving', 'false');
  }
  console.log(`ПРЕДУПРЕЖДЕНИЯ КОНСОЛИ (${warnings.size}):\n${[...warnings].join('\n')}`);
});
