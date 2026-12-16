import { parseMedia } from '../player/media.ts';

/**
 * Папка «Материалы программы» компьютера следователя (ART-96; прогон, этап 10): вводный фильм 13 и
 * восемь роликов-знакомств 14 — файлами. Всё — из текста пакета, без новых фактов: имя и длительность
 * файла, что в кадре и что звучит. Звука и настоящих кадров в сборке пока нет (K8): то, что звучит,
 * идёт субтитром внизу кадра, то, что видно, — подписью на заглушке кадра (`VideoPlayer`).
 */

type Mat = { id: string; title: string; body: string };

/** Отрезок записи: что в кадре и что звучит (пометка о голосе или звуке и слова). */
export interface Cue {
  start: number;
  end: number;
  /** Что видно в кадре (пока кадр — заглушка). */
  frame: string;
  /** Пометка о звуке: «мужской баритон, неторопливый», «короткая мелодия». */
  note: string;
  /** Слова, без кавычек; нет слов — пусто. */
  line: string;
  /**
   * То, что звучит, по порядку: фразы; чужая реплика — с именем («Мика: Он говорит, что…»); то, что
   * в записи происходит между репликами, — в квадратных скобках.
   */
  say: string[];
}

export interface Clip {
  /** Материал дела: «13» или «14». */
  material: string;
  /** Ключ окна и сохранения: «13», «14#3». */
  key: string;
  /** Номер ролика в материале, с единицы. */
  n: number;
  name: string;
  /** Секунды. */
  dur: number;
  cues: Cue[];
}

const sentences = (text: string) => text.split(/(?<=[.!?…])\s+/).filter(Boolean);

/**
 * «мужской баритон: «Добро пожаловать…»» → пометка о голосе и то, что звучит, по порядку; без кавычек —
 * одна пометка. После слов в описании бывает ещё реплика другого человека и действие («Мика: «Он
 * говорит, что…» Габриэль кивает») — они идут следом, ничего не теряется.
 */
export function splitSound(sound: string): { note: string; line: string; say: string[] } {
  const s = sound.replace(/\s+/g, ' ').trim();
  const clean = (x: string) => x.replace(/[.:]\s*$/, '').trim();
  const first = s.indexOf('«');
  if (first < 0) return { note: clean(s), line: '', say: [] };
  const say: string[] = [];
  let label = '';
  for (const m of s.slice(first).matchAll(/«([^»]*)»|([^«]+)/g)) {
    if (m[1] !== undefined) {
      const parts = sentences(m[1].trim());
      parts.forEach((p, k) => {
        say.push(k === 0 && label ? `${label} ${p}` : p);
      });
      label = '';
    } else {
      const text = (m[2] ?? '').trim();
      if (!text) continue;
      if (text.endsWith(':')) label = text;
      else say.push(`[${text}]`);
    }
  }
  return { note: clean(s.slice(0, first)), line: say.join(' '), say };
}

/** Описание ролика: что видно — до слова «Голос», дальше — голос и слова. */
export function splitClipText(text: string): {
  frame: string;
  note: string;
  line: string;
  say: string[];
} {
  const s = text.replace(/\s+/g, ' ').trim();
  const at = s.search(/(^|[.!?]\s)Голос\s/);
  if (at < 0) {
    const only = splitSound(s);
    return only.line ? { ...only, frame: only.note, note: '' } : { ...only, frame: s };
  }
  const cut = s[at] === 'Г' ? at : at + 2;
  const frame = s.slice(0, cut).trim();
  const sound = splitSound(s.slice(cut));
  const note = sound.note.charAt(0).toLowerCase() + sound.note.slice(1);
  return { frame, note, line: sound.line, say: sound.say };
}

/** Файлы папки по порядку: фильм, затем ролики. */
export function clipsOf(materials: readonly Mat[]): Clip[] {
  const out: Clip[] = [];
  const film = materials.find((m) => m.id === '13');
  const media13 = film ? parseMedia(film.body) : null;
  if (film && media13?.kind === 'timed') {
    out.push({
      material: '13',
      key: '13',
      n: 1,
      name: /Файл:\s*`([^`]+)`/.exec(film.body)?.[1] ?? 'VL31_intro.mov',
      dur: media13.dur,
      cues: media13.rows.map((r) => ({
        start: r.start,
        end: r.end,
        frame: r.cells[0] ?? '',
        ...splitSound(r.cells[1] ?? ''),
      })),
    });
  }
  const meet = materials.find((m) => m.id === '14');
  const media14 = meet ? parseMedia(meet.body) : null;
  if (meet && media14?.kind === 'files') {
    media14.files.forEach((f, k) => {
      out.push({
        material: '14',
        key: `14#${k + 1}`,
        n: k + 1,
        name: f.name,
        dur: f.dur,
        cues: [{ start: 0, end: f.dur, ...splitClipText(f.text) }],
      });
    });
  }
  return out;
}

export const clipByKey = (clips: readonly Clip[], key: string) =>
  clips.find((c) => c.key === key) ?? null;

export const cueAt = (clip: Clip, t: number) =>
  clip.cues.find((c) => c.start <= t && t < c.end) ?? clip.cues[clip.cues.length - 1] ?? null;

/**
 * Субтитр в точке t: слова отрезка идут фразами, каждая — долю отрезка по своей длине (как у
 * настоящих субтитров); пометка о голосе видна весь отрезок — по ней узнают голос, пока звука нет.
 */
export function subtitleAt(clip: Clip, t: number): { note: string; line: string } | null {
  const cue = cueAt(clip, t);
  if (!cue || (!cue.note && !cue.say.length)) return null;
  if (!cue.say.length) return { note: cue.note, line: '' };
  const total = cue.say.reduce((n, p) => n + p.length, 0);
  const pos = Math.min(0.999, Math.max(0, (t - cue.start) / Math.max(0.001, cue.end - cue.start)));
  let acc = 0;
  for (const p of cue.say) {
    acc += p.length / total;
    if (pos < acc) return { note: cue.note, line: p };
  }
  return { note: cue.note, line: cue.say[cue.say.length - 1] ?? '' };
}

const flat = (x: string) => x.toLowerCase().replace(/\s+/g, ' ').trim();

/**
 * Где в записи стоят слова (из поиска или выписки): секунда, на которой они видны на кадре или идут
 * субтитром; нет таких слов — null.
 */
export function timeOf(clip: Clip, words: string): number | null {
  const q = flat(words);
  if (!q) return null;
  for (let t = 0; t < clip.dur; t += 0.5) {
    const cue = cueAt(clip, t);
    const sub = subtitleAt(clip, t);
    const shown = flat(`${cue?.frame ?? ''} ${sub?.note ?? ''} ${sub?.line ?? ''}`);
    if (shown.includes(q)) return t;
  }
  return null;
}

/** В какой записи стоят слова: первая, где они есть. */
export function clipWith(clips: readonly Clip[], words: string): { clip: Clip; at: number } | null {
  for (const clip of clips) {
    const at = timeOf(clip, words);
    if (at !== null) return { clip, at };
  }
  return null;
}

/** «00:12». */
export const mmss2 = (t: number) =>
  `${String(Math.floor(t / 60)).padStart(2, '0')}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
/** «1:40» — длительность в списке файлов. */
export const mss = (t: number) =>
  `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;

/**
 * Строка таблицы свойств для файла (L970, L971, L972): заголовки и значения. Ролики — по имени файла,
 * записи почты — по номеру строки (у оператора свои имена файлов).
 */
export function propsRow(
  body: string,
  file: { name: string; n: number },
): { head: string[]; cells: string[] } | null {
  const rows = body
    .split('\n')
    .filter((l) => l.trim().startsWith('|'))
    .map((l) =>
      l
        .trim()
        .replace(/^\||\|$/g, '')
        .split('|')
        .map((c) => c.trim().replace(/`/g, '')),
    );
  const head = rows[0];
  const data = rows.slice(2);
  if (!head || !data.length) return null;
  const row = data.find((r) => r[0] === file.name) ?? data[file.n - 1];
  return row ? { head, cells: row } : null;
}

/** Крупные детали кадра (L913, L914): общие строки и строки этого ролика («03: …»). */
export function closeUps(body: string, clip: Pick<Clip, 'material' | 'n'>): string[] {
  const lines = body
    .replace(/\n\s{2,}/g, ' ')
    .split('\n')
    .filter((l) => /^\s*-\s+/.test(l))
    .map((l) => l.replace(/^\s*-\s+/, '').trim());
  if (clip.material !== '14') return lines;
  const mine = String(clip.n).padStart(2, '0');
  return lines
    .filter((l) => !/^\d{2}:/.test(l) || l.startsWith(`${mine}:`))
    .map((l) => l.replace(/^\d{2}:\s*/, ''));
}
