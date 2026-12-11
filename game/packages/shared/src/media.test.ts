import { describe, expect, it } from 'vitest';
import { isStub, MEDIA, stubNames } from './media.ts';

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
