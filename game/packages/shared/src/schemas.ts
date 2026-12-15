import { z } from 'zod';
import { CONTAINER_IDS } from './archive.ts';

/** Мельче «всей доски» не бывает (boardCamera); 0,1 — запас для низкого окна (T-34; было 0,2). */
export const ZOOM_MIN = 0.1;
export const ZOOM_MAX = 3;

/**
 * Каким предметом материал лежит на столе (TECH_PLAN 4.2, UX-A1): форма по типу, не по значимости.
 * sheet — лист на бланке; stapled — скреплённые листы; half — половина листа; photos — отпечатки;
 * pack — пачка сканов; notebook — тетрадь; disc — диск в конверте; bag — пакет вещдоков;
 * folded — лист, сложенный вдвое (подлинник акта из ячейки, A-272): сгиб виден.
 */
export const MaterialKindSchema = z.enum([
  'sheet',
  'stapled',
  'half',
  'photos',
  'pack',
  'notebook',
  'disc',
  'bag',
  'folded',
]);
export type MaterialKind = z.infer<typeof MaterialKindSchema>;

export const MaterialSchema = z.object({
  /**
   * 01…52 — стартовые; L101…L999 — закрытые (открываются действиями игрока).
   */
  id: z.string().regex(/^(\d{2}|L\d{3})$/),
  title: z.string().min(1),
  placement: z.enum(['desk', 'evidence']),
  kind: MaterialKindSchema,
  body: z.string(),
  sourceFile: z.string(),
});
export type Material = z.infer<typeof MaterialSchema>;

export const CameraSchema = z.object({
  x: z.number(),
  y: z.number(),
  zoom: z.number().min(ZOOM_MIN).max(ZOOM_MAX),
});
export type Camera = z.infer<typeof CameraSchema>;

/**
 * Что висит на стене: материал дела (01…51, L…), карточка персонажа («p:…») или записка
 * игрока («n:…»). Место, наклон на одной кнопке, порядок наложения.
 */
export const WallItemSchema = z.object({
  id: z.string().min(1).max(80),
  x: z.number(),
  y: z.number(),
  z: z.number().int(),
  rot: z.number().min(-180).max(180),
});
export type WallItem = z.infer<typeof WallItemSchema>;

/**
 * Вещь на столе (3D-стол): метры стола — x от центра доски вправо, z от стены к игроку; rot —
 * поворот вокруг вертикали, радианы; layer — порядок укладки (больше — лежит выше). Без x и z —
 * только что высыпана из конверта: где лечь, решает стол (разброс у конверта).
 */
export const DeskItemSchema = z.object({
  id: z.string().min(1).max(80),
  x: z.number().min(-3).max(3).optional(),
  z: z.number().min(-3).max(3).optional(),
  rot: z.number().min(-7).max(7).optional(),
  layer: z.number().int().min(0).max(1_000_000),
});
export type DeskItem = z.infer<typeof DeskItemSchema>;

/** Нить между двумя вещами на стене; игра её не читает и не проверяет (T-5-A). */
export const ThreadSchema = z.object({
  id: z.string().min(1).max(64),
  from: z.string(),
  to: z.string(),
  label: z.string().max(200),
});
export type Thread = z.infer<typeof ThreadSchema>;

/** Записка игрока (карточка) или ярлык (полоска — заголовок своей группы); игра их не читает. */
export const NoteSchema = z.object({
  id: z.string().regex(/^n:[\w-]{1,64}$/),
  kind: z.enum(['note', 'label']),
  text: z.string().max(500),
  /** Размер шрифта, px (по умолчанию — NOTE_STYLE). */
  size: z.number().int().min(10).max(64).optional(),
  /** Ширина, мировые px (по умолчанию — NOTE_STYLE). */
  width: z.number().min(80).max(900).optional(),
});
export type Note = z.infer<typeof NoteSchema>;

/**
 * Выписка на стену (A-272, AC-6; DB-B): выделенные слова с сайта, из почты, с экрана устройства —
 * карточкой-каталожкой рукой следователя; внизу источник, «открыть» — источник на этом месте.
 * Материал — откуда выписано (для формы заключения и P-10: только открытое игроком).
 */
export const ExcerptPlaceSchema = z.object({
  /** `paper` — строка бумажного листа (CMP-C, A-288): полоска на стене, щелчок — лист на строке. */
  kind: z.enum(['site', 'pc', 'laptop', 'phone', 'camera', 'paper']),
  /** Сайт: адрес с путём (`vaultline-program.com/cabinet`). */
  address: z.string().max(300).optional(),
  /** Веб-почта: номер письма. */
  letter: z.number().int().min(1).max(999).optional(),
  /** Устройство: раздел программы сервера или экран телефона, где выписано (7.5, автор 21.11). */
  screen: z.string().max(80).optional(),
});
export const ExcerptSchema = z.object({
  id: z.string().regex(/^x:[\w-]{1,64}$/),
  text: z.string().min(1).max(600),
  material: z.string().regex(/^(\d{2}|L\d{3})$/),
  source: z.string().max(160),
  place: ExcerptPlaceSchema,
});
export type WallExcerpt = z.infer<typeof ExcerptSchema>;

/**
 * Карточка (K-A): выделенная строка материала или материал целиком (тогда цитата — его
 * название) — опора в форме заключения (FM-A). У карточки нет типов, меток и подсветки (P-1).
 * M001… — письма-ответы на запросы, снятые A-272: номер остаётся допустимым, чтобы старое
 * сохранение с такой карточкой читалось (карточка просто не найдёт материала).
 */
export const CardSchema = z.object({
  file: z.string().regex(/^(\d{2}|L\d{3}|M\d{3})$/),
  quote: z.string().min(1).max(2000),
});
export type Card = z.infer<typeof CardSchema>;

/**
 * Ответ на вопрос формы заключения (A-270; FM-A): человек (id карточки или «nobody»), карточка
 * материала (как в запросе) или номер варианта. Своего текста нет. null — пусто.
 */
export const VerdictAnswerSchema = z
  .union([
    z.object({ person: z.string().min(1).max(40) }),
    z.object({ card: CardSchema }),
    z.object({ choice: z.number().int().min(0).max(9) }),
  ])
  .nullable();
export type VerdictAnswer = z.infer<typeof VerdictAnswerSchema>;
/** Сколько вопросов в форме L999 (A-270). */
export const VERDICT_QUESTIONS = 5;
export const VerdictSchema = z.object({
  answers: z.array(VerdictAnswerSchema).length(VERDICT_QUESTIONS),
});

/** Виды: стол (от первого лица) и стена (рабочая поверхность) — решение автора 08.11. */
export const ViewSchema = z.enum(['desk', 'wall']);
export type View = z.infer<typeof ViewSchema>;

/** Окно на рабочем столе ноутбука: что в нём (вид и путь или адрес), где, какого размера. */
export const LapWindowSchema = z.object({
  id: z.string().min(1).max(240),
  kind: z.enum(['folder', 'file', 'props', 'browser', 'printer']),
  /** Папка или файл: путь от рабочего стола («Тревога/vneshnee_take1.wav»). */
  path: z.string().max(240).optional(),
  /** Браузер: открытый адрес. */
  url: z.string().max(400).optional(),
  x: z.number(),
  y: z.number(),
  w: z.number(),
  h: z.number(),
  z: z.number(),
  min: z.boolean(),
  max: z.boolean(),
});
export type LapWindow = z.infer<typeof LapWindowSchema>;

/** Вкладка браузера компьютера и ноутбука (ART-98, ART-103): адрес и свои «назад» и «вперёд». */
export const PcTabSchema = z.object({
  url: z.string().max(400),
  back: z.array(z.string().max(400)).max(30).optional(),
  fwd: z.array(z.string().max(400)).max(30).optional(),
  /** Письмо веб-почты, открытое по выписке. */
  letter: z.number().int().min(1).max(99).optional(),
});
export type PcTab = z.infer<typeof PcTabSchema>;

export const LaptopDeskSchema = z.object({
  /** Значки, которые игрок передвинул: имя → место (px экрана ноутбука). */
  icons: z.record(z.string().max(120), z.object({ x: z.number(), y: z.number() })).optional(),
  windows: z.array(LapWindowSchema).max(30).optional(),
  /** Вкладки браузера ноутбука и номер открытой (ART-103 п. 5; прогон, этап 11). */
  tabs: z.array(PcTabSchema).max(12).optional(),
  tab: z.number().int().min(0).max(11).optional(),
});
export type LaptopDesk = z.infer<typeof LaptopDeskSchema>;

/**
 * Окно компьютера следователя (4c-3): те же поля; path — материал (документ, вкладка терминала). С
 * этапа 10 прогона (ART-95…ART-97): `folder` — папка «Материалы программы», `video` — проигрыватель
 * (path — «13» или «14#3»), `mail` — почта, `audio` — запись из письма (path — «21#2»), `props` —
 * свойства файла (path — файл). Прежние `incoming`, `mbx`, `enc` — из сохранений до A-272, не показываются.
 */
export const PcWindowSchema = LapWindowSchema.extend({
  kind: z.enum([
    'incoming',
    'terminal',
    'browser',
    'doc',
    'mbx',
    'enc',
    'folder',
    'video',
    'mail',
    'audio',
    'props',
  ]),
});
export type PcWindow = z.infer<typeof PcWindowSchema>;
export const PcDeskSchema = z.object({
  icons: z.record(z.string().max(120), z.object({ x: z.number(), y: z.number() })).optional(),
  windows: z.array(PcWindowSchema).max(30).optional(),
  /** Вид папки «Материалы программы» (ART-96): плитка или таблица — выбор игрока. */
  view: z.enum(['tiles', 'table']).optional(),
  /** Вкладки браузера и номер открытой (ART-98). */
  tabs: z.array(PcTabSchema).max(12).optional(),
  tab: z.number().int().min(0).max(11).optional(),
  /** Вводный фильм уже запускался сам при первом подходе к монитору (ART-100). */
  film: z.boolean().optional(),
});

/**
 * 6 (волна 1, RV-54): перевод 5 → 6 один раз применяет догадку про пакет «Изъятое» (seizedFromScene);
 * в версии 6 догадок по отсутствию поля нет.
 */
export const STATE_VERSION = 6;

/**
 * Сколько знаков помещает блокнот (T-41): около 80 страниц обычным почерком. Было 20 000 — прежние
 * страницы (`notebookPages`) склеиваются в сплошной текст и не должны обрезаться.
 */
export const NOTEBOOK_MAX = 60_000;
/** Имя на обложке блокнота: сколько знаков помещает строка «Имя» на табличке. */
export const NOTEBOOK_OWNER_MAX = 24;

export const PlayerStateSchema = z.object({
  version: z.literal(STATE_VERSION),
  view: ViewSchema,
  wall: z.object({
    camera: CameraSchema,
    items: z.array(WallItemSchema),
    threads: z.array(ThreadSchema),
    notes: z.array(NoteSchema),
  }),
  /** Диск сервера вынут из конверта 52 и лежит на столе (A-272, DD-A); вставлен — L214 открыт. */
  discOut: z.boolean().optional(),
  /**
   * Прежнее «кассета вставлена» (UX-17). С 21.11 кассета всегда в проигрывателе (6.4) — поле не
   * пишется, остаётся, чтобы старые сохранения читались.
   */
  cassetteIn: z.boolean().optional(),
  /** Выписки на стене (A-272, DB-B). Нет поля — выписок нет. */
  excerpts: z.array(ExcerptSchema).max(300).optional(),
  /**
   * Вскрытые конверты архива (A-260). Нет поля — сохранение из времени до конвертов: всё уже
   * на стене, конверты считаются вскрытыми (openedOf).
   */
  opened: z.array(z.enum(CONTAINER_IDS)).max(CONTAINER_IDS.length).optional(),
  /**
   * Папки, вынутые из пачек (RD-A, правка автора 10.11): «П-02/18» — папка, что лежала перед
   * листом 18 пачки П-02. Вынутая из пачки пропадает: её листов там больше нет.
   */
  taken: z
    .array(z.string().regex(/^П-0[1-9]\/\d{1,3}$/))
    .max(20)
    .optional(),
  /**
   * Листы, что лежали текстом вниз и перевёрнуты (П-05, листы 19–24): «П-05/19» — блок с листа 19.
   * После переворота они лежат лицом вверх — пачку листают дальше (правка автора 10.11).
   */
  turned: z.array(z.string()).max(20).optional(),
  /**
   * Обрывки, вынутые из материалов (SRC-A, правка автора 10.11): «42/1» — п. 1 личных вещей
   * Н. Харта, обгоревшая половина листа. На стене — своей карточкой «S:42/1».
   */
  pieces: z
    .array(z.string().regex(/^\d{2}\/\d{1,2}$/))
    .max(20)
    .optional(),
  /**
   * Первый день дела у игрока — его настоящая дата (ГГГГ-ММ-ДД). Часы устройств (CL-D, автор
   * 10.11): время — настоящее, дата — 16.11.2009 плюс столько дней, сколько прошло с этого дня.
   */
  started: z
    .string()
    .regex(/^\d{4}-\d{2}-\d{2}$/)
    .optional(),
  /**
   * Блокнот следователя: записи игрока сплошным текстом; игра их не читает (P-1, DV-A — автор 11.11).
   * Страницы считаются раскладкой под размер почерка (T-41), поэтому в сохранении их нет.
   */
  notebook: z.string().max(NOTEBOOK_MAX).optional(),
  /** Прежние страницы блокнота (до T-41): при первой записи склеиваются в `notebook`. */
  notebookPages: z.array(z.string().max(4000)).max(300).optional(),
  /**
   * Имя на обложке служебной книжки (T-41): пишет игрок при первом открытии. Есть значение (хотя бы
   * пустое) — обложку уже открывали, дальше блокнот открывается на странице.
   */
  notebookOwner: z.string().max(NOTEBOOK_OWNER_MAX).optional(),
  /**
   * Рабочий стол ноутбука руководителя (4c-1, правка автора 10.11): где стоят значки и какие
   * окна открыты — как на настоящем ноутбуке, после выхода всё на месте.
   */
  laptop: LaptopDeskSchema.optional(),
  /** Телефон Габриэля (4c-2): какой экран открыт — после выхода телефон там же. */
  phone: z.object({ screen: z.string().max(80) }).optional(),
  /** Компьютер следователя (4c-3): значки и окна рабочего стола — после выхода всё на месте. */
  pc: PcDeskSchema.optional(),
  /**
   * Регистратор радиопоста (4d-1): где стоит перемотка (секунды от начала записи) и метки игрока
   * на шкале (PM-A, автор 12.11 — «пока сделать, потом посмотрю»).
   */
  radio: z
    .object({
      pos: z.number().min(0).max(2_000_000),
      marks: z
        .array(z.object({ t: z.number().min(0).max(2_000_000), label: z.string().max(60) }))
        .max(50),
    })
    .optional(),
  /**
   * Черновик заключения (A-270; RT-B): ответы по вопросам и вопрос, открытый в форме (5 —
   * «Проверьте заключение»). Отправленное заключение хранит сервер.
   */
  verdict: z
    .object({
      answers: z.array(VerdictAnswerSchema).max(VERDICT_QUESTIONS),
      step: z.number().int().min(0).max(VERDICT_QUESTIONS),
      /** Эпилог на столе открыт — конверт больше не подсвечен. */
      epilogueRead: z.boolean().optional(),
    })
    .optional(),
  /**
   * Что лежит на столе свободно (3D-стол, автор 24.11): листы и изъятые устройства из вскрытых
   * конвертов — место и порядок укладки. Нет поля — на столе свободно ничего не лежит.
   */
  desk: z.array(DeskItemSchema).max(300).optional(),
  /**
   * Где лежат открытые папки (автор 27.11: папку тянут — едут листы на ней): метры стола, как у
   * `desk`. Нет записи — папка на своём месте в ряду папок.
   */
  folderAt: z
    .record(
      z.string().max(20),
      z.object({
        x: z.number().min(-3).max(3),
        z: z.number().min(-3).max(3),
        rot: z.number().min(-7).max(7),
        layer: z.number().int().min(-1).max(1_000_000),
      }),
    )
    .optional(),
  /**
   * Что игрок открывал (OP-A, A-288): лист в просмотрщике, вещь в руках. Опись дела ставит у строки
   * карандашную галочку. «Открывал», не «прочитал» и не «важно».
   */
  looked: z
    .array(z.string().regex(/^(\d{2}|L\d{3})$/))
    .max(400)
    .optional(),
  /**
   * Время игры, мс (SD5-A, A-288): идёт, пока игра открыта и видна. По нему — звонок камеры
   * хранения: вторая порция приходит не раньше чем через 20 минут игры и не позже чем через 40.
   */
  playMs: z.number().int().min(0).max(1e11).optional(),
  /**
   * Короба из камеры хранения внесены (SD5-A): после звонка они появляются у стола, когда игрок на
   * стол не смотрит (стена, лист, устройство), — не из воздуха у него на глазах.
   */
  boxesIn: z.boolean().optional(),
  /** Совмещённые на стене листы (WL-A, MG-A): «L990» — висит вместо своих половин. */
  joined: z
    .array(z.string().regex(/^L\d{3}$/))
    .max(20)
    .optional(),
});
export type PlayerState = z.infer<typeof PlayerStateSchema>;
