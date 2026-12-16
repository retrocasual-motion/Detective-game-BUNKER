import type { Page } from '@playwright/test';
import {
  answerWithNewspaper,
  bringIntoView,
  expect,
  fillVerdict,
  must,
  test,
  units,
} from './fixtures.ts';

const folder = (page: Page) => page.getByTestId('verdict-folder');
const question = (page: Page) => page.getByTestId('verdict-question');

/** «Решить дело» → предупреждение → «Продолжить»: форма открыта (A-243, A-270). */
async function openForm(page: Page) {
  await page.getByTestId('solve-case').click();
  await expect(page.getByTestId('solve-warning')).toBeVisible();
  await page.getByTestId('solve-continue').click();
  await expect(folder(page)).toBeVisible();
}

test('«Решить дело»: предупреждение ни к чему не обязывает — «Вернуться к делу»', async ({
  page,
}) => {
  await page.getByTestId('solve-case').click();
  await expect(page.getByTestId('solve-warning')).toContainText('назад пути нет');
  await page.getByTestId('solve-back').click();
  await expect(page.getByTestId('solve-warning')).toHaveCount(0);
  await expect(page.getByTestId('solve-case')).toBeVisible();
});

test('форма: пять вопросов по одному, проверка, исправить, отправить — ответ бюро сразу, эпилог на столе', async ({
  page,
}) => {
  await openForm(page);
  // Кнопка ушла: расследование закрыто (P-9).
  await expect(page.getByTestId('solve-case')).toHaveCount(0);
  // Предупреждение и форма — окна «Решить дело», не материалы во «Входящих».
  await expect(page.getByTestId('arrival-note')).toHaveCount(0);

  // 1. Кто — карточка человека.
  await expect(page.getByText('Вопрос 1 из 5')).toBeVisible();
  await expect(question(page)).toHaveText('Кто действовал в момент гибели Адама Коула?');
  await page.getByTestId('verdict-person-p:moreau').click();
  await expect(page.getByTestId('verdict-person-p:moreau')).toHaveAttribute('aria-pressed', 'true');
  await page.getByTestId('verdict-next').click();

  // 2. Почему — карточка материала. Панель свернули «‹» — карточка CP-A: «Заключение · вопрос 2 из 5»,
  // вопрос, а при открытом листе — [Приложить этот документ] (бывшее «В заключение целиком»).
  await expect(question(page)).toHaveText('Почему этот человек так поступил?');
  await page.getByTestId('verdict-corner').click();
  const mini = page.getByTestId('verdict-card-mini');
  await expect(mini).toContainText('Заключение · вопрос 2 из 5');
  await expect(mini).toContainText('Почему этот человек так поступил?');
  await expect(page.getByTestId('viewer-whole-to-folder')).toHaveCount(0);
  // Газета (15) лежит на столе: «Помним» — Том Бернар.
  // На 3D-столе (автор 25.11) — щелчок по самой газете.
  const paper = must(
    await page.evaluate(() =>
      (
        window as unknown as { __desk: { grab(id: string): { x: number; y: number } | null } }
      ).__desk.grab('15'),
    ),
    'paper',
  );
  await page.mouse.click(paper.x, paper.y);
  await expect(mini.getByTestId('viewer-whole-to-folder')).toHaveText('Приложить этот документ');
  await page.getByTestId('viewer-whole-to-folder').click();
  await page.keyboard.press('Escape');
  await expect(folder(page)).toBeVisible();
  await expect(page.getByTestId('verdict-card')).toContainText('15');
  await page.getByTestId('verdict-next').click();

  // 3. Как — выбор из трёх, без «не установлено».
  await expect(page.getByTestId('verdict-option-2')).toHaveText('убили не специально, без умысла');
  await expect(page.getByTestId('verdict-option-3')).toHaveCount(0);
  await page.getByTestId('verdict-option-1').click();
  await page.getByTestId('verdict-next').click();

  // 4. Без ответа дальше нельзя (VER-A): «Далее» не нажимается, сказано, что сделать.
  await expect(page.getByTestId('verdict-next')).toBeDisabled();
  await expect(page.getByTestId('verdict-need-answer')).toContainText('Приложите материал');
  await answerWithNewspaper(page);
  await expect(page.getByTestId('verdict-need-answer')).toHaveCount(0);
  await page.getByTestId('verdict-next').click();
  // 5. Кто за программой.
  await page.getByTestId('verdict-person-p:hale').click();
  await expect(page.getByTestId('verdict-person-nobody')).toHaveCount(0);
  await page.getByTestId('verdict-next').click();

  // Проверьте заключение: все ответы на месте.
  await expect(page.getByTestId('verdict-answer-2')).toHaveText('столкнули намеренно');
  await expect(page.getByTestId('verdict-missing')).toHaveCount(0);
  // Исправить «как» до отправки (RT-B).
  await page.getByTestId('verdict-edit-2').click();
  await page.getByTestId('verdict-option-2').click();
  for (let k = 0; k < 3; k++) await page.getByTestId('verdict-next').click();
  await expect(page.getByTestId('verdict-answer-0')).toHaveText('Лея Моро');
  await expect(page.getByTestId('verdict-answer-2')).toHaveText('убили не специально, без умысла');

  await page.getByTestId('verdict-send').click();

  // Ответ бюро — сразу на экране (автор 17.11): гибель Адама раскрыта, программа — нет.
  const result = page.getByTestId('verdict-result');
  await expect(result).toBeVisible();
  await expect(result).toContainText('Лея Моро — подтверждается');
  await expect(result).toContainText('убили не специально, без умысла — подтверждается');
  await expect(page.getByTestId('verdict-result-total')).toContainText(
    'Гибель Адама Коула: раскрыто',
  );
  await expect(page.getByTestId('verdict-result-total')).toContainText('Программа: не раскрыто');
  // Писем нет: «Входящие» не пополнились.
  await expect(page.getByTestId('arrival-note')).toHaveCount(0);

  // «Дальше» — стол: конверт с эпилогом светится, записка зовёт открыть.
  await page.getByTestId('verdict-result-next').click();
  await expect(result).toHaveCount(0);
  await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'desk');
  const envelope = page.getByTestId('epilogue-envelope');
  await expect(envelope).toHaveClass(/desk-spot-fresh/);
  await expect(page.getByTestId('epilogue-note')).toBeVisible();
  await envelope.click();
  await expect(page.getByTestId('viewer')).toContainText('Эпилог');
  // Эпилог не закрыть — «Завершить дело» → титры → «Вернуться к делу».
  await page.getByTestId('finish-case').click();
  await page.getByTestId('credits-menu').click();
  await page.getByTestId('menu-continue').click();
  await expect(envelope).not.toHaveClass(/desk-spot-fresh/);
  await expect(page.getByTestId('epilogue-note')).toHaveCount(0);

  // В папке «Заключение» — ответы и «Ответ бюро» снова.
  await page.getByTestId('verdict-corner').click();
  await expect(page.getByTestId('verdict-edit-0')).toHaveCount(0);
  await page.getByTestId('verdict-open-result').click();
  await expect(result).toBeVisible();
});

test('ответы формы сохраняются: после перезагрузки — тот же вопрос и ответ', async ({ page }) => {
  await openForm(page);
  await page.getByTestId('verdict-person-p:moreau').click();
  await page.getByTestId('verdict-next').click();
  await expect(question(page)).toHaveText('Почему этот человек так поступил?');
  // Сохранение уходит с задержкой — ждём, пока сервер его примет.
  await page.waitForTimeout(1500);
  await page.reload();
  await expect(page.getByTestId('solve-case')).toHaveCount(0);
  await page.getByTestId('verdict-corner').click();
  await expect(question(page)).toHaveText('Почему этот человек так поступил?');
  await page.getByTestId('verdict-prev').click();
  await expect(page.getByTestId('verdict-person-p:moreau')).toHaveAttribute('aria-pressed', 'true');
});

test('карточку человека можно перетащить со стены в ответ «кто»', async ({ page }) => {
  await openForm(page);
  await page.keyboard.press('ArrowUp');
  await expect(page.getByTestId('scene')).toHaveAttribute('data-moving', 'false');
  const card = page.getByTestId('wall-p:moreau');
  // Панель заключения слева (PN-A) закрывает левый край доски — доску двигают, как игрок.
  await bringIntoView(page, 'p:moreau');
  const from = await card.boundingBox();
  const to = await page.getByTestId('verdict-people').boundingBox();
  if (!from || !to) throw new Error('нет карточки или формы');
  // Взяться за видимую часть карточки (RV-80): форма может закрыть её край — ищем открытое место;
  // карточка закрыта целиком — тест падает, а не пропускается.
  const grip = await page.evaluate(
    ({ x, y, w, h }) => {
      // Сначала — верх карточки по центру (как раньше), затем другие точки.
      for (const dy of [12, h * 0.5, h - 12])
        for (const fx of [0.5, 0.2, 0.8]) {
          const px = x + w * fx;
          const py = y + dy;
          if (document.elementFromPoint(px, py)?.closest('[data-testid="wall-p:moreau"]'))
            return { x: px, y: py };
        }
      return null;
    },
    { x: from.x, y: from.y, w: from.width, h: from.height },
  );
  expect(grip, 'карточку Моро целиком закрыла форма').not.toBeNull();
  if (!grip) return;
  await page.mouse.move(grip.x, grip.y);
  await page.mouse.down();
  await page.mouse.move(to.x + 40, to.y + 10, { steps: 12 });
  await page.mouse.up();
  await expect(page.getByTestId('verdict-person-p:moreau')).toHaveAttribute('aria-pressed', 'true');
});

test('конец игры: эпилог → «Завершить дело» → титры → главное меню', async ({ page }) => {
  await openForm(page);
  await fillVerdict(page);
  await page.getByTestId('verdict-send').click();
  await page.getByTestId('verdict-result-next').click();
  await page.getByTestId('epilogue-envelope').click();
  await expect(page.getByTestId('viewer')).toContainText('Голосовое сообщение');
  await expect(page.getByTestId('viewer')).toContainText('The Signal');
  // Закрыть эпилог нельзя (автор 17.11): ни Esc, ни ✕, ни щелчок мимо — только «Завершить дело».
  await page.keyboard.press('Escape');
  await page.mouse.click(20, 400);
  await expect(page.getByTestId('viewer')).toBeVisible();
  await expect(page.getByTestId('viewer-tools')).toBeHidden();
  // Кнопка — прямо под статьёй.
  const paper = must(await page.getByTestId('viewer-paper').boundingBox(), 'paper');
  const btn = must(await page.getByTestId('finish-case').boundingBox(), 'btn');
  expect(btn.y - (paper.y + paper.height)).toBeGreaterThanOrEqual(0);
  expect(btn.y - (paper.y + paper.height)).toBeLessThan(60);
  await page.getByTestId('finish-case').click();
  await expect(page.getByTestId('credits')).toContainText('Дело № 09-1128 закрыто');
  await page.getByTestId('credits-menu').click();
  await expect(page.getByTestId('main-menu')).toBeVisible();
  await expect(page.getByTestId('menu-continue')).toHaveText('Вернуться к делу');
});

test('PN-A, RV-41, RV-42: панель заключения не закрывает кнопки игры; «‹» — и лоток свободен; на вопросе о человеке «Приложить» нет', async ({
  page,
}) => {
  await openForm(page);
  const under = (id: string) =>
    page.evaluate((tid) => {
      const el = document.querySelector(`[data-testid="${tid}"]`);
      if (!el) return 'нет';
      const r = el.getBoundingClientRect();
      const top = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      return top?.closest('.verdict-panel')
        ? 'панель'
        : top?.closest(`[data-testid="${tid}"]`)
          ? 'сама'
          : 'другое';
    }, id);
  // Тёмная панель слева между строками кнопок (PN-A): кнопки игры под мышью — сами кнопки.
  for (const id of ['menu-tab', 'search-tab', 'notebook-tab', 'nav-up'])
    expect(await under(id), id).toBe('сама');
  // Панель заключения — в единицах кадра: форма осталась прежнего размера (T-60).
  const { vp, u0: u } = units(page);
  const panel = must(await folder(page).boundingBox(), 'панель');
  expect(Math.abs(panel.x - 16 * u)).toBeLessThan(2);
  expect(Math.abs(panel.width - 364 * u)).toBeLessThan(2);
  expect(panel.y).toBeGreaterThanOrEqual(60 * u);
  expect(panel.y + panel.height).toBeLessThanOrEqual(vp.height - 60 * u);
  // «Далее» — белой заливкой.
  expect(
    await page.getByTestId('verdict-next').evaluate((b) => getComputedStyle(b).backgroundColor),
  ).toBe('rgb(236, 234, 228)');
  // Лоток «Входящие» стоит слева, под панелью (его место задаёт кадр комнаты, T-34): «‹» сворачивает
  // панель в карточку — лоток под мышью снова лоток (RV-41, PN-A).
  await page.getByTestId('verdict-corner').click();
  await expect(folder(page)).toBeHidden();
  expect(await under('inbox-tray')).not.toBe('панель');
  await page.getByTestId('verdict-corner').click();
  await expect(folder(page)).toBeVisible();
  // Вопрос 1 — о человеке: открыли лист — кнопки «Приложить этот документ» нет.
  const paper = must(
    await page.evaluate(() =>
      (
        window as unknown as { __desk: { grab(id: string): { x: number; y: number } | null } }
      ).__desk.grab('15'),
    ),
    'газета 15',
  );
  await page.getByTestId('verdict-corner').click();
  await page.mouse.click(paper.x, paper.y);
  await expect(page.getByTestId('viewer')).toBeVisible();
  await expect(page.getByTestId('viewer-whole-to-folder')).toHaveCount(0);
});
