"""Плитки карты на локальной H3 — рецепт 08.12 (автор: «доработать локальную до вайба Nano Banana, всё записать»).

Отличия от прежних заданий (redo_jobs / tile_prompts), каждое — от найденной причины брака:
- Промпт по правилам самой модели (pe_i2i_system.md из H3 и руководства Runware/OpenArt): один абзац, сначала
  операция, потом раскладка, потом детали, потом свет; точные числа; **утвердительно** («стена сплошная»),
  без списков «no …» — прежние ~60 запретов называли модели двери, лампы, ржавчину, и она их рисовала.
- Метка лампы в опоре — маленький плоский светлый диск на линии стены, **без ореола**: светящиеся шары в опоре
  H3 копировала как «светящиеся шарики» (замечание автора к Узлу связи).
- Образец вида — принятая плитка Nano Banana другой комнаты (глубина света, контраст, материалы), а не кухня H3.
- Размер — около 2048×2048 по площади (~4,2 Мп): на эту площадь модель настроена (подсказка узла ComfyUI).

  python h3_recipe.py <папка> <комната>[,<комната>...] [seeds=1,2] [mp=4.2] [steps=6] [style=<плитка>] [eye=1]
                     [model=nbpro n=2]
Задание — <папка>/job_recipe.json для design/tools/comfy/h3_image.py; с model=nbpro — <папка>/job_nb.json для
design/tools/kie/kie_quick.py (Nano Banana Pro 2K, 18 кр. за кадр). Опора — gen/prep_recipe/<комната>.png.
"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import tiles, shape_words, tile_prompts as tp
from tile_rooms import ROOMS
from redo_jobs import shape

FINAL = tp.GUIDE / "final"
PREP = tp.GUIDE / "prep_recipe"
GREY, DARK = (150, 150, 146), (58, 58, 56)
NODE_A = -20.3

# Комнаты. furn — что стоит и где (утвердительно, точное число); lamps — None: места по правилу shape_words,
# иначе [(x, y) в долях кадра опоры]; lamp — какие это лампы; extra_light — свет, не висящий на стене (настольная
# лампа); erase/add — правка опоры (как в redo_jobs); floor — пол; zone — цвет зоны словами.
# Вид (автор 09.12 по складам: «светловато, не хватает киношности»; «металл плоский, как краской нарисовали — износ»).
# Прежнее (до 09.12): "Moderate exposure with slight cinematic contrast…" и "clean intact painted steel with light wear
# only on edges and handles".
LOOK_LIGHT = ("Slightly low-key exposure with clear cinematic film contrast and depth: the lamp pool is the brightest "
              "area, the light falls off into deeper soft shadow towards the far walls and corners, which stay dark "
              "grey-brown with every detail still visible.")
# автор 09.12 по g1e: Кладовая — «супер» (эталон износа); Снаряжение — «слишком грязно-пыльно»: убраны «dull rubbed
# patches» и тёмный износ пятнами — они давали грязные разводы на больших плоскостях шкафчиков.
# группа 2 (09.12): «a few tiny dents» давало россыпь вмятин (Холодный склад), а на шкафу — белую задиру (Хоз.) —
# вмятины убраны, царапины только волосяные.
LOOK_MAT = ("Materials photographed sharply as real, used but clean and cared-for objects with tactile surface texture: "
            "painted and powder-coated steel shows a fine orange-peel grain in the paint, only a few faint hairline "
            "scratches, paint worn thin only on the front edges, shelf lips and handles where hands touch, bare grey "
            "metal only in a few tiny spots on the very edges. Large flat steel surfaces stay clean, flat and even in "
            "tone: no dents, no gouges, no torn or peeled paint, no dirt, no dust, no white powder, no grime, no smudges, "
            "no stains, no blotchy or cloudy patches. Visible "
            "bolts, rivets, hinges and seams. Wood with real grain and darker handled edges, cardboard with soft creases "
            "and taped seams, matte concrete, rubber.")

# круг 2 группы 1: в круге 1 пол плоский и ровный (глубина 0,3–0,6), модель добавляла лампу посередине верхней стены
# круг 3: «sheen of wear» давал на полу облака-разводы вокруг пятна лампы (Снаряжение g1b) — матовый, мелкая ровная фактура
FLOOR_C = "matte grey painted concrete floor with a fine, even, uniform concrete grain"
LIGHT1 = (" The single lamp lights the floor below it most; the light falls off gradually across the room, so the "
          "side by the doorway and the corners are clearly dimmer.")


def _shaft_pocket(im, W, H, k):
    """Аварийный выход E2-A: карман шахты в левой стене (пол уходит в стену), лестница у задней стенки, решётка."""
    a = np.asarray(im).copy()
    fc = tuple(int(v) for v in a[int(.5 * H), int(.30 * W)])      # цвет пола опоры
    d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = .07 * W, .20 * W, .40 * H, .60 * H      # глубина ~0,6 м: глубже — карман уходит за край кадра (g5g 21)
    d.rectangle((x0, y0, x1, y1), fill=fc)
    d.rectangle((x1 - 2, .40 * H, .24 * W, .62 * H), fill=fc)   # стереть прежний блок «скобы в стене»
    g0 = x0 + .02 * W                                              # решётка: чуть темнее, частая сетка
    d.rectangle((g0, y0 + .01 * H, x1, y1 - .01 * H), fill=tuple(max(0, c - 28) for c in fc))
    st = max(2, int(.05 * k))
    for x in range(int(g0), int(x1), st): d.line((x, y0 + .01 * H, x, y1 - .01 * H), fill=tuple(max(0, c - 55) for c in fc))
    for y in range(int(y0 + .01 * H), int(y1 - .01 * H), st): d.line((g0, y, x1, y), fill=tuple(max(0, c - 55) for c in fc))
    return im

R = {
    "Техническая": dict(
        what="the technical room of the shelter, its machine heart",
        furn=["a tall grey two-door steel generator switchboard cabinet against the wall at the top left",
              "a wooden workbench along the left wall below the cabinet, with a pegboard of hand tools on the wall above it",
              "one upright cylindrical steel fuel tank at the lower left, seen from above as a circle with a small hatch on its lid",
              "two green electric water pumps with their motors, side by side on one shared raised grey concrete plinth "
              "at the lower centre",
              "light grey pipes with flanges, red hand-wheel valves and one round pressure gauge, running at floor level "
              "along the top wall and the right wall and into the pumps",
              "a small grey wall panel with one red button on the top wall, right of centre (the light grey box there in "
              "<Picture 1>)"],
        lamps=None, lamp="three caged round plafond wall lamps: one in the middle of the top wall, one on the left wall "
                         "above the workbench, one in the middle of the bottom wall behind the pumps", extra_light="",
        floor="smooth, evenly painted grey concrete floor",
        erase=[(.150, .575, .272, .835, (.32, .70)), (.555, .135, .648, .205, (.60, .25))],
        add=[("бак", .212, .705, .112, .112, None, GREY), ("панель", .60, .172, .035, .022, 0, (200, 200, 196))]),
    "Узел связи": dict(
        what="the communications room of the shelter, a 1960s telephone line node",
        furn=["four tall grey steel telephone line equipment racks with small indicator lamps, side by side along the "
              "top wall at the centre-left",
              "a long plain black ribbed rubber floor mat in front of the racks, parallel to them",
              "an open main distribution frame along the left end wall: a long low steel frame with rows of small "
              "terminal blocks and neat bundles of thin wires",
              "a wooden desk at the top right with a beige rotary telephone, a beige 1980s computer terminal and a dark "
              "metal desk lamp, and one wooden chair in front of it",
              "a tall grey two-door steel cabinet against the right end wall",
              "one compact low steel battery stand against the bottom wall right of centre, with one block of black "
              "lead-acid cells and a copper busbar, its short cables running flat straight into the wall behind it"],
        lamps=[(.487, .740), (.712, .630)], lamp="two caged round plafond wall lamps on the long bottom wall",
        extra_light=" The desk lamp is lit and casts a small warm pool on the desk.",
        floor="smooth, even grey-green linoleum floor",
        erase=[(.465, .655, .566, .790, (.50, .62)), (.666, .545, .790, .705, (.70, .52))],
        add=[("стойки", .312, .42, .14, .07, NODE_A, GREY), ("кросс", .214, .66, .2, .045, 60.7, GREY),
             ("батареи", .596, .640, .07, .045, -20.8, DARK), ("шкаф", .849, .498, .07, .06, 78.5, GREY),
             ("коврик", .413, .456, .30, .035, NODE_A, (40, 40, 40))]),
    # ---- группа 1 (09.12, только на плане — только локальная): склады нижнего яруса. Лампа — у двери, на стене без
    # стеллажа (у стены со стеллажом плафон сверху ложится на полки); у двери свободная полоса ≥ 1 м.
    "Склад": dict(
        what="the food storeroom of the shelter",
        furn=["a long light grey steel shelving unit along the top wall, its shelves holding rows of plain closed brown "
              "cardboard boxes and stacked plain tins",
              "a light grey steel shelving unit along the left wall holding shrink-wrapped packs of clear plastic water "
              "bottles",
              "a long light grey steel shelving unit along the bottom wall holding plain off-white cloth sacks of flour and "
              "rice and plain cardboard boxes",
              "one low wooden pallet with four plain off-white sacks stacked on it, flush against the right wall below "
              "the doorway",
              "a folded grey steel platform hand trolley standing flat against the right wall above the doorway"],
        # автор 09.12: стеллаж посередине мешал подойти к стеллажу у стены — убран, середина свободна для прохода
        free="The middle of the room is open floor, so every wall shelving unit can be reached directly.",
        lamps=[(.491, .214)], lamp="one caged round plafond wall lamp in the middle of the top wall", extra_light=LIGHT1,
        floor=FLOOR_C,
        add=[("паллет", .785, .655, .085, .13, 88, (150, 120, 80)), ("тележка", .815, .295, .14, .035, 88, GREY),
             ]),
    "Снаряжение": dict(
        what="the equipment room of the shelter, where the residents' outdoor and emergency gear is kept",
        furn=["a row of six tall light grey steel lockers along the bottom wall, doors closed, with small handles and "
              "vent slots",
              "a light grey steel shelving unit along the left wall holding neatly rolled sleeping bags in dark blue and "
              "grey and stacked plain grey storage boxes",
              "a light grey steel shelving unit along the top wall holding a row of plain white hard hats, black hand "
              "torches and plain grey first-aid cases",
              "a low wooden shoe rack with pairs of rubber boots and trainers, flush against the right wall above the "
              "doorway",
              "one plain wooden bench flush against the right wall below the doorway"],
        lamps=[(.780, .250)], lamp="one caged round plafond wall lamp on the top wall, right of the shelving, above the free floor near the doorway", extra_light=LIGHT1,
        floor=FLOOR_C,
        add=[("обувь", .815, .335, .13, .05, 92, (120, 95, 65)), ("скамья", .805, .705, .14, .055, 92, (150, 120, 80))]),
    "Кладовая": dict(
        what="a small storeroom for cleaning supplies and household stock",
        furn=["plain light grey steel shelves along the left wall holding closed cardboard boxes and plastic-wrapped packs "
              "of toilet rolls",
              "plain light grey steel shelves along the top wall holding plain white and pale blue plastic bottles of "
              "cleaning liquid and stacked plastic buckets",
              "plain light grey steel shelves along the right wall holding closed cardboard boxes and rolls of paper "
              "towels",
              "a grey plastic mop bucket on castors with a mop, standing in the corner against the bottom wall right of "
              "the doorway",
              "a small grey steel platform trolley with two stacked closed cardboard boxes, standing flush against the "
              "bottom wall left of the doorway"],
        lamps=[(.500, .200)], lamp="one caged round plafond wall lamp in the middle of the top wall", extra_light=LIGHT1,
        floor=FLOOR_C,
        add=[("ведро", .705, .765, .065, .06, 0, (110, 110, 110)), ("тележка", .30, .755, .13, .08, 0, (150, 120, 80))]),
    # ---- группа 2 (09.12, только на плане — только локальная). Износ — как Кладовая (чистый металл, LOOK_MAT).
    "Холодный склад": dict(
        what="the walk-in cold store of the shelter, a refrigerated room for food",
        furn=["a long light grey steel shelving unit along the top wall, right part, holding plain closed white plastic "
              "food crates and plain cardboard boxes",
              "a light grey steel shelving unit along the right wall holding plain closed white plastic food crates",
              "a long light grey steel shelving unit along the bottom wall, right part, holding plain closed cardboard boxes "
              "and stacked plain tins",
              "a neat stack of three empty grey plastic crates flush against the left wall above the doorway"],
        free="The left half of the room by the doorway is open floor.",
        lamps=[(.300, .215)], lamp="one caged round plafond wall lamp on the top wall, left of the shelving, above the "
                                     "free floor near the doorway",
        extra_light=LIGHT1 + " The light is cold white, as in a refrigerated room.",
        floor=FLOOR_C,   # g2b: «pale grey» — пол 127–146 при норме до 125
        add=[("ящики", .215, .33, .07, .07, 0, GREY)]),
    "Хоз. помещение": dict(
        what="the small utility room of the shelter, where the caretaker keeps the cleaning equipment",
        furn=["a long run of plain light grey steel shelves along the bottom wall holding plastic buckets, folded cloths, "
              "plain white and pale blue plastic bottles of cleaning liquid and closed cardboard boxes",
              "a grey janitor's cleaning cart with a yellow mop bucket, a mop and a broom, parked flush in the corner "
              "against the top wall at the right",
              "a deep grey utility sink with one tap, fixed flush against the top wall left of the middle",
              "a tall narrow light grey steel cleaning cupboard with two closed doors, flush against the right wall"],
        lamps=[(.520, .215)], lamp="one caged round plafond wall lamp in the middle of the top wall", extra_light=LIGHT1,
        floor=FLOOR_C,
        add=[("раковина", .36, .245, .11, .07, 0, (170, 170, 166)), ("шкаф", .815, .58, .16, .06, 90, GREY)]),
    "Склад мед.": dict(
        what="the small medical storeroom of the shelter, next to the doctor's room",
        furn=["a light grey steel shelving unit along the whole left wall holding plain closed white cardboard boxes",
              "a light grey steel shelving unit along the top wall, left part, holding plain closed white cardboard boxes "
              "and clear plastic storage boxes of bandages",
              "a light grey steel shelving unit along the bottom wall, left part, holding plain closed white cardboard "
              "boxes and stacked plain plastic trays"],
        free="The right part of the room by the doorway is open floor.",
        # g2: «flat white plafond» вышел большим белым шаром, светлый линолеум — пол 128–141 (норма до 125)
        # 09.12 автор: «лампа странная, что-то закрывается и круг» (белый шар в полу-решётке) — обычный плафон в решётке
        lamps=[(.720, .240)], lamp="one caged round plafond wall lamp on the top wall, right of the shelving, above the "
                                     "free floor near the doorway",
        extra_light=LIGHT1,
        floor="smooth, even mid grey linoleum floor"),
    # ---- группа 3 (09.12, только на плане — только локальная H3)
    "Кабинет координатора": dict(
        what="the coordinator's office of the shelter, a tidy small work office",
        furn=["a plain wooden office desk flush against the top wall, on it one beige 1980s computer terminal with its "
              "keyboard and one brass desk lamp, no papers",
              "one grey office swivel chair at the desk",
              "a tall light grey steel shelving unit flush against the right wall, holding rows of plain grey box files "
              "with blank spines",
              "one plain wooden visitor chair against the left wall, facing the desk",
              "a low grey steel cabinet with a small beige office printer on it, flush against the left wall above the "
              "visitor chair",
              "one green potted plant in a plain pot in the bottom left corner"],
        # g3: модель во всех 6 кадрах добавляла плафон посередине верхней стены (вторую лампу) — ставим его туда
        lamps=[(.480, .185)], lamp="one dim caged round plafond wall lamp in the middle of the top wall, above the desk",
        extra_light=(" The brass desk lamp is lit and is the main light: a warm pool on the desk and the floor around "
                     "it; the rest of the room falls off into soft shadow."),
        floor="smooth, even blue-grey linoleum floor",
        add=[("принтер", .225, .33, .11, .06, 90, GREY), ("цветок", .26, .76, .055, .055, 0, (70, 110, 60))]),
    "Душевая": dict(
        what="the shower room of the living block",
        # g3: шторка сверху читалась как полки с полотенцами или батарея — убрана
        furn=["three open shower stalls side by side along the left wall, separated by two low partition walls tiled "
              "in warm grey, each stall with one chrome shower head and mixer on the left wall and a small round floor "
              "drain, open at the front with no curtain and no door",
              "one plain wooden bench flush against the right wall above the doorway, with a row of empty chrome "
              "wall hooks above it"],
        lamps=[(.560, .215), (.560, .770)], lamp="two oval frosted-glass bulkhead wall lamps with a thin grille, one "
                                                 "in the middle of the top wall and one in the middle of the bottom wall",
        extra_light="",
        floor="small warm grey ceramic floor tiles with fine grout lines, clean and dry"),
    "Санузлы": dict(
        what="the toilets of the living block",
        furn=["a row of three toilet cubicles along the bottom wall, right part, separated by pale grey laminate "
              "partition walls, each with its door closed",
              "a long warm grey tiled counter with three white washbasins and chrome taps flush against the left wall, "
              "with a long plain mirror on the wall above it",
              "one small chrome waste bin and a white paper towel dispenser on the wall by the washbasins"],
        # g3/g3b: с двумя лампами у верхней стены плоско (глубина 0,46–0,61 из 12 кадров) — одна лампа на глухой правой стене
        lamps=[(.855, .500)], lamp="one oval frosted-glass bulkhead wall lamp with a thin grille in the middle of the "
                                   "right wall",
        extra_light=(" The single lamp lights the right part of the room most; the light falls off across the room, so "
                     "the washbasins on the left wall and the corners are clearly dimmer."),
        floor="small warm grey ceramic floor tiles with fine grout lines, clean and dry"),
    # ---- группа 4 (09.12, только на плане — только локальная H3). Коридоры — без мебели: вместо списка блоков
    # body; пожарные двери не рисуем (правило V1: проём без полотна); пол без «worn path» (давал облака).
    "Машинный зал (агрегаты)": dict(
        what="the plant room of the shelter",
        furn=["a large dark green diesel generator set on a low grey concrete plinth, seen from above: engine block, "
              "radiator grille at one end and a short exhaust pipe going into the wall",
              "a second identical dark green diesel generator set on its own low grey concrete plinth next to the first",
              "a light grey steel air filtration unit, a tall box with a round fan housing and a square duct rising into "
              "the wall"],
        lamps=None, lamp="three caged round plafond wall lamps",
        extra_light=" The machines cast long soft shadows across the floor.",
        floor=FLOOR_C),
    "Узел переходов": dict(
        what="an empty straight junction corridor of the lower level that links several passages",
        body="The corridor is empty: nothing stands on the floor, which fills the whole width from wall to wall. "
             "Along the foot of one long wall runs one thin pipe in the zone colour, held by small steel clamps.",
        # авто ставило все три на короткий торец — вручную на длинные стены между проёмами
        lamps=[(.13, .355), (.38, .645), (.86, .355)],
        # g4b: лишние лампы на обеих стенах — места названы
        lamp="three caged round plafond wall lamps: two on the upper long wall near its two ends and one on the lower "
             "long wall left of the middle; no other lamps anywhere", extra_light="",
        floor=FLOOR_C),
    "Верхний коридор": dict(
        what="an empty long curved corridor of the upper level of the shelter, a segment of a ring",
        body="The corridor is empty: nothing stands on the floor, which fills the whole width from wall to wall "
             "along the whole curve.",
        # g4b: лампы на обеих дугах, нижняя стена сбоку в перспективе — названо, где лампы и что стены видны только срезом
        lamps=None, lamp="caged round plafond wall lamps, all on the lower, shorter curved wall; the upper, longer curved "
                         "wall has no lamps at all", extra_light=" Both curved walls are seen only as their flat cut tops "
                         "with a thin strip of the inner face; neither wall is seen from the side.",
        floor="smooth, even warm grey linoleum floor"),
    "Поворот": dict(
        what="the empty corner where the upper corridor of the shelter turns",
        body="The corner is empty: nothing stands on the floor, which fills the whole space from wall to wall.",
        lamps=[(.855, .50)], lamp="one caged round plafond wall lamp in the middle of the right end wall",
        # g4b: спад слишком сильный (глубина 1,1–1,5, левый край тёмный) — мягче
        extra_light=" The single lamp lights the right part most; the far left end is only somewhat dimmer and stays "
                    "clearly lit, never dark.",
        floor="smooth, even warm grey linoleum floor"),
    # ---- группа 5 (09.12, только на плане — только локальная H3)
    "Аварийный выход": dict(
        # 10.12 автор: кольцо посреди комнаты (E1-C, 228) — «ужасно». По референсам (229, фото 5–6) выбран E2-A:
        # низ шахты — квадратный карман в левой стене, прямая стальная лестница у его задней стенки, пол — решётка.
        what="the small emergency-exit compartment of the shelter, the foot of a vertical escape shaft",
        # g5e: в 4 из 6 стена комнаты прошла поперёк входа в карман; лишний брусок от нарисованных боковин
        body=("In the middle of the left wall the room opens into a recess about one metre wide and "
              "sixty centimetres deep, exactly where <Picture 1> shows the floor reaching into the wall: this recess "
              "is the bottom of a vertical escape shaft. The recess is open to the room along its whole width: the left "
              "wall of the room stops on both sides of it and turns inwards to form the two side walls of the recess, "
              "so there is no wall, no sill and no door between the room and the recess, and one steps straight from the "
              "room onto the recess floor. Its three walls are plain grey concrete, cut at the same height as all the "
              "other walls. A straight steel ladder of the kind used in escape shafts, painted light grey, with two "
              "side rails and round rungs, stands exactly vertical against the back wall of the recess, the wall "
              "farthest from the room and parallel to the left wall of the room, fixed to it with short brackets, and "
              "rises up the shaft towards the escape hatch above (the ceiling is removed and not shown). Seen from "
              "above it shows as a narrow ladder lying along the inner face of that back wall, from the grating up to "
              "the cut top of the wall; it does not lean, it is not on the side walls of the recess and nothing of it "
              "hooks over or hangs over any wall top. The "
              "floor of the recess is a steel floor grating, exactly where <Picture 1> shows the fine grid. The rest of "
              "the room is open bare floor; nothing stands in the room."),
        paint=lambda im, W, H, k: _shaft_pocket(im, W, H, k),
        lamps=None, lamp="one caged round plafond wall lamp on the top wall; the bottom wall, the side walls and the recess "
        "have no lamps", extra_light=LIGHT1,
        floor=FLOOR_C),
    "Общая лестница (низ)": dict(
        what="the lower flight of the main staircase of the shelter, seen from above",
        body=("A straight run of plain grey concrete steps fills the whole floor area of <Picture 1>, each step a long "
              "narrow band across the width of the flight, following the gentle curve of the upper wall; the steps "
              "descend from the right end to the left end, where the flight ends on the floor of the junction corridor. "
              "A plain light grey steel handrail is fixed along the upper wall. Nothing stands on the steps."),
        lamps=[(.22, .33)], lamp="one caged round plafond wall lamp at the foot of the stair", extra_light=(
            " The lamp lights the lower steps most; the upper steps at the right end are clearly darker."),
        floor="bare grey painted concrete"),
}
ZONE_TXT = {
    "serv": "muted greyish olive (#5f5f40)",
    "work": "deep muted teal (#1f5c63)",
    "live": "muted mustard ochre (#b08a3a)",
}
NUMW = ["no", "one", "two", "three", "four", "five", "six"]


def lamp_marks(room, m, W, H):
    r = R[room]
    if r["lamps"] is not None:
        return [(x * W, y * H) for x, y in r["lamps"]]
    sx, sy = W / m["w"], H / m["h"]
    return [(x * sx, y * sy) for x, y in shape_words.lamp_points(room, ROOMS[room]["light"], m)]


def guide(room):
    """Опора: план Blender → тёмная порода вокруг, проёмы тёмным разрывом с косяками цвета зоны (как R-A),
    лампы — плоские светлые диски без ореола, правки блоков мебели."""
    m = tp.META[room]
    g = Image.open(tiles.GUIDE / f"{room}.png").convert("RGB")
    keep = tiles.keep_mask(room, m, g)
    lp = shape_words.lamp_points
    shape_words.lamp_points = lambda *a, **k: []        # двери — как в R-A, лампы рисуем сами
    try:
        tiles.paint_guide_R(g, room, m)
    finally:
        shape_words.lamp_points = lp
    im = Image.composite(g, Image.new("RGB", g.size, tiles.ROCK), keep)
    W, H = im.size
    r = R[room]
    if r.get("erase"):
        fl = np.asarray(tiles.room_mask(room, m, 0, size=(W, H))) > 0
        mk = Image.new("L", im.size, 0); dm = ImageDraw.Draw(mk)
        for x0, y0, x1, y1, _ in r["erase"]:
            dm.rectangle((x0 * W, y0 * H, x1 * W, y1 * H), fill=255)
        hole = (np.asarray(mk) > 0) & fl
        known = (fl & ~hole).astype(np.float32)
        a = np.asarray(im, np.float32)
        den = ndimage.gaussian_filter(known, 25) + 1e-6
        fill = np.stack([ndimage.gaussian_filter(a[..., c] * known, 25) / den for c in range(3)], -1)
        im = Image.fromarray(np.clip(np.where(hole[..., None], fill, a), 0, 255).astype(np.uint8))
    if r.get("paint"):   # своя правка опоры рисунком (карман шахты и т.п.): paint(im, W, H, k) -> im
        im = r["paint"](im, W, H, W / m["w_m"])
    sh = Image.new("L", im.size, 0); ds = ImageDraw.Draw(sh)
    for _, cx, cy, L, D, ang, col in r.get("add", []):
        shape(ds, cx, cy, L, D, ang, W, H, off=6, fill=120)
    im = Image.composite(Image.new("RGB", im.size, (20, 20, 20)), im, sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    for _, cx, cy, L, D, ang, col in r.get("add", []):
        shape(d, cx, cy, L, D, ang, W, H, fill=col, outline=tuple(max(0, c - 40) for c in col))
    k = W / m["w_m"]; rr = 0.14 * k
    for x, y in lamp_marks(room, m, W, H):
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(214, 212, 204), outline=(120, 118, 112))
    PREP.mkdir(exist_ok=True); p = PREP / f"{room}.png"; im.save(p); return p


def walls_txt(room):
    """Форма комнаты и стены — словами shape_words, но утвердительно (без «NOT», «not straight», «no doorway…»)."""
    t = shape_words.describe(room)
    t = t.replace("the first image", "<Picture 1>")
    t = re.sub(r"The room is NOT a plain rectangle — follow the outline of the floor in <Picture 1> exactly:",
               "The floor outline follows <Picture 1> exactly:", t)
    t = re.sub(r", not straight", "", t)
    t = re.sub(r" Every wall marked solid is closed along its whole length:[^.]*\.", "", t)
    t = t.replace("solid, closed", "one continuous solid wall")
    return t


def doors_txt(room):
    ds = tiles.doors_of(room, tp.META[room])
    n = len(ds)
    if n == 0:        # лестница: концы марша открыты, дверей нет
        return ""
    where = "; ".join(f"at the {tp.where((x, y, x, y))}" for x, y in ds)
    return (f" The room has exactly {NUMW[n]} doorway{'s' if n != 1 else ''} ({where}), exactly where <Picture 1> shows "
            "the black gap in the wall: an empty opening through the full thickness of the wall, showing the dark unlit "
            "passage beyond, framed by a thin flat door frame in the zone colour.")


CAM_TOP = ("The camera is very high above the exact centre of the room and looks exactly straight down with a long "
           "telephoto lens, like an architectural plan photograph: the walls are seen almost only as their flat cut tops, "
           "the inner wall faces show at most as an equally thin sliver on all four sides, every wall line stays straight "
           "and exactly where <Picture 1> draws it, and no wall leans, slants or tilts towards the camera. ")


def prompt(room, style_n, eye_n=None, cam=None):
    r = R[room]; m = tp.META[room]
    zone = ZONE_TXT.get(ROOMS[room].get("zone", tp.SPACE[room]["zone"]), ZONE_TXT["serv"])
    W, H = tiles.Image.open(PREP / f"{room}.png").size
    n_l = len(lamp_marks(room, m, W, H))
    t = ("Turn <Picture 1>, a flat colour-block floor plan, into a realistic photograph of the same room of an underground "
         f"civil-defence shelter seen straight from above with the ceiling removed: {r['what']}. "
         "Keep the layout of <Picture 1> exactly: the floor outline, the dark bands that become the cut tops of thick "
         "concrete walls, the black gaps that become doorways, and every coloured block, each at the same position, "
         "size and orientation and within the same framing. "
         + walls_txt(room) + doors_txt(room) +
         (" " + r["body"] + " " if r.get("body") else
          " The blocks of <Picture 1> are, one by one: " + "; ".join(r["furn"]) + ". ") +
         f"The floor is {r['floor']}, clean, even in tone and free for walking between the pieces. " + (r.get("free", "") + " " if r.get("free") else "") +
         "From each doorway a clear free path at least one metre wide leads straight into the room. " +
         ("" if r.get("body") else "Every piece stands flush against its wall and parallel to it, exactly as the "
                                   "blocks in <Picture 1>. ")
         + (CAM_TOP if cam == "top" else "") +
         "The cut top of each wall is rough grey concrete; along it a thin strip of the inner wall face is visible, "
         f"painted {zone} on the lower metre with three thin stripes along its top and warm grey above. "
         "The dark area outside the walls is plain matte dark rock. "
         f"The {n_l} small light discs on the wall line in <Picture 1> are the light sources: {r['lamp']}, "
         f"{n_l} in total, each mounted on the inner face of its wall just below the wall top and sticking out into the "
         "room, seen from above as a small caged plafond at the foot of the wall band, with a small bright bulb behind "
         "the wire cage; the cut top of the wall above stays bare concrete and the rest of every wall is plain painted "
         "wall."
         + r["extra_light"] +
         " Light: these lamps are the only light. Each throws a soft neutral-warm pool onto the floor and the nearby "
         "wall that fades smoothly with distance, so the room has a clear gentle gradient from the bright pools to "
         "dimmer, softer corners and wall ends; every object casts a short soft shadow away from the nearest lamp and "
         "sits on a crisp dark contact shadow. " + LOOK_LIGHT + " " + LOOK_MAT + " Every surface is free of lettering. ")
    t += (f"<Picture {style_n}> is a finished tile of another room of this same map: match its camera, the way it "
          "renders wall tops and doorways, its colour grade and its photographic sharpness, with a slightly darker, "
          "more contrasty and deeper light than it; its furniture, outline and zone colour belong to that other room.")
    if eye_n:
        t += (f" <Picture {eye_n}> is this same room photographed from its doorway: take from it the look, colours and "
              "materials of the equipment; the camera stays straight overhead and the layout comes from <Picture 1>.")
    return t


STYLE_FOR = {"Техническая": FINAL / "LK-NB_Узел связи.png", "Узел связи": FINAL / "LK-NB_Техническая.png"}


def main():
    out = pathlib.Path(sys.argv[1]); rooms = sys.argv[2].split(",")
    opt = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
    mps = [float(x) for x in opt.get("mp", "4.2").split(",")]   # 4.2 Мп — площадь, на которую настроена H3
    jobs = []
    for room in rooms:
        g = guide(room)
        style = pathlib.Path(opt["style"]) if "style" in opt else STYLE_FOR.get(room, FINAL / "LK-NB_Техническая.png")
        refs = [str(g), str(style)]
        eye = ROOMS[room].get("look_ref") if opt.get("eye") == "1" else None
        if eye: refs.append(eye)
        pr = prompt(room, 2, 3 if eye else None, opt.get("cam"))
        if opt.get("model") == "nbpro":   # тот же рецепт для Nano Banana Pro (kie_quick.py, 18 кр. за кадр)
            pr = pr.replace("<Picture 1>", "the first image").replace("<Picture 2>", "the second image").replace(
                "<Picture 3>", "the third image")
            for k in range(int(opt.get("n", 2))):
                jobs.append({"label": f"NB_{k + 1}_{room}", "model": "nbpro", "prompt": pr, "ref": refs,
                             "aspect": tp.META[room]["aspect"]})
            continue
        for mp in mps:
            for s in [int(x) for x in opt.get("seeds", "1,2,3,4").split(",")]:
                jobs.append({"label": f"RC_{mp:g}_{s}_{room}", "prompt": pr, "refs": refs, "mp": mp, "seed": s,
                             "steps": int(opt.get("steps", 6)), "aspect": [tp.META[room]["w"], tp.META[room]["h"]]})
    out.mkdir(parents=True, exist_ok=True)
    jf = out / ("job_nb.json" if opt.get("model") == "nbpro" else "job_recipe.json")
    jf.write_text(json.dumps({"outDir": str(out), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf, len(jobs))


if __name__ == "__main__":
    main()
