import type { Locator, Page } from '@playwright/test';
import {
  at,
  deskSettled,
  expect,
  leavePc,
  readStack,
  siteInPc,
  spotTag,
  test,
} from './fixtures.ts';

/**
 * Путь игрока с анимациями (RV-73) и настоящей мышью (RV-74; проект «motion» в playwright.config):
 * остальной набор идёт в «уменьшить движение», а игрок по умолчанию видит полёты, вскрытия и
 * выезды. Четыре обязательных жеста — щелчком мыши в саму вещь, а не нажатием кнопки из кода:
 * пачка из коробки, конверт диска, короб «Изъятое», коробка из банка. И что 3D вообще нарисовано
 * (RV-76): с холстом стола и без него кадр разный, и он не чёрный.
 */
test.use({ sealed: true, reducedMotion: 'no-preference' });

/** Щелчок настоящей мышью в середину элемента (как игрок), не dispatchEvent. */
async function clickCenter(page: Page, el: Locator, dy = 0.5, upPx = 0) {
  await expect(el).toBeVisible();
  const b = await el.boundingBox();
  if (!b) throw new Error('элемента не видно');
  await page.mouse.click(b.x + b.width / 2, b.y + b.height * dy - upPx);
}

/** Средняя разница двух снимков и средняя яркость первого — в браузере, через canvas. */
async function compare(page: Page, a: Buffer, b: Buffer) {
  return page.evaluate(
    async ([x, y]) => {
      const load = async (s: string) => {
        const img = await createImageBitmap(
          await (await fetch(`data:image/png;base64,${s}`)).blob(),
        );
        const c = new OffscreenCanvas(img.width, img.height);
        const ctx = c.getContext('2d');
        if (!ctx) throw new Error('нет 2d');
        ctx.drawImage(img, 0, 0);
        return ctx.getImageData(0, 0, img.width, img.height).data;
      };
      const [pa, pb] = await Promise.all([load(x), load(y)]);
      let diff = 0;
      let lum = 0;
      for (let i = 0; i < pa.length; i++) {
        if (i % 4 === 3) continue;
        const u = pa[i] ?? 0;
        diff += Math.abs(u - (pb[i] ?? 0));
        lum += u;
      }
      const n = pa.length / 4;
      return { diff: diff / n / 3, lum: lum / n / 3 };
    },
    [a.toString('base64'), b.toString('base64')] as const,
  );
}

test('путь игрока с анимациями и мышью: стопка, папка, короб, пачка, диск, коробка банка; 3D нарисовано', async ({
  page,
}) => {
  test.slow();

  await test.step('3D нарисовано (RV-76): холст стола меняет кадр и не чёрный', async () => {
    await deskSettled(page);
    const [x, y] = at(page, 200, 450);
    const [width, height] = at(page, 966, 300);
    const clip = { x, y, width, height };
    const on = await page.screenshot({ clip });
    await page.addStyleTag({ content: '.desk3d canvas { visibility: hidden !important; }' });
    const off = await page.screenshot({ clip });
    await page.addStyleTag({ content: '.desk3d canvas { visibility: visible !important; }' });
    const r = await compare(page, on, off);
    // Стартовая стопка и опись — 3D: без холста их нет.
    expect(r.diff, 'с холстом стола кадр тот же — 3D не нарисовано').toBeGreaterThan(4);
    expect(r.lum, 'кадр стола почти чёрный').toBeGreaterThan(30);
  });

  await test.step('стартовая стопка: прочитать мышью, листы на стене', async () => {
    await readStack(page, '01');
  });

  await test.step('папка «Протоколы» мышью: в руки, открыть — сразу первый лист', async () => {
    await clickCenter(page, spotTag(page, 'protocols'));
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /^Папка/);
    // Папка долетела до рук — щелчок по обложке.
    await page.waitForTimeout(700);
    await clickCenter(page, page.getByTestId('envelope-open'));
    await expect(page.getByTestId('viewer')).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toBeHidden();
  });

  await test.step('короб «Изъятое» мышью: в руки, ленту — щелчком; устройства на столе', async () => {
    await clickCenter(page, page.getByTestId('container-seized'), 0.15);
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /^Короб/);
    await page.waitForTimeout(700);
    await clickCenter(page, page.getByTestId('envelope-open'));
    await expect(page.getByTestId('held')).toBeHidden();
    for (const d of ['24', '47', '48', '49', '50'])
      await expect
        .poll(() =>
          page.evaluate(
            (i) =>
              (window as unknown as { __desk?: { pieces(): { id: string }[] } }).__desk
                ?.pieces()
                .some((q) => q.id === i) ?? false,
            d,
          ),
        )
        .toBe(true);
  });

  await test.step('«Документация» → коробка пачек 29 → пачка П-01 мышью в руках', async () => {
    await clickCenter(page, page.getByTestId('container-bunker'));
    await page.waitForTimeout(700);
    await clickCenter(page, page.getByTestId('envelope-open'));
    await expect(page.getByTestId('viewer')).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toBeHidden();
    await clickCenter(page, page.getByTestId('device-29'), 0.3);
    const held = page.getByTestId('held');
    await expect(page.getByTestId('stack-П-01')).toHaveCount(1);
    await page.waitForTimeout(900);
    await clickCenter(page, page.getByTestId('stack-П-01'));
    await expect(held).toHaveAttribute('aria-label', /^Пачка П-01/);
    for (let k = 0; k < 4 && (await held.count()); k++) {
      await page.keyboard.press('Escape');
      await page.waitForTimeout(400);
    }
    await expect(held).toHaveCount(0);
  });

  await test.step('конверт диска мышью → вскрыть → в дисковод протяжкой', async () => {
    await clickCenter(page, page.getByTestId('server-disc'));
    await page.waitForTimeout(700);
    // Кнопка — у кончика клапана; мышью жмут сам клапан — чуть выше кончика.
    await clickCenter(page, page.getByTestId('disc-envelope-open'), 0.5, 40);
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Диск/);
    await page.keyboard.press('Escape');
    const disc = page.getByTestId('server-disc-out');
    await expect(disc).toBeVisible();
    // Диск ещё кладётся из рук на стол — тянуть его можно, когда он лёг.
    await expect(page.getByTestId('held')).toBeHidden();
    const d = await disc.boundingBox();
    const drive = await page.getByTestId('disc-drive').boundingBox();
    if (!d || !drive) throw new Error('нет диска или дисковода');
    await page.mouse.move(d.x + d.width / 2, d.y + d.height / 2);
    await page.mouse.down();
    await page.mouse.move(drive.x + drive.width / 2, drive.y + drive.height / 2, { steps: 12 });
    await page.mouse.up();
    await expect(page.getByTestId('computer')).toBeVisible({ timeout: 10_000 });
    await leavePc(page);
  });

  await test.step('коробка из банка мышью: форма банка → коробка на столе → вскрыть', async () => {
    const web = await siteInPc(page, 'aspen-bank.com');
    for (const [k, v] of Object.entries({ box: '845', surname: 'Коул', date: '13.10.2009' }))
      await web.getByTestId(`site-fr-death-${k}`).fill(v);
    await web.getByTestId('site-fr-death-submit').click();
    await expect(web.getByTestId('site-fr-death-msg')).toContainText('Сообщение принято');
    await leavePc(page);
    const box = page.getByTestId('container-bank');
    await clickCenter(page, box, 0.15);
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Ячейка|банк|Aspen/i);
    await page.waitForTimeout(700);
    await clickCenter(page, page.getByTestId('envelope-open'));
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /» · вскрыт/);
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toBeHidden();
  });
});
