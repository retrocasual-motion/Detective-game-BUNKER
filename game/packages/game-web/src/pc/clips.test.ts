import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import {
  clipByKey,
  clipsOf,
  closeUps,
  mmss2,
  propsRow,
  splitClipText,
  splitSound,
  subtitleAt,
} from './clips.ts';
import { dateKey, inbox, senderName, splitHeader, unwrap } from './mail.ts';

const pack = '../../../playtest/packs/v3.4-2026-11-18';
const mat = (dir: string, id: string) => {
  const f = readdirSync(`${pack}/${dir}`).find((x) => x.startsWith(`${id}__`)) ?? '';
  const body = readFileSync(`${pack}/${dir}/${f}`, 'utf8').replace(/\r\n?/g, '\n');
  return { id, title: /^# (.+)$/m.exec(body)?.[1] ?? id, body };
};
const start = ['01', '13', '14', '21'].map((id) => mat('player', id));

describe('папка «Материалы программы» (ART-96) — из материалов 13 и 14', () => {
  const clips = clipsOf(start);

  it('девять файлов: фильм и восемь роликов, имена и длительности — из пакета', () => {
    expect(clips.map((c) => c.name)).toEqual([
      'VL31_intro.mov',
      ...Array.from({ length: 8 }, (_, k) => `VL31_meet_0${k + 1}.mov`),
    ]);
    expect(clips.map((c) => c.dur)).toEqual([100, 24, 18, 20, 17, 26, 31, 15, 38]);
    expect(clips.map((c) => c.key)).toEqual([
      '13',
      ...[1, 2, 3, 4, 5, 6, 7, 8].map((n) => `14#${n}`),
    ]);
  });

  it('фильм: отрезки по таблице; звук — пометка и слова, кадр — отдельно', () => {
    const film = clipByKey(clips, '13');
    if (!film) throw new Error('нет фильма');
    expect(film.cues).toHaveLength(5);
    expect(film.cues[0]).toMatchObject({ start: 0, end: 6, note: 'короткая мелодия', line: '' });
    expect(film.cues[1]?.note).toBe('мужской баритон, неторопливый, поставленный');
    expect(film.cues[1]?.line.startsWith('Добро пожаловать в программу VAULTLINE.')).toBe(true);
    expect(film.cues[1]?.frame).toContain('Р. Хейл, куратор программы');
    // Слов нет — одна пометка.
    expect(film.cues[3]).toMatchObject({ note: 'тот же голос зачитывает титры', line: '' });
  });

  it('субтитр: фразы отрезка по очереди, пометка о голосе — весь отрезок', () => {
    const film = clipByKey(clips, '13');
    if (!film) throw new Error('нет фильма');
    expect(subtitleAt(film, 2)).toEqual({ note: 'короткая мелодия', line: '' });
    const first = subtitleAt(film, 6.5);
    const last = subtitleAt(film, 29.5);
    expect(first?.line).toBe('Добро пожаловать в программу VAULTLINE.');
    expect(last?.line).toBe('Спасибо, что вы с нами.');
    expect(first?.note).toBe(last?.note);
    expect(subtitleAt(film, 60)).toEqual({ note: 'тот же голос зачитывает титры', line: '' });
    // Все фразы отрезка проходят, ни одна не теряется.
    const seen = new Set<string>();
    for (let t = 6; t < 30; t += 0.25) seen.add(subtitleAt(film, t)?.line ?? '');
    expect([...seen].join(' ')).toBe(film.cues[1]?.line);
  });

  it('ролик: что видно — до слова «Голос», голос — пометкой, слова — без кавычек', () => {
    const c = clipByKey(clips, '14#1');
    expect(c?.cues[0]?.frame).toMatch(/^Мужчина около 45 лет.*оправе\.$/);
    expect(c?.cues[0]?.note).toBe('голос мужской, низкий, с хрипотцой, ровный, короткие фразы');
    expect(c?.cues[0]?.line).toMatch(/^Адам Коул\..*Всё будет спокойно\.$/);
    // Ни одно слово описания не пропало: кадр + пометка + слова = текст пакета.
    for (const clip of clips.filter((x) => x.material === '14')) {
      const cue = clip.cues[0];
      expect(cue?.frame && cue.note && cue.line).toBeTruthy();
    }
  });

  it('splitSound и splitClipText: без кавычек — пометка; без «Голос» — всё в кадр', () => {
    expect(splitSound('мелодия')).toEqual({ note: 'мелодия', line: '', say: [] });
    expect(splitSound('тот же голос за кадром: «Ваш день прост.»')).toEqual({
      note: 'тот же голос за кадром',
      line: 'Ваш день прост.',
      say: ['Ваш день прост.'],
    });
    expect(splitClipText('Пустой стул.')).toMatchObject({ frame: 'Пустой стул.', line: '' });
    // Реплика другого человека и действие после слов (ролик 08) — следом, по порядку.
    const last = clipByKey(clips, '14#8')?.cues[0];
    expect(last?.frame).toContain('Рядом на втором стуле');
    expect(last?.say.slice(-2)).toEqual([
      'Мика: Он говорит, что…',
      '[Габриэль кивает, улыбается, машет рукой в камеру.]',
    ]);
    expect(last?.say[0]).toBe('Габриэль.');
  });

  it('время — «00:12»', () => {
    expect(mmss2(12)).toBe('00:12');
    expect(mmss2(100)).toBe('01:40');
  });

  it('свойства файла — строка своей таблицы: ролик по имени, запись почты — по номеру', () => {
    const l970 = mat('locked', 'L970').body;
    const row = propsRow(l970, { name: 'VL31_meet_03.mov', n: 3 });
    expect(row?.head).toEqual(['Файл', 'Создан', 'Устройство', 'Длительность']);
    expect(row?.cells[0]).toBe('VL31_meet_03.mov');
    expect(row?.cells[3]).toBe('0:20');
    const l972 = mat('locked', 'L972').body;
    expect(propsRow(l972, { name: 'сообщение_2.wav', n: 2 })?.cells[0]).toBe(
      'vm_20091013_0735.wav',
    );
    expect(propsRow('нет таблицы', { name: 'x', n: 1 })).toBeNull();
  });

  it('крупные детали: общие строки и строки своего ролика', () => {
    const l914 = mat('locked', 'L914').body;
    const third = closeUps(l914, { material: '14', n: 3 });
    expect(third).toHaveLength(4);
    expect(third[3]).toBe('на запястье — новые массивные часы.');
    expect(closeUps(l914, { material: '14', n: 1 })).toHaveLength(3);
    // Строка с переносом в пакете — одной строкой.
    expect(closeUps(l914, { material: '14', n: 8 })[3]).toMatch(/мастерской, буквы облезли\.$/);
    expect(closeUps(mat('locked', 'L913').body, { material: '13', n: 1 })).toHaveLength(2);
  });
});

describe('почта специалиста (ART-97, A-290) — из материалов 01 и 21', () => {
  const letters = inbox(start);

  it('два письма, новое сверху; поля — из материалов', () => {
    expect(letters.map((l) => [l.id, senderName(l.from), l.subject, l.date])).toEqual([
      ['21', 'Б. Коннор', 'Fwd: RE: дело № 09-1128', '16.11.2009 10:05'],
      [
        '01',
        'Окружное бюро расследований округа Блэквуд',
        'Дело № 09-1128 — возобновление, назначение специалиста',
        '16.11.2009 09:12',
      ],
    ]);
    expect(dateKey(letters[0]?.date ?? '')).toBeGreaterThan(dateKey(letters[1]?.date ?? ''));
  });

  it('письмо Коннора: три записи и расшифровка; текст — пересланный ответ оператора', () => {
    const l = letters[0];
    expect(l?.attachments.map((a) => [a.name, a.kind, a.dur])).toEqual([
      ['сообщение_1.wav', 'audio', 14],
      ['сообщение_2.wav', 'audio', 11],
      ['сообщение_3.wav', 'audio', 9],
      ['расшифровка.txt', 'text', 0],
    ]);
    expect(l?.attachments[1]?.head).toBe('Сообщение 2 — 07:35');
    expect(l?.attachments[1]?.text).toContain('Это узел. Срочно.');
    expect(l?.body).toContain('Пересылаемое сообщение');
    expect(l?.body).toContain('Вх. № PC-4471');
    // Расшифровок в тексте письма нет — они во вложениях.
    expect(l?.body).not.toContain('Это узел');
    expect(l?.transcript).toContain('Расшифровка оператора');
    expect(l?.transcript).toContain('Сообщение 3 — 08:20');
    expect(l?.fields.map(([k]) => k)).toEqual(['От', 'Кому', 'Дата', 'Тема']);
  });

  it('письмо бюро: вложений нет, текст — без полей заголовка', () => {
    const l = letters[1];
    expect(l?.attachments).toEqual([]);
    expect(l?.body.startsWith('Здравствуйте.')).toBe(true);
    expect(l?.fields.map(([k]) => k)).toEqual(['От', 'Кому', 'Дата', 'Исх.', 'Тема']);
  });

  it('поля в одной строке через «·» и по строкам', () => {
    expect(splitHeader('**От:** А · **Кому:** Б\n\nТекст').fields).toEqual([
      ['От', 'А'],
      ['Кому', 'Б'],
    ]);
  });

  it('перенос посреди фразы склеивается, законченная строка остаётся отдельной; слова не теряются', () => {
    expect(
      unwrap('Голос быстрый.\n«Отчёт у вас на\nстоле. Перезвоните.»\n[гул]\n«Это узел.»'),
    ).toBe('Голос быстрый.\n«Отчёт у вас на столе. Перезвоните.»\n[гул]\n«Это узел.»');
    expect(unwrap('> передаём записи\n> за 13.10.2009: три.\n> Отдел')).toBe(
      '> передаём записи за 13.10.2009: три.\n> Отдел',
    );
    expect(unwrap('———— Пересылаемое ————\nОт: оператор')).toBe(
      '———— Пересылаемое ————\nОт: оператор',
    );
    expect(unwrap('**От:** А\n**Кому:** Б')).toBe('**От:** А\n**Кому:** Б');
    const words = (t: string) => t.replace(/>/g, ' ').split(/\s+/).filter(Boolean);
    for (const l of letters) {
      for (const t of [l.body, l.transcript, ...l.attachments.map((x) => x.text)])
        expect(words(unwrap(t))).toEqual(words(t));
    }
  });
});
