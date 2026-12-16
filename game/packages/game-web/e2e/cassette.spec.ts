import type { Page } from '@playwright/test';
import { expect, frames, leavePc, must, siteInPc as site, test } from './fixtures.ts';

/**
 * Проигрыватель микрокассет L462 — модель в руках (прогон «вид игры», этап 5;
 * `design/props-web/recorder462/VSCODE_TASK.md`): клавиши нажимают мышью на самой вещи; перемотка —
 * пока держат; красная клавиша возвращает запись в начало; сдвиг с клавиши — поворот вещи, а не
 * нажатие. Невидимые кнопки поверх клавиш — для клавиатуры и читалок (мышь сквозь них проходит).
 * Работает и без файлов вещи (CI): модель рисуется кодом, механика та же.
 */
test.use({ sealed: true });

async function recorderUp(page: Page) {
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
  await page.getByTestId('device-L462').click();
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /микрокассет/);
  // Модель собрана: с картами (мелкие, потом крупные) или кодом, когда файлов нет.
  await expect(canvas(page)).toHaveAttribute('data-prop', /^recorder-462:(low|full|code)$/, {
    timeout: 30_000,
  });
  await expect(canvas(page)).toHaveAttribute('data-counter', '000');
}

const canvas = (page: Page) => page.locator('.held canvas');
const caption = (page: Page) => page.getByTestId('cassette-caption');

/** Где на экране клавиша: середина её невидимой кнопки (кнопка стоит на самой клавише). */
async function keyAt(page: Page, id: string) {
  // Кнопки встают на место кадром сцены — дождаться, пока не стоят.
  let last = { x: -1, y: -1 };
  await expect
    .poll(
      async () => {
        await frames(page);
        const b = must(await page.getByTestId(id).boundingBox(), id);
        const now = { x: b.x + b.width / 2, y: b.y + b.height / 2 };
        const still = Math.hypot(now.x - last.x, now.y - last.y) < 0.5;
        last = now;
        return still;
      },
      { intervals: [150] },
    )
    .toBe(true);
  return last;
}

async function close(page: Page) {
  await page.getByTestId('cassette-player').click();
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'cassette');
  await expect(page.getByTestId('cassette-sheet')).toBeVisible();
  // Кнопки клавиш встают на вещь кадром сцены, когда грань с клавишами повернулась к игроку:
  // до этого кадра их нет, и Enter с клавиатуры ушёл бы мимо.
  await expect(page.getByTestId('cassette-play')).toBeVisible();
}

test('клавиши на самой вещи: пуск и стоп — мышью; лампочка и счётчик на корпусе; красная — в начало', async ({
  page,
}) => {
  await recorderUp(page);
  await close(page);
  await expect(caption(page)).toContainText('умер');
  await expect(canvas(page)).toHaveAttribute('data-lamp', 'off');
  // Пуск: щелчок по клавише на корпусе — запись идёт, лампочка горит, счётчик пошёл.
  const play = await keyAt(page, 'cassette-play');
  await page.mouse.click(play.x, play.y);
  await expect(canvas(page)).toHaveAttribute('data-tape', 'play');
  await expect(canvas(page)).toHaveAttribute('data-lamp', 'on');
  await expect(canvas(page)).not.toHaveAttribute('data-counter', '000', { timeout: 15_000 });
  // Стоп: лента встала, лампочка погасла; счётчик стоит на месте.
  const stop = await keyAt(page, 'cassette-stop');
  await page.mouse.click(stop.x, stop.y);
  await expect(canvas(page)).toHaveAttribute('data-tape', 'stop');
  await expect(canvas(page)).toHaveAttribute('data-lamp', 'off');
  const stood = await canvas(page).getAttribute('data-counter');
  expect(stood).not.toBe('000');
  await page.waitForTimeout(500);
  await expect(canvas(page)).toHaveAttribute('data-counter', must(stood));
  // Красная клавиша: запись — в самое начало, счётчик 000.
  const red = await keyAt(page, 'cassette-start');
  await page.mouse.click(red.x, red.y);
  await expect(canvas(page)).toHaveAttribute('data-counter', '000');
  await expect(canvas(page)).toHaveAttribute('data-tape', 'stop');
  await expect(caption(page)).toContainText('умер');
});

test('перемотка — только пока держат; воспроизведение после неё продолжается', async ({ page }) => {
  await recorderUp(page);
  await close(page);
  const ff = await keyAt(page, 'cassette-ff');
  // Щелчок без удержания ленту почти не двигает (шага «по нажатию» больше нет).
  await page.mouse.click(ff.x, ff.y);
  await expect(canvas(page)).toHaveAttribute('data-tape', 'stop');
  await expect(caption(page)).toContainText('умер');
  // Держат пустое место прорези у стрелки «вперёд» — лента мотается, лампочка горит.
  await page.mouse.move(ff.x, ff.y);
  await page.mouse.down();
  await expect(canvas(page)).toHaveAttribute('data-tape', 'ff');
  await expect(canvas(page)).toHaveAttribute('data-lamp', 'on');
  await expect(caption(page)).not.toContainText('умер', { timeout: 10_000 });
  // Пока держат перемотку, вещь не вращается: сдвиг указателя её не отпускает.
  await page.mouse.move(ff.x + 40, ff.y + 10, { steps: 4 });
  await expect(canvas(page)).toHaveAttribute('data-tape', 'ff');
  await page.mouse.up();
  await expect(canvas(page)).toHaveAttribute('data-tape', 'stop');
  await expect(canvas(page)).toHaveAttribute('data-lamp', 'off');
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'cassette');
  // Сам ползунок: взяли и повели к стрелке «вперёд» — перемотка; отпустили — встал на место.
  const rew0 = await keyAt(page, 'cassette-rew');
  const mid = { x: (ff.x + rew0.x) / 2, y: (ff.y + rew0.y) / 2 };
  await page.mouse.move(mid.x, mid.y);
  await page.mouse.down();
  await expect(canvas(page)).toHaveAttribute('data-tape', 'stop');
  await page.mouse.move(mid.x + (ff.x - rew0.x) * 3, mid.y + (ff.y - rew0.y) * 3, { steps: 6 });
  await expect(canvas(page)).toHaveAttribute('data-tape', 'ff');
  await page.mouse.move(mid.x + (rew0.x - ff.x) * 3, mid.y + (rew0.y - ff.y) * 3, { steps: 6 });
  await expect(canvas(page)).toHaveAttribute('data-tape', 'rew');
  await page.mouse.up();
  await expect(canvas(page)).toHaveAttribute('data-tape', 'stop');
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'cassette');
  // Назад — до начала записи.
  const rew = await keyAt(page, 'cassette-rew');
  await page.mouse.move(rew.x, rew.y);
  await page.mouse.down();
  await expect(canvas(page)).toHaveAttribute('data-tape', 'rew');
  await expect(canvas(page)).toHaveAttribute('data-counter', '000', { timeout: 10_000 });
  await page.mouse.up();
  // Во время воспроизведения: отпустили перемотку — запись идёт дальше.
  const play = await keyAt(page, 'cassette-play');
  await page.mouse.click(play.x, play.y);
  await expect(canvas(page)).toHaveAttribute('data-tape', 'play');
  await page.mouse.move(ff.x, ff.y);
  await page.mouse.down();
  await expect(canvas(page)).toHaveAttribute('data-tape', 'ff');
  await page.mouse.up();
  await expect(canvas(page)).toHaveAttribute('data-tape', 'play');
});

test('сдвиг с клавиши — поворот вещи, а не нажатие; щелчок по окну — кассета набок, дата', async ({
  page,
}) => {
  await recorderUp(page);
  await close(page);
  const play = await keyAt(page, 'cassette-play');
  await page.mouse.move(play.x, play.y);
  await page.mouse.down();
  await page.mouse.move(play.x + 30, play.y + 6, { steps: 5 });
  await page.mouse.up();
  await expect(canvas(page)).toHaveAttribute('data-tape', 'stop');
  // Отошли — вещь в руках; окно с кассетой — своя часть.
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', '');
  await page.getByTestId('cassette-window').click();
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'cassette-date');
  await expect(page.getByTestId('cassette-sheet')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', '');
  await expect(page.getByTestId('held')).toBeVisible();
});

test('с клавиатуры: кнопки клавиш — Enter; пробел, стрелки и Home — вплотную', async ({ page }) => {
  await recorderUp(page);
  await close(page);
  await page.getByTestId('cassette-ff').press('Enter');
  await page.getByTestId('cassette-ff').press('Enter');
  await page.getByTestId('cassette-ff').press('Enter');
  await expect(caption(page)).toContainText('Объявлять не будем');
  await page.getByTestId('cassette-play').press('Enter');
  await expect(canvas(page)).toHaveAttribute('data-tape', 'play');
  await page.getByTestId('cassette-stop').press('Enter');
  await expect(canvas(page)).toHaveAttribute('data-tape', 'stop');
  await page.getByTestId('cassette-start').press('Enter');
  await expect(canvas(page)).toHaveAttribute('data-counter', '000');
  await expect(caption(page)).toContainText('умер');
  // Пробел — пуск и стоп; стрелка — шаг; Home — в начало (когда фокус не на кнопке клавиши).
  await page.evaluate(() => (document.activeElement as HTMLElement | null)?.blur());
  await page.locator('body').press('Space');
  await expect(canvas(page)).toHaveAttribute('data-tape', 'play');
  await page.locator('body').press('Space');
  await expect(canvas(page)).toHaveAttribute('data-tape', 'stop');
  await page.locator('body').press('ArrowRight');
  await expect(canvas(page)).not.toHaveAttribute('data-counter', '000');
  await page.locator('body').press('Home');
  await expect(canvas(page)).toHaveAttribute('data-counter', '000');
});

test('в покое холст вещи не рисует; идёт лента — рисует', async ({ page }) => {
  await recorderUp(page);
  await close(page);
  await keyAt(page, 'cassette-play');
  // Счётчик вызовов отрисовки на холсте вещи.
  const drawn = () =>
    page.evaluate(async () => {
      const c = document.querySelector<HTMLCanvasElement>('.held canvas');
      const gl = (c?.getContext('webgl2') ?? null) as WebGL2RenderingContext | null;
      if (!gl) return -1;
      let n = 0;
      const { drawElements, drawArrays } = gl;
      gl.drawElements = function (this: WebGL2RenderingContext, ...a) {
        n++;
        return drawElements.apply(this, a);
      } as typeof gl.drawElements;
      gl.drawArrays = function (this: WebGL2RenderingContext, ...a) {
        n++;
        return drawArrays.apply(this, a);
      } as typeof gl.drawArrays;
      await new Promise((r) => setTimeout(r, 1000));
      gl.drawElements = drawElements;
      gl.drawArrays = drawArrays;
      return n;
    });
  // Карты могли ещё догружаться (крупный набор) — ждём, пока вещь встанет.
  await expect(canvas(page)).toHaveAttribute('data-prop', /:(full|code)$/, { timeout: 60_000 });
  await page.mouse.move(5, 5);
  await expect.poll(drawn, { timeout: 20_000 }).toBe(0);
  await page.getByTestId('cassette-play').press('Enter');
  await expect(canvas(page)).toHaveAttribute('data-tape', 'play');
  expect(await drawn()).toBeGreaterThan(0);
});
