import type { Page } from '@playwright/test';
import { expect, must, sheet, takeDevice, test, toWall } from './fixtures.ts';

/**
 * Телефон Габриэля (этап 4c-2; решения автора 11.11 — PH-A, PN-A, CALL-A; SCR-C, LK-A, DV-A; вид —
 * ART-105…ART-107, A-292; прогон, этап 12): экраном к игроку, код, главный экран, меню, приложения;
 * файлы остаются на телефоне.
 */

async function phoneUp(page: Page) {
  await takeDevice(page, '48');
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Телефон/);
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('phone-view')).toBeVisible();
}

/** Кнопка на корпусе телефона: где она на экране (по невидимой кнопке-отметке). */
async function keyAt(page: Page, id: string) {
  const b = await page.getByTestId(id).boundingBox();
  if (!b) throw new Error(`нет кнопки ${id}`);
  return { x: b.x + b.width / 2, y: b.y + b.height / 2 };
}

/** Нажать кнопку на корпусе мышью. */
async function pressKey(page: Page, id: string) {
  const at = await keyAt(page, id);
  await page.mouse.click(at.x, at.y);
}

async function typeCode(page: Page, code: string) {
  for (const d of code) await page.getByTestId(`phone-key-${d}`).click();
}

/** Где на странице стоит часть экрана телефона. */
async function box(page: Page, testId: string) {
  return must(await page.getByTestId(testId).first().boundingBox(), testId);
}

/** Щёлкнуть по шкале записи на доле её длины. */
async function seek(page: Page, part: number) {
  const b = await box(page, 'phone-track');
  await page.mouse.click(b.x + b.width * part, b.y + b.height / 2);
}

test('экран блокировки (ART-106): 240 × 400, уведомления плашками, «Enter passcode», клавиши с буквами; «Emergency» нет; неверный код — ничего не стирается', async ({
  page,
}) => {
  await phoneUp(page);
  // Экран — 240 × 400 логических точек, во весь экран модели (3 : 5).
  const view = await box(page, 'phone-view');
  expect(view.width / view.height).toBeCloseTo(240 / 400, 2);
  expect(
    await page.getByTestId('phone-view').evaluate((el) => [el.clientWidth, el.clientHeight]),
  ).toEqual([240, 400]);
  const notes = page.getByTestId('phone-notifications');
  await expect(notes).toContainText('Ana — 41 missed calls');
  await expect(notes).toContainText('13.10.2009, 22:10');
  await expect(notes).toContainText('Voicemail — 3 new');
  // Каждое уведомление — одной строкой: плашки одной высоты.
  const plates = await notes.locator('li').evaluateAll((els) => els.map((e) => e.clientHeight));
  expect(plates).toHaveLength(2);
  expect(plates[0]).toBe(plates[1]);
  await expect(page.getByTestId('phone-mail')).toBeVisible();
  await expect(page.getByTestId('phone-clock')).toHaveCSS('color', 'rgb(255, 204, 51)');
  await expect(page.getByTestId('phone-pass-msg')).toHaveText('Enter passcode');
  const pad = page.getByTestId('phone-passcode');
  await expect(pad.getByRole('button')).toHaveCount(11);
  await expect(pad).not.toContainText('Emergency');
  await expect(page.getByTestId('phone-key-7')).toContainText('pqrs');
  // «⌫» стирает цифру: после 1, 2, ⌫, 3, 4 код ещё не полон.
  await typeCode(page, '12');
  await page.getByTestId('phone-key-del').click();
  await typeCode(page, '34');
  await expect(page.getByTestId('phone-pass-msg')).toHaveText('Enter passcode');
  await expect(pad.locator('.ph-dot-on')).toHaveCount(3);
  await typeCode(page, '5');
  await expect(page.getByTestId('phone-pass-msg')).toHaveText('Wrong passcode');
  await expect(page.getByTestId('phone-pass-msg')).toHaveText('Enter passcode');
  await expect(pad.locator('.ph-dot-on')).toHaveCount(0);
  // Отвёл взгляд — телефон снова в руках.
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('phone-view')).toHaveCount(0);
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Телефон/);
});

test('три неверных кода подряд — «Try again in 1:5…» на месте «Enter passcode», клавиши молчат (LK-A)', async ({
  page,
}) => {
  await phoneUp(page);
  const msg = page.getByTestId('phone-pass-msg');
  const at = await box(page, 'phone-pass-msg');
  for (let k = 0; k < 2; k++) {
    await typeCode(page, '1111');
    // Дождаться ответа на эту попытку, потом — следующая.
    await expect(msg).toHaveText('Wrong passcode');
    await expect(msg).toHaveText('Enter passcode');
  }
  await typeCode(page, '1111');
  await expect(msg).toContainText('Try again in 1:5');
  // Строка отсчёта — на том же месте, клавиши не сдвинулись.
  expect(await box(page, 'phone-pass-msg')).toEqual(at);
  // Пока идёт отсчёт, цифры не набираются.
  await typeCode(page, '0110');
  await expect(page.getByTestId('phone-passcode').locator('.ph-dot-on')).toHaveCount(0);
  await expect(page.getByTestId('phone-home')).toHaveCount(0);
});

test('код с клавиатуры — главный экран (ART-105): часы, нижняя полоса «Call log · Phonebook · Menu»; дальше — «slide to unlock», без кода (PN-A)', async ({
  page,
}) => {
  await phoneUp(page);
  for (const d of '0110') await page.keyboard.press(d);
  const home = page.getByTestId('phone-home');
  await expect(home).toBeVisible();
  for (const app of ['Call log', 'Phonebook', 'Menu'])
    await expect(page.getByTestId(`phone-app-${app}`)).toBeVisible();
  // Кнопок без действия нет: на главном экране — только три значка полосы.
  await expect(home.getByRole('button')).toHaveCount(3);
  await expect(home).not.toContainText('Keypad');
  await expect(page.getByTestId('phone-clock')).toContainText(':');
  await expect(home.locator('.ph-home-date')).toHaveText(/^[A-Z][a-z]{2}, \d{1,2} [A-Z][a-z]{2}$/);
  // Полоса значков — у нижнего края экрана.
  const view = await box(page, 'phone-view');
  const dock = must(await home.locator('.ph-dock').boundingBox(), 'полоса значков');
  expect(Math.abs(dock.y + dock.height - (view.y + view.height))).toBeLessThan(1.5);
  // Файлы телефона — на телефоне: на стене и во «Входящих» их нет (DV-A).
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await expect(sheet(page, 'L540')).toHaveCount(0);
  await expect(page.getByTestId('inbox-L540')).toHaveCount(0);
  await phoneUp(page);
  await expect(page.getByTestId('phone-passcode')).toHaveCount(0);
  const knob = page.getByTestId('phone-slide-knob');
  const k = await knob.boundingBox();
  const track = await page.getByTestId('phone-slide').boundingBox();
  if (!k || !track) throw new Error('нет ползунка');
  await page.mouse.move(k.x + k.width / 2, k.y + k.height / 2);
  await page.mouse.down();
  await page.mouse.move(k.x + k.width / 2 + 30, k.y + k.height / 2, { steps: 4 });
  await page.mouse.up();
  // Не дотянул — ползунок вернулся, телефон заперт.
  await expect(page.getByTestId('phone-home')).toHaveCount(0);
  await page.mouse.move(k.x + k.width / 2, k.y + k.height / 2);
  await page.mouse.down();
  await page.mouse.move(track.x + track.width, k.y + k.height / 2, { steps: 10 });
  await page.mouse.up();
  await expect(page.getByTestId('phone-home')).toBeVisible();
});

test('меню и приложения (ART-105, ART-107): четыре значка; переписка облачками, голосовое идёт с субтитром; «Back» — на шаг назад; контакт без кнопки вызова', async ({
  page,
}) => {
  await phoneUp(page);
  await typeCode(page, '0110');
  await page.getByTestId('phone-app-Menu').click();
  const menu = page.getByTestId('phone-menu');
  await expect(menu.getByRole('button')).toHaveCount(4);
  for (const app of ['Call log', 'Phonebook', 'Messages', 'Voicemail'])
    await expect(page.getByTestId(`phone-menu-${app}`)).toBeVisible();
  // Экранной «Back» в меню нет: выходят средней кнопкой корпуса.
  await expect(page.getByTestId('phone-back')).toHaveCount(0);
  await page.getByTestId('phone-menu-Messages').click();
  await expect(page.getByTestId('phone-title')).toHaveText('Messages');
  await expect(page.getByTestId('phone-thread-Ana')).toContainText('Gabi, contesta por favor');
  await page.getByTestId('phone-thread-Ana').click();
  const thread = page.getByTestId('phone-thread');
  await expect(page.getByTestId('phone-title')).toHaveText('Ana');
  await expect(thread).toContainText('Gabi, contesta por favor');
  // Облачка: Ana — слева, Габриэль — справа, жёлтые; последние сверху.
  const view = await box(page, 'phone-view');
  const ana = must(await thread.locator('[data-from="Ana"]').first().boundingBox(), 'облачко Ana');
  const mine = thread.locator('[data-from="Gabriel"]').first();
  const gab = must(await mine.boundingBox(), 'облачко Габриэля');
  expect(ana.x - view.x).toBeLessThan(view.width * 0.1);
  expect(view.x + view.width - (gab.x + gab.width)).toBeLessThan(view.width * 0.1);
  expect(gab.x).toBeGreaterThan(ana.x + view.width * 0.08);
  await expect(mine).toHaveCSS('background-color', 'rgb(248, 227, 160)');
  await expect(thread.locator('.ph-bubble').first()).toContainText('13.10, 21:58');
  // Хвостик — того же цвета и с той же обводкой, что облачко.
  await expect(mine.locator('.ph-tail-edge')).toHaveCSS('fill', 'rgb(248, 227, 160)');
  await expect(mine.locator('.ph-tail-edge')).toHaveCSS('stroke', 'rgb(201, 169, 74)');
  // Голосовое: расшифровки на экране нет, пока запись не идёт.
  await expect(thread).not.toContainText('Ana, escucha');
  const voice = page.getByTestId('phone-voice');
  await voice.scrollIntoViewIfNeeded();
  await expect(voice).toContainText('Voice message · 1:10');
  await voice.click();
  await expect(voice).toHaveAttribute('aria-label', 'Pause voice message');
  const sub = page.getByTestId('phone-sub');
  await expect(sub).toContainText('Мужской голос, вполголоса');
  await expect(sub.locator('.ph-sub-line')).toHaveText('Ana, escucha.');
  await expect(page.getByTestId('phone-times')).toContainText('01:10');
  await voice.click();
  await expect(voice).toHaveAttribute('aria-label', 'Play voice message');
  // Щелчок по шкале — к этому месту записи.
  await seek(page, 0.64);
  await expect(sub.locator('.ph-sub-line')).toContainText('он не понимает');
  await expect(page.getByTestId('phone-times')).toContainText(/00:4[3-6]/);
  // «Back» — на шаг назад: переписка → список → меню.
  await page.getByTestId('phone-back').click();
  await expect(page.getByTestId('phone-conversations')).toBeVisible();
  await page.getByTestId('phone-back').click();
  await expect(menu).toBeVisible();
  // Средняя кнопка корпуса — из меню на главный экран.
  await pressKey(page, 'phone-home-btn');
  await expect(page.getByTestId('phone-home')).toBeVisible();
  await page.getByTestId('phone-app-Phonebook').click();
  await expect(page.getByTestId('phone-title')).toHaveText('Phonebook');
  await expect(page.getByTestId('phone-contacts').getByRole('button')).toHaveCount(4);
  await page.getByTestId('phone-contact-Ana').click();
  const card = page.getByTestId('phone-contact-card');
  await expect(page.getByTestId('phone-title')).toHaveText('Ana');
  await expect(card).toContainText('+7 926 555-30-14');
  await expect(card).toContainText('hermana');
  // CALL-A: звонить с изъятого телефона нельзя.
  await expect(card.getByRole('button')).toHaveCount(0);
  await page.getByTestId('phone-back').click();
  await expect(page.getByTestId('phone-contacts')).toBeVisible();
  // Открыли с главного экрана — «Back» возвращает на него.
  await page.getByTestId('phone-back').click();
  await expect(page.getByTestId('phone-home')).toBeVisible();
  await page.getByTestId('phone-app-Call log').click();
  await expect(page.getByTestId('phone-title')).toHaveText('Call log');
  const log = page.getByTestId('phone-recents');
  await expect(log).toContainText('13.10, 22:10');
  await expect(log.locator('li')).toHaveCount(5);
  await expect(log.locator('li').first()).toContainText('Ana (13)');
});

test('голосовая почта (ART-107 п. 4): три записи, последняя сверху; щелчок — плеер под записью, реплики субтитром; «пауза» и «стоп»; экран сохраняется', async ({
  page,
}) => {
  await phoneUp(page);
  await typeCode(page, '0110');
  await page.getByTestId('phone-app-Menu').click();
  await page.getByTestId('phone-menu-Voicemail').click();
  const list = page.getByTestId('phone-voicemail');
  await expect(list.locator('li')).toHaveCount(3);
  await expect(list.locator('li').first()).toContainText('13.10, 22:05');
  await expect(list.locator('li').first()).toContainText('0:20');
  // Пока запись не открыта, её слов на экране нет.
  await expect(list).not.toContainText('Mañana es el catorce');
  await page.getByTestId('phone-vm-2').click();
  const play = page.getByTestId('phone-play');
  await expect(play).toHaveAttribute('aria-label', 'Pause');
  await expect(page.getByTestId('phone-sub')).toHaveText('Mañana es el catorce.');
  await expect(page.getByTestId('phone-times')).toContainText('00:20');
  // Плеер — под своей записью, кнопки — по центру экрана.
  const row = must(await list.locator('li').first().boundingBox(), 'строка записи');
  const view = await box(page, 'phone-view');
  const a = await box(page, 'phone-play');
  const b = await box(page, 'phone-stop');
  expect(a.y).toBeGreaterThan(row.y);
  expect(a.y + a.height).toBeLessThanOrEqual(row.y + row.height + 0.5);
  expect(Math.abs((a.x + b.x + b.width) / 2 - (view.x + view.width / 2))).toBeLessThan(1.5);
  expect(Math.abs(a.width - a.height)).toBeLessThan(0.5);
  await play.click();
  await expect(play).toHaveAttribute('aria-label', 'Play');
  await seek(page, 0.5);
  await expect(page.getByTestId('phone-sub')).toHaveText('Si no pagamos, me quitan la fecha.');
  // Середина шкалы — десятая секунда из двадцати (щелчок — с точностью до пикселя).
  await expect(page.getByTestId('phone-times')).toContainText(/00:(09|10)/);
  await page.getByTestId('phone-stop').click();
  await expect(page.getByTestId('phone-times')).toContainText('00:00');
  await expect(page.getByTestId('phone-sub')).toHaveText('Mañana es el catorce.');
  // Другая запись — плеер переходит под неё; ещё щелчок — сворачивается.
  await page.getByTestId('phone-vm-0').click();
  await expect(page.getByTestId('phone-play')).toHaveCount(1);
  await expect(page.getByTestId('phone-sub')).toHaveText('Gabi, soy yo.');
  await page.getByTestId('phone-vm-0').click();
  await expect(page.getByTestId('phone-play')).toHaveCount(0);
  await page.waitForTimeout(700);
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await phoneUp(page);
  await page.keyboard.press('Enter');
  await expect(page.getByTestId('phone-screen-voicemail')).toBeVisible();
  // После перезагрузки «Back» из почты ведёт в меню.
  await page.getByTestId('phone-back').click();
  await expect(page.getByTestId('phone-menu')).toBeVisible();
});

test('выписка из субтитра голосового: по ссылке со стены телефон открывается на переписке, запись стоит на выписанных словах', async ({
  page,
}) => {
  await phoneUp(page);
  await typeCode(page, '0110');
  await page.getByTestId('phone-app-Menu').click();
  await page.getByTestId('phone-menu-Messages').click();
  await page.getByTestId('phone-thread-Ana').click();
  await page.getByTestId('phone-voice').click();
  await page.getByTestId('phone-voice').click();
  await seek(page, 0.64);
  const line = page.getByTestId('phone-sub').locator('.ph-sub-line');
  await expect(line).toContainText('он не понимает');
  await line.evaluate((root) => {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const i = (n.textContent ?? '').indexOf('он не понимает');
      if (i < 0) continue;
      const r = document.createRange();
      r.setStart(n, i);
      r.setEnd(n, i + 'он не понимает'.length);
      window.getSelection()?.removeAllRanges();
      window.getSelection()?.addRange(r);
      n.parentElement?.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
      return;
    }
  });
  await page.getByTestId('phone-to-wall').click();
  // Ушли на другой экран телефона и отложили его.
  await pressKey(page, 'phone-home-btn');
  await expect(page.getByTestId('phone-home')).toBeVisible();
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveCount(0);
  await toWall(page);
  await page.locator('.paper-excerpt .excerpt-text').click();
  await expect(page.getByTestId('phone-thread')).toBeVisible();
  await expect(page.getByTestId('phone-slide')).toHaveCount(0);
  await expect(page.getByTestId('phone-sub').locator('.ph-sub-line')).toContainText(
    'он не понимает',
  );
  // Запись стоит, не идёт.
  await expect(page.getByTestId('phone-voice')).toHaveAttribute('aria-label', 'Play voice message');
});

test('вплотную — та же вещь (WM-B): щелчок мимо телефона — снова в руках; кнопка «домой» — на корпусе', async ({
  page,
}) => {
  await phoneUp(page);
  const held = page.getByTestId('held');
  await expect(held).toHaveAttribute('data-focus', 'phone');
  await expect(page.getByTestId('phone-home-btn')).toBeVisible();
  await page.mouse.click(150, 400);
  await expect(held).toHaveAttribute('data-focus', '');
  await expect(page.getByTestId('phone-view')).toHaveCount(0);
  await expect(held).toBeVisible();
});

test('кнопки под экраном (модель, ART-73): до кода только нажимаются; после — средняя на главный экран, зелёная — журнал звонков, красная — ничего', async ({
  page,
}) => {
  await phoneUp(page);
  const canvas = page.locator('.held canvas');
  await expect(canvas).toHaveAttribute('data-prop', /^phone-48:/);
  // До кода: кнопка уходит под указателем, экран блокировки остаётся.
  const call = await keyAt(page, 'phone-call-btn');
  await page.mouse.move(call.x, call.y);
  await page.mouse.down();
  await expect(canvas).toHaveAttribute('data-key', 'key_call');
  await page.mouse.up();
  await expect(canvas).toHaveAttribute('data-key', '');
  await pressKey(page, 'phone-home-btn');
  await expect(page.getByTestId('phone-lock')).toBeVisible();
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'phone');
  // После кода: зелёная — журнал звонков, средняя — главный экран, красная — ничего не меняет.
  await typeCode(page, '0110');
  await expect(page.getByTestId('phone-home')).toBeVisible();
  await pressKey(page, 'phone-call-btn');
  await expect(page.getByTestId('phone-recents')).toContainText('13.10, 22:10');
  await pressKey(page, 'phone-end-btn');
  await expect(page.getByTestId('phone-recents')).toBeVisible();
  await pressKey(page, 'phone-home-btn');
  await expect(page.getByTestId('phone-home')).toBeVisible();
  // С клавиатуры — те же кнопки: «Вызов» по Enter.
  await page.getByTestId('phone-call-btn').focus();
  await page.keyboard.press('Enter');
  await expect(page.getByTestId('phone-recents')).toBeVisible();
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'phone');
});
