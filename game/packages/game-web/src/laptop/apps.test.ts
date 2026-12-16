import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { subtitleAt, timeOf } from '../pc/clips.ts';
import { dateNum } from '../pc/widgets.tsx';
import { fileAddress, folderAddress, pathOfAddress, sheetsOf, soundClip, unwrap } from './apps.tsx';
import { allFiles, buildLaptop, type Laptop } from './files.ts';

const pack = '../../../playtest/packs/v3.4-2026-11-18';
const read = (dir: string, prefix: string) => {
  const f = readdirSync(`${pack}/${dir}`).find((x: string) => x.startsWith(prefix));
  return readFileSync(`${pack}/${dir}/${f}`, 'utf8').replace(/\r\n?/g, '\n');
};
const lap = buildLaptop([
  ...['L560', 'L561', 'L562', 'L563', 'L564', 'L565'].map((id) => ({
    id,
    body: read('locked', `${id}__`),
  })),
  { id: '08', body: read('player', '08__') },
  { id: '09', body: read('player', '09__') },
]) as Laptop;
const file = (name: string) => {
  const f = allFiles(lap).find((x) => x.name === name);
  if (!f) throw new Error(`нет файла ${name}`);
  return f;
};

describe('таблица расходов — листы из текста пакета (L560)', () => {
  const { sheets, foot } = sheetsOf(file('расходы_объект_2008-2009.xls').body);
  it('два листа с названиями из пакета, «Составил» — отдельной строкой', () => {
    expect(sheets.map((s) => s.name)).toEqual(['Наличные', 'Перевод']);
    expect(foot).toMatch(/^Составил: /);
  });
  it('первый лист — таблица с заголовком и суммами в долларах', () => {
    const [head, ...rows] = sheets[0]?.rows ?? [];
    expect(head?.join(' ')).toContain('Сумма, $');
    expect(rows.length).toBeGreaterThan(1);
    expect(rows.flat().join(' ')).toContain('$');
  });
  it('второй лист — фраза пакета одной строкой, без слов «Второй лист таблицы»', () => {
    const rows = sheets[1]?.rows ?? [];
    expect(rows).toHaveLength(1);
    expect(rows[0]?.[0]).not.toContain('Второй лист');
    expect(rows[0]?.[0]?.length).toBeGreaterThan(5);
  });
  it('текст без листов — одним листом без названия', () => {
    const one = sheetsOf('Просто строка.\n\n| a | b |\n|---|---|\n| 1 | 2 |');
    expect(one.sheets).toHaveLength(1);
    expect(one.sheets[0]?.name).toBe('');
  });
});

describe('записи «Тревоги» — субтитром (K8: звука нет)', () => {
  it('у каждой записи длительность и то, что звучит, из пакета', () => {
    const wavs = allFiles(lap).filter((f) => f.type === 'wav');
    expect(wavs.length).toBeGreaterThan(1);
    for (const f of wavs) {
      const clip = soundClip(f);
      expect(clip.dur, f.name).toBeGreaterThan(0);
      const sub = subtitleAt(clip, clip.dur / 2);
      expect(`${sub?.note ?? ''}${sub?.line ?? ''}`.length, f.name).toBeGreaterThan(0);
    }
  });
  it('слова из записи находятся на её шкале', () => {
    const clip = soundClip(file('vneshnee_take1.wav'));
    // Фразы идут по очереди: последняя — ближе к концу записи.
    const say = clip.cues[0]?.say ?? [];
    expect(say.length).toBeGreaterThan(0);
    const at = timeOf(clip, say[say.length - 1] ?? '');
    expect(at).not.toBeNull();
    if (say.length > 1) expect(at).toBeGreaterThan(0);
    expect(timeOf(clip, 'таких слов в записи нет')).toBeNull();
  });
});

describe('документ — строки набора идут подряд, пункты — с новой строки', () => {
  const text = unwrap(file('Регламент_2009.doc').body);
  it('фраза, перенесённая в пакете посреди строки, не рвётся', () => {
    expect(text).toContain('арендованное компанией. Программа пребывания длится до 30 суток.');
    expect(text).toContain('Экземпляр из кабинета руководителя (изъят следствием).');
  });
  it('каждый пункт и заголовок — со своей строки, слова не теряются', () => {
    const lines = text.split('\n');
    for (const n of ['1.1.', '1.2.', '1.3.', '2.1.', '2.2.', '2.3.'])
      expect(
        lines.filter((l) => l.startsWith(`${n} `)),
        n,
      ).toHaveLength(1);
    const words = (s: string) => s.split(/\s+/).filter(Boolean);
    expect(words(text)).toEqual(words(file('Регламент_2009.doc').body));
  });
  it('таблица и короткие строки остаются как были', () => {
    const src = 'Короткая строка.\nЕщё одна.\n\n| a | b |\n|---|---|\n| 1 | 2 |';
    expect(unwrap(src)).toBe(src);
  });
});

describe('адреса проводника и даты', () => {
  it('папка и файл — путём, обратно — тем же', () => {
    expect(folderAddress('Тревога/vneshnee_take1.wav')).toBe('C:\\Рабочий стол\\Тревога');
    expect(folderAddress('Доклад_Р.txt')).toBe('C:\\Рабочий стол');
    expect(folderAddress('Корзина/Хейлу_заявление.doc')).toBe('Корзина');
    // Окна прежних сохранений: «file:///Сохранённое/…».
    expect(pathOfAddress('file:///Сохранённое/a.htm')).toBe('Сохранённое/a.htm');
    expect(pathOfAddress('aspen-bank.com')).toBeNull();
    expect(pathOfAddress(fileAddress('Тревога/vneshnee_take1.wav'))).toBe(
      'Тревога/vneshnee_take1.wav',
    );
  });
  it('даты сортируются числом, время учитывается', () => {
    expect(dateNum('13.10.2009 08:12')).toBeGreaterThan(dateNum('13.10.2009'));
    expect(dateNum('01.11.2009')).toBeGreaterThan(dateNum('30.10.2009'));
    expect(dateNum('02.01.2009')).toBeLessThan(dateNum('01.02.2009'));
    expect(dateNum('—')).toBe(0);
  });
});
