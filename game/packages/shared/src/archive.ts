import type { PlayerState } from './schemas.ts';

/**
 * Архив дела на столе (A-260, решения автора 09.11): со старта на стене — персонажи и 01–07,
 * остальные стартовые материалы — в опечатанных конвертах и в коробке «Личные вещи».
 * Конверты упаковал следователь при передаче дела специалисту 16.11.2009. Замков нет:
 * всё вскрывается одним действием в любой момент; содержимое ложится на стену группой под
 * названием конверта.
 */

export type ContainerId = 'protocols' | 'scene' | 'seized' | 'bunker' | 'personal' | 'bank';

export interface Container {
  id: ContainerId;
  /** Надпись на конверте и ярлык группы на стене. */
  label: string;
  /** Что ложится на стену (по описи). */
  files: string[];
  /** Устройства: при вскрытии появляются и на столе (и висят карточками на стене). */
  devices?: string[];
}

const range = (from: number, to: number) =>
  Array.from({ length: to - from + 1 }, (_, i) => String(from + i).padStart(2, '0'));

export const CONTAINERS: readonly Container[] = [
  { id: 'protocols', label: 'Протоколы опроса', files: range(30, 36) },
  {
    id: 'scene',
    label: 'Осмотр места происшествия',
    // Голосовая почта 21 — вложения письма в почте специалиста (A-290, ART-97), не лист папки.
    files: ['22', '23', '25', '26', '27', '51', '18', '19', '20'],
  },
  /**
   * Изъятое при осмотре (FM-B, автор 25.11): вещдоки лежат не в папке с отчётами, а отдельно —
   * в пакете вещдоков с красной лентой; потянули ленту — устройства на столе.
   */
  {
    id: 'seized',
    label: 'Изъятое при осмотре места',
    files: [],
    devices: ['24', '47', '48', '49', '50'],
  },
  {
    id: 'bunker',
    label: 'Документация объекта и программы',
    // Фильм 13 и ролики 14 — файлы на компьютере следователя (ART-96), не листы папки.
    files: [...range(8, 12), '28', '37', '38', '39'],
    // Пачки бумаг из помещений (29) — коробка с девятью пачками, физическая улика (PH-B, решение
    // автора 10.11): берут в руки, а не читают листом.
    devices: ['29'],
  },
  { id: 'personal', label: 'Личные вещи', files: range(40, 46) },
  /**
   * Коробка из банка (A-272, AC-4): появляется на столе после формы «Сообщить о смерти
   * арендатора» (L460 открыт). Опись и лист акта — на стену; микрокассета с проигрывателем бюро
   * (L462) — на стол, слушают на проигрывателе.
   */
  {
    id: 'bank',
    label: 'Aspen Bank · ячейка № 845 · вскрыта 17.11.2009',
    files: ['L460', 'L461'],
    devices: ['L462'],
  },
];

export const CONTAINER_IDS = CONTAINERS.map((c) => c.id) as [ContainerId, ...ContainerId[]];

/** Изъятые вещи (24, 47–50, коробка пачек 29, кассета с проигрывателем L462): берут в руки. */
export const DEVICE_IDS: ReadonlySet<string> = new Set(CONTAINERS.flatMap((c) => c.devices ?? []));

/**
 * 3D-стол (автор 24.11, вместо A-260 п. 3; DC-B — 25.11): содержимое при вскрытии ложится на стол —
 * листы стопкой, устройства из DESK_DEVICES свободно; прочитанное игрок отправляет на стену, закрыв
 * чтение. Коробки «Личные вещи» и из банка — пока как раньше, на стену.
 */
export const SPILL_CONTAINERS: ReadonlySet<ContainerId> = new Set([
  'protocols',
  'scene',
  'seized',
  'bunker',
]);
/**
 * Папки дела (FM-B, автор 25.11: «папки и пакеты прямо на столе»): бумаги не опечатаны — щелчок по
 * папке, и листы стопкой на столе. Пакет вещдоков и коробки вскрывают руками (лента, OG-B).
 */
export const FOLDER_IDS: ReadonlySet<ContainerId> = new Set(['protocols', 'scene', 'bunker']);
/**
 * Изъятые устройства, которые лежат на столе свободно и двигаются, как листы (автор 24.11: «все
 * устройства… ноутбук и радиопост тоже»): камера 24, ноутбук 47, телефон 48, ручка 49,
 * радиопост 50. Коробка пачек 29 и проигрыватель с кассетой L462 — пока на своих местах.
 */
export const DESK_DEVICES: ReadonlySet<string> = new Set(['24', '47', '48', '49', '50']);
/**
 * Можно ли повесить устройство на стену (автор 24.11: «не хочу… наверное… нужно подумать» —
 * пока нет): устройство всегда на столе, к нему возвращаются. Карточка устройства на стене из
 * старого сохранения уходит — устройство ложится на стол.
 */
export const DEVICES_ON_WALL = false;

/**
 * Стартовые листы 01–07 в новом деле (ST-B, A-288): стопкой на столе, письмо бюро 01 сверху; на стену
 * уходят после чтения — на свои начальные места. Сохранения, где они уже на стене, — как были.
 */
export const START_STACK: readonly string[] = ['01', '02', '03', '05', '06', '07'];

/**
 * Опись дела (лист 04) — рабочий лист на планшете с зажимом (OPS-A, автор 26.11): лежит на столе
 * отдельно от стопок, на стену сама не уходит; её можно передвинуть по столу. Галочки — OP-A.
 */
export const INVENTORY_ID = '04';

/**
 * Коробка «Личные вещи» (BOX-B, автор 26.11 — на пробу): вскрыли — остаётся на столе открытой,
 * пакеты 40–46 лежат в ней, их вынимают по одному; на стену сами не уходят.
 */
export const BOX_KEEPS: ReadonlySet<string> = new Set(['40', '41', '42', '43', '44', '45', '46']);

/**
 * Чья стопка лист на столе (VZ-A, A-288): папки — своя, стартовые 01–07 — своя, прочее — общая.
 * Чтение подряд идёт по одной стопке, а не по всему столу.
 */
export function deskGroupOf(id: string): string {
  if (id === INVENTORY_ID) return 'inventory';
  if (START_STACK.includes(id)) return 'start';
  return CONTAINERS.find((c) => c.files.includes(id))?.id ?? 'loose';
}

/** Газета на столе — бумажный номер (E44, A-260): видна, но на стене со старта не висит. */
export const NEWSPAPER_ID = '15';
/**
 * Газета на 3D-столе (автор 25.11): лежит перед игроком посередине — первое, что он видит; двигается
 * и вешается на стену, как лист. Метры стола: x — от середины доски, z — от стены.
 */
export const NEWSPAPER_AT = { x: 0.06, z: 0.64, rot: -0.05 };
/** Сайт газеты — только архив номеров, закладка браузера на компьютере следователя (E44, A-262). */
export const BOOKMARK_IDS = ['17'] as const;
/**
 * Конверт «Прил. 7 · Сервер VL-31» с диском (A-272, AC-2): лежит на столе, пока диск не вставлен
 * в дисковод компьютера; на стену не попадает никогда — это носитель, а не лист.
 */
export const SERVER_DISC_ID = '52';
/** Журналы сервера (L214) открываются, когда диск вставлен: по ним видно, что он в компьютере. */
export const SERVER_LOG_ID = 'L214';
/**
 * Записи на компьютере следователя (ART-96, ART-97, A-290; прогон, этап 10): фильм 13 и ролики 14 —
 * файлы папки «Материалы программы», голосовая почта 21 — вложения письма в почте специалиста. Есть у
 * игрока со старта; листами на стол и стену не ложатся — их смотрят и слушают на компьютере.
 */
export const PC_FILE_IDS = ['13', '14'] as const;
export const PC_MAIL_ID = '21';
export const PC_START_IDS: readonly string[] = [...PC_FILE_IDS, PC_MAIL_ID];
/**
 * Что движок открывает у этих записей: крупные детали кадров («увеличить» — L913, L914) и свойства
 * файлов («свойства» — L970, L971, L972). Тоже остаются на компьютере: детали — на кадре в
 * проигрывателе, свойства — в окне «Свойства».
 */
export const PC_FOUND_IDS: readonly string[] = ['L913', 'L914', 'L970', 'L971', 'L972'];
/** Не висят на стене ни при каком сохранении. */
export const NEVER_ON_WALL = new Set<string>([SERVER_DISC_ID, ...PC_START_IDS, ...PC_FOUND_IDS]);
/** Есть у игрока со старта, но не на стене: газета на столе, закладки браузера, конверт с диском, записи компьютера. */
export const OFF_WALL_IDS = new Set<string>([
  NEWSPAPER_ID,
  ...BOOKMARK_IDS,
  SERVER_DISC_ID,
  ...PC_START_IDS,
]);

/** Что лежит в конверте — материалы и устройства. */
export const containerContents = (c: Container) => [...c.files, ...(c.devices ?? [])];

/**
 * Сохранение без поля `opened` — из времени до конвертов (A-260): у такого игрока всё уже
 * на стене, считаем все конверты вскрытыми.
 */
export const openedOf = (s: Pick<PlayerState, 'opened'>): readonly ContainerId[] =>
  s.opened ?? CONTAINER_IDS;

/** Коробка банка на столе: её содержимое открыто движком (A-272). */
export const BANK_BOX_ID: ContainerId = 'bank';
export const BANK_LIST_ID = 'L460';

export const isOpened = (s: Pick<PlayerState, 'opened'>, id: ContainerId) =>
  openedOf(s).includes(id);

/** Стартовые материалы в невскрытых конвертах: их не видно, их не находит поиск (A-196). */
export function sealedIds(s: Pick<PlayerState, 'opened'>): Set<string> {
  const opened = openedOf(s);
  return new Set(CONTAINERS.filter((c) => !opened.includes(c.id)).flatMap(containerContents));
}

/**
 * Поэтапная выдача (SD5-A, A-288 п. 10; автор 26.11): дело приходит двумя порциями. Первая — бумаги:
 * опись, стартовые листы, три папки, коробка пачек 29, газета, конверт с диском 52. Вторая —
 * вещественные доказательства из камеры хранения бюро: «Изъятое при осмотре места» и «Личные вещи».
 * Её материалы не уходят в браузер, пока она не пришла (как закрытые, P-10).
 */
export const PORTION_2_CONTAINERS: readonly ContainerId[] = ['seized', 'personal'];
export const PORTION_2: ReadonlySet<string> = new Set(
  CONTAINERS.filter((c) => PORTION_2_CONTAINERS.includes(c.id)).flatMap(containerContents),
);
/** Первая порция — что считается для звонка («открывал», OP-A; все весят одинаково). */
export const PORTION_1: readonly string[] = [
  INVENTORY_ID,
  ...START_STACK,
  ...CONTAINERS.filter((c) => FOLDER_IDS.has(c.id)).flatMap(containerContents),
  NEWSPAPER_ID,
  SERVER_DISC_ID,
  // Записи на компьютере (ART-96, ART-97) раньше лежали листами в папках — считаются по-прежнему.
  ...PC_START_IDS,
];

/**
 * Когда звонит камера хранения (SD5-A): открыто не меньше `share` первой порции и прошло не меньше
 * `minMs` игры с её прихода — или, в любом случае, через `maxMs`. Числа — настройка.
 */
export const DELIVERY = { share: 0.7, minMs: 20 * 60_000, maxMs: 40 * 60_000 } as const;

/**
 * Звонок камеры хранения (SD5-A): дежурный без имени, одна фраза. Черновик — окончательный текст и
 * голос — на этапе дизайна.
 */
export const DELIVERY_CALL =
  'Специалист по делу девять — одиннадцать двадцать восемь? Камера хранения. Вещдоки по вашему делу подняли, сейчас принесут.';

/** Доля открытого из первой порции (0…1). */
export function portionShare(looked: readonly string[] | undefined): number {
  const seen = new Set(looked ?? []);
  return PORTION_1.filter((id) => seen.has(id)).length / PORTION_1.length;
}

/** Пора ли звонить (SD5-A): порог и время — или запасной срок. */
export function deliveryDue(s: Pick<PlayerState, 'looked' | 'playMs'>): boolean {
  const t = s.playMs ?? 0;
  return t >= DELIVERY.maxMs || (t >= DELIVERY.minMs && portionShare(s.looked) >= DELIVERY.share);
}

/**
 * Вторая порция уже у игрока по сохранению (SD5-A): сохранение до конвертов (`opened` нет) или
 * короба камеры хранения уже вскрыты — без звонка.
 */
export const deliveredBySave = (s: Pick<PlayerState, 'opened'> | null | undefined): boolean =>
  !!s && (s.opened === undefined || PORTION_2_CONTAINERS.some((c) => s.opened?.includes(c)));
