import type { Page } from '@playwright/test';
import {
  deskSettled,
  expect,
  must,
  START,
  savedPut,
  at as scr,
  sheet,
  spotTag,
  test,
  toWall,
} from './fixtures.ts';

// Новое дело, как у игрока: конверты архива опечатаны (A-260).
test.use({ sealed: true });

type Pt = { x: number; y: number };
const desk = (page: Page) =>
  page.evaluate(() => (window as unknown as { __desk?: unknown }).__desk !== undefined);
const grab = (page: Page, id: string) =>
  page.evaluate(
    (i) => (window as unknown as { __desk: { grab(id: string): Pt | null } }).__desk.grab(i),
    id,
  );
const pieces = (page: Page) =>
  page.evaluate(() =>
    (
      window as unknown as { __desk: { pieces(): { id: string; x: number; z: number }[] } }
    ).__desk.pieces(),
  );
/** Что на столе, кроме стартовой стопки 01–07 (ST-B: она лежит с начала дела, тут не о ней). */
const ids = async (page: Page) =>
  (await pieces(page))
    .map((q) => q.id)
    .filter((id) => !START.includes(id) && id !== '04')
    .sort();

/**
 * Открыть со стола (FM-B, DC-B; автор 25.11 — папку тоже в руки): папку или короб вещдоков — в руки
 * и открыть: из рук уходит, листы стопкой (устройства) — на столе.
 */
async function spill(page: Page, id: string, close = true) {
  const saved = savedPut(page);
  if (id === 'seized') {
    // За верх: перед коробом может лежать стопка листов — щелчок в середину взял бы лист (took.ts).
    const box = must(await page.getByTestId(`container-${id}`).boundingBox(), 'box');
    await page.mouse.click(box.x + box.width / 2, box.y + box.height * 0.15);
  } else {
    // Папки лежат стопкой — берут за бирку на видимой полоске (T-34g).
    await spotTag(page, id).click();
  }
  await expect(page.getByTestId('held')).toHaveAttribute(
    'aria-label',
    id === 'seized' ? /^Короб вещдоков/ : /^Папка/,
  );
  await page.getByTestId('envelope-open').dispatchEvent('click');
  // Папка: открыл — сразу чтение с первого листа (автор 27.11); закрыли — прочитанный на стене.
  if (id !== 'seized') {
    await expect(page.getByTestId('viewer')).toBeVisible();
    if (!close) {
      await saved;
      return;
    }
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('viewer')).toBeHidden();
  }
  await expect(page.getByTestId('held')).toBeHidden();
  await saved;
  await expect(page.getByTestId(`container-${id}`)).toHaveCount(0);
}

test('3D-стол (DC-B): конверт — стопкой на стол; читать подряд; прочитанное — на стену группой, оставленное — на столе; после перезагрузки так же', async ({
  page,
}) => {
  await expect.poll(() => desk(page)).toBe(true);
  // С начала дела на столе — газета (автор 25.11).
  await expect.poll(() => ids(page)).toEqual([]);
  // Открыли папку — сразу верхний лист (30), «1 из 7»; под ним стопка уже на столе.
  await spill(page, 'protocols', false);
  const all = ['30', '31', '32', '33', '34', '35', '36'];
  await expect.poll(() => ids(page)).toEqual(all);
  await expect(page.getByTestId('wall-n:archive-protocols')).toHaveCount(0);
  await expect(page.getByTestId('inbox-30')).toHaveCount(0);
  // Стопка: все листы в одном месте, первый по описи — сверху.
  await page.waitForTimeout(1200);
  const ps = (await pieces(page)).filter((q) => all.includes(q.id));
  const spread = Math.max(...ps.map((q) => q.x)) - Math.min(...ps.map((q) => q.x));
  expect(spread).toBeLessThan(0.02);

  await expect(page.getByTestId('viewer')).toHaveAttribute('data-material', '30');
  await expect(page.getByTestId('desk-run-count')).toHaveText('Документ 1 из 7');
  await page.getByTestId('desk-next').click();
  await expect(page.getByTestId('desk-run-count')).toHaveText('Документ 2 из 7');
  // Второй (31) — «▼ На стол» (BT-A): лист ложится на стол, сразу приходит следующий (32).
  await expect(page.getByTestId('desk-keep')).toHaveText(/^▼\s*На стол$/);
  await page.getByTestId('desk-keep').click();
  await expect(page.getByTestId('desk-run-count')).toHaveText('Документ 3 из 7');
  await expect(page.getByTestId('viewer')).toHaveAttribute('data-material', '32');

  // Закрыли: 30 и 32 — на стене под ярлыком конверта; 31 и непрочитанные — на столе.
  const filed = savedPut(page);
  await page.keyboard.press('Escape');
  await filed;
  await expect.poll(() => ids(page)).toEqual(['31', '33', '34', '35', '36']);
  await page.reload();
  await expect.poll(() => desk(page)).toBe(true);
  await expect.poll(() => ids(page)).toEqual(['31', '33', '34', '35', '36']);
  await toWall(page);
  await expect(page.getByTestId('wall-n:archive-protocols')).toBeVisible();
  await expect(sheet(page, '30')).toBeVisible();
  await expect(sheet(page, '32')).toBeVisible();
  await expect(sheet(page, '31')).toHaveCount(0);
});

test('3D-стол: лист двигается и остаётся после перезагрузки; дотащили до стены — висит, где отпустили', async ({
  page,
}) => {
  // Два протягивания мышью по 15 и 25 шагов: без видеокарты каждый шаг — кадр стола около 0,25 с,
  // весь тест — 27–30 с, вплотную к общему пределу (замер 16.12; на видеокарте — секунды).
  test.slow();
  await spill(page, 'protocols');
  await page.waitForTimeout(1200);
  // Верхний лист стопки (30 прочитан при открытии и на стене) — протянуть по столу.
  await deskSettled(page);
  const a = must(await grab(page, '31'), 'a');
  expect(a).not.toBeNull();
  const before = must(
    (await pieces(page)).find((q) => q.id === '31'),
    'лист 31 до',
  );
  const moved = savedPut(page);
  await page.mouse.move(a.x, a.y);
  await page.mouse.down();
  // По свободному столу — на 8 см влево и 6 см от себя (раскрытая папка лежит правее стопки закрытых,
  // T-34g; прежде тянули на 160 px влево — там теперь стопка папок, сквозь неё лист не идёт).
  const free = await page.evaluate(() => {
    const d = (
      window as unknown as {
        __desk: {
          desk(x: number, z: number): { x: number; y: number };
          pieces(): { id: string; x: number; z: number }[];
        };
      }
    ).__desk;
    const q = d.pieces().find((x) => x.id === '31');
    if (!q) return null;
    const from = d.desk(q.x, q.z);
    const to = d.desk(q.x - 0.08, q.z - 0.06);
    return { dx: to.x - from.x, dy: to.y - from.y };
  });
  const by = must(free, 'сдвиг по столу');
  await page.mouse.move(a.x + by.dx, a.y + by.dy, { steps: 15 });
  await page.waitForTimeout(400);
  await page.mouse.up();
  await moved;
  const after = must(
    (await pieces(page)).find((q) => q.id === '31'),
    'лист 31 после',
  );
  expect(Math.hypot(after.x - before.x, after.z - before.z)).toBeGreaterThan(0.05);
  await page.reload();
  await expect.poll(() => desk(page)).toBe(true);
  await expect
    .poll(async () => (await pieces(page)).find((q) => q.id === '31')?.x)
    .toBeCloseTo(after.x, 4);

  // На стену: дотащить за задний край стола — висит там, со стола ушёл.
  await page.waitForTimeout(600);
  await deskSettled(page);
  const b = must(await grab(page, '31'), 'b');
  const hung = savedPut(page);
  await page.mouse.move(b.x, b.y);
  await page.mouse.down();
  await page.mouse.move(683, 200, { steps: 25 });
  await page.waitForTimeout(400);
  await page.mouse.up();
  await page.waitForTimeout(1000);
  await hung;
  await expect.poll(async () => (await pieces(page)).some((q) => q.id === '31')).toBe(false);
  await toWall(page);
  await expect(sheet(page, '31')).toBeVisible();
});

test('отпустили раньше, чем успел кадр: лист уходит туда, где отпустили, — на стену и по столу', async ({
  page,
}) => {
  await spill(page, 'protocols');
  await page.waitForTimeout(1200);
  await deskSettled(page);
  // Движение и отпускание — одним разом, без кадра между ними (долгий кадр на слабой машине):
  // раньше лист оставался там, где его застал прошлый кадр, и на стену не уходил.
  const flick = async (id: string, to: { x: number; y: number }) => {
    const at = must(await grab(page, id), id);
    await page.mouse.move(at.x, at.y);
    await page.mouse.down();
    await page.evaluate((p) => {
      const ev = (type: string, buttons: number) =>
        window.dispatchEvent(
          new PointerEvent(type, { clientX: p.x, clientY: p.y, buttons, bubbles: true }),
        );
      ev('pointermove', 1);
      ev('pointerup', 0);
    }, to);
    await page.mouse.up();
  };
  // По столу: на 8 см влево и 6 см от себя.
  const before = must(
    (await pieces(page)).find((q) => q.id === '31'),
    'лист 31 до',
  );
  const from = must(await grab(page, '31'), 'откуда');
  const by = must(
    await page.evaluate(() => {
      const d = (
        window as unknown as {
          __desk: {
            desk(x: number, z: number): { x: number; y: number };
            pieces(): { id: string; x: number; z: number }[];
          };
        }
      ).__desk;
      const q = d.pieces().find((x) => x.id === '31');
      if (!q) return null;
      const a = d.desk(q.x, q.z);
      const b = d.desk(q.x - 0.08, q.z - 0.06);
      return { dx: b.x - a.x, dy: b.y - a.y };
    }),
    'сдвиг по столу',
  );
  const moved = savedPut(page);
  await flick('31', { x: from.x + by.dx, y: from.y + by.dy });
  await moved;
  const after = must(
    (await pieces(page)).find((q) => q.id === '31'),
    'лист 31 после',
  );
  expect(Math.hypot(after.x - before.x, after.z - before.z)).toBeGreaterThan(0.05);
  // На стену: мышь сразу у доски.
  await page.waitForTimeout(600);
  await deskSettled(page);
  const hung = savedPut(page);
  await flick('31', { x: 683, y: 200 });
  await hung;
  await expect.poll(async () => (await pieces(page)).some((q) => q.id === '31')).toBe(false);
  await toWall(page);
  await expect(sheet(page, '31')).toBeVisible();
});

test('3D-стол: «Осмотр места» — папка стопкой; пакет «Изъятое» — все пять устройств на столе; телефон — в руки', async ({
  page,
}) => {
  await spill(page, 'scene');
  // Первый лист (22) прочитан при открытии — на стене.
  // Лист 21 (голосовая почта) в конверте больше не лежит: он письмом в почте компьютера (этап 10, A-290).
  const sheets = ['18', '19', '20', '23', '25', '26', '27', '51'];
  await expect.poll(() => ids(page)).toEqual(sheets);
  await spill(page, 'seized');
  const devices = ['24', '47', '48', '49', '50'];
  await expect.poll(() => ids(page)).toEqual([...sheets, ...devices].sort());
  await expect(page.getByTestId('device-48')).toHaveCount(0);
  // Устройства долетают из пакета не сразу.
  await page.waitForTimeout(2500);
  // Щелчок по телефону на столе — он в руках.
  await deskSettled(page);
  const t = must(await grab(page, '48'), 't');
  await page.mouse.click(t.x, t.y);
  await expect(page.getByTestId('held')).toBeVisible();
  await page.waitForTimeout(1500);
  await page.keyboard.press('Escape');
});

test('устройство проходит мимо другого (автор 26.11): приёмник — вперёд через ноутбук', async ({
  page,
}) => {
  await spill(page, 'seized');
  await page.waitForTimeout(1200);
  await deskSettled(page);
  const at = async (id: string) => (await pieces(page)).find((q) => q.id === id);
  const laptop = must(await at('47'), 'laptop');
  const radio0 = must(await at('50'), 'radio0');
  expect(radio0.z < laptop.z).toBe(true);
  const g = must(await grab(page, '50'), 'g');
  const saved = savedPut(page);
  await page.mouse.move(g.x, g.y);
  await page.mouse.down();
  await page.mouse.move(g.x - 40, g.y + 170, { steps: 20 });
  await page.waitForTimeout(300);
  await page.mouse.up();
  await saved;
  const radio = must(await at('50'), 'radio');
  // Прошёл мимо ноутбука и встал перед ним, а не упёрся сзади.
  expect(radio.z).toBeGreaterThan(laptop.z);
});

test('потеря изображения 3D (RV-11): плашка «обновите страницу»; вернул браузер — плашки нет', async ({
  page,
}) => {
  type R = { forceContextLoss(): void; forceContextRestore(): void };
  const lose = (restore: boolean) =>
    page.evaluate((r) => {
      const gl = (window as unknown as { __gl?: R[] }).__gl?.[0];
      if (!gl) return false;
      if (r) gl.forceContextRestore();
      else gl.forceContextLoss();
      return true;
    }, restore);
  await expect
    .poll(() => page.evaluate(() => (window as unknown as { __gl?: unknown[] }).__gl?.length ?? 0))
    .toBeGreaterThan(0);
  expect(await lose(false)).toBe(true);
  await expect(page.getByTestId('gl-lost')).toContainText('Обновить страницу');
  await lose(true);
  await expect(page.getByTestId('gl-lost')).toBeHidden();
});

test('вещь взяли и положили — плашки «изображение пропало» нет (проверка Fable)', async ({
  page,
}) => {
  await page.getByTestId('container-seized').click();
  await expect(page.getByTestId('held')).toBeVisible();
  await page.waitForTimeout(1500);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toBeHidden();
  await page.waitForTimeout(2500);
  await expect(page.getByTestId('gl-lost')).toHaveCount(0);
});

test('окно стало меньше (вышли из F11, RV-3): ручка у края — в кадре и берётся', async ({
  page,
}) => {
  await page.setViewportSize({ width: 1920, height: 1080 });
  await spill(page, 'seized');
  await page.waitForTimeout(1200);
  await deskSettled(page);
  const g = must(await grab(page, '49'), 'g');
  const saved = savedPut(page);
  await page.mouse.move(g.x, g.y);
  await page.mouse.down();
  // К ближнему краю большого окна.
  await page.mouse.move(g.x, 1065, { steps: 40 });
  await page.waitForTimeout(1000);
  await page.mouse.up();
  await saved;
  // Вышли из полноэкранного: окно ниже (панель браузера).
  await page.setViewportSize({ width: 1920, height: 900 });
  await expect
    .poll(async () => {
      const p = await grab(page, '49');
      return !!p && p.x > 0 && p.x < 1920 && p.y > 0 && p.y < 900;
    })
    .toBe(true);
  await deskSettled(page);
  const t = must(await grab(page, '49'), 'ручка 49');
  await page.mouse.click(t.x, t.y);
  await expect(page.getByTestId('held')).toBeVisible();
});

const folders = (page: Page) =>
  page.evaluate(
    () =>
      (
        window as unknown as { __desk?: { folders(): { id: string; x: number; z: number }[] } }
      ).__desk?.folders() ?? [],
  );

test('пока читают только что открытую папку — на столе она закрыта; закрыли лист — открыта, листы на ней (автор 27.11)', async ({
  page,
}) => {
  await spill(page, 'protocols', false);
  // Под листом на столе — та же закрытая папка: раскладки не видно.
  await expect(page.getByTestId('container-protocols')).toHaveCount(1);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('viewer')).toBeHidden();
  await expect(page.getByTestId('container-protocols')).toHaveCount(0);
  await expect
    .poll(async () => (await folders(page)).map((f) => f.id))
    .toEqual(['folder:protocols']);
});

test('папка — вещь стола (автор 27.11): тянут папку — едут листы на ней; лист — один; на стену не уходит; после перезагрузки там же', async ({
  page,
}) => {
  // Три протяжки и перезагрузка: на машине CI (программная графика) дольше 30 с.
  test.slow();
  // Соседние папки открыты — закрытых на столе больше нет (они преграда), есть куда тянуть. Папка
  // раскрыта «книгой» 49 см (прогон, этап 7; T-39c): рядом с закрытой ей двигаться некуда — тест
  // переписан: прежде хватало открыть одну соседнюю.
  await spill(page, 'bunker');
  await spill(page, 'scene');
  await spill(page, 'protocols');
  await page.waitForTimeout(1200);
  await deskSettled(page);
  const sheetsOn = ['31', '32', '33', '34', '35', '36'];
  const at = async () => new Map((await pieces(page)).map((q) => [q.id, q]));
  const before = must(await at(), 'before');
  const f0 = (await folders(page)).find((f) => f.id === 'folder:protocols');
  // Тянуть папку (за край, что не под листами).
  const g = must(await grab(page, 'folder:protocols'), 'g');
  expect(g).not.toBeNull();
  const moved = savedPut(page);
  await page.mouse.move(g.x, g.y);
  await page.mouse.down();
  // К середине стола. Сдвиги заданы в точках окна 1366 × 768; на другом окне — та же часть стола.
  const [sx, sy] = scr(page, 1, 1);
  await page.mouse.move(g.x - 260 * sx, g.y - 60 * sy, { steps: 25 });
  await page.waitForTimeout(400);
  await page.mouse.up();
  await moved;
  const f1 = (await folders(page)).find((f) => f.id === 'folder:protocols');
  const dx = (f1?.x ?? 0) - (f0?.x ?? 0);
  const dz = (f1?.z ?? 0) - (f0?.z ?? 0);
  expect(Math.hypot(dx, dz)).toBeGreaterThan(0.05);
  const after = must(await at(), 'after');
  for (const id of sheetsOn) {
    expect(after.get(id)?.x ?? 0).toBeCloseTo((before.get(id)?.x ?? 0) + dx, 3);
    expect(after.get(id)?.z ?? 0).toBeCloseTo((before.get(id)?.z ?? 0) + dz, 3);
  }
  // Лист тянут — едет один.
  await page.waitForTimeout(600);
  await deskSettled(page);
  const s = must(await grab(page, '31'), 's');
  const one = savedPut(page);
  await page.mouse.move(s.x, s.y);
  await page.mouse.down();
  // Вправо и к игроку: дальше от игрока — короба у стены, лист встал бы рядом с ними, почти где был
  // («книга» шире прежней папки и после протяжки лежит ближе к коробам).
  await page.mouse.move(s.x + 120 * sx, s.y + 80 * sy, { steps: 15 });
  await page.waitForTimeout(400);
  await page.mouse.up();
  await one;
  const next = await at();
  expect(Math.hypot((next.get('31')?.x ?? 0) - (after.get('31')?.x ?? 0), 1e-9)).toBeGreaterThan(
    0.02,
  );
  expect(next.get('32')?.x ?? 0).toBeCloseTo(after.get('32')?.x ?? 0, 4);
  // Папку — к стене: не уходит, остаётся на столе.
  await page.waitForTimeout(600);
  await deskSettled(page);
  const h = must(await grab(page, 'folder:protocols'), 'h');
  await page.mouse.move(h.x, h.y);
  await page.mouse.down();
  await page.mouse.move(...scr(page, 683, 150), { steps: 25 });
  await page.waitForTimeout(400);
  await page.mouse.up();
  await page.waitForTimeout(800);
  await expect.poll(async () => (await folders(page)).length).toBe(3);
  await toWall(page);
  await expect(sheet(page, '33')).toHaveCount(0);
  await page.keyboard.press('ArrowDown');
  // После перезагрузки — там же.
  const mine = async () => (await folders(page)).find((f) => f.id === 'folder:protocols');
  const f2 = must(await mine(), 'f2');
  await page.reload();
  await expect.poll(async () => (await mine())?.x).toBeCloseTo(f2.x, 4);
});

type M = { id: string; mode: string; cy: number; dist: number };
/** Записывать положение вещей стола каждый кадр, мс (проверка движения по кадрам). */
const sample = (page: Page, ms: number) =>
  page.evaluate((ms) => {
    const w = window as unknown as { __desk: { motion(): M[] }; __frames?: M[][] };
    w.__frames = [];
    const end = performance.now() + ms;
    const tick = () => {
      w.__frames?.push(w.__desk.motion());
      if (performance.now() < end) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }, ms);
const frames = (page: Page) =>
  page.evaluate(() => (window as unknown as { __frames: M[][] }).__frames);

test.describe('движение по кадрам (автор 27.11)', () => {
  test.use({ reducedMotion: 'no-preference' });

  test('папку отпустили — листы ложатся вместе с ней, не догоняют', async ({ page }) => {
    // Одна раскрытая папка: вторая теперь ложится внахлёст с первой (места раскрытых папок на столе
    // кадра комнаты, T-34g), и листы верхней лежат выше на толщину чужой стопки — унесли папку,
    // они опускаются на неё. Это не «догоняют», проверка — про папку со своей стопкой.
    await spill(page, 'protocols');
    await page.waitForTimeout(1500);
    await deskSettled(page);
    const g = must(await grab(page, 'folder:protocols'), 'g');
    await page.mouse.move(g.x, g.y);
    await page.mouse.down();
    await page.mouse.move(g.x - 200, g.y - 50, { steps: 20 });
    await page.waitForTimeout(500);
    await sample(page, 900);
    await page.mouse.up();
    await page.waitForTimeout(1200);
    const fr = await frames(page);
    // Высота листа над папкой — та же в каждом кадре укладки (±1 px округления).
    const gap = (f: M[], id: string) =>
      (f.find((m) => m.id === id)?.cy ?? 0) - (f.find((m) => m.id === 'folder:protocols')?.cy ?? 0);
    for (const id of ['31', '33', '36']) {
      const gaps = fr.map((f) => gap(f, id));
      expect(Math.max(...gaps) - Math.min(...gaps)).toBeLessThanOrEqual(2);
    }
  });

  test('окно меняется — вещи стола на своих местах в каждом кадре, не доезжают', async ({
    page,
  }) => {
    await page.setViewportSize({ width: 1920, height: 1080 });
    await spill(page, 'protocols');
    await page.waitForTimeout(1500);
    await sample(page, 1200);
    for (const h of [1040, 1000, 960, 920, 880]) {
      await page.setViewportSize({ width: 1920, height: h });
      await page.waitForTimeout(40);
    }
    await page.waitForTimeout(1300);
    const lag = (await frames(page)).map((f) =>
      Math.max(0, ...f.filter((m) => m.mode === 'rest').map((m) => m.dist)),
    );
    expect(Math.max(...lag)).toBeLessThanOrEqual(1);
  });
});
