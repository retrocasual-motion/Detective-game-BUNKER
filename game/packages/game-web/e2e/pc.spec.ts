import type { Page } from '@playwright/test';
import { expect, sheet, test } from './fixtures.ts';

/**
 * Компьютер следователя (этап 4c-3; решения автора 11.11 — CO-A, DI-A; полицейский вид) и диск
 * сервера (A-272, AC-2; автор 19.11): конверт 52 на столе → «Вскрыть конверт» → диск в руках →
 * диск отложили — он на столе → зажать и дотащить до дисковода под монитором (DD-A) → лоток,
 * раскрутка на столе → «Сервер объекта VL-31» на рабочем столе.
 * Браузер — архив номеров газеты. Файлы остаются на компьютере.
 */

/** Открыть материалы служебной строкой движка (как в сквозном проходе пакета), затем перезагрузка. */
async function grant(page: Page, lines: string[]) {
  for (const line of lines) {
    const r = await page.request.post('/api/dev/action-line', { data: { line } });
    expect(r.ok(), line).toBe(true);
  }
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
}

/** Диск вставлен (A-272): журналы, терминал технической. */
const DISC = ['ОСМОТР | 52__конверт_прил_7_сервер.md | вставить диск в дисковод'];
const SERVER = 'Сервер объекта VL-31';

async function pcUp(page: Page) {
  await page.getByTestId('computer-monitor').click();
  await expect(page.getByTestId('pc-desktop')).toBeVisible();
}

const icon = (page: Page, name: string) => page.getByTestId(`lap-icon-${name}`);

/** Окно по началу заголовка (у проигрывателя и браузера заголовок — с именем файла или страницы). */
const win = (page: Page, title: string) => page.locator(`[data-testid^="lap-win-${title}"]`);

/** Закрыть окно проигрывателя с вводным фильмом — так компьютер встречает дело (ART-100). */
async function closeFilm(page: Page) {
  await win(page, 'VL31_intro.mov').locator('.lap-x').click();
  await expect(page.getByTestId('pc-video')).toHaveCount(0);
}

test('рабочее место бюро (ART-95): полоса бюро и «ДСП», часы, значки — папка, почта, браузер; без диска программы сервера нет', async ({
  page,
}) => {
  await pcUp(page);
  const banner = page.locator('.pc-banner');
  await expect(banner).toContainText('ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ · ОКРУГ БЛЭКВУД');
  await expect(banner.locator('b')).toHaveText('ДЛЯ СЛУЖЕБНОГО ПОЛЬЗОВАНИЯ');
  // В полосе нет «рабочего места» и номера дела (ART-95).
  await expect(banner).not.toContainText('Рабочее место');
  await expect(banner).not.toContainText('09-1128');
  await expect(page.getByTestId('pc-clock')).toContainText(':');
  for (const name of ['Материалы программы', 'Почта', 'Браузер'])
    await expect(icon(page, name)).toBeVisible();
  await expect(icon(page, SERVER)).toHaveCount(0);
  // Знак бюро на обоях — картинкой; нет файла — нарисованный.
  await expect(page.getByTestId('pc-mark').or(page.getByTestId('pc-seal'))).toBeVisible();
  // «Бюро»: программы и «Отойти от компьютера»; окна на панели задач — значками, имя — подсказкой.
  await page.getByTestId('pc-startbtn').click();
  await expect(page.getByTestId('pc-start')).toContainText('Специалист');
  await page.getByTestId('pc-start-mail').click();
  await expect(page.getByTestId('pc-mail')).toBeVisible();
  await expect(page.getByTestId('pc-task-mail')).toHaveAttribute('title', 'Почта — Входящие');
  await expect(page.getByTestId('pc-task-mail')).toHaveText('');
  // Стрелки при открытом компьютере не переключают вид; Esc и щелчок мимо — отойти.
  await page.keyboard.press('ArrowUp');
  await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'desk');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('computer')).toHaveCount(0);
  await pcUp(page);
  // Окна на месте: почта открыта, как оставили.
  await expect(page.getByTestId('pc-mail')).toBeVisible();
  await page.getByTestId('computer-close').click({ position: { x: 10, y: 10 } });
  await expect(page.getByTestId('computer')).toHaveCount(0);
});

test('папка «Материалы программы» (ART-96): плитка ↔ таблица, сортировка по заголовку, «Свойства» правым щелчком', async ({
  page,
}) => {
  await pcUp(page);
  await closeFilm(page);
  await icon(page, 'Материалы программы').dblclick();
  const folder = page.getByTestId('pc-folder');
  // Путь — «крошками» (ART-103): строки-адреса больше нет.
  await expect(page.getByTestId('os-crumbs')).toHaveText('Рабочий стол › Материалы программы');
  await expect(win(page, 'Проводник — Материалы программы')).toBeVisible();
  await expect(page.getByTestId('pc-folder-count')).toHaveText('Объектов: 9');
  // Плитка: кадр, имя, длительность.
  await expect(folder).toHaveAttribute('data-view', 'tiles');
  await expect(folder.locator('.pc-tile')).toHaveCount(9);
  await expect(page.getByTestId('pc-file-13')).toContainText('VL31_intro.mov');
  await expect(page.getByTestId('pc-file-13')).toContainText('1:40');
  // Таблица: «Имя», «Длительность»; колонки «Создан» нет.
  await page.getByTestId('pc-view-table').click();
  await expect(folder).toHaveAttribute('data-view', 'table');
  await expect(folder.locator('thead th')).toHaveText([/^Имя\s*▲$/, 'Длительность']);
  const names = () => folder.locator('tbody tr td:first-child').allTextContents();
  const durs = () => folder.locator('tbody tr td:nth-child(2)').allTextContents();
  expect((await names())[0]).toContain('VL31_intro.mov');
  // Щелчок по заголовку — сортировка ▲, ещё раз — ▼; колонка подсвечена.
  await page.getByTestId('os-sort-dur').click();
  await expect(folder.locator('thead th').nth(1)).toHaveClass(/os-th-on/);
  expect(await durs()).toEqual([
    '0:15',
    '0:17',
    '0:18',
    '0:20',
    '0:24',
    '0:26',
    '0:31',
    '0:38',
    '1:40',
  ]);
  await page.getByTestId('os-sort-dur').click();
  expect((await durs())[0]).toBe('1:40');
  // Вид сохраняется: отошли, вернулись — таблица.
  await page.keyboard.press('Escape');
  await pcUp(page);
  await expect(folder).toHaveAttribute('data-view', 'table');
  // Правый щелчок → «Свойства»: дата создания и устройство — из дела (L970), по файлу.
  await page.getByTestId('pc-file-14#3').click({ button: 'right' });
  await expect(page.getByTestId('os-menu')).toBeVisible();
  // Esc закрывает меню, компьютер остаётся.
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('os-menu')).toHaveCount(0);
  await expect(page.getByTestId('pc-desktop')).toBeVisible();
  await page.getByTestId('pc-file-14#3').click({ button: 'right' });
  await page.getByTestId('pc-menu-props').click();
  const props = page.getByTestId('pc-props');
  await expect(props).toContainText('VL31_meet_03.mov');
  await expect(page.getByTestId('pc-props-row')).toHaveAttribute('data-material', 'L970');
  await expect(page.getByTestId('pc-props-row')).toContainText('Создан');
  await page.getByTestId('pc-props-ok').click();
  await expect(props).toHaveCount(0);
  // Свойства остаются на компьютере: ни на стене, ни во «Входящих».
  await page.keyboard.press('Escape');
  await expect(sheet(page, 'L970')).toHaveCount(0);
  await expect(page.getByTestId('inbox-L970')).toHaveCount(0);
});

test('проводник компьютера (ART-103): дерево, «крошки», «▲» и «◀»; почта и сервер из дерева открываются своими окнами', async ({
  page,
}) => {
  await grant(page, DISC);
  await pcUp(page);
  await closeFilm(page);
  await icon(page, 'Материалы программы').dblclick();
  const folder = page.getByTestId('pc-folder');
  const tree = page.getByTestId('os-tree');
  await expect(tree.locator('button')).toHaveText([
    'Рабочий стол',
    'Материалы программы',
    'Почта',
    'Прил. 7 · Сервер VL-31 (D:)',
  ]);
  await expect(page.getByTestId('os-tree-folder')).toHaveAttribute('data-on', 'true');
  await expect(page.getByTestId('os-back')).toBeDisabled();
  // «▲» — на рабочий стол: в списке его значки, переключателя вида нет.
  await page.getByTestId('os-up').click();
  await expect(folder).toHaveAttribute('data-place', 'desk');
  await expect(win(page, 'Проводник — Рабочий стол')).toBeVisible();
  await expect(page.getByTestId('os-crumbs')).toHaveText('Рабочий стол');
  await expect(page.getByTestId('os-up')).toBeDisabled();
  await expect(page.getByTestId('pc-view-table')).toHaveCount(0);
  await expect(page.getByTestId('pc-desk-list').locator('tbody tr')).toHaveCount(4);
  await expect(page.getByTestId('pc-folder-count')).toHaveText('Объектов: 4');
  // Двойной щелчок по папке в списке — внутрь; «◀» — назад на рабочий стол; «крошка» — тоже переход.
  await page.getByTestId('pc-desk-folder').dblclick();
  await expect(folder).toHaveAttribute('data-place', 'folder');
  await page.getByTestId('os-back').click();
  await expect(folder).toHaveAttribute('data-place', 'desk');
  await page.getByTestId('os-tree-folder').click();
  await page.getByTestId('os-crumb-Рабочий стол').click();
  await expect(folder).toHaveAttribute('data-place', 'desk');
  // Место проводника сохраняется: отошли, вернулись — рабочий стол.
  await page.keyboard.press('Escape');
  await pcUp(page);
  await expect(folder).toHaveAttribute('data-place', 'desk');
  // «Почта» и сервер в дереве — свои окна, не папки.
  await page.getByTestId('os-tree-mail').click();
  await expect(page.getByTestId('pc-mail')).toBeVisible();
  await page.getByTestId('pc-task-folder').click();
  await page.getByTestId('os-tree-terminal').click();
  await expect(win(page, SERVER)).toBeVisible();
});

test('проигрыватель (ART-96 п. 3): шкала, время, «в начало · стоп · пуск», громкость; расшифровки нет — субтитры', async ({
  page,
}) => {
  await pcUp(page);
  await closeFilm(page);
  await icon(page, 'Материалы программы').dblclick();
  // Двойной щелчок по файлу — запись идёт.
  await page.getByTestId('pc-file-14#1').dblclick();
  const video = page.getByTestId('pc-video');
  await expect(video).toHaveAttribute('data-clip', '14#1');
  await expect(win(page, 'VL31_meet_01.mov — Проигрыватель')).toBeVisible();
  await expect(page.getByTestId('os-state')).toHaveText('Воспроизведение');
  await expect(page.getByTestId('os-time')).toContainText('/ 00:24');
  await expect(page.getByTestId('os-time')).not.toHaveText('00:00 / 00:24');
  // Пауза — кнопкой; щелчок по кадру — снова пуск.
  await page.getByTestId('os-play').click();
  await expect(page.getByTestId('os-state')).toHaveText('Пауза');
  await page.getByTestId('pc-video-screen').click();
  await expect(page.getByTestId('os-state')).toHaveText('Воспроизведение');
  // Стоп — в начало и пауза.
  await page.getByTestId('os-stop').click();
  await expect(page.getByTestId('os-time')).toHaveText('00:00 / 00:24');
  await expect(page.getByTestId('os-state')).toHaveText('Пауза');
  // Щелчок по шкале — к месту: субтитр этой секунды внизу кадра (звука в записи пока нет).
  const seek = page.getByTestId('os-seek');
  const box = await seek.boundingBox();
  if (!box) throw new Error('нет шкалы');
  await seek.click({ position: { x: box.width * 0.5, y: box.height / 2 } });
  await expect(page.getByTestId('os-time')).toHaveText('00:12 / 00:24');
  await expect(page.getByTestId('pc-video-sub')).not.toHaveText('');
  // Колесо над кадром — ближе: движок открывает крупные детали записи (как «увеличить» у листа).
  await page.getByTestId('pc-video-screen').hover();
  await page.mouse.wheel(0, -200);
  await expect(video).toHaveAttribute('data-zoom', '1.5');
  await expect
    .poll(async () => {
      const r = await page.request.get('/api/materials');
      return ((await r.json()) as { id: string }[]).some((m) => m.id === 'L914');
    })
    .toBe(true);
  await page.mouse.wheel(0, 200);
  await expect(video).toHaveAttribute('data-zoom', '1');
  await page.getByTestId('os-to-start').click();
  await expect(page.getByTestId('os-time')).toHaveText('00:00 / 00:24');
  // Громкость: полоска и процент; кнопка выключает звук.
  await expect(page.getByTestId('os-volume-num')).toHaveText('60%');
  await page.getByTestId('os-mute').click();
  await expect(page.getByTestId('os-volume-num')).toHaveText('0%');
  await page.getByTestId('os-mute').click();
  await expect(page.getByTestId('os-volume-num')).toHaveText('60%');
  // Расшифровки под записью нет; листом запись не открывается и на стену не идёт.
  await expect(page.getByTestId('media-player')).toHaveCount(0);
  await expect(page.getByTestId('media-caption')).toHaveCount(0);
  await page.keyboard.press('Escape');
  for (const id of ['13', '14', '21']) {
    await expect(sheet(page, id)).toHaveCount(0);
    await expect(page.getByTestId(`inbox-${id}`)).toHaveCount(0);
  }
});

test('почта (ART-97): два письма; запись-вложение — в проигрывателе со своей расшифровкой; «расшифровка.txt» — документом', async ({
  page,
}) => {
  await pcUp(page);
  await closeFilm(page);
  await icon(page, 'Почта').dblclick();
  const mail = page.getByTestId('pc-mail');
  await expect(mail.locator('tbody tr')).toHaveCount(2);
  // Новые сверху; непрочитанное — жирным, пока не открыли.
  await expect(mail.locator('tbody tr').first()).toContainText('Б. Коннор');
  await expect(page.getByTestId('pc-mail-row-21')).toHaveClass(/pc-mail-new/);
  await page.getByTestId('pc-mail-row-21').click();
  await expect(page.getByTestId('pc-mail-row-21')).not.toHaveClass(/pc-mail-new/);
  const letter = page.getByTestId('pc-letter-21');
  await expect(letter).toContainText('lawful@skycell-mobile.com');
  // Вложения: три записи и расшифровка.
  await expect(letter.locator('.pc-mail-att button')).toHaveCount(4);
  // Правый щелчок по записи → «Свойства»: строка этого файла из дела (L972).
  await page.getByTestId('pc-att-1').click({ button: 'right' });
  await page.getByTestId('pc-menu-props').click();
  await expect(page.getByTestId('pc-props-row')).toHaveAttribute('data-material', 'L972');
  await page.getByTestId('pc-props-ok').click();
  await page.getByTestId('pc-att-2').dblclick();
  const audio = page.getByTestId('pc-audio');
  await expect(audio).toHaveAttribute('data-att', '2');
  await expect(page.getByTestId('pc-audio-name')).toHaveText('сообщение_2.wav');
  await expect(page.getByTestId('pc-audio-text')).toContainText('Сообщение 2');
  await expect(page.getByTestId('pc-audio-text')).toContainText('узел');
  await expect(audio.getByTestId('os-time')).toContainText('/ 00:11');
  await win(page, 'сообщение_2.wav').locator('.lap-x').click();
  await page.getByTestId('pc-att-4').dblclick();
  await expect(page.getByTestId('pc-transcript')).toContainText('Сообщение 3');
  // Письмо бюро — второе; вложений нет.
  await win(page, 'расшифровка.txt').locator('.lap-x').click();
  await page.getByTestId('pc-mail-row-01').click();
  await expect(page.getByTestId('pc-letter-01')).toContainText('Здравствуйте.');
  await expect(page.getByTestId('pc-letter-01').locator('.pc-mail-att')).toHaveCount(0);
});

test.describe('первый экран дела (ART-100)', () => {
  test.use({ firstEvening: true });
  test('вечер: настольная лампа погашена; на мониторе — фильм на паузе, через 15 с — «▶»; подошли — фильм идёт', async ({
    page,
  }) => {
    test.setTimeout(90_000);
    const scene = page.getByTestId('scene');
    await expect(scene).toHaveAttribute('data-lamp', 'off');
    // Экран монитора в комнате: открыт проигрыватель (если кадры комнаты есть).
    if ((await scene.getAttribute('data-frames')) === 'on') {
      const mini = page.getByTestId('pc-miniature');
      await expect(mini).toHaveAttribute('data-top', 'video');
      await expect(page.getByTestId('pcm-play')).toHaveCount(0);
      await expect(page.getByTestId('pcm-play')).toBeVisible({ timeout: 20_000 });
    }
    // Подошли к монитору — фильм идёт; дело уже начато: 13 отмечен как открытый.
    await pcUp(page);
    await expect(page.getByTestId('pc-video')).toHaveAttribute('data-clip', '13');
    await expect(page.getByTestId('os-state')).toHaveText('Воспроизведение');
    await expect(page.getByTestId('os-time')).toContainText('/ 01:40');
    await page.getByTestId('os-play').click();
    await expect(page.getByTestId('os-state')).toHaveText('Пауза');
    // Отошли и вернулись — фильм стоит, где остановили: сам второй раз не идёт.
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('computer')).toHaveCount(0);
    // Лампу включают цепочкой — сама она не загорается.
    await expect(scene).toHaveAttribute('data-lamp', 'off');
    await pcUp(page);
    await expect(page.getByTestId('os-state')).toHaveText('Пауза');
    await page.keyboard.press('Escape');
    // Перезагрузка — уже не первый вход: лампа горит, как всегда.
    await page.waitForTimeout(800);
    await page.reload();
    await expect(page.getByTestId('room')).toBeVisible();
    await expect(scene).toHaveAttribute('data-lamp', 'on');
  });
});

test('диск сервера: конверт → вскрыть → диск на столе → дотащить до дисковода → компьютер с программой (DD-A)', async ({
  page,
}) => {
  const envelope = page.getByTestId('server-disc');
  await expect(envelope).toBeVisible();
  await expect(sheet(page, '52')).toHaveCount(0);
  await envelope.click();
  await expect(page.getByTestId('held')).toBeVisible();
  await page.getByTestId('disc-envelope-open').dispatchEvent('click');
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Диск/);
  // Кнопки «Вставить» нет: диск отложили — он на столе.
  await expect(page.getByTestId('disc-insert')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveCount(0);
  const disc = page.getByTestId('server-disc-out');
  await expect(disc).toBeVisible();
  // Щелчок без сдвига — снова в руки.
  await disc.click();
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Диск/);
  await page.keyboard.press('Escape');
  // Отпустили мимо дисковода — ничего.
  const d = await disc.boundingBox();
  const drive = await page.getByTestId('disc-drive').boundingBox();
  if (!d || !drive) throw new Error('нет диска или дисковода');
  await page.mouse.move(d.x + d.width / 2, d.y + d.height / 2);
  await page.mouse.down();
  await page.mouse.move(700, 300, { steps: 8 });
  await page.mouse.up();
  await expect(disc).toBeVisible();
  // Дотащили до дисковода — вставка на столе, потом компьютер с новым значком.
  await page.mouse.move(d.x + d.width / 2, d.y + d.height / 2);
  await page.mouse.down();
  await page.mouse.move(drive.x + drive.width / 2, drive.y + drive.height / 2, { steps: 10 });
  await page.mouse.up();
  await expect(disc).toHaveCount(0);
  await expect(page.getByTestId('computer')).toBeVisible({ timeout: 6000 });
  await expect(icon(page, SERVER)).toBeVisible();
  // Журналы — в программе, не на столе и не на стене.
  await expect(page.getByTestId('inbox-L214')).toHaveCount(0);
  await expect(sheet(page, 'L214')).toHaveCount(0);
  await page.keyboard.press('Escape');
  // После перезагрузки — так же: диск в компьютере.
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await expect(page.getByTestId('server-disc')).toHaveCount(0);
  await expect(page.getByTestId('server-disc-out')).toHaveCount(0);
  await pcUp(page);
  await expect(icon(page, SERVER)).toBeVisible();
});

test('диск в руках — щелчок по дисководу за ним вставляет диск (UX-3: путь без удержания)', async ({
  page,
}) => {
  await page.getByTestId('server-disc').click();
  await page.getByTestId('disc-envelope-open').dispatchEvent('click');
  await page.keyboard.press('Escape');
  const disc = page.getByTestId('server-disc-out');
  // Вынутый диск не мигает «новым» (UX-8).
  await expect(disc).not.toHaveClass(/desk-spot-fresh/);
  await disc.click();
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Диск/);
  await page.getByTestId('held-drive').click();
  await expect(page.getByTestId('held')).toHaveCount(0);
  await expect(disc).toHaveCount(0);
  // Диск вставлен — компьютер открывается сам (раньше тест успевал щёлкнуть по монитору до этого
  // и зависел от скорости машины).
  await expect(page.getByTestId('pc-desktop')).toBeVisible({ timeout: 6000 });
  await expect(icon(page, SERVER)).toBeVisible();
});

// Клавиатуры на столе нет (автор 25.11: «пока уберём клавиатуру»).

test('вынутый диск после перезагрузки — на столе, не в конверте', async ({ page }) => {
  await page.getByTestId('server-disc').click();
  await page.getByTestId('disc-envelope-open').dispatchEvent('click');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('server-disc-out')).toBeVisible();
  await page.waitForTimeout(800);
  await page.reload();
  await expect(page.getByTestId('server-disc-out')).toBeVisible();
  await expect(page.getByTestId('server-disc')).toHaveCount(0);
});

/** Открыть программу сервера (диск вставлен). */
async function serverUp(page: Page) {
  await grant(page, DISC);
  await pcUp(page);
  await closeFilm(page);
  await icon(page, SERVER).dblclick();
  await expect(page.getByTestId('srv')).toBeVisible();
}

test('программа сервера (ART-99): вкладки-клавиши F1–F4 и F6, плашки часов, свёрнутые подтверждения, сортировка', async ({
  page,
}) => {
  await serverUp(page);
  const srv = page.getByTestId('srv');
  const log = page.getByTestId('srv-log');
  await expect(page.getByTestId('srv-title')).toHaveText('Журнал событий 13.10.2009');
  await expect(srv).toContainText('только чтение');
  await expect(log).toContainText('08:43:10');
  // Часы — плашками, не строками журнала.
  await expect(log.locator('.srv-hour').first()).toHaveText('04:00');
  // Результат «—» не печатается: у строки «вход» стрелки нет.
  await expect(log.locator('tr.srv-row', { hasText: '06:58:40' })).not.toContainText('→');
  // «Состояние на 00:00» и пометка бюро — свёрнутыми строками; щелчок раскрывает.
  await expect(page.getByTestId('srv-state')).toHaveAttribute('aria-expanded', 'false');
  await page.getByTestId('srv-state').click();
  await expect(page.getByTestId('srv-state')).toHaveAttribute('aria-expanded', 'true');
  await page.getByTestId('srv-state').click();
  await expect(page.getByTestId('srv-note')).toHaveAttribute('aria-expanded', 'false');
  await expect(srv).not.toContainText('Время — часы сервера объекта.');
  await page.getByTestId('srv-note').click();
  await expect(srv).toContainText('Время — часы сервера объекта.');
  await page.getByTestId('srv-note').click();
  // Подряд идущие подтверждения сводки свёрнуты «▸ N поста»; щелчок раскрывает строки.
  const group = log.locator('.srv-group-btn').first();
  await expect(group).toHaveText('▸ 3 поста');
  const rows = await log.locator('tr.srv-row').count();
  await group.click();
  await expect(group).toHaveAttribute('aria-expanded', 'true');
  await expect(log.locator('tr.srv-row')).toHaveCount(rows + 3);
  await group.click();
  await expect(log.locator('tr.srv-row')).toHaveCount(rows);
  // Сортировка по заголовку: «кто» ▲ — плашек часов нет; «время» — снова по часам.
  await page.getByTestId('srv-sort-account').click();
  await expect(log.locator('th').nth(2)).toHaveAttribute('aria-sort', 'ascending');
  await expect(log.locator('.srv-hour')).toHaveCount(0);
  await page.getByTestId('srv-sort-time').click();
  await expect(log.locator('.srv-hour').first()).toHaveText('04:00');
  // Вкладки — и мышью, и клавишами.
  await page.getByTestId('srv-menu-node').click();
  await expect(page.getByTestId('srv-menu-node')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.getByTestId('srv-page')).toContainText('Внешние отправки');
  await page.keyboard.press('F3');
  await expect(page.getByTestId('srv-menu-tech')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.getByTestId('srv-page')).toContainText('панель насосной');
  await page.keyboard.press('F4');
  await expect(page.getByTestId('srv-code')).toBeVisible();
  await page.keyboard.press('F6');
  await expect(page.getByTestId('srv-tape')).toBeVisible();
  await page.keyboard.press('F1');
  await expect(log).toBeVisible();
  // Подсказки — мелко, справа внизу.
  await expect(srv.getByTestId('os-hints')).toContainText('отметить значение');
});

test('сервер: отметка значения — оранжевым везде, счёт строк, F5 — только отмеченные, Esc и «×» снимают', async ({
  page,
}) => {
  await serverUp(page);
  const log = page.getByTestId('srv-log');
  const all = await log.locator('tr.srv-row').count();
  await expect(page.getByTestId('srv-mark')).toHaveCount(0);
  // Щелчок по «05» в колонке «кто».
  await log.locator('td:nth-child(3) .srv-val', { hasText: /^05$/ }).first().click();
  await expect(page.getByTestId('srv-mark')).toHaveText('05 ×');
  const hits = await log.locator('tr.srv-row-hit').count();
  expect(hits).toBeGreaterThan(0);
  await expect(page.getByTestId('srv-mark-count')).toContainText(String(hits));
  // Отмечено и в «кто», и в тексте события; остальные строки приглушены.
  await expect(log.locator('td:nth-child(3) .srv-val-on').first()).toHaveText('05');
  await expect(log.locator('td:nth-child(4) .srv-val-on').first()).toHaveText('05');
  expect(await log.locator('tr.srv-row-dim').count()).toBeGreaterThan(0);
  // «05» внутри чисел («0,5», «2005») не отмечается: все отмеченные — ровно «05».
  for (const t of await log.locator('.srv-val-on').allTextContents()) expect(t).toBe('05');
  // F5 — только отмеченные строки; ещё раз — все.
  await page.keyboard.press('F5');
  await expect(log.locator('tr.srv-row-dim')).toHaveCount(0);
  await expect(log.locator('tr.srv-row-hit')).toHaveCount(hits);
  await page.keyboard.press('F5');
  expect(await log.locator('tr.srv-row-dim').count()).toBeGreaterThan(0);
  // То же мышью — щелчок по подсказке «F5» внизу (клавиша — не единственный путь).
  await page.getByTestId('srv-only').click();
  await expect(log.locator('tr.srv-row-dim')).toHaveCount(0);
  await expect(log.locator('tr.srv-row-hit')).toHaveCount(hits);
  await page.getByTestId('srv-only').click();
  expect(await log.locator('tr.srv-row-dim').count()).toBeGreaterThan(0);
  // Отметка живёт на всех вкладках программы.
  await page.keyboard.press('F2');
  await expect(page.getByTestId('srv-page').locator('.srv-val-on').first()).toHaveText('05');
  await page.keyboard.press('F1');
  // Esc снимает отметку — компьютер остаётся; следующий Esc — отойти.
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('srv-mark')).toHaveCount(0);
  await expect(page.getByTestId('pc-desktop')).toBeVisible();
  await expect(log.locator('tr.srv-row')).toHaveCount(all);
  // Другое значение — терминал; «×» снимает.
  await log
    .locator('td:nth-child(2) .srv-val', { hasText: /^узел связи$/ })
    .first()
    .click();
  await expect(page.getByTestId('srv-mark')).toHaveText('узел связи ×');
  await page.getByTestId('srv-mark').click();
  await expect(page.getByTestId('srv-mark')).toHaveCount(0);
});

test('сервер, F6 «Лента»: дорожки по местам, полосы сеансов из журнала, метка → строка под лентой, ←/→, Enter — в журнал', async ({
  page,
}) => {
  await serverUp(page);
  await page.keyboard.press('F6');
  const tape = page.getByTestId('srv-tape');
  await expect(page.getByTestId('srv-title')).toHaveText('Лента 13.10.2009');
  for (const lane of ['кабинет руководителя', 'узел связи', 'координатор', 'техническая'])
    await expect(tape.locator('.srv-lane-name', { hasText: lane }).first()).toBeVisible();
  // Обзор суток с рамкой видимой части.
  await expect(page.getByTestId('srv-tape-frame')).toBeVisible();
  // Полосы сеансов — только из строк «вход» / «выход»; блокировка экрана — штриховкой.
  expect(await tape.locator('.srv-bar').count()).toBeGreaterThan(0);
  expect(await tape.locator('.srv-lock').count()).toBeGreaterThan(0);
  // Выхода в журнале нет — полоса до края, помечена.
  expect(await tape.locator('.srv-bar[data-open]').count()).toBeGreaterThan(0);
  // Щелчок по метке — строка журнала под лентой.
  const row = page.getByTestId('srv-tape-row');
  const mark = tape.locator('.srv-mk').first();
  await mark.click();
  await expect(mark).toHaveClass(/srv-mk-sel/);
  const first = (await row.textContent()) ?? '';
  expect(first).toMatch(/\d\d:\d\d:\d\d/);
  // → — соседняя метка по времени; ← — обратно.
  await page.keyboard.press('ArrowRight');
  await expect(row).not.toHaveText(first);
  await expect(page.getByTestId('pc-desktop')).toBeVisible();
  await page.keyboard.press('ArrowLeft');
  await expect(row).toHaveText(first);
  // Отмеченное значение — оранжевым и на ленте.
  await row.locator('.srv-val').first().click();
  await expect(page.getByTestId('srv-mark')).toBeVisible();
  expect(await tape.locator('.srv-mk.srv-on').count()).toBeGreaterThan(0);
  // Enter — эта строка в журнале, обведена.
  const time = (first.match(/\d\d:\d\d:\d\d/) ?? [''])[0];
  await page.keyboard.press('Enter');
  await expect(page.getByTestId('srv-log')).toBeVisible();
  await expect(page.getByTestId('srv-log').locator('tr.srv-row-focus')).toContainText(time);
  // То же мышью: двойной щелчок по метке — её строка в журнале.
  await page.keyboard.press('F6');
  await expect(tape).toBeVisible();
  await mark.dblclick();
  await expect(page.getByTestId('srv-log').locator('tr.srv-row-focus')).toContainText(time);
  // Колесо над лентой меняет масштаб: рамка в обзоре становится уже.
  await page.keyboard.press('F6');
  const frame = page.getByTestId('srv-tape-frame');
  const before = (await frame.boundingBox())?.width ?? 0;
  const box = await tape.boundingBox();
  if (!box) throw new Error('нет ленты');
  await page.mouse.move(box.x + box.width * 0.6, box.y + 160);
  await page.mouse.wheel(0, -300);
  await expect.poll(async () => (await frame.boundingBox())?.width ?? 0).toBeLessThan(before);
});

test('сеансы пользователей: код 07 — нет; 02 — без файлов; 05 — сеанс и папка «Экспорты»', async ({
  page,
}) => {
  await grant(page, DISC);
  await pcUp(page);
  await icon(page, SERVER).dblclick();
  await page.getByTestId('srv-menu-sessions').click();
  const code = page.getByTestId('srv-code');
  const msg = page.getByTestId('srv-msg');
  await code.fill('07');
  await page.getByTestId('srv-code-open').click();
  await expect(msg).toHaveText('Такого кода нет.');
  await code.fill('02');
  await page.getByTestId('srv-code-open').click();
  await expect(msg).toContainText('Сохранённых файлов');
  await code.fill('05');
  await page.getByTestId('srv-code-open').click();
  await expect(page.getByTestId('srv-session')).toContainText('координатор программы');
  await page.getByTestId('srv-file-L389').click();
  await expect(page.getByTestId('srv-export')).toHaveAttribute('data-material', 'L389');
  await expect(sheet(page, 'L387')).toHaveCount(0);
});

test('код сеанса: неверные подряд — поле не ждёт (NP-A, автор 21.11)', async ({ page }) => {
  await grant(page, DISC);
  await pcUp(page);
  await icon(page, SERVER).dblclick();
  await page.getByTestId('srv-menu-sessions').click();
  for (const c of ['11', '12', '13', '14']) {
    await page.getByTestId('srv-code').fill(c);
    await page.getByTestId('srv-code-open').click();
    await expect(page.getByTestId('srv-msg')).not.toHaveText('');
    await expect(page.getByTestId('srv-msg')).not.toContainText('Повторите через');
  }
  await expect(page.getByTestId('srv-code')).toBeEnabled();
});

test('архив номеров газеты: много неоцифрованных дат подряд — поле не ждёт (NP-A)', async ({
  page,
}) => {
  await pcUp(page);
  await icon(page, 'Браузер').dblclick();
  for (let d = 1; d <= 12; d++) {
    await page.getByTestId('pc-news-date').fill(`${String(d).padStart(2, '0')}.01.2001`);
    await page.getByTestId('pc-news-open').click();
    await expect(page.getByTestId('pc-news-msg')).toHaveText('Выпуск за эту дату не оцифрован.');
  }
  await expect(page.getByTestId('pc-news-date')).toBeEnabled();
});

test('браузер: архив номеров — дата выпуска; неоцифрованная дата — отказ', async ({ page }) => {
  await pcUp(page);
  await icon(page, 'Браузер').dblclick();
  await expect(page.getByTestId('pc-web')).toContainText('Выпуск открывается по дате');
  await page.getByTestId('pc-news-date').fill('12.12.1987');
  await page.getByTestId('pc-news-open').click();
  await expect(page.getByTestId('pc-news-msg')).toHaveText('Выпуск за эту дату не оцифрован.');
  await page.getByTestId('pc-news-date').fill('14-10-2009');
  await page.getByTestId('pc-news-open').click();
  await expect(page.getByTestId('pc-issue')).toContainText('14.10.2009');
  await expect(page.getByTestId('pc-web')).toHaveAttribute('data-material', 'L833');
  // Выпуск — на компьютере, не на стене.
  await page.keyboard.press('Escape');
  await expect(sheet(page, 'L833')).toHaveCount(0);
});

test('из поиска — программа сервера открыта на нужном разделе', async ({ page }) => {
  await grant(page, [...DISC, 'ПАРОЛЬ | сервер объекта: сеансы пользователей | 05']);
  await page.getByTestId('search-tab').click();
  await page.getByTestId('search-input').fill('сеансов пользователя 05');
  await page.getByTestId('search-L387').locator('.search-hit').first().click();
  await expect(page.getByTestId('srv-session')).toBeVisible();
});

test('окна меняют размер за угол; не меньше 460×300', async ({ page }) => {
  await grant(page, DISC);
  await pcUp(page);
  await icon(page, SERVER).dblclick();
  const win = page.getByTestId(`lap-win-${SERVER}`);
  const before = await win.boundingBox();
  const g = await win.getByTestId('lap-resize-se').boundingBox();
  if (!before || !g) throw new Error('нет окна');
  await page.mouse.move(g.x + 5, g.y + 5);
  await page.mouse.down();
  await page.mouse.move(g.x - 2000, g.y - 2000, { steps: 6 });
  await page.mouse.up();
  const small = await win.boundingBox();
  if (!small) throw new Error('нет окна');
  expect(small.width).toBeLessThan(before.width);
  // Минимум: 460×300 логических px экрана (на экране — с масштабом монитора).
  const scale = before.width / 1156;
  expect(small.width).toBeGreaterThan(455 * scale);
  expect(small.height).toBeGreaterThan(295 * scale);
});
