import type { PcTab } from '@bunker/shared';
import { type FormEvent, useEffect, useRef, useState } from 'react';
import Markdown from 'react-markdown';
import remarkBreaks from 'remark-breaks';
import remarkGfm from 'remark-gfm';
import { postAction } from '../api.ts';
import { formatWait, OFFLINE, useFieldWait } from '../lock.ts';
import { NO_LINKS, remarkSites } from '../paperLinks.tsx';
import { domainOf, goToSite } from '../site.ts';
import { CaseSite } from '../sites/CaseSite.tsx';
import { useGame } from '../store.ts';
import { dateForEngine, forScreen, issueOf, normalizeDate } from './content.ts';
import {
  addBlank,
  closeTab,
  follow,
  fromSaved,
  goBack,
  goFwd,
  openAddress,
  settle,
  type Tab,
  type Tabs,
  toSaved,
} from './tabs.ts';

/**
 * Программы компьютера следователя (4c-3; CO-A, DI-A): браузер со вкладками (ART-98) и архивом номеров
 * газеты (дата выпуска), документ окном. «Сервер объекта VL-31» — ServerApp.tsx (A-272). Всё остаётся на компьютере (DV-A); текст — в запрос (data-material).
 */

const md = (text: string) => (
  <Markdown remarkPlugins={[remarkGfm, remarkBreaks, remarkSites]} components={NO_LINKS}>
    {text}
  </Markdown>
);

/** Ответ движка на ввод в поле: открыто (released / уже было), отказ с текстом, пауза. */
export async function enter(field: string, value: string) {
  const r = await postAction('ПАРОЛЬ', field, value).catch(() => null);
  const g = useGame.getState();
  if (r?.released.length) g.addFound(r.released, 'pc', []);
  if (r?.wait) g.blockField(field, r.wait);
  return r;
}

/** Документ (выпуск газеты и т. п.) — страницей, текст выделяется. */
export function DocWindow({ id }: { id: string }) {
  const m = useGame((g) => g.materials.find((x) => x.id === id));
  if (!m) return null;
  return (
    <div className="lap-doc-scroll">
      <div className="lap-page" data-material={m.id} data-testid="pc-doc">
        {md(forScreen(m.body))}
      </div>
    </div>
  );
}

const ARCHIVE = 'blackwood-chronicle.com/arhiv';
const isArchive = (address: string) => domainOf(address) === 'blackwood-chronicle.com';

/**
 * Браузер компьютера дела (ART-98; образец — `S17_BR-B.png`): вкладки с названием страницы и «×», «＋» —
 * пустая вкладка с адресной строкой; назад и вперёд — у каждой вкладки свои. Сайт из листа, записки,
 * выписки (`pcSite`), из адресной строки или закладки — новой вкладкой; уже открытый адрес — переход
 * на его вкладку. Закладка «Архив газеты» (17) — поле «Дата выпуска» (движок, LK-A), открытый выпуск —
 * страницей. Настоящая вкладка браузера игрока не открывается (A-288 п. 9). Вкладки сохраняются
 * вместе с окнами (`state.pc`).
 */
export function PcBrowser({
  saved,
  at,
  onSave,
  onTitle,
}: {
  saved?: readonly PcTab[];
  at?: number;
  onSave?: (s: { tabs: PcTab[]; tab: number }) => void;
  /** Название открытой страницы — в заголовок окна («Браузер — Архив номеров»). */
  onTitle?: (title: string) => void;
}) {
  const archive = useGame((g) => g.materials.some((m) => m.id === '17'));
  const [s, setS] = useState<Tabs>(() => fromSaved(saved, at, ARCHIVE));
  const [titles, setTitles] = useState<Record<number, string>>({});
  /** «Открыть заново» у вкладки: закладка архива на самой вкладке архива возвращает к полю даты. */
  const [kick, setKick] = useState<{ id: number; n: number }>({ id: 0, n: 0 });
  const cur = s.tabs[s.at];
  const [typed, setTyped] = useState(cur?.url ?? '');
  // biome-ignore lint/correctness/useExhaustiveDependencies: адресная строка — по вкладке и её адресу
  useEffect(() => {
    setTyped(cur?.url ?? '');
  }, [cur?.id, cur?.url]);

  const save = useRef(onSave);
  save.current = onSave;
  useEffect(() => {
    save.current?.(toSaved(s));
  }, [s]);

  /** Адрес «снаружи»: из материала, выписки, адресной строки, закладки. */
  const open = (address: string, letter?: number) =>
    setS((prev) => {
      const next = openAddress(prev, address, letter);
      const tab = next.tabs[next.at];
      if (tab && prev.tabs[prev.at]?.id === tab.id) setKick((k) => ({ id: tab.id, n: k.n + 1 }));
      return next;
    });

  // Ссылка на сайт из листа, записки, выписки — сюда (pcSite.at — каждый новый переход).
  const want = useGame((g) => g.pcSite);
  // biome-ignore lint/correctness/useExhaustiveDependencies: только на новый переход
  useEffect(() => {
    if (!want) return;
    open(want.address, want.letter);
    // Переход сделан — при следующем открытии компьютера браузер не пойдёт по старой ссылке.
    useGame.setState({ pcSite: null });
  }, [want?.at]);

  const title = (t: Tab) =>
    !t.url
      ? 'Новая вкладка'
      : (titles[t.id] ?? (isArchive(t.url) ? 'Архив номеров' : domainOf(t.url)));

  const curTitle = cur?.url ? title(cur) : '';
  const say = useRef(onTitle);
  say.current = onTitle;
  useEffect(() => {
    say.current?.(curTitle);
  }, [curTitle]);

  return (
    <div className="lap-browser pc-browser" data-testid="pc-browser">
      <div className="pc-tabs" role="tablist">
        {s.tabs.map((t, k) => (
          <div
            key={t.id}
            className={k === s.at ? 'pc-tab pc-tab-on' : 'pc-tab'}
            data-testid={`pc-tab-${k + 1}`}
            data-on={k === s.at || undefined}
          >
            <button
              type="button"
              role="tab"
              aria-selected={k === s.at}
              className="pc-tab-name"
              title={title(t)}
              onClick={() => setS((p) => ({ ...p, at: k }))}
            >
              {title(t)}
            </button>
            <button
              type="button"
              className="pc-tab-x"
              aria-label={`Закрыть вкладку «${title(t)}»`}
              data-testid={`pc-tab-close-${k + 1}`}
              onClick={() => setS((p) => closeTab(p, k))}
            >
              ×
            </button>
          </div>
        ))}
        <button
          type="button"
          className="pc-tab-add"
          aria-label="Новая вкладка"
          title="Новая вкладка"
          data-testid="pc-tab-add"
          onClick={() => setS(addBlank)}
        >
          ＋
        </button>
      </div>
      <form
        className="lap-toolbar lap-navbar"
        onSubmit={(e) => {
          e.preventDefault();
          if (typed.trim()) open(typed.trim());
        }}
      >
        <button
          type="button"
          className="lap-round"
          aria-label="Назад"
          data-testid="pc-back"
          disabled={!cur?.back.length}
          onClick={() => setS(goBack)}
        >
          ←
        </button>
        <button
          type="button"
          className="lap-round"
          aria-label="Вперёд"
          data-testid="pc-forward"
          disabled={!cur?.fwd.length}
          onClick={() => setS(goFwd)}
        >
          →
        </button>
        <span className="lap-label">Адрес</span>
        <input
          className="lap-url"
          maxLength={300}
          value={typed}
          aria-label="Адрес"
          data-testid="pc-url"
          // Пустая вкладка «＋» — сразу печатать адрес.
          key={cur?.id}
          // biome-ignore lint/a11y/noAutofocus: новая пустая вкладка — курсор в адресной строке, как в браузерах
          autoFocus={!cur?.url}
          onChange={(e) => setTyped(e.target.value)}
        />
        <button type="submit">Переход</button>
      </form>
      <div className="lap-favbar">
        <span className="lap-label">Закладки</span>
        {archive && (
          <button
            type="button"
            data-testid="pc-fav-17"
            title="Архив номеров газеты"
            onClick={() => open(ARCHIVE)}
          >
            ☆ Архив газеты
          </button>
        )}
      </div>
      {s.tabs.map((t, k) => (
        <TabPage
          key={t.id}
          tab={t}
          on={k === s.at}
          kick={kick.id === t.id ? kick.n : 0}
          onFollow={(address) => setS((p) => (p.tabs[p.at]?.id === t.id ? follow(p, address) : p))}
          onSettle={(address) => setS((p) => settle(p, t.id, address))}
          onTitle={(name) => setTitles((m) => (m[t.id] === name ? m : { ...m, [t.id]: name }))}
        />
      ))}
    </div>
  );
}

type PcPage =
  | { kind: 'blank' }
  | { kind: 'archive' }
  | { kind: 'doc'; id: string }
  | { kind: 'text'; text: string }
  | { kind: 'site'; address: string };

/** Страница вкладки: живёт, пока вкладка открыта (поля форм не теряются при переходе между вкладками). */
function TabPage({
  tab,
  on,
  kick,
  onFollow,
  onSettle,
  onTitle,
}: {
  tab: Tab;
  on: boolean;
  kick: number;
  onFollow: (address: string) => void;
  onSettle: (address: string) => void;
  onTitle: (name: string) => void;
}) {
  const archive = useGame((g) => g.materials.find((m) => m.id === '17'));
  const [page, setPage] = useState<PcPage>({ kind: 'blank' });
  const [date, setDate] = useState('');
  const [msg, setMsg] = useState('');
  const field = 'архив номеров газеты';
  const wait = useFieldWait(field);
  /** Адрес, который вкладка уже загрузила: поправка адреса сервером не грузит страницу второй раз. */
  const loaded = useRef<string | null>(null);
  /** Номер запроса страницы: ответ на прежний адрес не ложится поверх нового. */
  const req = useRef(0);

  // biome-ignore lint/correctness/useExhaustiveDependencies: страница — по адресу вкладки и «открыть заново»
  useEffect(() => {
    const address = tab.url;
    if (!address) {
      loaded.current = '';
      setPage({ kind: 'blank' });
      return;
    }
    if (isArchive(address)) {
      loaded.current = address;
      setPage({ kind: 'archive' });
      onTitle('Архив номеров');
      return;
    }
    if (loaded.current === address) return;
    loaded.current = address;
    const id = ++req.current;
    setPage({ kind: 'text', text: 'Загрузка…' });
    void goToSite(address).then((r) => {
      if (req.current !== id) return;
      if ('address' in r) {
        loaded.current = r.address;
        if (r.address !== address) onSettle(r.address);
        setPage({ kind: 'site', address: r.address });
      } else {
        onTitle(domainOf(address));
        setPage({ kind: 'text', text: r.reply });
      }
    });
  }, [tab.url, kick]);

  const openDate = async (e: FormEvent) => {
    e.preventDefault();
    const d = normalizeDate(date);
    if (!d) {
      setMsg('Дата — в виде ДД.ММ.ГГГГ.');
      return;
    }
    if (wait > 0) return;
    const r = await enter(field, dateForEngine(date, d));
    const issue = r?.released[0] ?? issueOf(useGame.getState().materials, d);
    if (issue) {
      setPage({ kind: 'doc', id: issue.id });
      setMsg('');
    } else setMsg(!r ? `${OFFLINE}.` : (r.reply ?? 'Выпуск за эту дату не оцифрован.'));
  };

  return (
    <div
      className="lap-web"
      hidden={!on}
      data-testid={on ? 'pc-web' : undefined}
      data-material={page.kind === 'doc' ? page.id : page.kind === 'archive' ? '17' : undefined}
    >
      {page.kind === 'archive' && archive ? (
        <div className="pc-news">
          {/* Служебные строки описания (где закладка, какое поле) — не текст страницы. */}
          {md(archive.body.replace(/^(Поле ввода|Закладка браузера)[^\n]*\n?/gm, ''))}
          <form className="pc-news-form" onSubmit={(e) => void openDate(e)}>
            <label>
              Дата выпуска
              <input
                data-testid={on ? 'pc-news-date' : undefined}
                placeholder="ДД.ММ.ГГГГ"
                value={date}
                disabled={wait > 0}
                onChange={(e) => {
                  setDate(e.target.value);
                  setMsg('');
                }}
              />
            </label>
            <button type="submit" data-testid={on ? 'pc-news-open' : undefined} disabled={wait > 0}>
              Открыть
            </button>
          </form>
          <div className="pc-news-msg" data-testid={on ? 'pc-news-msg' : undefined} role="status">
            {wait > 0 ? `Поле не принимает значение. Повторите через ${formatWait(wait)}` : msg}
          </div>
        </div>
      ) : page.kind === 'doc' ? (
        <DocBody id={page.id} on={on} />
      ) : page.kind === 'text' ? (
        <p data-testid={on ? 'pc-web-text' : undefined}>{page.text}</p>
      ) : page.kind === 'site' ? (
        <CaseSite address={page.address} letter={tab.letter} onGo={onFollow} onTitle={onTitle} />
      ) : (
        <p className="pc-empty" data-testid={on ? 'pc-web-blank' : undefined}>
          Пустая страница
        </p>
      )}
    </div>
  );
}

function DocBody({ id, on }: { id: string; on: boolean }) {
  const m = useGame((g) => g.materials.find((x) => x.id === id));
  return m ? <div data-testid={on ? 'pc-issue' : undefined}>{md(m.body)}</div> : null;
}
