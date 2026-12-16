import { useEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { postAction } from '../api.ts';
import { gameNow, hhmm } from '../clock.ts';
import { useFindOnScreen, useSelectionCard } from '../device/deviceView.tsx';
import { useGame } from '../store.ts';
import { lockContent, noteParts, phoneContent, type Screen, screensWith } from './content.ts';
import { usePhoneImage } from './images.ts';
import {
  ContactCard,
  ContactList,
  Conversations,
  PhoneIcon,
  Recents,
  Thread,
  VoicemailList,
} from './PhoneApps.tsx';
import { Passcode, Slider } from './PhoneLock.tsx';
import { phoneHome } from './phoneHome.ts';
import './phone.css';

/** Экран телефона, логические точки: 240 × 400, как у сенсорных телефонов 2009 года (ART-72); на модели — масштабом. */
export const PHONE_PX: [number, number] = [240, 400];
const [SCREEN_W, SCREEN_H] = PHONE_PX;

const DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
/** «Mon, 16 Nov» — дата на экране телефона. */
export const phoneDate = (d: Date) => `${DAYS[d.getDay()]}, ${d.getDate()} ${MONTHS[d.getMonth()]}`;

type App = 'calllog' | 'phonebook' | 'messages' | 'voicemail';
const APPS: readonly { id: App; label: string; screen: Screen }[] = [
  { id: 'calllog', label: 'Call log', screen: 'recents' },
  { id: 'phonebook', label: 'Phonebook', screen: 'contacts' },
  { id: 'messages', label: 'Messages', screen: 'messages' },
  { id: 'voicemail', label: 'Voicemail', screen: 'voicemail' },
];

const TITLE: Record<string, string> = {
  recents: 'Call log',
  contacts: 'Phonebook',
  voicemail: 'Voicemail',
  messages: 'Messages',
  thread: 'Ana',
};

/** Цвета сетки «Menu» на главном экране: девять глянцевых квадратиков. */
const MENU_DOTS = [
  '#3a8fe0',
  '#e0602a',
  '#e8b020',
  '#3c9a1c',
  '#8a4bc0',
  '#d0302a',
  '#20a0a0',
  '#e07ab0',
  '#6a7f96',
];

/** Откуда на экран пришли — туда «Back»: переписка — к списку, карточка — к контактам, списки — в меню или на главный. */
const parentOf = (s: Screen, root: 'home' | 'menu'): Screen =>
  s === 'thread'
    ? 'messages'
    : s.startsWith('contact:')
      ? 'contacts'
      : s === 'messages' || s === 'voicemail'
        ? 'menu'
        : s === 'menu'
          ? 'home'
          : root;

/** Доля экрана, из которой раскрывается приложение: середина нажатого значка. */
function originOf(el: HTMLElement): string {
  const r = el.getBoundingClientRect();
  const s = el.closest('.ph-screen')?.getBoundingClientRect();
  if (!s) return '50% 50%';
  const pct = (v: number, from: number, size: number) =>
    `${(((v - from) / size) * 100).toFixed(0)}%`;
  return `${pct(r.left + r.width / 2, s.left, s.width)} ${pct(r.top + r.height / 2, s.top, s.height)}`;
}

/** Значок уведомления экрана блокировки: пропущенный вызов или конверт. */
const NoteIcon = ({ title }: { title: string }) =>
  /missed/i.test(title) ? (
    <svg className="ph-note-ic ph-note-call" viewBox="0 0 12 12" aria-hidden>
      <circle cx="6" cy="6" r="4.6" />
      <path d="M3.2 8.8 8.8 3.2" />
    </svg>
  ) : (
    <svg className="ph-note-ic ph-note-mail" viewBox="0 0 12 12" aria-hidden>
      <rect x="1.2" y="2.7" width="9.6" height="6.6" />
      <path d="M1.5 3 6 6.6 10.5 3" />
    </svg>
  );

/**
 * Живой экран телефона Габриэля (4c-2; решения автора 11.11 — PH-A, PN-A, CALL-A; WM-B — автор
 * 17.11; вид — ART-105…ART-107, A-292; прогон, этап 12): разметка 240 × 400 приклеена к экрану
 * 3D-телефона в руках (Held3D, useScreenAnchor) — щелчок по экрану, камера подъезжает, телефон
 * остаётся той же вещью. Первый раз — код (Passcode), дальше — «slide to unlock» (Slider). Главный
 * экран — обои L949, часы и нижняя полоса «Call log · Phonebook · Menu»; меню — четыре значка;
 * приложение раскрывается из значка, экраны въезжают сбоку, внизу — «Back». Кнопка «домой» — на
 * корпусе модели (phoneHome), из меню выходят ею. Что открыто — сохраняется (`state.phone`). Esc,
 * правая кнопка мимо экрана или щелчок мимо — снова вещь в руках; сеанс живёт, пока экран вплотную.
 */
export function PhoneLive() {
  const materials = useGame((g) => g.materials);
  const body540 = materials.find((m) => m.id === 'L540')?.body ?? null;
  const body48 = materials.find((m) => m.id === '48')?.body ?? '';
  const content = useMemo(() => (body540 ? phoneContent(body540) : null), [body540]);
  const lock = useMemo(() => lockContent(body48), [body48]);
  // Открыт на файле (выписка, поиск) — сразу экран, без «slide to unlock» (7.5, автор 21.11).
  const [session, setSession] = useState(() => !!useGame.getState().phone?.material);
  const saved = useGame((g) => g.state?.phone?.screen) as Screen | undefined;
  const [screen, setScreen] = useState<Screen>(saved ?? 'home');
  const [dir, setDir] = useState<'open' | 'push' | 'back' | 'none'>('none');
  const [origin, setOrigin] = useState('50% 50%');
  /** Откуда открыли «Call log» и «Phonebook»: с главного экрана или из меню. */
  const root = useRef<'home' | 'menu'>('home');
  const started = useGame((g) => g.state?.started);
  const [now, setNow] = useState(() => gameNow(started));
  useEffect(() => {
    const t = setInterval(() => setNow(gameNow(started)), 10_000);
    return () => clearInterval(t);
  }, [started]);
  const { onUp, button } = useSelectionCard('phone-to-folder', 'phone');
  useFindOnScreen('.held-screen', true);
  const wall = usePhoneImage('wall');
  const zoomed = useRef(false);
  useEffect(
    () => () => {
      phoneHome.go = null;
      phoneHome.calls = null;
    },
    [],
  );

  // Что открыто — в сохранение.
  useEffect(() => {
    if (!content) return;
    useGame.getState().updateState((s) => ({ ...s, phone: { screen } }));
  }, [screen, content]);

  const go = (s: Screen, how: 'open' | 'push' | 'back' = 'push') => {
    setDir(how);
    setScreen(s);
  };
  const unlocked = !!content && session;

  // Открыт на словах выписки или поиска — на том экране, где они стоят.
  const find = useGame((g) => g.find);
  // biome-ignore lint/correctness/useExhaustiveDependencies: только когда пришли слова
  useEffect(() => {
    if (!unlocked || !content || !find || (find.for && find.for !== 'L540')) return;
    const where = screensWith(content, find.q);
    const first = where[0];
    if (first && !where.includes(screen)) {
      setDir('none');
      setScreen(first);
    }
  }, [find, unlocked, content]);

  // Кнопка «домой» на корпусе (3D) — на главный экран.
  phoneHome.go = () => unlocked && screen !== 'home' && go('home', 'back');
  // Зелёная кнопка на корпусе — журнал звонков: раскрывается от неё, как приложение из значка.
  phoneHome.calls = () => {
    if (!unlocked || screen === 'recents') return;
    root.current = screen === 'menu' ? 'menu' : 'home';
    setOrigin('22% 100%');
    go('recents', 'open');
  };
  const date = phoneDate(now);
  const wallStyle = wall ? { backgroundImage: `url(${wall.src})` } : undefined;
  const wallClass = `ph-wall${wall ? '' : ' ph-wall-none'}`;

  // Крупный план обоев экрана блокировки (L949) — на самом телефоне (DV-A).
  const zoomWallpaper = () => {
    if (zoomed.current) return;
    zoomed.current = true;
    void postAction('ОСМОТР', '48 экран блокировки', 'увеличить')
      .then((r) => r.released.length && useGame.getState().addFound(r.released, '48', []))
      // Сбой сети (RV-25): можно приблизить ещё раз.
      .catch(() => {
        zoomed.current = false;
      });
  };

  const open = (a: (typeof APPS)[number], from: 'home' | 'menu', el: HTMLElement) => {
    root.current = from;
    setOrigin(originOf(el));
    go(a.screen, 'open');
  };

  let inner: React.ReactNode;
  if (!unlocked) {
    inner = (
      <div className="ph-lock" data-testid="phone-lock">
        <button
          type="button"
          className={`${wallClass} ph-wallpaper`}
          style={wallStyle}
          aria-label="Обои экрана блокировки"
          tabIndex={-1}
          onDoubleClick={zoomWallpaper}
          onWheel={(e) => e.deltaY < 0 && zoomWallpaper()}
        />
        <div className="ph-lock-top">
          <span className="ph-lock-time">{hhmm(now)}</span>
          <span className="ph-lock-date">{date}</span>
        </div>
        <ul className="ph-notes" data-testid="phone-notifications">
          {lock.notifications.map((n) => {
            const { who, what } = noteParts(n.title);
            return (
              <li key={n.title}>
                <NoteIcon title={n.title} />
                <span className="ph-note-text">
                  <b>{who}</b>
                  {what}
                </span>
                {n.when && <span className="ph-note-when">{n.when}</span>}
              </li>
            );
          })}
        </ul>
        {content ? (
          <div className="ph-lock-bottom">
            <Slider onUnlock={() => setSession(true)} />
          </div>
        ) : (
          <Passcode onUnlock={() => setSession(true)} />
        )}
      </div>
    );
  } else if (screen === 'home' || !content) {
    inner = (
      <div className={`ph-home ph-anim-${dir}`} data-testid="phone-home">
        <div className={wallClass} style={wallStyle} />
        <div className="ph-home-clock">
          <div className="ph-home-time">{hhmm(now)}</div>
          <div className="ph-home-date">{date}</div>
        </div>
        <div className="ph-dock">
          {APPS.slice(0, 2).map((a) => (
            <button
              key={a.id}
              type="button"
              className="ph-dock-btn"
              data-testid={`phone-app-${a.label}`}
              onClick={(e) => open(a, 'home', e.currentTarget)}
            >
              <PhoneIcon name={a.id} size={32} />
              <span>{a.label}</span>
            </button>
          ))}
          <button
            type="button"
            className="ph-dock-btn"
            data-testid="phone-app-Menu"
            onClick={(e) => {
              setOrigin(originOf(e.currentTarget));
              go('menu', 'open');
            }}
          >
            <span className="ph-menu-dots" aria-hidden>
              {MENU_DOTS.map((c) => (
                <i key={c} style={{ backgroundColor: c }} />
              ))}
            </span>
            <span>Menu</span>
          </button>
        </div>
      </div>
    );
  } else if (screen === 'menu') {
    inner = (
      <div
        className={`ph-menu ph-anim-${dir}`}
        style={{ transformOrigin: origin }}
        data-testid="phone-menu"
      >
        {APPS.map((a) => (
          <button
            key={a.id}
            type="button"
            className="ph-menu-btn"
            data-testid={`phone-menu-${a.label}`}
            onClick={(e) => open(a, 'menu', e.currentTarget)}
          >
            <PhoneIcon name={a.id} size={48} />
            <span>{a.label}</span>
          </button>
        ))}
      </div>
    );
  } else {
    const contact = screen.startsWith('contact:') ? screen.slice(8) : null;
    inner = (
      <div
        key={screen}
        className={`ph-app-screen ph-anim-${dir}`}
        style={{ transformOrigin: origin }}
        data-screen={screen}
        data-testid={`phone-screen-${contact ? 'contact' : screen}`}
      >
        <div className="ph-head" data-testid="phone-title">
          {contact ?? TITLE[screen]}
        </div>
        <div className={`ph-content${screen === 'thread' ? ' ph-content-thread' : ''}`}>
          {screen === 'recents' && <Recents p={content} />}
          {screen === 'voicemail' && <VoicemailList p={content} />}
          {screen === 'contacts' && <ContactList p={content} go={(s) => go(s)} />}
          {contact && <ContactCard p={content} name={contact} />}
          {screen === 'messages' && <Conversations p={content} go={(s) => go(s)} />}
          {screen === 'thread' && <Thread p={content} />}
        </div>
        <div className="ph-foot">
          <button
            type="button"
            className="ph-back"
            data-testid="phone-back"
            onClick={() => go(parentOf(screen, root.current), 'back')}
          >
            Back
          </button>
        </div>
      </div>
    );
  }

  return (
    // biome-ignore lint/a11y/noStaticElementInteractions: выделение текста мышью на экране телефона
    <div
      className="ph-screen"
      data-testid="phone-view"
      style={{ width: SCREEN_W, height: SCREEN_H }}
      onMouseUp={onUp}
      onContextMenu={(e) => e.preventDefault()}
    >
      <div className="ph-status" aria-hidden>
        <span className="ph-signal">
          <i />
          <i />
          <i />
          <i />
          <i />
        </span>
        <span className="ph-net">E</span>
        {lock.notifications.length > 0 && (
          <svg className="ph-mail" viewBox="0 0 12 9" data-testid="phone-mail" aria-hidden>
            <rect x="0.6" y="0.6" width="10.8" height="7.8" />
            <path d="M1 1 6 5 11 1" />
          </svg>
        )}
        <span className="ph-battery">
          <i />
        </span>
        <span className="ph-status-time" data-testid="phone-clock">
          {hhmm(now)}
        </span>
      </div>
      <div className="ph-stage">{inner}</div>
      {/* Кнопки у выделения («На стену», «В заключение») — поверх страницы: внутри экрана их бы масштабировало. */}
      {button && createPortal(button, document.body)}
    </div>
  );
}
