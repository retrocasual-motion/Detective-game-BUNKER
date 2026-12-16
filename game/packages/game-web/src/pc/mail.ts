import { parseMedia } from '../player/media.ts';

/**
 * Почта специалиста на компьютере следователя (ART-97, A-290; прогон, этап 10): два письма — письмо
 * бюро (материал 01) и письмо Б. Коннора с пересланным ответом оператора связи (материал 21). Всё — из
 * текста пакета: поля заголовка, текст, вложения; новых слов нет.
 */

type Mat = { id: string; title: string; body: string };

export interface Attachment {
  /** Номер вложения в письме, с единицы. */
  n: number;
  name: string;
  kind: 'audio' | 'text';
  /** Запись: секунды, заголовок сообщения у оператора («Сообщение 2 — 07:35») и его расшифровка. */
  dur: number;
  head: string;
  text: string;
}

export interface Letter {
  /** Материал дела. */
  id: string;
  from: string;
  subject: string;
  /** «16.11.2009 10:05». */
  date: string;
  /** Поля заголовка по порядку, как в материале. */
  fields: [string, string][];
  /** Текст письма (markdown). */
  body: string;
  attachments: Attachment[];
  /** «расшифровка.txt» — текстом (markdown). */
  transcript: string;
}

const stripTitle = (body: string) => body.replace(/^#\s[^\n]*\n+/, '');

/** Раздел «## Заголовок» материала: текст до следующего «## ». */
function section(body: string, head: RegExp): string | null {
  const parts = body.split(/\n(?=## )/);
  const p = parts.find((x) => head.test(/^## ([^\n]*)/.exec(x)?.[1] ?? ''));
  return p ? p.replace(/^##[^\n]*\n+/, '') : null;
}

/** Поля «**От:** … · **Кому:** …» в начале письма и текст после них. */
export function splitHeader(text: string): { fields: [string, string][]; body: string } {
  const lines = text.replace(/\r\n?/g, '\n').trim().split('\n');
  const fields: [string, string][] = [];
  let k = 0;
  for (; k < lines.length; k++) {
    const line = lines[k] ?? '';
    if (!/^\*\*[^*]+:\*\*/.test(line.trim())) break;
    for (const m of line.matchAll(/\*\*([^*:]+):\*\*\s*(.*?)(?=\s*·\s*\*\*[^*:]+:\*\*|$)/g))
      fields.push([(m[1] ?? '').trim(), (m[2] ?? '').trim()]);
  }
  return { fields, body: lines.slice(k).join('\n').trim() };
}

const secs = (s: string) => {
  const m = /(\d{1,2}):(\d{2})/.exec(s);
  return m ? Number(m[1]) * 60 + Number(m[2]) : 0;
};

/** Письмо из материала: 01 — целиком, 21 — раздел «Письмо в почте специалиста» и вложения. */
export function letterOf(m: Mat): Letter | null {
  const text = stripTitle(m.body.replace(/\r\n?/g, '\n'));
  const own = section(text, /^Письмо в почте/);
  const { fields, body } = splitHeader(own ?? text.split(/\n(?=## )/)[0] ?? '');
  const get = (k: string) => fields.find(([name]) => name === k)?.[1] ?? '';
  if (!get('От') || !get('Тема')) return null;
  const media = own ? parseMedia(m.body) : null;
  const files = media?.kind === 'files' ? media.files : [];
  const attachments: Attachment[] = get('Вложения')
    .split(/,\s*/)
    .filter(Boolean)
    .map((raw, k) => {
      const name = raw.replace(/\s*\([^)]*\)\s*$/, '').trim();
      const audio = /\.(wav|mp3)$/i.test(name);
      const f = audio ? files[k] : undefined;
      return {
        n: k + 1,
        name,
        kind: audio ? ('audio' as const) : ('text' as const),
        dur: f?.dur ?? secs(raw),
        head: f?.name ?? '',
        text: f?.text ?? '',
      };
    });
  // «расшифровка.txt»: строка раздела «Вложения» и сами сообщения — как у оператора.
  const intro = section(text, /^Вложения/)?.trim() ?? '';
  const transcript = [
    intro,
    ...attachments.filter((a) => a.kind === 'audio').map((a) => `**${a.head}**\n\n${a.text}`),
  ]
    .filter(Boolean)
    .join('\n\n');
  return {
    id: m.id,
    from: get('От'),
    subject: get('Тема'),
    date: get('Дата').replace(/,\s*/, ' '),
    fields: fields.filter(([k]) => k !== 'Вложения'),
    body,
    attachments,
    transcript,
  };
}

/**
 * Перенос строки посреди фразы — это ширина файла пакета, а не абзац: такие строки склеиваются.
 * Строка, законченная знаком (точка, «»», «]», двоеточие), остаётся отдельной — как в материале.
 */
export function unwrap(text: string): string {
  const out: string[] = [];
  for (const raw of text.replace(/\r\n?/g, '\n').split('\n')) {
    const prev = out[out.length - 1];
    const quote = /^>\s?/.test(raw);
    const cur = raw.replace(/^>\s?/, '').trim();
    const soft =
      prev !== undefined &&
      cur !== '' &&
      /^>/.test(prev) === quote &&
      /[\p{L}\p{N},–—-]$/u.test(prev.trimEnd()) &&
      !/^[—–-]{2,}/.test(prev.trim()) &&
      !/^(#|[-*] |\*\*|\[|«|—)/.test(cur);
    if (soft) out[out.length - 1] = `${prev.trimEnd()} ${cur}`;
    else out.push(raw);
  }
  return out.join('\n');
}

/** Отправитель в списке писем — без адреса в угловых скобках. */
export const senderName = (from: string) => from.replace(/\s*<[^>]*>\s*$/, '');

/** «16.11.2009 10:05» → число для сортировки. */
export function dateKey(date: string): number {
  const m = /(\d{2})\.(\d{2})\.(\d{4})\s+(\d{1,2}):(\d{2})/.exec(date);
  return m ? Date.UTC(Number(m[3]), Number(m[2]) - 1, Number(m[1]), Number(m[4]), Number(m[5])) : 0;
}

/** Письма ящика: новые сверху. */
export function inbox(materials: readonly Mat[]): Letter[] {
  return ['21', '01']
    .flatMap((id) => {
      const m = materials.find((x) => x.id === id);
      const l = m ? letterOf(m) : null;
      return l ? [l] : [];
    })
    .sort((a, b) => dateKey(b.date) - dateKey(a.date));
}
