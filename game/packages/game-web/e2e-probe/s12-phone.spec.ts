import type { Page } from '@playwright/test';
import { expect, must, takeDevice, test } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 12 (VISUAL_RUN): экраны телефона 48 (`PHONE_SCREEN_TASK.md`). Виды для сверки с образцами
 * `design_ui/pc/`: `S41_lock` (код), `S41_home` (главный), `S42_menu-M-1` (меню), `S40_thread-C-V`
 * (переписка), `S41_vm-M-1` (голосовая почта), `S39_msg-H-1` (список сообщений).
 */
/** Прогон без медиа (`MEDIA_DIR` — пустая папка) — в свою папку: обои и значки рисует код. */
const STAGE = process.env.MEDIA_DIR ? '12/nomedia' : '12';
/** Без видеокарты переход камеры идёт секундами. */
const REST_MS = Number(process.env.PROBE_REST ?? 2500);

async function phoneUp(page: Page) {
  await takeDevice(page, '48');
  await expect(page.getByTestId('held')).toBeVisible();
  await expect(page.locator('.held canvas')).toHaveAttribute('data-prop', /:(full|code)$/, {
    timeout: 60_000,
  });
  await page.waitForTimeout(1500);
}
async function toScreen(page: Page) {
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('phone-view')).toBeVisible();
  await page.waitForTimeout(REST_MS);
}
async function typeCode(page: Page, code: string) {
  for (const d of code) await page.getByTestId(`phone-key-${d}`).click();
}
async function unlock(page: Page) {
  await typeCode(page, '0110');
  await expect(page.getByTestId('phone-home')).toBeVisible();
  await page.waitForTimeout(500);
}
async function pressKey(page: Page, id: string) {
  const b = must(await page.getByTestId(id).boundingBox(), id);
  await page.mouse.click(b.x + b.width / 2, b.y + b.height / 2);
}
async function seek(page: Page, part: number) {
  const b = must(await page.getByTestId('phone-track').boundingBox(), 'шкала');
  await page.mouse.click(b.x + b.width * part, b.y + b.height / 2);
}
/** Только экран телефона — крупно, для сверки с образцом. */
async function screen(page: Page, info: Parameters<typeof shot>[1], name: string) {
  await shot(page, info, STAGE, name);
}

test('код: в руках, экран, набор, неверный код по кадрам, пауза', async ({ page }, info) => {
  await phoneUp(page);
  await shot(page, info, STAGE, 'held_lock');
  await toScreen(page);
  await screen(page, info, 'lock');
  await typeCode(page, '12');
  await page.waitForTimeout(200);
  await screen(page, info, 'lock_typing');
  await typeCode(page, '34');
  // Точки дрожат и гаснут — серией.
  await burst(page, info, STAGE, 'lock_wrong', 12, 40);
  await page.waitForTimeout(1200);
  await typeCode(page, '1111');
  await page.waitForTimeout(1500);
  await typeCode(page, '1111');
  await page.waitForTimeout(900);
  await expect(page.getByTestId('phone-pass-msg')).toContainText('Try again');
  await screen(page, info, 'lock_pause');
});

test('главный экран, меню, списки, переписка, голосовое, почта, контакты', async ({
  page,
}, info) => {
  await phoneUp(page);
  await toScreen(page);
  await unlock(page);
  await screen(page, info, 'home');
  await page.getByTestId('phone-app-Menu').click();
  await page.waitForTimeout(600);
  await screen(page, info, 'menu');
  await page.getByTestId('phone-menu-Messages').click();
  await page.waitForTimeout(600);
  await screen(page, info, 'messages');
  await page.getByTestId('phone-thread-Ana').click();
  await page.waitForTimeout(600);
  await screen(page, info, 'thread');
  const voice = page.getByTestId('phone-voice');
  await voice.scrollIntoViewIfNeeded();
  await voice.click();
  await page.waitForTimeout(400);
  await voice.click();
  await seek(page, 0.64);
  await page.waitForTimeout(300);
  await screen(page, info, 'thread_voice');
  await page.getByTestId('phone-thread').evaluate((el) => {
    const box = el.closest('.ph-content');
    if (box) box.scrollTop = box.scrollHeight;
  });
  await page.waitForTimeout(300);
  await screen(page, info, 'thread_end');
  await page.getByTestId('phone-back').click();
  await page.getByTestId('phone-back').click();
  await page.getByTestId('phone-menu-Voicemail').click();
  await page.waitForTimeout(600);
  await screen(page, info, 'voicemail');
  await page.getByTestId('phone-vm-2').click();
  await page.waitForTimeout(300);
  await page.getByTestId('phone-play').click();
  await seek(page, 0.35);
  await page.getByTestId('phone-play').click();
  await page.waitForTimeout(250);
  await screen(page, info, 'voicemail_play');
  await page.getByTestId('phone-play').click();
  await page.waitForTimeout(200);
  await screen(page, info, 'voicemail_pause');
  await page.getByTestId('phone-back').click();
  await page.getByTestId('phone-menu-Call log').click();
  await page.waitForTimeout(600);
  await screen(page, info, 'calllog');
  await page.getByTestId('phone-back').click();
  await page.getByTestId('phone-menu-Phonebook').click();
  await page.waitForTimeout(600);
  await screen(page, info, 'phonebook');
  await page.getByTestId('phone-contact-Ana').click();
  await page.waitForTimeout(600);
  await screen(page, info, 'contact');
  // Выделение текста на экране — кнопка «На стену».
  await page.getByTestId('phone-contact-card').evaluate((root) => {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const i = (n.textContent ?? '').indexOf('+7 926');
      if (i < 0) continue;
      const r = document.createRange();
      r.setStart(n, i);
      r.setEnd(n, (n.textContent ?? '').length);
      window.getSelection()?.removeAllRanges();
      window.getSelection()?.addRange(r);
      n.parentElement?.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
      return;
    }
  });
  await page.waitForTimeout(300);
  await screen(page, info, 'contact_select');
  await page.evaluate(() => window.getSelection()?.removeAllRanges());
  // Средняя кнопка корпуса — на главный экран; отложили и взяли снова — «slide to unlock».
  await pressKey(page, 'phone-home-btn');
  await page.waitForTimeout(600);
  await page.keyboard.press('Escape');
  await page.waitForTimeout(REST_MS);
  await shot(page, info, STAGE, 'held_slide');
  await toScreen(page);
  await screen(page, info, 'slide');
});

test('движение: приложение раскрывается из значка, «Back» — по кадрам; с «Уменьшить движение» — сразу', async ({
  page,
}, info) => {
  await phoneUp(page);
  await toScreen(page);
  await unlock(page);
  /** Размер и сдвиг экрана приложения по кадрам браузера. */
  const trace = (testId: string) =>
    page.evaluate(
      (id) =>
        new Promise<string[]>((done) => {
          const out: string[] = [];
          let n = 0;
          const step = () => {
            const el = document.querySelector<HTMLElement>(`[data-testid="${id}"]`);
            const view = document.querySelector('[data-testid="phone-view"]');
            if (el && view) {
              const b = el.getBoundingClientRect();
              const v = view.getBoundingClientRect();
              out.push(
                `${(b.width / v.width).toFixed(2)}/${((b.left - v.left) / v.width).toFixed(2)}`,
              );
            } else out.push('-');
            if (++n < 26) requestAnimationFrame(step);
            else done(out);
          };
          requestAnimationFrame(step);
        }),
      testId,
    );
  await page.getByTestId('phone-app-Menu').click();
  await page.waitForTimeout(600);
  const [opening] = await Promise.all([
    trace('phone-screen-messages'),
    page.getByTestId('phone-menu-Messages').click(),
  ]);
  console.log(`[${info.project.name}] раскрытие (ширина/сдвиг в долях экрана):`, opening.join(' '));
  const sizes = opening.filter((x) => x !== '-').map((x) => Number(x.split('/')[0]));
  expect(sizes.length).toBeGreaterThanOrEqual(12);
  expect(Math.min(...sizes)).toBeLessThan(0.7);
  expect(sizes[sizes.length - 1]).toBeCloseTo(1, 1);
  await page.waitForTimeout(500);
  const [pushing] = await Promise.all([
    trace('phone-screen-thread'),
    page.getByTestId('phone-thread-Ana').click(),
  ]);
  console.log(`[${info.project.name}] въезд сбоку:`, pushing.join(' '));
  const shifts = pushing.filter((x) => x !== '-').map((x) => Number(x.split('/')[1]));
  expect(Math.max(...shifts)).toBeGreaterThan(0.3);
  expect(Math.abs(shifts[shifts.length - 1] ?? 9)).toBeLessThan(0.02);
  // Кадры перехода — глазами.
  await page.getByTestId('phone-back').click();
  await page.waitForTimeout(600);
  await Promise.all([
    burst(page, info, STAGE, 'push', 12, 30),
    page.getByTestId('phone-thread-Ana').click(),
  ]);
  // Экран телефона успевает лечь в сохранение.
  await page.waitForTimeout(900);
  // «Уменьшить движение» — своя настройка игры (RM-A), читается при загрузке страницы.
  await page.evaluate(() => localStorage.setItem('bunker.reduceMotion', '1'));
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await phoneUp(page);
  await toScreen(page);
  await page.keyboard.press('Enter');
  await expect(page.getByTestId('phone-screen-thread')).toBeVisible();
  await page.getByTestId('phone-back').click();
  const [still] = await Promise.all([
    trace('phone-screen-thread'),
    page.getByTestId('phone-thread-Ana').click(),
  ]);
  console.log(`[${info.project.name}] с уменьшенным движением:`, still.join(' '));
  const moved = still.filter((x) => x !== '-').map((x) => Number(x.split('/')[1]));
  expect(Math.max(...moved.map(Math.abs))).toBeLessThan(0.02);
});

test('лампа погашена: телефон в руках и экран вплотную', async ({ page }, info) => {
  await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
  await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off');
  await page.waitForTimeout(1500);
  await phoneUp(page);
  await shot(page, info, STAGE, 'lampoff_held');
  await toScreen(page);
  await screen(page, info, 'lampoff_lock');
  await unlock(page);
  await screen(page, info, 'lampoff_home');
  await page.getByTestId('phone-app-Phonebook').click();
  await page.waitForTimeout(600);
  await screen(page, info, 'lampoff_phonebook');
});
