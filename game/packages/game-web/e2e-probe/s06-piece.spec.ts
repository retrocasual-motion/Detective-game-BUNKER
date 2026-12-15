import type { Page, TestInfo } from '@playwright/test';
import { expect, must, STRIP, sheet, test, toWall } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 6 (VISUAL_RUN): обгоревший лист из пакета 42 — вещь в руках (R2-A, ART-83). Виды для сверки с
 * лёгкой страницей демо (лист `s42` в руках): лицо, поворот, оборот, вплотную — лампа горит и погашена.
 */
const STAGE = '06';

async function turn(page: Page, dx: number, dy = 0) {
  const v = must(page.viewportSize());
  const x0 = v.width * 0.5 - 300;
  const y0 = v.height * 0.5 + 230;
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  await page.mouse.move(x0 + dx, y0 + dy, { steps: 8 });
  await page.mouse.up();
  await page.waitForTimeout(900);
}

async function pieceUp(page: Page) {
  await toWall(page);
  await sheet(page, '42').click(STRIP);
  await page.getByTestId('bag-open').click();
  await page.getByTestId('sheet-piece').click();
  await expect(page.getByTestId('sheet-piece-gone')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(sheet(page, 'S:42/1')).toHaveAttribute('data-found', 'true');
  await sheet(page, 'S:42/1').locator('.card').click();
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /^Половина листа/);
  await expect(page.locator('.held canvas')).toHaveAttribute('data-piece', /picture|code/, {
    timeout: 30_000,
  });
  await page.waitForTimeout(1500);
}

async function views(page: Page, info: TestInfo, tag: string) {
  const v = must(page.viewportSize());
  console.log('лист:', await page.locator('.held canvas').getAttribute('data-piece'));
  await shot(page, info, STAGE, `piece_front${tag}`);
  await turn(page, 110, 40);
  await shot(page, info, STAGE, `piece_turned${tag}`);
  await turn(page, -110, -40);
  await turn(page, 349);
  await shot(page, info, STAGE, `piece_back${tag}`);
  await turn(page, -349);
  await page.mouse.move(v.width / 2, v.height / 2);
  for (let k = 0; k < 20; k++) await page.mouse.wheel(0, -120);
  await page.waitForTimeout(1000);
  await shot(page, info, STAGE, `piece_zoom${tag}`);
  for (let k = 0; k < 20; k++) await page.mouse.wheel(0, 120);
  await page.waitForTimeout(800);
}

test('обгоревший лист 42 в руках: лампа горит; щелчок — текст, закрыли — снова в руках', async ({
  page,
}, info) => {
  test.setTimeout(300_000);
  const out: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'warning' || m.type() === 'error') out.push(`${m.type()}: ${m.text()}`);
  });
  await pieceUp(page);
  await views(page, info, '');
  // Поворот по кадрам: край листа не мигает, оборот не просвечивает.
  const v = must(page.viewportSize());
  await page.mouse.move(v.width * 0.5 - 300, v.height * 0.5 + 230);
  await page.mouse.down();
  for (let k = 0; k < 14; k++) {
    await page.mouse.move(v.width * 0.5 - 300 + (k + 1) * 25, v.height * 0.5 + 230);
    await burst(page, info, STAGE, `piece_spin${String(k).padStart(2, '0')}`, 1, 0);
  }
  await page.mouse.up();
  // Правая кнопка — «как было»: лист снова лицом (у оборота кнопки чтения нет).
  await page.mouse.click(v.width * 0.5 - 300, v.height * 0.5 + 230, { button: 'right' });
  await page.waitForTimeout(1200);
  await page.getByTestId('piece-open').click();
  await expect(page.getByTestId('viewer')).toBeVisible();
  await page.waitForTimeout(800);
  await shot(page, info, STAGE, 'piece_text');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toBeVisible();
  console.log(`консоль:\n${[...new Set(out)].join('\n')}`);
});

test('обгоревший лист 42 в руках: лампа погашена', async ({ page }, info) => {
  test.setTimeout(300_000);
  await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
  await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off', { timeout: 60_000 });
  await pieceUp(page);
  await views(page, info, '_off');
});
