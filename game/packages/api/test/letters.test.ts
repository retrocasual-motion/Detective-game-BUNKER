import type { Material } from '@bunker/shared';
import { describe, expect, it } from 'vitest';
import { bureauLetter, MAIL_IMAGES } from '../src/mail/letters.ts';

const m01: Material = {
  id: '01',
  title: 'Входящее письмо',
  placement: 'desk',
  kind: 'sheet',
  sourceFile: '01__письмо.md',
  body: [
    '# Входящее письмо',
    '',
    '**От:** Окружное бюро расследований округа Блэквуд <duty@blackwood-bi.org>',
    '**Кому:** вам',
    '**Дата:** 16.11.2009, 09:12',
    '**Исх.:** № 2318/09',
    '**Тема:** Дело № 09-1128 — возобновление, назначение специалиста',
    '',
    'Здравствуйте.',
    '',
    'Дело возобновлено. Вы назначены независимым специалистом; бюро ждёт ваше письменное',
    'заключение.',
    '',
    'Дежурная служба',
    'Окружного бюро расследований',
  ].join('\n'),
};

describe('письмо бюро — бланк LT-B (ART-85)', () => {
  const letter = bureauLetter('player@example.org', m01, 'https://game.test/', {
    mark: true,
    stamp: true,
  });

  it('тема и простой текст — из материала 01; реквизиты в текст не попадают', () => {
    expect(letter.subject).toBe('Дело № 09-1128 — возобновление, назначение специалиста');
    expect(letter.text).toContain('Здравствуйте.');
    expect(letter.text).toContain('Дело: https://game.test/');
    expect(letter.text).not.toContain('Исх.');
    expect(letter.text).not.toContain('**');
  });

  it('HTML — табличная вёрстка шириной 600, стили в тегах, без <style> и скриптов', () => {
    expect(letter.html).toContain('<table role="presentation" width="600"');
    expect(letter.html).not.toMatch(/<style|<script|<link/i);
    expect(letter.html).toContain('background:#f3efe4');
  });

  it('«Исх.» и дата — в шапке бланка; время в шапку не идёт', () => {
    expect(letter.html).toContain('Дело № 09-1128<br>Исх. № 2318/09');
    expect(letter.html).toContain('>16.11.2009<');
    expect(letter.html).not.toContain('09:12');
  });

  it('абзац склеен из строк файла; подпись — отдельной строкой бланка', () => {
    expect(letter.html).toContain('бюро ждёт ваше письменное заключение.</p>');
    expect(letter.html).toContain('Дежурная служба<br>Окружного бюро расследований');
  });

  it('кнопка «Открыть дело» — ссылка на дело; картинки — с сервера игры, с пустым alt', () => {
    expect(letter.html).toMatch(/<a href="https:\/\/game\.test\/"[^>]*>ОТКРЫТЬ ДЕЛО<\/a>/);
    for (const name of Object.keys(MAIL_IMAGES))
      expect(letter.html).toContain(`<img src="https://game.test/api/mail/${name}"`);
    expect(letter.html.match(/<img [^>]*alt=""/g)).toHaveLength(2);
  });

  it('письмо читается без картинок: весь текст материала — в HTML словами', () => {
    const plain = letter.html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
    for (const part of ['Здравствуйте.', 'Дело возобновлено.', 'ОТКРЫТЬ ДЕЛО', 'Дежурная служба'])
      expect(plain).toContain(part);
  });

  it('файлов картинок на сервере нет — письмо без них: штамп рамкой, битых картинок нет', () => {
    const bare = bureauLetter('p@example.org', m01, 'https://game.test/', {
      mark: false,
      stamp: false,
    });
    expect(bare.html).not.toContain('<img');
    expect(bare.html).toContain('ВОЗОБНОВЛЕНО<br>');
  });

  it('материал без «Исх.» и подписи (старый пакет) — бланк собирается', () => {
    const old = { ...m01, body: '# Письмо\n\n**Тема:** Дело\n\nЗдравствуйте. Дело возобновлено.' };
    const l = bureauLetter('p@example.org', old, 'https://game.test/');
    expect(l.html).toContain('Здравствуйте. Дело возобновлено.</p>');
    expect(l.html).not.toContain('Исх.');
  });
});
