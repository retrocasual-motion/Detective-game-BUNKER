import type { Material } from '@bunker/shared';
import { describe, expect, it } from 'vitest';
import { bureauLetter, formPage, loginLetter, MAIL_IMAGES, notePage } from '../src/mail/letters.ts';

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

describe('вход — тем же листом (T-62)', () => {
  const link = 'https://game.test/api/login/verify?token=abc';

  it('письмо бюро новому адресу: кнопка «Открыть дело» — одноразовая ссылка; срок — под листом', () => {
    const l = bureauLetter(
      'p@example.org',
      m01,
      link,
      { mark: true, stamp: true },
      { minutes: 30 },
    );
    expect(l.subject).toBe('Дело № 09-1128 — возобновление, назначение специалиста');
    expect(l.html).toContain(`<a href="${link}"`);
    expect(l.html).toMatch(/>ОТКРЫТЬ ДЕЛО<\/a>/);
    // Текст бюро — как в материале 01: служебные слова о ссылке на лист не попадают.
    const sheet = l.html.slice(0, l.html.indexOf('ОТКРЫТЬ ДЕЛО'));
    expect(sheet).not.toContain('минут');
    expect(l.html).toContain(
      'Ссылка открывает дело. Она действует 30 минут и открывается один раз. Если вы не запрашивали вход, просто не открывайте ссылку.</div>',
    );
    // Простой текст: ссылка — отдельной строкой, после неё пробельный символ.
    expect(l.text).toContain(`Дело: ${link}\n`);
    expect(l.html).toContain('<img src="https://game.test/api/mail/mark.png"');
  });

  it('письмо игры со ссылкой: тот же лист без реквизитов бюро, слова прежние', () => {
    const l = loginLetter('p@example.org', link, 30);
    expect(l.fromName).toBe('БУНКЕР');
    expect(l.subject).toBe('Вход в дело № 09-1128');
    expect(l.text).toContain(`\n${link}\n`);
    expect(l.html).toContain('background:#f3efe4');
    expect(l.html).toContain(`<a href="${link}"`);
    expect(l.html).toMatch(/>ВОЙТИ В ДЕЛО<\/a>/);
    expect(l.html).not.toMatch(/БЮРО|Исх\.|ВОЗОБНОВЛЕНО|<img|<style|<script/);
    const plain = l.html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
    expect(plain).toContain(
      'Ссылка для входа в дело № 09-1128. Она действует 30 минут и открывается один раз.',
    );
    expect(plain).toContain('Если вы не запрашивали вход, просто не открывайте ссылку.');
  });

  it('страницы входа — на том же листе; кнопка — форма POST, значение экранировано', () => {
    const page = formPage('Вход в дело № 09-1128', 'Нажмите «Войти».', {
      action: '/api/login/verify',
      field: 'token',
      value: 'a"b<c',
      button: 'Войти',
    });
    expect(page).toContain('background:#f3efe4');
    expect(page).toContain('<form method="post" action="/api/login/verify"');
    expect(page).toContain('value="a&quot;b&lt;c"');
    expect(page).toMatch(/<button type="submit"[^>]*>Войти<\/button>/);
    expect(page).toContain('<meta name="referrer" content="no-referrer">');
    const note = notePage('Ссылка не работает', 'Запросите новую.', {
      label: 'Открыть игру',
      href: 'https://game.test/',
    });
    expect(note).toMatch(/<a href="https:\/\/game\.test\/"[^>]*>Открыть игру<\/a>/);
    expect(note).toContain('<meta name="robots" content="noindex">');
  });
});
