import {
  expect,
  expectErrors,
  must,
  STRIP,
  sheet,
  takeDevice,
  test,
  toWall,
} from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/** Этап 2, блок A: основа H1 — сверка с `design_ui/ui/ui_H1_desk.png`, `button_BK-B2_*.png`. */
test('A: стол и стена — кнопки H1, наведение на вещь', async ({ page }, info) => {
  await page.waitForTimeout(800);
  await shot(page, info, '02', 'A_desk');
  const spot = page.getByTestId('computer-monitor');
  await spot.hover();
  await page.waitForTimeout(300);
  await shot(page, info, '02', 'A_desk_hover_monitor');
  const dev = page.locator('.desk-spot').nth(2);
  await dev.hover();
  await page.waitForTimeout(300);
  await shot(page, info, '02', 'A_desk_hover_thing');
  await page.getByTestId('search-tab').hover();
  await page.waitForTimeout(200);
  await shot(page, info, '02', 'A_desk_hover_search');
  await toWall(page);
  await page.waitForTimeout(600);
  await shot(page, info, '02', 'A_wall');
  await expect(page.getByTestId('nav-down')).toBeVisible();
});

test('C: вещь в руках — путь, подсказки, размытая сцена', async ({ page }, info) => {
  await takeDevice(page, '47');
  await expect(page.getByTestId('held')).toBeVisible();
  await page.waitForTimeout(900);
  await shot(page, info, '02', 'C_held47');
});

test('E: лист — целиком, чтение, прокрутка, снова целиком', async ({ page }, info) => {
  await toWall(page);
  await sheet(page, '22').click({ position: STRIP.position });
  await expect(page.getByTestId('viewer')).toBeVisible();
  await page.waitForTimeout(700);
  await shot(page, info, '02', 'E_whole');
  const paper = must(await page.getByTestId('viewer-paper').boundingBox(), 'лист');
  await page.mouse.click(paper.x + paper.width / 2, paper.y + paper.height * 0.4);
  await page.waitForTimeout(600);
  await shot(page, info, '02', 'E_read');
  for (let i = 0; i < 3; i++) await page.mouse.wheel(0, 120);
  await page.waitForTimeout(300);
  await shot(page, info, '02', 'E_read_scrolled');
  await page.mouse.click(paper.x + paper.width / 2, 400);
  await page.waitForTimeout(300);
  await shot(page, info, '02', 'E_read_selected');
  await page.mouse.click(paper.x + paper.width / 2, 400, { button: 'right' });
  await page.waitForTimeout(600);
  await shot(page, info, '02', 'E_whole_again');
});

test('D: панель заключения PN-A, карточка CP-A, вкладка WR-A', async ({ page }, info) => {
  await page.getByTestId('solve-case').click();
  await page.waitForTimeout(300);
  await shot(page, info, '02', 'D_warning');
  await page.getByTestId('solve-back').click();
  await toWall(page);
  await sheet(page, '22').click({ position: STRIP.position });
  await expect(page.getByTestId('viewer')).toBeVisible();
  await page.getByTestId('solve-case').click();
  await page.getByTestId('solve-continue').click();
  await expect(page.getByTestId('verdict-folder')).toBeVisible();
  await page.waitForTimeout(600);
  await shot(page, info, '02', 'D_panel_q1_with_sheet');
  await page.getByTestId('verdict-person-p:moreau').click();
  await page.getByTestId('verdict-next').click();
  await page.waitForTimeout(400);
  await shot(page, info, '02', 'D_panel_q2_with_sheet');
  await page.getByTestId('notebook-tab').click();
  await page.waitForTimeout(700);
  await shot(page, info, '02', 'D_card_CP-A');
  const paper = must(await page.getByTestId('viewer-paper').boundingBox(), 'лист');
  await page.mouse.click(paper.x + paper.width / 2, paper.y + paper.height * 0.4);
  await page.waitForTimeout(700);
  await shot(page, info, '02', 'D_tab_WR-A');
});

test('D2: панель заключения над столом — вопрос о человеке и о материале; свернуть — карточка', async ({
  page,
}, info) => {
  await page.getByTestId('solve-case').click();
  await page.getByTestId('solve-continue').click();
  await expect(page.getByTestId('verdict-folder')).toBeVisible();
  await page.waitForTimeout(600);
  await shot(page, info, '02', 'D_panel_q1');
  await page.getByTestId('verdict-person-p:moreau').click();
  await page.getByTestId('verdict-next').click();
  await page.waitForTimeout(400);
  await shot(page, info, '02', 'D_panel_q2');
  // Движение: панель сворачивается «‹» — серия кадров.
  await page.getByTestId('verdict-corner').click();
  await burst(page, info, '02', 'D_fold_motion', 12, 30);
  await page.waitForTimeout(400);
  await shot(page, info, '02', 'D_card_desk');
});

test('B: состояния — «Сохранено», «Не сохранено — нет связи», подпись нити', async ({
  page,
}, info) => {
  expectErrors();
  await toWall(page);
  const drag = async (id: string, to: { x: number; y: number }) => {
    const b = must(await sheet(page, id).boundingBox(), id);
    await page.mouse.move(b.x + STRIP.position.x, b.y + STRIP.position.y);
    await page.mouse.down();
    await page.mouse.move(to.x, to.y, { steps: 8 });
    await page.mouse.up();
  };
  const vp = must(page.viewportSize(), 'окно');
  await drag('02', { x: vp.width * 0.25, y: vp.height * 0.78 });
  await expect(page.getByTestId('save-ok')).toBeVisible();
  await shot(page, info, '02', 'B_saved');
  await page.route('**/api/state', (route) =>
    route.request().method() === 'PUT' ? route.fulfill({ status: 500 }) : route.continue(),
  );
  await drag('05', { x: vp.width * 0.66, y: vp.height * 0.78 });
  await expect(page.getByTestId('save-error')).toBeVisible();
  await page.getByTestId('save-retry').hover();
  await page.waitForTimeout(200);
  await shot(page, info, '02', 'B_not_saved');
  await page.unroute('**/api/state');
  await page.getByTestId('save-retry').click();
  await expect(page.getByTestId('save-error')).toBeHidden();
});

test('C2: ноутбук в работе — путь и кнопки H1 вокруг экрана', async ({ page }, info) => {
  await takeDevice(page, '47');
  await expect(page.getByTestId('held')).toBeVisible();
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('laptop-view')).toBeVisible();
  await page.waitForTimeout(900);
  await shot(page, info, '02', 'C_laptop_view');
});

test.describe('новое дело: папки опечатаны', () => {
  test.use({ sealed: true });
  test('E2: серия ND-A и «▼ На стол»; ход «целиком → чтение» и «на стол» кадрами', async ({
    page,
  }, info) => {
    const box = must(await page.getByTestId('container-protocols').boundingBox(), 'папка');
    await page.mouse.click(box.x + box.width / 2, box.y + box.height * 0.15);
    await expect(page.getByTestId('held')).toBeVisible();
    await page.getByTestId('envelope-open').dispatchEvent('click');
    await expect(page.getByTestId('desk-run')).toBeVisible();
    await page.waitForTimeout(900);
    await shot(page, info, '02', 'E_series_whole');
    const paper = must(await page.getByTestId('viewer-paper').boundingBox(), 'лист');
    await page.mouse.move(paper.x + paper.width / 2, paper.y + paper.height * 0.55);
    await page.mouse.down();
    await page.mouse.up();
    // Движение: лист едет к ширине чтения — серия кадров.
    await burst(page, info, '02', 'E_glide_motion', 12, 25);
    await page.waitForTimeout(400);
    await shot(page, info, '02', 'E_series_read');
    // Крупный план нажатием колеса — ход кадрами.
    await page.mouse.click(paper.x + paper.width / 2, 380, { button: 'middle' });
    await burst(page, info, '02', 'E_closer_motion', 12, 25);
    await page.waitForTimeout(300);
    await shot(page, info, '02', 'E_closer');
    await page.mouse.click(paper.x + paper.width / 2, 380, { button: 'right' });
    await page.waitForTimeout(500);
    await page.getByTestId('desk-keep').hover();
    await page.waitForTimeout(200);
    await shot(page, info, '02', 'E_put_hover');
    // «▼ На стол»: лист уходит вниз, следующий приходит справа.
    await page.getByTestId('desk-keep').click();
    await burst(page, info, '02', 'E_put_motion', 16, 25);
    await page.waitForTimeout(400);
    await shot(page, info, '02', 'E_put_next');
  });
});

test.describe('уменьшить движение', () => {
  test.use({ reducedMotion: 'reduce' });
  test('E3: «целиком → чтение» без хода; панель заключения без выезда', async ({ page }, info) => {
    await toWall(page);
    await sheet(page, '22').click({ position: STRIP.position });
    await expect(page.getByTestId('viewer')).toBeVisible();
    await page.waitForTimeout(500);
    const paper = must(await page.getByTestId('viewer-paper').boundingBox(), 'лист');
    await page.mouse.move(paper.x + paper.width / 2, paper.y + paper.height * 0.55);
    await page.mouse.down();
    await page.mouse.up();
    await burst(page, info, '02', 'E_glide_reduced', 12, 25);
    await page.keyboard.press('Escape');
    await page.getByTestId('solve-case').click();
    await page.getByTestId('solve-continue').click();
    await expect(page.getByTestId('verdict-folder')).toBeVisible();
    await page.getByTestId('verdict-corner').click();
    await burst(page, info, '02', 'D_fold_reduced', 12, 30);
  });
});
