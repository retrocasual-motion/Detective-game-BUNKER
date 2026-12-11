import { expect, test } from '../e2e/fixtures.ts';
import { shot } from './shot.ts';

/**
 * Этап 3 (VISUAL_RUN): комната готовыми кадрами — стол, доска, телефон; лампа; пути камеры сериями.
 * Сверка глазами с лёгкой страницей демо (`design/props-web/desk-demo/lite.html`).
 */
const framesOn = async (page: import('@playwright/test').Page) => {
  await expect(page.getByTestId('scene')).not.toHaveAttribute('data-frames', 'wait', {
    timeout: 20_000,
  });
};
const settled = async (page: import('@playwright/test').Page, view: string) => {
  await expect(page.getByTestId('scene')).toHaveAttribute('data-spot', view, { timeout: 15_000 });
  await expect(page.getByTestId('scene')).toHaveAttribute('data-moving', 'false');
};

test('комната: стол, доска, телефон, лампа', async ({ page }, info) => {
  await framesOn(page);
  console.log('frames:', await page.getByTestId('scene').getAttribute('data-frames'));
  await page.waitForTimeout(2500);
  await shot(page, info, '3', 'desk_on');
  await page.getByTestId('nav-up').click();
  await settled(page, 'wall');
  await page.waitForTimeout(300);
  await shot(page, info, '3', 'wall_on');
  await page.getByTestId('nav-down').click();
  await settled(page, 'desk');
  await page.getByTestId('desk-phone').click();
  await settled(page, 'phone');
  await page.waitForTimeout(300);
  await shot(page, info, '3', 'phone_on');
  await page.getByTestId('nav-phone-back').click();
  await settled(page, 'desk');
  await page.getByTestId('lamp-chain').click();
  await page.waitForTimeout(1500);
  await shot(page, info, '3', 'desk_off');
  // Лампа погашена: телефон и доска; у доски — вблизи (фактура пробки, свет карточек).
  await page.getByTestId('desk-phone').click();
  await settled(page, 'phone');
  await page.waitForTimeout(600);
  await shot(page, info, '3', 'phone_off');
  await page.getByTestId('nav-phone-back').click();
  await settled(page, 'desk');
  await page.getByTestId('nav-up').click();
  await settled(page, 'wall');
  await page.waitForTimeout(600);
  await shot(page, info, '3', 'wall_off');
  const vp = page.viewportSize() ?? { width: 1366, height: 768 };
  await page.mouse.move(vp.width * 0.35, vp.height * 0.45);
  await page.mouse.wheel(0, -1500);
  await page.waitForTimeout(900);
  await shot(page, info, '3', 'wall_near_off');
  await page.keyboard.press('ArrowDown');
  await settled(page, 'desk');
  await page.getByTestId('lamp-chain').click();
  await page.waitForTimeout(1200);
  await page.getByTestId('nav-up').click();
  await settled(page, 'wall');
  await page.mouse.move(vp.width * 0.35, vp.height * 0.45);
  await page.mouse.wheel(0, -1500);
  await page.waitForTimeout(900);
  await shot(page, info, '3', 'wall_near_on');
  // Край стены: доску увели в угол — чёрного за плитой нет.
  await page.mouse.wheel(0, 3000);
  await page.waitForTimeout(500);
  await page.mouse.wheel(0, -500);
  await page.waitForTimeout(500);
  await page.mouse.move(vp.width * 0.8, vp.height * 0.8);
  await page.mouse.down();
  await page.mouse.move(vp.width * 0.1, vp.height * 0.15, { steps: 8 });
  await page.mouse.up();
  await page.waitForTimeout(500);
  await shot(page, info, '3', 'wall_corner_on');
});

test.describe('новое дело', () => {
  test.use({ sealed: true });
  test('стол в начале дела: опись, стартовая стопка, папки стопкой', async ({ page }, info) => {
    await framesOn(page);
    await page.waitForTimeout(2500);
    await shot(page, info, '3', 'start_desk_on');
    // Низ цепочки в начале дела закрыт коробом «Изъятое» — берут за видимый верх.
    await page.getByTestId('lamp-chain').click({ position: { x: 14, y: 6 } });
    await page.waitForTimeout(1500);
    await shot(page, info, '3', 'start_desk_off');
  });
});

/** Серия кадров перехода: переход останавливается на долях пути (крючок `__roomHold`) и снимается. */
async function path(
  page: import('@playwright/test').Page,
  info: import('@playwright/test').TestInfo,
  name: string,
  go: () => Promise<void>,
  count = 13,
) {
  await page.evaluate(() =>
    (window as unknown as { __roomHold(t: number | null): void }).__roomHold(0),
  );
  await go();
  for (let k = 0; k < count; k++) {
    const t = k / (count - 1);
    await page.evaluate(
      (v) => (window as unknown as { __roomHold(t: number | null): void }).__roomHold(v),
      t,
    );
    await page.waitForTimeout(120);
    await shot(page, info, '3', `${name}_${String(k).padStart(2, '0')}`);
  }
  await page.evaluate(() =>
    (window as unknown as { __roomHold(t: number | null): void }).__roomHold(null),
  );
}

test('пути камеры: к доске и к телефону — серии кадров', async ({ page }, info) => {
  await framesOn(page);
  await page.waitForTimeout(4000);
  await path(page, info, 'to_wall', () => page.getByTestId('nav-up').click());
  await settled(page, 'wall');
  await path(page, info, 'to_desk', () => page.getByTestId('nav-down').click());
  await settled(page, 'desk');
  await path(page, info, 'to_phone', () => page.getByTestId('desk-phone').click());
  await settled(page, 'phone');
  await path(page, info, 'from_phone', () => page.getByTestId('nav-phone-back').click());
  await settled(page, 'desk');
});
