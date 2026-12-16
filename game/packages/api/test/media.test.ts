import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { type Material, MEDIA, NOTEBOOK_MEDIA_DIR, PROPS, ROOM_MEDIA_DIR } from '@bunker/shared';
import { afterAll, beforeAll, beforeEach, describe, expect, inject, it } from 'vitest';
import { createApp } from '../src/app.ts';
import { connectDb, type Db, migrateDb, playerProgress, playerState } from '../src/db/client.ts';

const dir = mkdtempSync(join(tmpdir(), 'bunker-media-'));
const sticker = MEDIA['sticker-47']?.path ?? '';
mkdirSync(join(dir, dirname(sticker)), { recursive: true });
writeFileSync(join(dir, sticker), 'PNG-0123456789');
// Черновик рядом — его в списке нет, отдавать нельзя (A-226).
writeFileSync(join(dir, dirname(sticker), 'P-A_Z2_sticker_v1.png'), 'утечка');

// Кадры комнаты (T-34): кадр стола и черновик рядом с ним.
mkdirSync(join(dir, ROOM_MEDIA_DIR), { recursive: true });
writeFileSync(join(dir, ROOM_MEDIA_DIR, 'room_on.webp'), 'WEBP-room');
writeFileSync(join(dir, ROOM_MEDIA_DIR, 'pd_3.png'), 'PNG-depth');
writeFileSync(join(dir, ROOM_MEDIA_DIR, 'lite.json'), '{"size":[5184,2592]}');
writeFileSync(join(dir, ROOM_MEDIA_DIR, 'light_on.png'), 'PNG-light');
// Карта света стола (T-38) и глубина кадра рядом с ней (в игру не идёт).
writeFileSync(join(dir, ROOM_MEDIA_DIR, 'desk_off.png'), 'PNG-desk');
writeFileSync(join(dir, ROOM_MEDIA_DIR, 'desk_d.png'), 'утечка');
writeFileSync(join(dir, ROOM_MEDIA_DIR, 'lite_pre40.json'), 'утечка');
// Живые части (T-36): участки кадров и то, что в игру не идёт (диск демо, запасной лист).
for (const n of ['chain_fg_on.png', 'tray_off_d1.webp', 'key_on_rg.webp', 'lq_led_off_8.webp'])
  writeFileSync(join(dir, ROOM_MEDIA_DIR, n), `LIVE-${n}`);
for (const n of ['disc_on.webp', 'tray_on_d2.webp', 'chain_fg_on.webp', 'dev_on_a.webp'])
  writeFileSync(join(dir, ROOM_MEDIA_DIR, n), 'утечка');
writeFileSync(join(dir, ROOM_MEDIA_DIR, 'room_on_backup.webp'), 'утечка');
writeFileSync(join(dir, ROOM_MEDIA_DIR, 'index.html'), 'утечка');
// Фактура пробки — общая карта демо в соседней папке `tex`; остальные карты оттуда наружу не идут.
mkdirSync(join(dir, ROOM_MEDIA_DIR, '../tex'), { recursive: true });
writeFileSync(join(dir, ROOM_MEDIA_DIR, '../tex/cork_d.jpg'), 'JPG-cork');
writeFileSync(join(dir, ROOM_MEDIA_DIR, '../tex/cork_a.jpg'), 'утечка');

// Блокнот следователя (T-41): страница книжки и задание рядом с ней, которое отдавать нельзя.
mkdirSync(join(dir, NOTEBOOK_MEDIA_DIR), { recursive: true });
writeFileSync(join(dir, NOTEBOOK_MEDIA_DIR, 'notebook_page_low.png'), 'PNG-notebook');
writeFileSync(join(dir, NOTEBOOK_MEDIA_DIR, 'NOTEBOOK_VSCODE_TASK.md'), 'утечка');

// Знак бюро для экрана компьютера следователя (ART-95) и соседний файл, который отдавать нельзя.
mkdirSync(join(dir, 'design_ui/letter'), { recursive: true });
writeFileSync(join(dir, 'design_ui/letter/mark.png'), 'PNG-mark');
writeFileSync(join(dir, 'design_ui/letter/letterhead.png'), 'утечка');

// Значки телефона 48 (ART-105) и соседний файл, который отдавать нельзя.
mkdirSync(join(dir, 'design_ui/pc/icons/phone'), { recursive: true });
writeFileSync(join(dir, 'design_ui/pc/icons/phone/calllog.png'), 'PNG-calllog');
writeFileSync(join(dir, 'design_ui/pc/icons/phone/draft.png'), 'утечка');

// Карты вещей в руках (T-37): набор ноутбука, его наклейка рядом и то, что наружу не идёт.
const laptop = PROPS['laptop-47'].dir;
for (const set of ['pack', 'pack_low']) {
  mkdirSync(join(dir, laptop, set), { recursive: true });
  writeFileSync(join(dir, laptop, set, 'lid_a.jpg'), `JPG-${set}`);
}
mkdirSync(join(dir, laptop, 'src'), { recursive: true });
writeFileSync(join(dir, laptop, 'src', 'lid_a.jpg'), 'утечка');
writeFileSync(join(dir, laptop, '_maps_report.json'), 'утечка');
writeFileSync(join(dir, laptop, '../../sticker_47_v4_rgba_low.png'), 'PNG-sticker');
writeFileSync(join(dir, laptop, '../../shot_final.png'), 'утечка');
// Карты папки дела (T-39): два набора и описание рядом, которое отдавать нельзя.
for (const set of ['full', 'low']) {
  mkdirSync(join(dir, 'probes/3d/casefolder/textures', set), { recursive: true });
  writeFileSync(join(dir, 'probes/3d/casefolder/textures', set, 'front2_a.webp'), `WEBP-${set}`);
}
writeFileSync(join(dir, 'probes/3d/casefolder/textures/maps.json'), '{}');
mkdirSync(join(dir, PROPS['recorder-462'].dir, 'pack'), { recursive: true });
writeFileSync(join(dir, PROPS['recorder-462'].dir, 'pack', 'cass_a.jpg'), 'JPG-cassette');

const mat = (id: string): Material => ({
  id,
  title: id,
  placement: id === '47' ? 'evidence' : 'desk',
  kind: 'sheet',
  body: `# ${id}\n`,
  sourceFile: `${id}__x.md`,
});
const materials = [mat('01'), mat('47')];

let db: Db;
let close: () => Promise<void>;
beforeAll(async () => {
  ({ db, close } = connectDb(inject('databaseUrl')));
  await migrateDb(db);
});
afterAll(async () => close());
beforeEach(async () => {
  await db.delete(playerProgress);
  await db.delete(playerState);
});

const app = (mediaDir = dir) => createApp({ db, materials, production: false, mediaDir });
/** Ноутбук (47) пришёл из камеры хранения (SD5-A). */
const withLaptop = async (a: ReturnType<typeof app>) => {
  await a.request('/api/dev/delivery', { method: 'POST' });
  return a;
};

describe('медиа из bunker-media (T-…; RV-67)', () => {
  it('файл из списка — с типом, когда его вещь у игрока', async () => {
    const a = await withLaptop(app());
    const res = await a.request('/api/media/sticker-47');
    expect(res.status).toBe(200);
    expect(res.headers.get('content-type')).toBe('image/png');
    expect(res.headers.get('accept-ranges')).toBe('bytes');
    expect(await res.text()).toBe('PNG-0123456789');
  });

  it('вещи у игрока ещё нет — 404 (P-10)', async () => {
    expect((await app().request('/api/media/sticker-47')).status).toBe(404);
  });

  it('Range: кусок файла — 206 с Content-Range; за концом — 416', async () => {
    const a = await withLaptop(app());
    const part = await a.request('/api/media/sticker-47', { headers: { range: 'bytes=4-7' } });
    expect(part.status).toBe(206);
    expect(part.headers.get('content-range')).toBe('bytes 4-7/14');
    expect(await part.text()).toBe('0123');
    const tail = await a.request('/api/media/sticker-47', { headers: { range: 'bytes=-4' } });
    expect(await tail.text()).toBe('6789');
    const out = await a.request('/api/media/sticker-47', { headers: { range: 'bytes=99-' } });
    expect(out.status).toBe(416);
  });

  it('чего нет в списке — 404: ни черновик по имени, ни путь, ни свойство объекта', async () => {
    const a = await withLaptop(app());
    for (const p of [
      '/api/media/P-A_Z2_sticker_v1.png',
      '/api/media/..%2F..%2Fpackage.json',
      '/api/media/constructor',
      '/api/media/toString',
    ])
      expect((await a.request(p)).status).toBe(404);
  });

  it('нет папки медиа (CI) — 404, игра рисует заглушку', async () => {
    const a = await withLaptop(app(join(dir, 'нет')));
    expect((await a.request('/api/media/sticker-47')).status).toBe(404);
  });
});

describe('кадры комнаты следователя (T-34)', () => {
  it('файл из белого списка имён — с типом, любому вошедшему: к материалу дела не привязан', async () => {
    const res = await app().request('/api/room/room_on.webp');
    expect(res.status).toBe(200);
    expect(res.headers.get('content-type')).toBe('image/webp');
    expect(await res.text()).toBe('WEBP-room');
    const depth = await app().request('/api/room/pd_3.png');
    expect(depth.headers.get('content-type')).toBe('image/png');
    expect(await depth.text()).toBe('PNG-depth');
  });

  it('описание кадров и карта света доски — тоже из списка', async () => {
    const meta = await app().request('/api/room/lite.json');
    expect(meta.status).toBe(200);
    expect(meta.headers.get('content-type')).toBe('application/json');
    expect(await meta.json()).toEqual({ size: [5184, 2592] });
    const light = await app().request('/api/room/light_on.png');
    expect(light.headers.get('content-type')).toBe('image/png');
    const desk = await app().request('/api/room/desk_off.png');
    expect(desk.headers.get('content-type')).toBe('image/png');
    expect(await desk.text()).toBe('PNG-desk');
    expect((await app().request('/api/room/desk_d.png')).status).toBe(404);
    const cork = await app().request('/api/room/cork_d.jpg');
    expect(cork.headers.get('content-type')).toBe('image/jpeg');
    expect(await cork.text()).toBe('JPG-cork');
  });

  it('участки живых частей (T-36) — по своему правилу имён, с типом картинки', async () => {
    for (const [n, type] of [
      ['chain_fg_on.png', 'image/png'],
      ['tray_off_d1.webp', 'image/webp'],
      ['key_on_rg.webp', 'image/webp'],
      ['lq_led_off_8.webp', 'image/webp'],
    ] as const) {
      const res = await app().request(`/api/room/${n}`);
      expect(res.status, n).toBe(200);
      expect(res.headers.get('content-type')).toBe(type);
      expect(await res.text()).toBe(`LIVE-${n}`);
    }
    for (const n of ['disc_on.webp', 'tray_on_d2.webp', 'chain_fg_on.webp', 'dev_on_a.webp'])
      expect((await app().request(`/api/room/${n}`)).status, n).toBe(404);
  });

  it('чужое имя — 404: ни черновик из той же папки, ни страница демо, ни путь наружу', async () => {
    for (const p of [
      '/api/room/room_on_backup.webp',
      '/api/room/index.html',
      '/api/room/lite_pre40.json',
      '/api/room/lite.html',
      '/api/room/env_on_old.png',
      '/api/room/cork_a.jpg',
      '/api/room/..%2F..%2F..%2F..%2Fpackage.json',
      '/api/room/path_on_9.webp',
      '/api/room/constructor',
    ])
      expect((await app().request(p)).status).toBe(404);
  });

  it('блокнот следователя (T-41): фото книжки — любому вошедшему; соседние файлы — 404', async () => {
    const res = await app().request('/api/room/notebook_page_low.png');
    expect(res.status).toBe(200);
    expect(res.headers.get('content-type')).toBe('image/png');
    expect(await res.text()).toBe('PNG-notebook');
    // Файла нет (CI, чужая машина) — 404: книжка рисуется кодом.
    expect((await app().request('/api/room/notebook_cover.png')).status).toBe(404);
    for (const n of ['NOTEBOOK_VSCODE_TASK.md', 'notebook_page_low.webp', 'notebook_back.png'])
      expect((await app().request(`/api/room/${n}`)).status, n).toBe(404);
  });

  it('знак бюро для экрана компьютера (ART-95): по своему имени; нет файла и чужие имена — 404', async () => {
    const res = await app().request('/api/room/bureau_mark.png');
    expect(res.status).toBe(200);
    expect(res.headers.get('content-type')).toBe('image/png');
    expect(await res.text()).toBe('PNG-mark');
    // Малого знака нет (CI, чужая машина) — 404: кнопка «Бюро» рисует герб кодом.
    expect((await app().request('/api/room/bureau_mark_small.png')).status).toBe(404);
    for (const n of ['mark.png', 'letterhead.png', 'bureau_mark.webp', 'hasOwnProperty'])
      expect((await app().request(`/api/room/${n}`)).status, n).toBe(404);
  });

  it('значки телефона 48 (ART-105): по своим именам; нет файла и чужие имена — 404', async () => {
    const res = await app().request('/api/room/phone_ic_calllog.png');
    expect(res.status).toBe(200);
    expect(res.headers.get('content-type')).toBe('image/png');
    expect(await res.text()).toBe('PNG-calllog');
    // Файла нет (CI, чужая машина) — 404: значок рисуется кодом.
    expect((await app().request('/api/room/phone_ic_voicemail.png')).status).toBe(404);
    for (const n of ['phone_ic_draft.png', 'calllog.png', 'draft.png'])
      expect((await app().request(`/api/room/${n}`)).status, n).toBe(404);
  });

  it('нет папки медиа или самого файла — 404, игра рисует серую комнату', async () => {
    expect((await app(join(dir, 'нет')).request('/api/room/room_on.webp')).status).toBe(404);
    expect((await app().request('/api/room/room_off.webp')).status).toBe(404);
  });
});

describe('карты вещей в руках (T-37)', () => {
  it('карта набора — с типом, когда вещь у игрока; наклейка ноутбука — своим именем', async () => {
    const a = await withLaptop(app());
    for (const set of ['pack', 'pack_low']) {
      const res = await a.request(`/api/prop/laptop-47/${set}/lid_a.jpg`);
      expect(res.status, set).toBe(200);
      expect(res.headers.get('content-type')).toBe('image/jpeg');
      expect(await res.text()).toBe(`JPG-${set}`);
    }
    const st = await a.request('/api/prop/laptop-47/sticker/sticker_47_v4_rgba_low.png');
    expect(st.status).toBe(200);
    expect(st.headers.get('content-type')).toBe('image/png');
    expect(await st.text()).toBe('PNG-sticker');
  });

  it('вещи у игрока ещё нет — 404 (P-10): дата на кассете не утекает раньше коробки банка', async () => {
    expect((await app().request('/api/prop/laptop-47/pack/lid_a.jpg')).status).toBe(404);
    const a = await withLaptop(app());
    expect((await a.request('/api/prop/recorder-462/pack/cass_a.jpg')).status).toBe(404);
  });

  it('чужое имя — 404: ни исходники рядом, ни отчёт, ни снимок, ни путь наружу', async () => {
    const a = await withLaptop(app());
    for (const p of [
      '/api/prop/laptop-47/src/lid_a.jpg',
      '/api/prop/laptop-47/pack/_maps_report.json',
      '/api/prop/laptop-47/pack/..%2F_maps_report.json',
      '/api/prop/laptop-47/sticker/shot_final.png',
      '/api/prop/laptop-47/sticker/lid_a.jpg',
      '/api/prop/laptop-47/pack/LID_A.JPG',
      '/api/prop/constructor/pack/lid_a.jpg',
      '/api/prop/desk-47/pack/lid_a.jpg',
      '/api/prop/laptop-47/pack/lid_b.jpg',
    ])
      expect((await a.request(p)).status, p).toBe(404);
  });

  it('нет папки медиа (CI) — 404, модель рисует себя сама', async () => {
    const a = await withLaptop(app(join(dir, 'нет')));
    expect((await a.request('/api/prop/laptop-47/pack/lid_a.jpg')).status).toBe(404);
  });

  it('карты папки дела (T-39) — каждому игроку: папки на столе с первой минуты', async () => {
    for (const set of ['full', 'low']) {
      const res = await app().request(`/api/prop/casefolder/${set}/front2_a.webp`);
      expect(res.status, set).toBe(200);
      expect(res.headers.get('content-type')).toBe('image/webp');
      expect(await res.text()).toBe(`WEBP-${set}`);
    }
    for (const p of [
      '/api/prop/casefolder/low/front4_a.webp',
      '/api/prop/casefolder/low/maps.json',
      '/api/prop/casefolder/src/front2_a.webp',
      '/api/prop/casefolder/low/..%2Fmaps.json',
      '/api/prop/casefolder/low/front2_a.png',
      '/api/prop/casefolder/pack/front2_a.webp',
    ])
      expect((await app().request(p)).status, p).toBe(404);
    expect(
      (await app(join(dir, 'нет')).request('/api/prop/casefolder/low/front2_a.webp')).status,
    ).toBe(404);
  });
});
