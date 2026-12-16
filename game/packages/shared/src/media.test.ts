import { describe, expect, it } from 'vitest';
import {
  CASEFOLDER_BASE,
  isStub,
  MEDIA,
  pieceMedia,
  propFile,
  roomFile,
  sheetMedia,
  stubNames,
} from './media.ts';
import { PIECES } from './pieces.ts';

describe('заглушки медиа (ART-117)', () => {
  it('у заглушки в имени и в файле остаётся .stub — по нему её находит проверка перед выпуском', () => {
    const stubs = Object.entries(MEDIA).filter(([name]) => isStub(name));
    expect(stubs.length).toBeGreaterThan(0);
    for (const [name, m] of stubs) {
      expect(name).toContain('.stub');
      expect(m.path).toMatch(/design_ui\/stubs\/Z-[AB]\/.+\.stub\.png$/);
    }
  });

  it('настоящий файл заглушкой не считается', () => {
    expect(isStub('sticker-47')).toBe(false);
    expect(stubNames().some((x) => x.startsWith('sticker-47'))).toBe(false);
  });

  it('список для выпуска: кадры фильма и роликов, обои телефона, одиннадцать снимков камеры', () => {
    const names = stubNames().join('\n');
    for (const n of [
      'V13_hale_still.stub',
      'V14_cole_meet01.stub',
      'PH_wall_woman_yellow.stub',
      'CAM_frame1_generator_panel.stub',
      'CAM_frame2.stub',
      'CAM_frame11.stub',
    ])
      expect(names).toContain(n);
    expect(stubNames()).toHaveLength(14);
  });

  it('каждая заглушка привязана к материалу, без которого её не отдают (P-10)', () => {
    for (const [name, m] of Object.entries(MEDIA))
      if (isStub(name)) expect(m.material).toMatch(/^\d\d$/);
  });
});

describe('карты папки дела (T-39)', () => {
  it('только свои наборы и имена карт; открыты каждому игроку', () => {
    expect(propFile('casefolder', 'low', 'inside3_a.webp')).toEqual({
      path: 'probes/3d/casefolder/textures/low/inside3_a.webp',
      type: 'image/webp',
      material: null,
    });
    expect(propFile('casefolder', 'full', 'edge_paper_a.webp')?.material).toBeNull();
    for (const [set, file] of [
      ['pack', 'front1_a.webp'],
      ['low', 'front4_a.webp'],
      ['low', 'inside1_n.webp'],
      ['low', 'front1_a.jpg'],
      ['low', '../maps.json'],
      ['..', 'maps.json'],
    ] as const)
      expect(propFile('casefolder', set, file), `${set}/${file}`).toBeNull();
    // Вещи со своим материалом открываются по-прежнему только им.
    expect(propFile('laptop-47', 'pack', 'lid_a.jpg')?.material).toBe('47');
    expect(CASEFOLDER_BASE).toBe('/api/prop/casefolder/');
  });
});

describe('картинки листов, обрывка и диска (T-38)', () => {
  it('лист отдаётся по своему материалу; у листа без рельефа и тени их имён нет', () => {
    expect(sheetMedia('11')).toEqual({
      color: 'sheet-11',
      normal: 'sheet-11-n',
      shadow: 'sheet-11-shd',
    });
    expect(sheetMedia('32')).toEqual({ color: 'sheet-32', normal: null, shadow: 'sheet-32-shd' });
    expect(sheetMedia('30')?.shadow).toBeNull();
    expect(sheetMedia('12')).toBeNull();
    expect(sheetMedia('constructor')).toBeNull();
    for (const id of ['11', '30', '32', '51']) expect(MEDIA[`sheet-${id}`]?.material).toBe(id);
  });

  it('обрывок — по материалу, из которого вынут (P-10): картинка не раньше текста', () => {
    const p = PIECES.find((x) => x.key === '42/1');
    expect(p?.from).toBe('42');
    expect(pieceMedia('42/1')).toEqual({ color: 'piece-42-1', normal: 'piece-42-1-n' });
    expect(MEDIA['piece-42-1']?.material).toBe('42');
    expect(MEDIA['piece-42-1-n']?.material).toBe('42');
    expect(pieceMedia('42/2')).toBeNull();
    expect(pieceMedia('toString')).toBeNull();
  });

  it('диск — по конверту с диском (52)', () => {
    expect(MEDIA['disc-top']?.material).toBe('52');
    expect(MEDIA['disc-wear']?.material).toBe('52');
  });

  it('картинки экранов (знак бюро, фон входа ноутбука) — по своим именам; чужое имя — нет', () => {
    expect(roomFile('bureau_mark.png')?.path).toBe('design_ui/letter/mark.png');
    expect(roomFile('laptop_lock_bg.png')).toEqual({
      path: 'design_ui/pc/gen/LG_bg_mountains_dusk.png',
      type: 'image/png',
    });
    expect(roomFile('phone_ic_voicemail.png')).toEqual({
      path: 'design_ui/pc/icons/phone/voicemail.png',
      type: 'image/png',
    });
    for (const n of ['phone_ic_keypad.png', 'phone_ic_calllog.jpg', 'phone_ic_.png'])
      expect(roomFile(n)).toBeNull();
    expect(roomFile('LG_bg_mountains_dusk.png')).toBeNull();
    expect(roomFile('toString')).toBeNull();
  });
});
