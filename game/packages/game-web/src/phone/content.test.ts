import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import {
  lockContent,
  noteParts,
  phoneContent,
  phraseAt,
  phrases,
  phraseTime,
  screensWith,
  seconds,
} from './content.ts';

const pack = '../../../playtest/packs/v3.4-2026-11-18';
const read = (dir: string, prefix: string) => {
  const f = readdirSync(`${pack}/${dir}`).find((x) => x.startsWith(prefix));
  return readFileSync(`${pack}/${dir}/${f}`, 'utf8').replace(/\r\n?/g, '\n');
};

describe('телефон Габриэля — из канона', () => {
  const p = phoneContent(read('locked', 'L540__'));
  it('контакты и экстренный контакт', () => {
    expect(p.contacts.map((c) => c.name)).toEqual(['Ana', 'Mamá', 'Taller', 'Clínica San Rafael']);
    expect(p.contacts[0]?.number).toBe('+7 926 555-30-14');
    expect(p.ice).toContain('Ana');
  });
  it('пропущенные по дням — 41, последний 13.10, 22:10', () => {
    expect(p.missed.reduce((n, d) => n + d.count, 0)).toBe(41);
    expect(p.lastMissed).toBe('13.10, 22:10');
  });
  it('переписка в порядке канона; голосовое — с расшифровкой', () => {
    expect(p.thread[0]).toMatchObject({ when: '13.10, 21:58', from: 'Ana' });
    const voice = p.thread.find((m) => m.voice);
    expect(voice?.voice?.duration).toBe('1:10');
    expect(voice?.voice?.transcript).toContain('он не понимает');
    expect(p.thread.at(-1)?.when).toBe('30.09, 22:14');
  });
  it('голосовая почта — три сообщения', () => {
    expect(p.voicemail.map((v) => v.duration)).toEqual(['0:18', '0:12', '0:20']);
    expect(p.voicemail[2]?.text).toContain('catorce');
  });
  it('экран блокировки — уведомления из 48', () => {
    const l = lockContent(read('player', '48__'));
    expect(l.notifications[0]).toEqual({
      title: 'Ana — 41 missed calls',
      when: '13.10.2009, 22:10',
    });
    expect(l.notifications[1]?.title).toBe('Voicemail — 3 new');
    expect(noteParts('Ana — 41 missed calls')).toEqual({ who: 'Ana', what: ' — 41 missed calls' });
    expect(noteParts('Voicemail')).toEqual({ who: 'Voicemail', what: '' });
  });
  it('голосовое — с пометкой о голосе из канона', () => {
    const voice = p.thread.find((m) => m.voice)?.voice;
    expect(voice?.note).toMatch(/^Мужской голос, вполголоса/);
    expect(voice?.note).not.toContain('Ana, escucha');
  });
});

describe('запись идёт фразами (звука нет — субтитр)', () => {
  const p = phoneContent(read('locked', 'L540__'));
  const voice = p.thread.find((m) => m.voice)?.voice;
  const text = voice?.transcript ?? '';
  const dur = seconds(voice?.duration ?? '0:00');
  it('длительность и разбивка по предложениям — ничего не теряется', () => {
    expect(dur).toBe(70);
    const list = phrases(text);
    expect(list.length).toBeGreaterThan(8);
    expect(list.join(' ')).toBe(text.replace(/\s+/g, ' ').trim());
  });
  it('в начале — первая фраза, в конце — последняя; фразы идут по порядку', () => {
    const list = phrases(text);
    expect(phraseAt(text, 0, dur)).toBe(list[0]);
    expect(phraseAt(text, dur, dur)).toBe(list.at(-1));
    const seen: string[] = [];
    for (let t = 0; t <= dur; t += 0.5) {
      const ph = phraseAt(text, t, dur);
      if (seen.at(-1) !== ph) seen.push(ph);
    }
    expect(seen).toEqual(list);
  });
  it('слова из выписки — секунда, на которой они идут', () => {
    const list = phrases(text);
    const words = (list[4] ?? '').slice(3, 20);
    const at = phraseTime(text, dur, words);
    expect(at).not.toBeNull();
    expect(phraseAt(text, at ?? 0, dur)).toBe(list[4]);
    expect(phraseTime(text, dur, 'таких слов в записи нет')).toBeNull();
    expect(phraseTime(text, dur, '  ')).toBeNull();
  });
  it('экран, на котором стоят слова', () => {
    expect(screensWith(p, p.voicemail[2]?.text.slice(13, 34) ?? '')).toEqual(['voicemail']);
    // Слова, что есть и в переписке, и в почте, — оба экрана, переписка первой.
    expect(screensWith(p, p.voicemail[2]?.text.slice(0, 12) ?? '')).toEqual([
      'thread',
      'voicemail',
    ]);
    expect(screensWith(p, (phrases(text)[2] ?? '').slice(0, 16))).toEqual(['thread']);
    expect(screensWith(p, p.contacts[1]?.number ?? '')).toEqual(['contact:Mamá']);
    expect(screensWith(p, 'hermana')).toEqual(['contact:Ana']);
    expect(screensWith(p, 'нет таких слов')).toEqual([]);
  });
});
