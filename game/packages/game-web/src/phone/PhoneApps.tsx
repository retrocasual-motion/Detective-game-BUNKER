import { useEffect, useRef, useState } from 'react';
import { mmss2 } from '../pc/clips.ts';
import { type Playback, usePlayback } from '../pc/widgets.tsx';
import { useSubtitles } from '../player/subtitles.ts';
import { useGame } from '../store.ts';
import {
  type Message,
  type PhoneContent,
  phraseAt,
  phraseTime,
  type Screen,
  seconds,
  type Voicemail,
} from './content.ts';
import { type PhoneImage, usePhoneImage } from './images.ts';

/**
 * Приложения телефона (4c-2; вид — ART-105, ART-107; прогон, этап 12): как у сенсорного телефона
 * 2009 года — белые списки со значком слева, фиолетовая шапка и нижняя полоса с «Back» (их рисует
 * `PhoneView`). «Call log» — пропущенные по дням, «Phonebook» — список и карточка, «Messages» —
 * переписка облачками, «Voicemail» — записи с плеером под строкой. Звонить нельзя (CALL-A): кнопок
 * вызова нет, номера только читают. Звука в сборке пока нет (K8): то, что звучит, идёт субтитром
 * всегда. Текст выделяется для выписки (data-material = L540).
 */

const MAT = 'L540';

/** Слова из выписки или поиска, если они для этого телефона. */
const useFindWords = () =>
  useGame((g) => (g.find && (!g.find.for || g.find.for === MAT) ? g.find.q : null));

const GLYPH: Record<Exclude<PhoneImage, 'wall'>, React.ReactNode> = {
  calllog: (
    <path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1l-2.3 2.2Z" />
  ),
  phonebook: (
    <path d="M5 2h13a1 1 0 0 1 1 1v18a1 1 0 0 1-1 1H5Zm7 5.2a2.6 2.6 0 1 0 0 5.2 2.6 2.6 0 0 0 0-5.2Zm-4.4 10h8.8c-.3-2.4-2-3.9-4.4-3.9s-4.1 1.5-4.4 3.9Z" />
  ),
  messages: <path d="M2 5h20v14H2Zm2.3 2 7.7 5.6L19.7 7Zm15.7 1.5-8 5.8-8-5.8V17h16Z" />,
  voicemail: (
    <path d="M6.5 7a5 5 0 1 0 3.9 8.1h3.2A5 5 0 1 0 17.5 7a5 5 0 0 0-3.9 8.1h-3.2A5 5 0 0 0 6.5 7Zm0 2.2a2.8 2.8 0 1 1 0 5.6 2.8 2.8 0 0 1 0-5.6Zm11 0a2.8 2.8 0 1 1 0 5.6 2.8 2.8 0 0 1 0-5.6Z" />
  ),
};

/** Значок приложения: PNG «дешёвое 3D»; нет файла — простой рисунок кодом. */
export function PhoneIcon({ name, size }: { name: Exclude<PhoneImage, 'wall'>; size: number }) {
  const im = usePhoneImage(name);
  return im ? (
    <img
      className="ph-ic"
      src={im.src}
      width={size}
      height={size}
      alt=""
      draggable={false}
      data-icon={name}
    />
  ) : (
    <svg
      className="ph-ic ph-ic-draw"
      viewBox="0 0 24 24"
      width={size}
      height={size}
      aria-hidden
      data-icon={name}
    >
      {GLYPH[name]}
    </svg>
  );
}

/** Шкала записи: тонкая линия с рисочкой; щелчок — к этому месту. */
function Track({ p }: { p: Playback }) {
  const pct = p.dur ? (p.t / p.dur) * 100 : 0;
  return (
    <button
      type="button"
      className="ph-track"
      data-testid="phone-track"
      aria-label="Seek"
      onClick={(e) => {
        const r = e.currentTarget.getBoundingClientRect();
        p.seek(((e.clientX - r.left) / r.width) * p.dur);
      }}
    >
      <span className="ph-track-line">
        <span className="ph-track-fill" style={{ width: `${pct}%` }} />
        <span className="ph-track-tick" style={{ left: `${pct}%` }} />
      </span>
    </button>
  );
}

const Times = ({ p }: { p: Playback }) => (
  <div className="ph-times" data-testid="phone-times">
    <span>{mmss2(p.t)}</span>
    <span>{mmss2(p.dur)}</span>
  </div>
);

/** То, что сейчас звучит: субтитр; пометка о голосе — отдельной строкой, как она стоит в каноне. */
function Subtitle({ note, text }: { note?: string; text: string }) {
  const shown = useSubtitles();
  if (!shown) return null;
  return (
    <p className="ph-sub" data-testid="phone-sub">
      {note && <span className="ph-sub-note">{note}</span>}
      <span className="ph-sub-line">{text}</span>
    </p>
  );
}

const PLAY = <path d="M2 1 9 5 2 9Z" />;
const PAUSE = (
  <>
    <rect x="1.5" y="1" width="2.6" height="8" />
    <rect x="5.9" y="1" width="2.6" height="8" />
  </>
);
const STOP = <rect x="1.5" y="1.5" width="7" height="7" />;
const Glyph = ({ children }: { children: React.ReactNode }) => (
  <svg viewBox="0 0 10 10" width="10" height="10" aria-hidden>
    {children}
  </svg>
);

export function Recents({ p }: { p: PhoneContent }) {
  // Сверху — последние: по дням, с числом пропущенных (L540).
  const days = [...p.missed].reverse();
  return (
    <ul className="ph-list" data-material={MAT} data-testid="phone-recents">
      {days.map((d, k) => (
        <li key={d.day} className="ph-row ph-row-flat">
          <svg className="ph-row-ic ph-missed-ic" viewBox="0 0 20 20" aria-hidden>
            <path d="M4 5.5 10 11l6-5.5" />
            <path d="M4 5.5V9M4 5.5h3.5" />
            <path d="M3 15c4-3.3 10-3.3 14 0" />
          </svg>
          <span className="ph-row-text">
            <span className="ph-row-main ph-missed">Ana{d.count > 1 ? ` (${d.count})` : ''}</span>
            <span className="ph-row-sub">missed</span>
          </span>
          <span className="ph-row-side">{k === 0 && p.lastMissed ? p.lastMissed : d.day}</span>
        </li>
      ))}
    </ul>
  );
}

/** Плеер голосовой почты под строкой записи (образец — диктофон 2009 года). */
function VmPlayer({ v, at }: { v: Voicemail; at: number | null }) {
  const dur = seconds(v.duration);
  const p = usePlayback(dur);
  // Открыли щелчком — запись идёт; открыта на словах выписки — стоит на них.
  // biome-ignore lint/correctness/useExhaustiveDependencies: только при открытии записи
  useEffect(() => {
    if (at === null) p.play();
    else p.seek(at);
  }, []);
  return (
    <div className="ph-vm-body">
      <Times p={p} />
      <Track p={p} />
      <div className="ph-vm-btns">
        <button
          type="button"
          className="ph-round"
          data-testid="phone-play"
          aria-label={p.playing ? 'Pause' : 'Play'}
          onClick={p.toggle}
        >
          <Glyph>{p.playing ? PAUSE : PLAY}</Glyph>
        </button>
        <button
          type="button"
          className="ph-round"
          data-testid="phone-stop"
          aria-label="Stop"
          onClick={p.stop}
        >
          <Glyph>{STOP}</Glyph>
        </button>
      </div>
      <Subtitle text={phraseAt(v.text, p.t, dur)} />
    </div>
  );
}

export function VoicemailList({ p }: { p: PhoneContent }) {
  const [open, setOpen] = useState<{ i: number; at: number | null } | null>(null);
  const words = useFindWords();
  useEffect(() => {
    if (!words) return;
    p.voicemail.some((v, i) => {
      const at = phraseTime(v.text, seconds(v.duration), words);
      if (at === null) return false;
      setOpen({ i, at });
      return true;
    });
  }, [words, p]);
  // Сверху — последние, как в журнале и переписке.
  const rows = p.voicemail.map((v, i) => ({ v, i })).reverse();
  return (
    <ul className="ph-list" data-material={MAT} data-testid="phone-voicemail">
      {rows.map(({ v, i }) => (
        <li key={v.when} className={`ph-row${open?.i === i ? ' ph-row-open' : ''}`}>
          <button
            type="button"
            className="ph-row-hit"
            data-testid={`phone-vm-${i}`}
            aria-expanded={open?.i === i}
            onClick={() => setOpen(open?.i === i ? null : { i, at: null })}
          >
            <PhoneIcon name="voicemail" size={20} />
            <span className="ph-row-text">
              <span className="ph-row-main">Ana</span>
              <span className="ph-row-sub">{v.duration}</span>
            </span>
            <span className="ph-row-side">{v.when}</span>
          </button>
          {open?.i === i && <VmPlayer key={`${i}:${open.at}`} v={v} at={open.at} />}
        </li>
      ))}
    </ul>
  );
}

const PERSON = (
  <svg className="ph-row-ic ph-person" viewBox="0 0 20 20" aria-hidden>
    <circle cx="10" cy="7" r="3.6" />
    <path d="M3 18c.5-4 3.3-6.2 7-6.2s6.5 2.2 7 6.2Z" />
  </svg>
);

export function ContactList({ p, go }: { p: PhoneContent; go: (s: Screen) => void }) {
  return (
    <ul className="ph-list" data-testid="phone-contacts">
      {p.contacts.map((c) => (
        <li key={c.name} className="ph-row">
          <button
            type="button"
            className="ph-row-hit"
            data-testid={`phone-contact-${c.name}`}
            onClick={() => go(`contact:${c.name}`)}
          >
            {PERSON}
            <span className="ph-row-text">
              <span className="ph-row-main">{c.name}</span>
            </span>
          </button>
        </li>
      ))}
    </ul>
  );
}

export function ContactCard({ p, name }: { p: PhoneContent; name: string }) {
  const c = p.contacts.find((x) => x.name === name);
  if (!c) return null;
  const ice = p.ice.startsWith(name);
  return (
    <div className="ph-card" data-material={MAT} data-testid="phone-contact-card">
      <div className="ph-card-top">
        <div className="ph-card-pic" aria-hidden>
          {PERSON}
        </div>
        <div className="ph-card-name">{c.name}</div>
      </div>
      {/* CALL-A: номер только читают — звонить с изъятого телефона нельзя (P-7). */}
      <div className="ph-card-field">
        <span>Mobile</span>
        {c.number}
      </div>
      {ice && (
        <div className="ph-card-field">
          <span>ICE</span>
          {p.ice}
        </div>
      )}
    </div>
  );
}

export function Conversations({ p, go }: { p: PhoneContent; go: (s: Screen) => void }) {
  const last = p.thread[0];
  return (
    <ul className="ph-list" data-testid="phone-conversations">
      <li className="ph-row">
        <button
          type="button"
          className="ph-row-hit"
          data-testid="phone-thread-Ana"
          onClick={() => go('thread')}
        >
          <PhoneIcon name="messages" size={20} />
          <span className="ph-row-text">
            <span className="ph-row-main">Ana</span>
            <span className="ph-row-sub ph-row-snippet">{last?.text}</span>
          </span>
          <span className="ph-row-side">{last?.when.split(',')[0]}</span>
        </button>
      </li>
    </ul>
  );
}

/** Голосовое в облачке: «▶ Voice message · 1:10»; нажали — идёт, под строкой шкала и субтитр. */
function VoiceMessage({ v }: { v: NonNullable<Message['voice']> }) {
  const dur = seconds(v.duration);
  const p = usePlayback(dur);
  const [open, setOpen] = useState(false);
  const body = useRef<HTMLDivElement>(null);
  // Раскрылась — облачко со шкалой и субтитром целиком на экране.
  useEffect(() => {
    if (open) body.current?.parentElement?.scrollIntoView({ block: 'nearest' });
  }, [open]);
  const words = useFindWords();
  // Открыто на словах выписки — запись стоит на них.
  // biome-ignore lint/correctness/useExhaustiveDependencies: только когда пришли слова
  useEffect(() => {
    if (!words) return;
    const q = words.toLowerCase().replace(/\s+/g, ' ').trim();
    const at =
      phraseTime(v.transcript, dur, words) ?? (v.note.toLowerCase().includes(q) ? 0 : null);
    if (at === null) return;
    setOpen(true);
    p.seek(at);
  }, [words]);
  return (
    <>
      <button
        type="button"
        className="ph-voice"
        data-testid="phone-voice"
        aria-label={p.playing ? 'Pause voice message' : 'Play voice message'}
        onClick={() => {
          setOpen(true);
          p.toggle();
        }}
      >
        <Glyph>{p.playing ? PAUSE : PLAY}</Glyph>
        Voice message · {v.duration}
      </button>
      {open && (
        <div className="ph-voice-body" ref={body}>
          <Times p={p} />
          <Track p={p} />
          <Subtitle note={v.note} text={phraseAt(v.transcript, p.t, dur)} />
        </div>
      )}
    </>
  );
}

/** Хвостик облачка — одна фигура с ним: та же заливка и обводка, шва нет (ART-107 п. 2). */
const Tail = () => (
  <svg className="ph-tail" viewBox="0 0 9 12" width="9" height="12" aria-hidden>
    <path className="ph-tail-edge" d="M0 0 L9 6 L0 12" />
    <rect className="ph-tail-join" x="-1" y="1" width="1.6" height="10" />
  </svg>
);

export function Thread({ p }: { p: PhoneContent }) {
  // Порядок — как в каноне: последние сверху (L540).
  return (
    <div className="ph-thread" data-material={MAT} data-testid="phone-thread">
      {p.thread.map((m) => (
        <div
          key={m.when}
          className={`ph-bubble${m.from === 'Gabriel' ? ' ph-bubble-mine' : ''}`}
          data-from={m.from}
        >
          <Tail />
          {m.voice ? <VoiceMessage v={m.voice} /> : m.text}
          <div className="ph-bubble-when">{m.when}</div>
        </div>
      ))}
    </div>
  );
}
