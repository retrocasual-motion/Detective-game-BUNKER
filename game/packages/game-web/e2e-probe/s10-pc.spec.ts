import type { Page } from '@playwright/test';
import { deskSettled, expect, test } from '../e2e/fixtures.ts';
import { shot } from './shot.ts';

/**
 * Этап 10 (VISUAL_RUN): экран компьютера следователя (`PC_SCREEN_TASK.md`). Виды для сверки с
 * образцами `design_ui/pc/`: `S10_LK-A` (стол), `S12_PL` (проигрыватель), `S12_VW-tiles/table`
 * (папка), `S12_ML-A` (почта), `S17_BR-B` (браузер), `S19_SV-C3`, `S19_SV-D3`, `S20_F2…F4` (сервер),
 * `S6_SC-B` (слой экрана).
 */
const STAGE = '10';

async function grant(page: Page, lines: string[]) {
  for (const line of lines) {
    const r = await page.request.post('/api/dev/action-line', { data: { line } });
    expect(r.ok(), line).toBe(true);
  }
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
}
const DISC = ['ОСМОТР | 52__конверт_прил_7_сервер.md | вставить диск в дисковод'];

async function pcUp(page: Page) {
  await deskSettled(page);
  await page.getByTestId('computer-monitor').click();
  await expect(page.getByTestId('pc-desktop')).toBeVisible();
  await page.waitForTimeout(700);
}
const icon = (page: Page, name: string) => page.getByTestId(`lap-icon-${name}`);
test('первый экран, папка, проигрыватель', async ({ page }, info) => {
  await pcUp(page);
  await shot(page, info, STAGE, 'first');
  // Закрыть ролик — чистый стол.
  await page.locator('.lap-win .lap-x').first().click();
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'desk');
  await icon(page, 'Материалы программы').dblclick();
  await page.waitForTimeout(400);
  await shot(page, info, STAGE, 'folder_tiles');
  await page.getByTestId('pc-view-table').click();
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'folder_table');
  await page.getByTestId('pc-view-tiles').click();
  await page.locator('.pc-tile').nth(1).dblclick();
  await page.waitForTimeout(2500);
  await shot(page, info, STAGE, 'player');
});

test('почта и браузер', async ({ page }, info) => {
  await pcUp(page);
  await page.locator('.lap-win .lap-x').first().click();
  await icon(page, 'Почта').dblclick();
  await page.waitForTimeout(500);
  await shot(page, info, STAGE, 'mail');
  await page.locator('.pc-mail-list tbody tr').first().click();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'mail_letter');
  await page.locator('.pc-mail-att button').first().dblclick();
  await page.waitForTimeout(1500);
  await shot(page, info, STAGE, 'mail_audio');
  await page.locator('.lap-win .lap-x').last().click();
  await page.locator('.lap-win .lap-x').last().click();
  await icon(page, 'Браузер').dblclick();
  await page.waitForTimeout(600);
  await shot(page, info, STAGE, 'browser');
});

test('сервер: журнал, отметка, лента, F2–F4', async ({ page }, info) => {
  await grant(page, DISC);
  await pcUp(page);
  await page.locator('.lap-win .lap-x').first().click();
  await icon(page, 'Сервер объекта VL-31').dblclick();
  await expect(page.getByTestId('srv')).toBeVisible();
  await page.waitForTimeout(500);
  await shot(page, info, STAGE, 'srv_log');
  await page.locator('.srv-val').filter({ hasText: /^05$/ }).first().click();
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'srv_mark');
  await page.keyboard.press('F5');
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'srv_only');
  await page.keyboard.press('F5');
  await page.keyboard.press('F6');
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'srv_tape');
  for (const k of ['F2', 'F3', 'F4']) {
    await page.keyboard.press(k);
    await page.waitForTimeout(300);
    await shot(page, info, STAGE, `srv_${k}`);
  }
});

test.describe('первый экран дела', () => {
  test.use({ firstEvening: true });
  test('вечер: лампа погашена, на мониторе — фильм на паузе; «▶» через 15 с', async ({
    page,
  }, info) => {
    await deskSettled(page);
    await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off');
    await page.waitForTimeout(1500);
    await shot(page, info, STAGE, 'room_first');
    const box = await page.getByTestId('computer-monitor').boundingBox();
    if (!box) throw new Error('нет монитора');
    const clip = { x: box.x - 30, y: box.y - 30, width: box.width + 60, height: box.height + 60 };
    await shot(page, info, STAGE, 'room_first_monitor', clip);
    await expect(page.getByTestId('pcm-play')).toBeVisible({ timeout: 20_000 });
    await page.waitForTimeout(1500);
    await shot(page, info, STAGE, 'room_first_monitor_idle', clip);
    await page.getByTestId('computer-monitor').click();
    await expect(page.getByTestId('pc-desktop')).toBeVisible();
    await page.waitForTimeout(2500);
    await shot(page, info, STAGE, 'first_film_runs');
  });
});

test('монитор в комнате при свете лампы: открытые окна на своих местах', async ({ page }, info) => {
  await pcUp(page);
  await page.locator('.lap-win .lap-x').first().click();
  await icon(page, 'Почта').dblclick();
  await page.waitForTimeout(300);
  await page.keyboard.press('Escape');
  await deskSettled(page);
  await page.waitForTimeout(800);
  await shot(page, info, STAGE, 'room_lamp_on');
  const box = await page.getByTestId('computer-monitor').boundingBox();
  if (!box) throw new Error('нет монитора');
  await shot(page, info, STAGE, 'room_lamp_on_monitor', {
    x: box.x - 30,
    y: box.y - 30,
    width: box.width + 60,
    height: box.height + 60,
  });
});

test('движение: «▶» проступает на стоящем кадре; окно открывается', async ({ page }, info) => {
  test.setTimeout(120_000);
  await pcUp(page);
  // Фильм на паузе.
  if ((await page.getByTestId('os-state').textContent()) !== 'Пауза')
    await page.getByTestId('os-play').click();
  await expect(page.getByTestId('os-state')).toHaveText('Пауза');
  const box = await page.getByTestId('pc-video-screen').boundingBox();
  if (!box) throw new Error('нет кадра');
  const clip = {
    x: box.x + box.width / 2 - 160,
    y: box.y + box.height / 2 - 110,
    width: 320,
    height: 220,
  };
  await page.mouse.move(40, 400);
  await page.waitForTimeout(14_600);
  for (let k = 0; k < 14; k++) {
    await shot(page, info, STAGE, `idle_play_${String(k).padStart(2, '0')}`, clip);
    await page.waitForTimeout(110);
  }
  await expect(page.getByTestId('pc-video-idle')).toBeVisible();
  // Двинули мышь — «▶» уходит.
  await page.mouse.move(60, 420);
  await expect(page.getByTestId('pc-video-idle')).toHaveCount(0);
});

test('охота: окна — свернуть, развернуть, размер, меню у края, выделение в письме', async ({
  page,
}, info) => {
  await pcUp(page);
  const film = page.locator('[data-testid^="lap-win-VL31_intro.mov"]');
  // Развернуть проигрыватель — во весь экран между полосой и панелью задач.
  await film.locator('.lap-title button').nth(1).click();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'hunt_video_max');
  await film.locator('.lap-title button').nth(1).click();
  // Свернуть и вернуть с панели задач.
  await film.locator('.lap-title button').first().click();
  await expect(film).toBeHidden();
  await page.getByTestId('pc-task-video').click();
  await expect(film).toBeVisible();
  // Маленькое окно проигрывателя: кнопки не налезают.
  const g = await film.getByTestId('lap-resize-se').boundingBox();
  if (!g) throw new Error('нет угла');
  await page.mouse.move(g.x + 5, g.y + 5);
  await page.mouse.down();
  await page.mouse.move(g.x - 900, g.y - 600, { steps: 6 });
  await page.mouse.up();
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'hunt_video_small');
  await film.locator('.lap-x').click();
  // Папка: меню правого щелчка у нижнего правого файла.
  await icon(page, 'Материалы программы').dblclick();
  await page.getByTestId('pc-file-14#8').click({ button: 'right' });
  await page.waitForTimeout(150);
  await shot(page, info, STAGE, 'hunt_menu');
  await page.getByTestId('pc-menu-props').click();
  await page.waitForTimeout(600);
  await shot(page, info, STAGE, 'hunt_props');
  await page.getByTestId('pc-props-ok').click();
  // Пуск.
  await page.getByTestId('pc-startbtn').click();
  await page.waitForTimeout(150);
  await shot(page, info, STAGE, 'hunt_start');
  await page.keyboard.press('Escape');
});
