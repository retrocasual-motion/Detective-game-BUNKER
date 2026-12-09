"""Карта эксперимента (GR-B): что в каждом помещении и какой там свет — для заданий генератору (tile_prompts.py).

Источник — design/places/INVENTORY.md (строки «Мебель», «Вид», «Можно», «Нет») и мебель сцены v3. Правила автора 07.12:
- у каждой комнаты свой подход: свои светильники, своё расположение, своя яркость;
- «светлее» — это яркость кадра, а не число ламп; светильники — стандартные для типа комнаты, поимённо и количеством;
  зона отдыха и жилые — уютный тёплый свет (торшеры, бра), рабочие — строже, служебные — плафоны в решётке;
- главное — глубина: градиент света и тени, всё читается;
- у каждой комнаты свой цвет зоны (арт-библия §5): жилые охра, рабочие бирюза, служебные олива.
Карта показывает бункер «как построен»: без следов событий дела (лента, обломки, листы), без личных вещей и бумаг (P-1).

Поля: desc — что это за место и пол; light — светильники (ровно эти); zone — цвет зоны, если отличается от графа;
en — как назвать мебель этой комнаты (вид из сцены → английское название); part_of — помещение рисуется в плитке другого.
"""

# общие названия мебели из сцены v3 (m_<комната>_<вид>)
EN = {
    "длинный стол": "long dark-wood dining table with nine wooden chairs around it (four on each side, one at the end)", "ковёр": "rug",
    "диван": "fabric sofa", "кресло": "fabric armchair", "журнальный столик": "low wooden coffee table",
    "книжный шкаф": "dark wooden bookcase", "тумба проигрывателя": "low cabinet with a vinyl record player on top",
    "полка пластинок": "small shelf of vinyl records",
    "доска объявлений": "notice board on the wall with a few blank pinned sheets", "кулер": "water cooler",
    "стол медика": "doctor's desk with one chair", "стеклянный шкаф": "glass-front medicine cabinet",
    "кушетка": "padded examination couch", "тумба копира": "small cabinet with an office copier on it",
    "щит ключей": "narrow wooden key rack with six small hooks on the wall (seen from above as a thin strip; not a musical instrument)", "раковина": "small wall sink", "кровать": "single bed",
    "тумбочка": "small bedside table", "шкаф": "wardrobe", "столик": "small table with one chair",
    "перегородка": "row of partitioned cubicles", "скамья": "plain wooden bench", "умывальники": "row of washbasins",
    "пульт двери": "small door control panel on the wall (no readable text)", "стеллаж для обуви": "low shoe rack",
    "скобы лестницы": "steel ladder rungs set into the wall", "стол": "desk with one chair",
    "стеллаж с папками": "shelving with plain box files (no readable labels)", "стеллаж": "metal shelving unit",
    "полки": "plain shelves", "тележка": "janitor's cleaning cart", "шкафчики": "row of steel lockers",
    "вытяжка": "extractor hood over the cooker", "остров": "kitchen island with a steel top",
    "плита": "large cooker", "рабочие столы": "stainless-steel worktops", "холодильник": "tall fridge",
    "терминал кухни": "small wall-mounted computer terminal", "панель отметки": "small wall panel with one button",
    "щит генератора": "generator switchboard cabinet on the wall", "насос": "water pump on a plinth",
    "бак суточного запаса": "daily fuel tank", "верстак": "workbench", "генератор": "large diesel generator",
    "фильтровентиляция": "air filtration and ventilation unit", "резервуар": "large water tank",
    "стойка приёмника": "radio receiver equipment rack", "переговорное устройство": "intercom box on the wall",
    "стол оператора": "operator's desk with one chair", "стойка аппаратуры": "telephone line equipment rack",
    "заслонка вентиляции": "small steel ventilation hatch in the wall",
    "заслонка кабельного ввода": "small steel cable-entry hatch in the wall",
    "шкаф со стеклом": "dark wooden cabinet with glass doors", "приставной столик": "side table with a printer on it",
    "раскладушка": "folding camp bed, folded and standing upright against the wall (not set up)",
    "спальник": "rolled-up dark sleeping bag on the floor", "дорожная сумка": "dark travel bag on the floor",
    "план эвакуации": "framed evacuation plan on the wall (no readable text)",
}
SKIP = {"стул", "спинка", "изголовье", "проигрыватель", "копир", "принтер"}   # входят в соседнюю вещь

CAGED = "plain round ceiling-style plafond lamps in a wire cage, mounted on the walls"

ROOMS = {
    # ---------------------------------------------------------------- верхний ярус
    "Тоннель к порталу (BP1)": dict(
        # база всех коридоров — AD-1 (автор 06.12), акцент зоны меняется: служебная — терракота
        look_ref="E:/Projects/bunker-media/references/places/probe_gen89_recolor/AD-1_tablichki_ohra_1800.jpg",
        look_ref_other=True, zone="none",
        desc="Entrance tunnel of the shelter, built exactly like its corridors: board-formed concrete walls with a "
             "darker lower band about 1 m high, a muted terracotta pipe on dark brackets along one wall, a black ladder "
             "cable tray with black conduits along the other wall, a narrow floor drainage channel with a steel grating "
             "along one wall, smooth grey painted concrete floor. Seen from above, the pipe, the cable tray and the "
             "lamps read as narrow shapes hugging the walls. The camera looks strictly straight down: the inner wall faces "
             "are NOT visible, only a thin strip of each; no wall is seen from the side. The light grey square at the far "
             "left end of the attached layout is the open door passage into the airlock, cut through the wall — not a "
             "block, not a box. Door frames in muted terracotta. No signs, no arrows.",
        light=f"Light sources (exactly these, no others): three {CAGED}, evenly spaced along one wall; dim, warm-neutral; "
              "darker towards the far end."),
    "Шлюз": dict(
        desc="Airlock entrance room behind a heavy military blast door (no wheel): the one place where the bunker "
             "feels like a real bunker. Painted concrete floor.",
        light=f"Light sources (exactly these, no others): two {CAGED}, neutral-cool, strict."),
    "Аварийный выход": dict(
        desc="Small emergency-exit compartment: a vertical shaft with steel ladder rungs in the wall; bare painted "
             "concrete; nothing else.",
        light=f"Light sources (exactly these, no others): one {CAGED}; dim."),
    "Коридор жилого блока": dict(
        # итог 07.12: текст той плитки коридора, что на картинке 111 (автор: «один в один»)
        desc="This image shows ONLY a narrow, completely EMPTY curved corridor of the living block — no "
             "furniture of any kind, no beds, no benches, no shelves, no cabinets, nothing standing on the floor. Floor: "
             "wood-look linoleum with a subtle worn walking path along the middle. The light rectangles cutting through the "
             "thick walls on both sides are door openings into rooms that are NOT part of this image: draw each as an open "
             "doorway with a thin ochre door frame on BOTH walls of the corridor (inner and outer), every opening clearly "
             "visible as a dark gap in the wall; no door leaves sticking out into the corridor; keep everything beyond the "
             "openings dark. The open left end continues as an arch into the common room — keep it as plain floor fading out.",
        light="Light sources (exactly these, no others): three plain round wall plafonds evenly spaced along the outer (longer) "
              "wall, warm-neutral light; the corridor gets a little darker between them."),
    **{f"Жилая {i}": dict(
        desc="A small two-bed bedroom of the living block. Floor: wood-look linoleum. Beds with plain grey-blue "
             "blankets and white pillows, made neatly; furniture in dark wood. No personal belongings.",
        light="Light sources (exactly these, no others): two small brass wall sconces, one on the wall above the head of each "
              "bed, warm and soft. No floor lamps, no ceiling light.") for i in range(1, 7)},
    "Душевая": dict(
        desc="Shower room of the living block: three shower cubicles with partitions and a bench; warm grey tiles on "
             "walls and floor, a rubber mat; clean.",
        light="Light sources (exactly these, no others): two plain flat white wall plafonds; soft neutral light."),
    "Санузлы": dict(
        desc="Toilets of the living block: a row of toilet cubicles with partitions and a row of washbasins; warm grey "
             "tiles on walls and floor; clean.",
        light="Light sources (exactly these, no others): two plain flat white wall plafonds; soft neutral light."),
    "Общая зона": dict(
        desc="The common room (dining and lounge) — the warmest, cosiest place of the shelter. Floor: warm wood-look "
             "linoleum. A large terracotta-red wool rug under the lounge. Sofas and armchairs in muted ochre and olive "
             "fabric; tables, chairs and cabinets in dark wood. The middle of the room is an open walkway: keep it free.",
        light="Light sources — count them exactly: TWO brass floor lamps with warm fabric shades in the lounge (one at "
              "the end of each sofa) and FOUR brass wall sconces in total, spaced far apart along the long walls. "
              "Nothing else gives light: no table lamps, no side tables, no extra sconces. The dining area is a little "
              "less lit than the lounge.",
        en={"ковёр": "large terracotta-red rug"}),
    "Медкабинет": dict(
        look_ref="E:/Projects/bunker-media/references/places/eye/EYE_medkabinet.jpg",  # R-B (автор 08.12): фото-вид eye_photo3 вариант 2 (одна дверь, без щита ключей и пятен) + L-A (автор 08.12, «2, генератор»): свет переснят генератором — источники с формой и спадом, глубина; промпт — eye_relight.py; до света — old_0812_before_light
        desc="Small medical room of the shelter — cleaner and lighter than the rest, light grey linoleum floor. Not an "
             "operating room: no surgical lamp, no hospital beds, no white tiles. The doctor's desk has one closed "
             "computer terminal on it and nothing else.",
        light="Light sources (exactly these, no others): plain round white wall plafonds as on the eye-level photo, "
              "bright neutral-warm light — the brightest room — with soft falloff. No floor lamps, no table lamps."),
    "Склад мед.": dict(
        desc="Small medical storeroom: metal shelving along three walls with plain closed cardboard boxes (no labels); "
             "light grey linoleum floor.",
        light="Light sources (exactly these, no others): one plain flat white wall plafond; the room is a little dim at the far end."),
    "Общая лестница (верх)": dict(
        desc="Top of the main staircase: a small landing and a concrete stair flight going down, plain light "
             "grey steel railing along the open side; concrete wall behind the corner post with no opening.",
        light=f"Light sources (exactly these, no others): one {CAGED}, neutral; the flight gets darker as it goes down."),
    "Кабинет координатора": dict(
        desc="Coordinator's office: a desk with one chair at the far wall, a shelving unit with plain box files, a "
             "chair for a visitor. Linoleum floor; work desk tidy, no papers.",
        light="Light sources (exactly these, no others): one brass desk lamp on the desk (the main warm pool of light) and one "
              "dim plain wall plafond.", en={"стол": "desk with one chair and a brass desk lamp"}),
    "Верхний коридор": dict(
        desc="This image shows ONLY an empty corridor of the shelter: warm grey painted walls with the company stripe "
             "(three thin lines, no text), linoleum floor with a worn walking path; nothing standing on the floor.",
        light="Light sources (exactly these, no others): plain wall sconces about every five metres along one wall, warm-neutral; "
              "darker between them."),
    "Поворот": dict(
        desc="This image shows ONLY the corner of the upper corridor: an empty corridor turning, with a steel fire "
             "door standing open, folded flat against the wall. Nothing standing on the floor.",
        light="Light sources (exactly these, no others): one plain wall sconce; dim."),
    "Восточный служебный коридор": dict(
        desc="This image shows ONLY an empty service corridor with shallow niches at the doors on both sides; flat "
             "olive-painted lower wall band (no panels) and the company stripe (three thin lines, no text), interrupted at the doors; painted "
             "concrete floor; at the far end a closed steel door. Nothing standing on the floor.",
        light=f"Light sources (exactly these, no others): three {CAGED} along the corridor; neutral, a little dim.",
        zone="serv"),
    "ниша С": dict(part_of="Восточный служебный коридор"),
    "ниша Ю": dict(part_of="Восточный служебный коридор"),
    "Кабинет руководителя": dict(
        # V-B (автор 07.12): вид комнаты — принятый эталон ART-51 вторым кадром; ковёр, пол, панели — как на нём
        look_ref="E:/Projects/bunker-media/references/places/eye/EYE_kabinet.jpg",   # JPG 1800 px — копия EYE_*.png (большие PNG обрывают загрузку); R-B (автор 08.12): фото-вид eye_photo2 вариант 2 (раскладушка сложена — K-A), правка генератором вклеена только местами (дверь, ковёр, план, ноутбук) + L-A (автор 08.12, «2, генератор»): свет переснят генератором — источники с формой и спадом, глубина; промпт — eye_relight.py; до света — old_0812_before_light
        desc="Director's office, the best-kept room of the shelter: narrow and deep; dark-wood plank floor; light warm "
             "grey walls with the lower metre flat-painted deep teal (no panels) and a teal door frame; dark mahogany furniture. On the desk "
             "exactly: one flat-screen computer monitor with a keyboard (the terminal), one closed laptop beside it and a "
             "brass desk lamp; no second laptop, no papers. The desk is seen strictly from above as one flat "
             "dark-wood top. Nothing stands on the floor except the listed pieces: no boxes, crates, trays or drawers on "
             "the floor, no visitor chairs.",
        light="Light sources (exactly these, no others): the brass desk lamp on the desk (main warm pool) and one dim plain wall "
              "plafond near the door. The rug is evenly lit: no dark blotches and no shadows of things that are not in the room.",
        en={"стол": "large dark mahogany pedestal desk", "ковёр": "one large plain flat-woven beige rug with a thin "
            "grey-green border, filling its whole marked area, slightly flattened on the path from the door to the desk",
            "кресло": "brown leather desk chair", "шкаф со стеклом": "dark mahogany cabinet with glass doors"}),
    "Комната анкет": dict(
        desc="Small questionnaire room: a desk with one chair at the far wall facing the door, a shelving unit on the "
             "left wall with plain stacks of blank forms (no text). Linoleum floor.",
        light="Light sources (exactly these, no others): one desk lamp on the desk — the only light; the corners stay in soft "
              "shadow."),
    "Хоз. помещение": dict(
        desc="Small utility room: plain shelves and a janitor's cleaning cart with a bucket; painted concrete floor.",
        light=f"Light sources (exactly these, no others): one {CAGED}; dim."),
    # ---------------------------------------------------------------- нижний ярус
    "Узел переходов": dict(
        desc="This image shows ONLY an empty junction corridor of the lower level: grey painted "
             "concrete floor filling the whole width, the olive wall paint only as a thin line along the inner edge of the wall tops, a framed evacuation plan on the wall (no readable text); two steel fire doors standing "
             "open against the walls. Nothing standing on the floor.",
        light=f"Light sources (exactly these, no others): three {CAGED} along the corridor; neutral."),
    "Кухня": dict(
        desc="Shelter kitchen — part of the living zone, warm: stainless-steel worktops and a cooker with an extractor "
             "hood along one wall, a kitchen island, two tall fridges, a shelving unit, a small wall terminal. Floor: "
             "warm-grey tiles. Clean, no food packaging with brands.",
        light="Light sources (exactly these, no others): three warm wall lights above the worktops; the island gets the most "
              "light, the corners are softer."),
    "Склад": dict(
        desc="Food storeroom: metal shelving along the walls and one in the middle with plain closed boxes, sacks and "
             "water bottles (no readable labels); painted concrete floor.",
        light=f"Light sources (exactly these, no others): one {CAGED}; neutral, dim corners."),
    "Снаряжение": dict(
        desc="Equipment room: a row of steel lockers and metal shelving with helmets, torches and rolled sleeping bags; "
             "painted concrete floor.",
        light=f"Light sources (exactly these, no others): one {CAGED}; neutral."),
    "Техническая": dict(
        look_ref="E:/Projects/bunker-media/references/places/eye/EYE_tehnicheskaya.jpg",  # R-B (автор 08.12): фото-вид eye_photo3 вариант 2 (одна дверь, ровно один бак) + L-A (автор 08.12, «2, генератор»): свет переснят генератором — источники с формой и спадом, глубина; промпт — eye_relight.py; до света — old_0812_before_light
        desc="Technical room — the machine heart of the shelter: a generator switchboard cabinet, two water pumps, a "
             "daily fuel tank, a workbench, pipes with valves along the walls; painted concrete floor. Brighter than the "
             "living rooms.",
        light=f"Light sources (exactly these, no others): three {CAGED}, neutral-white, evenly spaced — exactly three lamps in the whole room, not four or five; the most evenly lit room."),
    "Холодный склад": dict(
        desc="Cold store: a walk-in cold room with steel shelving on three walls, plain closed boxes; pale steel or "
             "painted concrete floor. Empty in the middle.",
        light=f"Light sources (exactly these, no others): one {CAGED}, cold white."),
    "Западная галерея": dict(
        desc="This image shows ONLY an empty long service gallery: grey painted concrete floor with a worn path, filling the whole width from wall to wall; "
             "the olive wall paint shows only as a thin olive line along the inner edge of the wall tops, never on the floor. Nothing on the floor.",   # проба Z-C 08.12: «открытая пожарная дверь» спорит с V1 (проём без полотна)
        light=f"Light sources (exactly these, no others): {CAGED}, about every five metres along one wall; neutral, darker "
              "between them."),
    "Машинный зал (агрегаты)": dict(
        desc="Plant room: two large diesel generators and an air filtration unit on plinths, pipes and ducts between "
             "them; painted concrete floor. No water tank.",
        light=f"Light sources (exactly these, no others): three {CAGED}, neutral; machinery casts long soft shadows."),
    "Нижний коридор": dict(
        desc="This image shows ONLY an empty long corridor of the lower level: grey painted concrete "
             "floor filling the whole width from wall to wall, the olive wall paint only as a thin line along the inner edge of the wall tops; at the far end it opens to the "   # без полотна пожарной двери — правило V1 (проба Z-C 08.12)
             "foot of a stair. Nothing standing on the floor.",
        light=f"Light sources (exactly these, no others): {CAGED}, about every five metres along one wall; neutral, darker "
              "between them."),
    "Кладовая": dict(
        desc="Small storeroom: plain shelves along three walls with closed boxes and cleaning supplies without labels; "
             "painted concrete floor.",
        light=f"Light sources (exactly these, no others): one {CAGED}; dim."),
    "Узел связи": dict(
        desc="Communications room — the only link to the outside: a long narrow room, a desk with a telephone and a "
             "computer terminal and one chair, a telephone line equipment rack; two small steel hatches in the far wall. "
             "Linoleum floor.",
        light="Light sources (exactly these, no others): two plain flat white wall plafonds; neutral, strict.",
        en={"стол": "desk with a telephone, a computer terminal and one chair"}),
    "Радиопост": dict(
        look_ref="E:/Projects/bunker-media/references/places/eye/EYE_radiopost.jpg",  # R-B (автор 08.12): фото-вид eye_photo3 вариант 2 + L-A (автор 08.12, «2, генератор»): свет переснят генератором — источники с формой и спадом, глубина; промпт — eye_relight.py; до света — old_0812_before_light; тени чуть подняты кривой (гамма 0.88), без местных правок
        desc="Radio room, muted and calm (not a military control room): an operator's desk with one chair, a radio "
             "receiver equipment rack by the wall with a small dimly glowing dial, an intercom box and a small steel "
             "grille window in the wall towards the stair shaft. On the operator's desk: the radio-post computer terminal "
             "(one flat monitor with a keyboard) and the desk lamp. The grille window is a narrow rectangle of dense "
             "perforated steel sheet with many small round holes (no bars) in an olive frame, set into the wall next to the rack, seen from above as a strip in the "
             "wall, directly at the intercom box in the bottom wall (left of the rack), not on a side wall. "
             "The room is NOT a rectangle — follow the outline of the first image exactly: the floor is L-shaped. The "
             "bottom wall steps: on the right (under the rack and the intercom) it is the straight wall of the stair shaft; "
             "on the left the floor continues further down into a small bay below it. The left wall is slanted, not "
             "parallel to the right wall. Worn linoleum floor with a visible fine texture and light even wear, not a flat plain surface; no stains or blotches.",
        light="Light sources (exactly these, no others): one desk lamp on the operator's desk (main warm pool) and the faint glow "
              "of the receiver dial; the rest of the room in soft shadow.",
        en={"стол оператора": "operator's desk with one chair, a computer terminal and a desk lamp"}),
    # лестницы и шахта: только «как построено»; угол ограждения, стойки, плиты — нейтрально, без деталей дела (P-1)
    "Проём общей лестницы": dict(part_of="Общая лестница (верх)"),
    "Общая лестница (низ)": dict(
        zone="serv",
        desc="Bottom of the main staircase: a straight concrete stair flight seen from above, coming down along a "
             "curved wall and ending on the floor of the junction corridor; plain light grey steel railing on the open "
             "side. Bare painted concrete, nothing standing on the steps.",
        light=f"Light sources (exactly these, no others): one {CAGED} at the foot of the stair; the upper steps darker."),
    "стык лестницы и F": dict(part_of="Общая лестница (низ)"),
    "Площадка": dict(
        zone="serv",
        desc="Upper level of the east service stair shaft: a small landing of ribbed steel plate at the west wall with "
             "a plain steel guard railing (handrail and mid-rail on posts) along its open edge, and a steep steel stair "
             "flight going down along the south wall; the rest of the shaft is an open drop, dark below. Nothing on "
             "the landing or the steps.",
        light=f"Light sources (exactly these, no others): one {CAGED} by the door of the landing; the shaft falls off into "
              "shadow below."),
    "Шахта (подножие)": dict(
        zone="serv",
        desc="Bottom of the east service stair shaft: a bare concrete floor about 3 by 4 m where the steep steel stair "
             "flight along the south wall ends; open shaft above. Completely empty floor.",
        light=f"Light sources (exactly these, no others): one {CAGED} on the wall near the corridor door; dim, the far corner "
              "in shadow."),
}
