import type { Page, TestInfo } from '@playwright/test';
import { expect, leavePc, must, siteInPc as site, test } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 5 (VISUAL_RUN): проигрыватель микрокассет L462 — модель в руках. Виды для сверки с кадрами
 * вещи (`bunker-media/probes/3d/462_recorder_web/send3…5`): перед, спинка, грань с клавишами,
 * вплотную, дата, предел приближения; движение — пуск, перемотка удержанием, красная клавиша;
 * лампа комнаты горит и погашена.
 */
test.use({ sealed: true });

const STAGE = '05/recorder';

async function recorderUp(page: Page, lampOff = false) {
  const fr = await site(page, 'aspen-bank.com');
  for (const [k, v] of Object.entries({ box: '845', surname: 'Коул', date: '13.10.2009' }))
    await fr.getByTestId(`site-fr-death-${k}`).fill(v);
  await fr.getByTestId('site-fr-death-submit').click();
  await expect(fr.getByTestId('site-fr-death-msg')).toContainText('Сообщение принято');
  await leavePc(page);
  await page.getByTestId('container-bank').click();
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /ячейка № 845/);
  await page.getByTestId('envelope-open').dispatchEvent('click');
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /» · вскрыт/);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toBeHidden();
  if (lampOff) {
    // В новом деле короб «Изъятое» стоит перед лампой и закрывает низ цепочки — берём её за верх.
    await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
    await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off');
    await page.waitForTimeout(1500);
  }
  await page.getByTestId('device-L462').click();
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /микрокассет/);
  // Карты вещи — крупные: ждём, пока встанут (без медиа — вид кодом).
  await expect(page.locator('.held canvas')).toHaveAttribute('data-prop', /:(full|code)$/, {
    timeout: 60_000,
  });
  await page.waitForTimeout(1500);
}

/** Повернуть вещь: тянуть левой кнопкой мимо клавиш (по пустому месту у края кадра). */
async function turn(page: Page, dx: number, dy = 0) {
  const v = must(page.viewportSize());
  const x0 = v.width * 0.5 - 260;
  const y0 = v.height * 0.5 + 200;
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  await page.mouse.move(x0 + dx, y0 + dy, { steps: 8 });
  await page.mouse.up();
  await page.waitForTimeout(900);
}

const spotAt = async (page: Page, id: string) => {
  const b = must(await page.getByTestId(id).boundingBox(), id);
  return { x: b.x + b.width / 2, y: b.y + b.height / 2 };
};

function logs(page: Page) {
  const out: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'warning' || m.type() === 'error') out.push(`${m.type()}: ${m.text()}`);
  });
  return out;
}

async function views(page: Page, info: TestInfo, tag: string) {
  await shot(page, info, STAGE, `hands_front${tag}`);
  await turn(page, 349);
  await shot(page, info, STAGE, `hands_back${tag}`);
  await turn(page, -349);
  await turn(page, -105, -40);
  await shot(page, info, STAGE, `hands_keys_side${tag}`);
  await page.keyboard.press('r');
}

test('L462 в руках: виды', async ({ page }, info) => {
  const out = logs(page);
  await recorderUp(page);
  await views(page, info, '');
  // Вплотную: окно и клавиши.
  await page.getByTestId('cassette-player').click();
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'cassette');
  await page.waitForTimeout(1500);
  await shot(page, info, STAGE, 'close_keys');
  // Пуск мышью по самой клавише: защёлка, лампочка, счётчик.
  const play = await spotAt(page, 'cassette-play');
  await page.mouse.click(play.x, play.y);
  await page.waitForTimeout(400);
  await burst(page, info, STAGE, 'play', 14, 250);
  await shot(page, info, STAGE, 'close_playing');
  // Перемотка: держать пустое место прорези.
  const ff = await spotAt(page, 'cassette-ff');
  await page.mouse.move(ff.x, ff.y);
  await page.mouse.down();
  await burst(page, info, STAGE, 'wind_ff', 12, 60);
  await page.mouse.up();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'close_after_wind');
  const stop = await spotAt(page, 'cassette-stop');
  await page.mouse.click(stop.x, stop.y);
  await page.waitForTimeout(400);
  await shot(page, info, STAGE, 'close_stopped');
  // Красная клавиша: лента уходит в начало.
  const rec = await spotAt(page, 'cassette-start');
  await page.mouse.move(rec.x, rec.y);
  await page.mouse.down();
  await page.waitForTimeout(60);
  await page.mouse.up();
  await burst(page, info, STAGE, 'to_start', 12, 50);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', '');
  await page.waitForTimeout(1200);
  // Дата на кассете.
  await page.getByTestId('cassette-window').click();
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'cassette-date');
  await page.waitForTimeout(1500);
  await shot(page, info, STAGE, 'close_date');
  await page.keyboard.press('Escape');
  await page.waitForTimeout(1200);
  // Предел приближения: колесо до упора у счётчика.
  const v = must(page.viewportSize());
  await page.mouse.move(v.width / 2 + 20, v.height / 2 - 30);
  for (let k = 0; k < 30; k++) await page.mouse.wheel(0, -120);
  await page.waitForTimeout(1200);
  await shot(page, info, STAGE, 'zoom_max');
  console.log(`консоль (${out.length}):\n${[...new Set(out)].join('\n')}`);
});

test('L462 в руках: лампа погашена', async ({ page }, info) => {
  await recorderUp(page, true);
  await views(page, info, '_off');
  await page.getByTestId('cassette-player').click();
  await page.waitForTimeout(1500);
  await shot(page, info, STAGE, 'close_keys_off');
});

test('L462: переход «в руки → вплотную → дата» по кадрам', async ({ page }, info) => {
  await recorderUp(page);
  await page.getByTestId('cassette-player').click();
  await burst(page, info, STAGE, 'to_close', 14, 50);
  await page.waitForTimeout(800);
  await page.keyboard.press('Escape');
  await burst(page, info, STAGE, 'from_close', 14, 50);
});
