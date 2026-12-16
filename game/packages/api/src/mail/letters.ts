import type { Material } from '@bunker/shared';
import type { OutLetter } from './mailer.ts';

/**
 * Тексты служебных писем (6a-1). Письмо бюро о возобновлении дела — материал 01 пакета
 * (И-1); ответы на запросы — тело письма-ответа из игры. Своих фактов здесь нет.
 */

export const CASE_NO = '09-1128';

/** Служебные строки о ссылке входа: сколько живёт и что делать, если вход не запрашивали. */
const linkLife = (minutes: number) => `Она действует ${minutes} минут и открывается один раз.`;
const NOT_ASKED = 'Если вы не запрашивали вход, просто не открывайте ссылку.';

/**
 * Ссылка для входа (T-14-A): письмо игры, не бюро — его получает игрок, у которого дело уже
 * открыто (новому адресу ссылку несёт письмо бюро, T-62). Тот же лист, что у бланка бюро, но без
 * реквизитов бюро: слова письма — служебные, не текст дела.
 */
export function loginLetter(to: string, link: string, minutes: number): OutLetter {
  const lead = `Ссылка для входа в дело № ${CASE_NO}. ${linkLife(minutes)}`;
  const text = ['Здравствуйте.', '', lead, '', link, '', NOT_ASKED].join('\n');
  const subject = `Вход в дело № ${CASE_NO}`;
  return {
    to,
    fromName: 'БУНКЕР',
    subject,
    text,
    html: sheetHtml({
      subject,
      head: `<div style="font-family:${NARROW};color:${INK};font-size:15px;letter-spacing:3px;">ДЕЛО № ${CASE_NO}</div>`,
      body: [para('Здравствуйте.', false), para(lead, true)].join('\n'),
      button: { label: 'ВОЙТИ В ДЕЛО', href: link },
      note: NOT_ASKED,
    }),
  };
}

/** Строки шапки «**Поле:** значение» в начале материала-письма. */
const HEAD = /^\*\*(От|Кому|Дата|Исх\.|Тема):\*\*\s*(.*)$/;

/** Картинки бланка — с сервера игры, без входа (`/api/mail/<имя>`): их запрашивает почта игрока. */
export const MAIL_IMAGES: Record<string, { path: string; type: string }> = {
  'mark.png': { path: 'design_ui/letter/mark_240.png', type: 'image/png' },
  'stamp.png': { path: 'design_ui/letter/stamp_resumed.png', type: 'image/png' },
};

const esc = (s: string) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/** Цвета и шрифты бланка LT-B (ART-85): кремовая бумага, синий реквизит, машинопись. */
const INK = '#1C346E';
const NARROW = "'Arial Narrow',Arial,sans-serif";
const TYPED = "'Courier New',Courier,monospace";

const para = (text: string, last: boolean) =>
  `<p style="margin:0 0 ${last ? 22 : 14}px 0;">${esc(text)}</p>`;

/**
 * Лист письма: тёмное поле, кремовая бумага шириной 600, шапка, двойная линейка, машинописный
 * текст, кнопка-ссылка в рамке, строка под листом. Табличная вёрстка с инлайн-стилями (почтовые
 * программы), фон — цветом. На нём собраны и бланк бюро, и письмо со ссылкой входа.
 */
function sheetHtml(l: {
  subject: string;
  /** Шапка листа (по центру). */
  head: string;
  /** Строка реквизитов под линейкой (бланк бюро). */
  ref?: string;
  /** Текст письма — готовые абзацы. */
  body: string;
  button: { label: string; href: string };
  /** Подпись под кнопкой (бланк бюро). */
  signature?: string;
  /** Строка под листом, мелко. */
  note: string;
}): string {
  return [
    '<!doctype html>',
    '<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
    `<title>${esc(l.subject)}</title></head>`,
    '<body style="margin:0;padding:0;background:#2b2a28;">',
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#2b2a28;"><tr><td align="center" style="padding:32px 12px;">',
    '<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#f3efe4;">',
    '<tr><td align="center" style="padding:34px 40px 0 40px;">',
    l.head,
    '</td></tr>',
    '<tr><td style="padding:16px 40px 0 40px;">',
    `<div style="border-top:2px solid ${INK};border-bottom:1px solid ${INK};height:3px;line-height:3px;font-size:0;">&nbsp;</div>`,
    '</td></tr>',
    l.ref
      ? `<tr><td style="padding:14px 40px 0 40px;font-family:${TYPED};font-size:13px;color:#2a2a2a;">\n${l.ref}\n</td></tr>`
      : '',
    `<tr><td style="padding:22px 40px 0 40px;font-family:${TYPED};font-size:15px;line-height:1.65;color:#1f1f1f;">`,
    l.body,
    '</td></tr>',
    `<tr><td align="center" style="padding:0 40px ${l.signature ? 26 : 34}px 40px;">`,
    `<a href="${esc(l.button.href)}" style="display:inline-block;border:2px solid ${INK};color:${INK};font-family:${NARROW};font-size:16px;letter-spacing:3px;text-decoration:none;padding:12px 34px;">${esc(l.button.label)}</a>`,
    '</td></tr>',
    l.signature
      ? `<tr><td style="padding:0 40px 30px 40px;font-family:${TYPED};font-size:13px;line-height:1.5;color:#4a4a4a;">\n${l.signature}\n</td></tr>`
      : '',
    '</table>',
    `<div style="font-family:Arial,sans-serif;font-size:11px;color:#8d8a84;padding-top:12px;">${esc(l.note)}</div>`,
    '</td></tr></table>',
    '</body></html>',
  ]
    .filter(Boolean)
    .join('\n');
}

/**
 * Бланк бюро LT-B (ART-85, образец `bunker-media/design_ui/letter/LT-B.html`): табличная вёрстка с
 * инлайн-стилями (почтовые программы), ширина 600, фон — цветом, а не картинкой. Знак и штамп —
 * картинки с сервера игры; письмо читается и без них (у картинок пустой alt, штамп повторяет
 * слова письма «Дело возобновлено»). Файла штампа пока нет (его делает сессия дизайна:
 * `design_ui/letter/stamp_resumed.png`, 300×144) — до тех пор штамп ровной рамкой, без наклона.
 */
function blankHtml(l: {
  subject: string;
  from: string;
  date: string;
  out: string;
  paragraphs: string[];
  signature: string[];
  caseLink: string;
  images: { mark: boolean; stamp: boolean };
  /** Строка под листом: что за ссылка у кнопки. */
  note: string;
}): string {
  // Адрес картинки — от корня сервера игры, что бы ни стояло в ссылке на дело (путь, параметры).
  const img = (name: string) => new URL(`/api/mail/${name}`, l.caseLink).href;
  const ref = [`Дело № ${CASE_NO}`, l.out && `Исх. ${l.out}`]
    .filter(Boolean)
    .map((x) => esc(String(x)));
  return sheetHtml({
    subject: l.subject,
    head: [
      l.images.mark
        ? `<img src="${esc(img('mark.png'))}" width="72" height="72" alt="" style="display:block;margin:0 auto 10px auto;">`
        : '',
      `<div style="font-family:${NARROW};color:${INK};font-size:15px;letter-spacing:3px;">ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ</div>`,
      `<div style="font-family:${NARROW};color:${INK};font-size:11px;letter-spacing:4px;margin-top:3px;">ОКРУГА БЛЭКВУД</div>`,
    ]
      .filter(Boolean)
      .join('\n'),
    ref: [
      '<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>',
      `<td>${ref.join('<br>')}</td><td align="right" valign="top">${esc(l.date)}</td></tr></table>`,
    ].join('\n'),
    body: [
      // Штамп — картинкой (наклон стилями почта не показывает); файла штампа нет — ровной рамкой.
      l.images.stamp
        ? `<img src="${esc(img('stamp.png'))}" width="150" height="72" alt="" align="right" style="float:right;margin:0 0 8px 14px;border:0;">`
        : `<div style="float:right;margin:0 0 8px 14px;border:2px solid #a3322b;color:#a3322b;font-family:${NARROW};font-size:13px;letter-spacing:2px;padding:6px 10px;">ВОЗОБНОВЛЕНО${l.date ? `<br><span style="font-size:11px;letter-spacing:1px;">${esc(l.date)}</span>` : ''}</div>`,
      ...l.paragraphs.map((t, k) => para(t, k === l.paragraphs.length - 1)),
    ].join('\n'),
    button: { label: 'ОТКРЫТЬ ДЕЛО', href: l.caseLink },
    signature: l.signature.map(esc).join('<br>'),
    note: `${l.from}${l.from ? ' · ' : ''}${l.note}`,
  });
}

/**
 * Письмо бюро о возобновлении дела (01, И-1) — первое письмо игрока. Тема и текст — из
 * материала 01 дословно; реквизиты («Дата», «Исх.») — в шапку бланка, не в текст. Простой текст —
 * как был; HTML — бланк LT-B (ART-85).
 *
 * Новому адресу оно и несёт вход (T-62): `entry` — кнопка «Открыть дело» ведёт по одноразовой
 * ссылке, под листом и в простом тексте — служебные строки о ней. Без `entry` ссылка — просто
 * адрес дела.
 */
export function bureauLetter(
  to: string,
  m01: Material,
  caseLink: string,
  /** Какие картинки бланка есть на сервере (нет файла — письмо без него, не с битой картинкой). */
  images: { mark: boolean; stamp: boolean } = { mark: true, stamp: false },
  /** Ссылка — одноразовый вход: сколько минут она живёт. */
  entry?: { minutes: number },
): OutLetter {
  const lines = m01.body.split(/\r?\n/);
  const head = (name: string) =>
    lines.map((l) => HEAD.exec(l)).find((x) => x?.[1] === name)?.[2] ?? '';
  const subject = head('Тема') || `Дело № ${CASE_NO}`;
  const body = lines
    .filter((l) => !/^#\s/.test(l) && !HEAD.test(l))
    .join('\n')
    .replace(/^\n+/, '')
    .trimEnd();
  const life = entry ? `Ссылка открывает дело. ${linkLife(entry.minutes)}` : '';
  const text = entry
    ? `${body}\n\nДело: ${caseLink}\n\n${life} ${NOT_ASKED}`
    : `${body}\n\nДело: ${caseLink}`;
  // Абзацы — по пустой строке; строки внутри абзаца — перенос файла, в письме склеены. Последний
  // абзац — подпись (её строки — отдельно).
  const blocks = body.split(/\n{2,}/).map((b) => b.split('\n').map((x) => x.trim()));
  const signature = blocks.length > 1 ? (blocks.pop() ?? []) : [];
  return {
    to,
    subject,
    text,
    html: blankHtml({
      subject,
      // «Бюро <адрес>» — в подвал только адрес.
      from: /<([^>]+)>/.exec(head('От'))?.[1] ?? '',
      // «16.11.2009, 09:12» — на бланке только дата.
      date: head('Дата').split(',')[0]?.trim() ?? '',
      out: head('Исх.'),
      paragraphs: blocks.map((b) => b.join(' ')),
      signature,
      caseLink,
      images,
      note: entry ? `${life} ${NOT_ASKED}` : 'Ссылка ведёт к делу в этом браузере.',
    }),
  };
}

/**
 * Страница с одной кнопкой-формой (POST). Ссылка входа из письма открывает её, а вход — только
 * по нажатию: почтовые сканеры (Safe Links, антивирусы) открывают
 * ссылки раньше человека и тратили одноразовый вход (R1-01).
 */
export function formPage(
  title: string,
  text: string,
  form: { action: string; field: string; value: string; button: string },
) {
  return page(
    title,
    text,
    `<form method="post" action="${esc(form.action)}" style="margin:0;"><input type="hidden" name="${esc(form.field)}" value="${esc(form.value)}"><button type="submit" style="${BUTTON}background:none;cursor:pointer;">${esc(form.button)}</button></form>`,
    '<meta name="referrer" content="no-referrer">',
  );
}

/** Простая страница со ссылкой (вход не удался и т. п.), без игры. */
export function notePage(title: string, text: string, link?: { label: string; href: string }) {
  return page(
    title,
    text,
    link ? `<a href="${esc(link.href)}" style="${BUTTON}">${esc(link.label)}</a>` : '',
  );
}

const BUTTON = `display:inline-block;border:2px solid ${INK};color:${INK};font-family:${NARROW};font-size:16px;letter-spacing:3px;text-transform:uppercase;text-decoration:none;padding:12px 34px;`;

/** Страница входа — тот же лист, что у писем: игрок приходит на неё из письма (T-62). */
function page(title: string, text: string, action: string, head = '') {
  return [
    '<!doctype html>',
    `<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">${head}`,
    `<title>${esc(title)}</title></head>`,
    '<body style="margin:0;padding:48px 12px;background:#2b2a28;">',
    '<div style="max-width:520px;margin:0 auto;background:#f3efe4;padding:34px 40px;text-align:center;">',
    `<h1 style="margin:0;font-family:${NARROW};font-weight:normal;color:${INK};font-size:15px;letter-spacing:3px;text-transform:uppercase;">${esc(title)}</h1>`,
    `<div style="margin:16px 0 22px 0;border-top:2px solid ${INK};border-bottom:1px solid ${INK};height:3px;"></div>`,
    `<p style="margin:0 0 ${action ? 24 : 0}px 0;font-family:${TYPED};font-size:15px;line-height:1.65;color:#1f1f1f;text-align:left;">${esc(text)}</p>`,
    action,
    '</div>',
    '</body></html>',
  ]
    .filter(Boolean)
    .join('\n');
}
