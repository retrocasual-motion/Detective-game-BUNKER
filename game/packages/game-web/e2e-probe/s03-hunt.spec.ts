import { expect, test } from '../e2e/fixtures.ts';
import { shot } from './shot.ts';

/**
 * Этап 3, охота на баги (VISUAL_RUN, раздел 3, п. 7): робот идёт через комнату «неудобно» — частые
 * нажатия, смена лампы и окна посреди перехода, доска в углах. Ошибки страницы и console.error роняют
 * тест (фикстура RV-75); в конце — комната на месте и отвечает.
 */
const scene = (page: import('@playwright/test').Page) => page.getByTestId('scene');
const rest = async (page: import('@playwright/test').Page, spot: string) => {
  await expect(scene(page)).toHaveAttribute('data-spot', spot, { timeout: 15_000 });
  await expect(scene(page)).toHaveAttribute('data-moving', 'false', { timeout: 15_000 });
};

test('охота: частые нажатия, лампа и окно посреди перехода, углы доски', async ({ page }, info) => {
  const vp = page.viewportSize() ?? { width: 1366, height: 768 };
  // 1. Сразу после входа — стрелки подряд, пока пути ещё грузятся.
  for (const k of ['ArrowUp', 'ArrowDown', 'ArrowUp', 'ArrowDown', 'ArrowUp'])
    await page.keyboard.press(k);
  await rest(page, 'wall');
  await shot(page, info, '3', 'hunt_1_wall');
  // 2. Лампа посреди перехода к столу и обратно.
  await page.keyboard.press('ArrowDown');
  await page.waitForTimeout(150);
  await page.getByTestId('lamp-chain').dispatchEvent('click');
  await rest(page, 'desk');
  await expect(scene(page)).toHaveAttribute('data-lamp', 'off');
  await shot(page, info, '3', 'hunt_2_desk_off');
  // 3. Телефон — и тут же стена, стол, телефон.
  await page.getByTestId('desk-phone').click();
  await page.waitForTimeout(200);
  await page.keyboard.press('Escape');
  await page.keyboard.press('ArrowUp');
  await rest(page, 'wall');
  await page.keyboard.press('ArrowDown');
  await page.getByTestId('desk-phone').click({ timeout: 10_000 });
  await rest(page, 'phone');
  await shot(page, info, '3', 'hunt_3_phone_off');
  // 4. Окно меняется у телефона и посреди перехода.
  await page.setViewportSize({ width: 1024, height: 768 });
  await page.waitForTimeout(700);
  await shot(page, info, '3', 'hunt_4_phone_1024');
  await page.getByTestId('nav-phone-back').click();
  await page.waitForTimeout(250);
  await page.setViewportSize({ width: 1600, height: 700 });
  await rest(page, 'desk');
  await page.waitForTimeout(700);
  await shot(page, info, '3', 'hunt_4_desk_1600x700');
  await page.setViewportSize(vp);
  await page.waitForTimeout(700);
  // 5. Доска: приблизить, увести во все углы, отдалить.
  await page.getByTestId('lamp-chain').click();
  await page.keyboard.press('ArrowUp');
  await rest(page, 'wall');
  await page.mouse.move(vp.width / 2, vp.height / 2);
  await page.mouse.wheel(0, -2500);
  await page.waitForTimeout(500);
  for (const [fx, fy, tx, ty] of [
    [0.2, 0.2, 0.9, 0.9],
    [0.8, 0.2, 0.1, 0.9],
    [0.5, 0.8, 0.5, 0.1],
  ] as const) {
    for (let i = 0; i < 4; i++) {
      await page.mouse.move(vp.width * fx, vp.height * fy);
      await page.mouse.down();
      await page.mouse.move(vp.width * tx, vp.height * ty, { steps: 5 });
      await page.mouse.up();
    }
    await page.waitForTimeout(300);
    await shot(page, info, '3', `hunt_5_corner_${fx}_${fy}`);
  }
  await page.mouse.wheel(0, 5000);
  await page.waitForTimeout(600);
  await shot(page, info, '3', 'hunt_5_far');
  // 6. Компьютер со стола и обратно; комната отвечает.
  await page.keyboard.press('ArrowDown');
  await rest(page, 'desk');
  await page.getByTestId('computer-monitor').click();
  await expect(page.getByTestId('computer')).toBeVisible({ timeout: 10_000 });
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('computer')).toBeHidden();
  await rest(page, 'desk');
  await shot(page, info, '3', 'hunt_6_desk');
  await expect(scene(page)).toHaveAttribute('data-frames', 'on');
});
