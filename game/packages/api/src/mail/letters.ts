import type { Material } from '@bunker/shared';
import { letterHtml, type OutLetter } from './mailer.ts';

/**
 * Тексты служебных писем (6a-1). Письмо бюро о возобновлении дела — материал 01 пакета
 * (И-1); ответы на запросы — тело письма-ответа из игры. Своих фактов здесь нет.
 */

export const CASE_NO = '09-1128';

/** Ссылка для входа (T-14-A): письмо игры, не бюро. */
export function loginLetter(to: string, link: string, minutes: number): OutLetter {
  const text = [
    'Здравствуйте.',
    '',
    `Ссылка для входа в дело № ${CASE_NO}. Она действует ${minutes} минут и открывается один раз.`,
    '',
    link,
    '',
    'Если вы не запрашивали вход, просто не открывайте ссылку.',
  ].join('\n');
  return {
    to,
    fromName: 'БУНКЕР',
    subject: `Вход в дело № ${CASE_NO}`,
    text,
    html: letterHtml(text.replace(`\n\n${link}\n`, '\n'), [{ label: 'Войти в дело', href: link }]),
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
}): string {
  // Адрес картинки — от корня сервера игры, что бы ни стояло в ссылке на дело (путь, параметры).
  const img = (name: string) => new URL(`/api/mail/${name}`, l.caseLink).href;
  const p = (text: string, last: boolean) =>
    `<p style="margin:0 0 ${last ? 22 : 14}px 0;">${esc(text)}</p>`;
  const ref = [`Дело № ${CASE_NO}`, l.out && `Исх. ${l.out}`]
    .filter(Boolean)
    .map((x) => esc(String(x)));
  return [
    '<!doctype html>',
    '<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
    `<title>${esc(l.subject)}</title></head>`,
    '<body style="margin:0;padding:0;background:#2b2a28;">',
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#2b2a28;"><tr><td align="center" style="padding:32px 12px;">',
    '<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#f3efe4;">',
    '<tr><td align="center" style="padding:34px 40px 0 40px;">',
    l.images.mark
      ? `<img src="${esc(img('mark.png'))}" width="72" height="72" alt="" style="display:block;margin:0 auto 10px auto;">`
      : '',
    `<div style="font-family:${NARROW};color:${INK};font-size:15px;letter-spacing:3px;">ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ</div>`,
    `<div style="font-family:${NARROW};color:${INK};font-size:11px;letter-spacing:4px;margin-top:3px;">ОКРУГА БЛЭКВУД</div>`,
    '</td></tr>',
    '<tr><td style="padding:16px 40px 0 40px;">',
    `<div style="border-top:2px solid ${INK};border-bottom:1px solid ${INK};height:3px;line-height:3px;font-size:0;">&nbsp;</div>`,
    '</td></tr>',
    `<tr><td style="padding:14px 40px 0 40px;font-family:${TYPED};font-size:13px;color:#2a2a2a;">`,
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>',
    `<td>${ref.join('<br>')}</td><td align="right" valign="top">${esc(l.date)}</td></tr></table>`,
    '</td></tr>',
    `<tr><td style="padding:22px 40px 0 40px;font-family:${TYPED};font-size:15px;line-height:1.65;color:#1f1f1f;">`,
    // Штамп — картинкой (наклон стилями почта не показывает); файла штампа нет — ровной рамкой.
    l.images.stamp
      ? `<img src="${esc(img('stamp.png'))}" width="150" height="72" alt="" align="right" style="float:right;margin:0 0 8px 14px;border:0;">`
      : `<div style="float:right;margin:0 0 8px 14px;border:2px solid #a3322b;color:#a3322b;font-family:${NARROW};font-size:13px;letter-spacing:2px;padding:6px 10px;">ВОЗОБНОВЛЕНО${l.date ? `<br><span style="font-size:11px;letter-spacing:1px;">${esc(l.date)}</span>` : ''}</div>`,
    ...l.paragraphs.map((t, k) => p(t, k === l.paragraphs.length - 1)),
    '</td></tr>',
    '<tr><td align="center" style="padding:0 40px 26px 40px;">',
    `<a href="${esc(l.caseLink)}" style="display:inline-block;border:2px solid ${INK};color:${INK};font-family:${NARROW};font-size:16px;letter-spacing:3px;text-decoration:none;padding:12px 34px;">ОТКРЫТЬ ДЕЛО</a>`,
    '</td></tr>',
    `<tr><td style="padding:0 40px 30px 40px;font-family:${TYPED};font-size:13px;line-height:1.5;color:#4a4a4a;">`,
    l.signature.map(esc).join('<br>'),
    '</td></tr>',
    '</table>',
    `<div style="font-family:Arial,sans-serif;font-size:11px;color:#8d8a84;padding-top:12px;">${esc(l.from)}${l.from ? ' · ' : ''}Ссылка ведёт к делу в этом браузере.</div>`,
    '</td></tr></table>',
    '</body></html>',
  ].join('\n');
}

/**
 * Письмо бюро о возобновлении дела (01, И-1) — при первом входе игрока. Тема и текст — из
 * материала 01 дословно; реквизиты («Дата», «Исх.») — в шапку бланка, не в текст. Простой текст —
 * как был; HTML — бланк LT-B (ART-85).
 */
export function bureauLetter(
  to: string,
  m01: Material,
  caseLink: string,
  /** Какие картинки бланка есть на сервере (нет файла — письмо без него, не с битой картинкой). */
  images: { mark: boolean; stamp: boolean } = { mark: true, stamp: false },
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
  const text = `${body}\n\nДело: ${caseLink}`;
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
  const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
  return `<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta name="referrer" content="no-referrer"><title>${esc(title)}</title></head><body style="font-family:Georgia,serif;max-width:560px;margin:48px auto;padding:0 16px;color:#222"><h1 style="font-size:22px">${esc(title)}</h1><p>${esc(text)}</p><form method="post" action="${esc(form.action)}"><input type="hidden" name="${esc(form.field)}" value="${esc(form.value)}"><button type="submit" style="font:inherit;font-size:18px;padding:8px 20px;cursor:pointer">${esc(form.button)}</button></form></body></html>`;
}

/** Простая страница со ссылкой (вход не удался и т. п.), без игры. */
export function notePage(title: string, text: string, link?: { label: string; href: string }) {
  const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  return `<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${esc(title)}</title></head><body style="font-family:Georgia,serif;max-width:560px;margin:48px auto;padding:0 16px;color:#222"><h1 style="font-size:22px">${esc(title)}</h1><p>${esc(text)}</p>${link ? `<p><a href="${esc(link.href)}">${esc(link.label)}</a></p>` : ''}</body></html>`;
}
