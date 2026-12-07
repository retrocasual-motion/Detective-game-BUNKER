"""Задания на генерацию плиток карты (GR-B): опора-рендер комнаты + вид (LK-…) + что в комнате по описи.

  python tile_prompts.py <папка выхода> <модель nb2|seedream-edit|nbpro> <вид A|B|C|B2> <комната> [<комната> …]
печатает путь к job.json: nb2 и seedream-edit — design/tools/kie/kie_quick.py; nbpro — тот же формат, модель nano-banana-pro.

Мебель — только из design/places/INVENTORY.md (раздел комнаты: «Мебель», «Можно» встроенное, «Нет»).
Где стоит каждая вещь — словами по опоре (guides.json → furn, доли кадра), чтобы генератор её не переставлял.
Цвет зоны — у каждой комнаты свой по графу v3 (арт-библия, раздел 5): жилые охра, рабочие бирюза, служебные олива.
Личных вещей, бумаг, мелочи нет: на карте для проверки версий лишний предмет — ложная улика (P-1).
"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

GUIDE = pathlib.Path("E:/Projects/bunker-media/places/experiment/gen")
ROOT = pathlib.Path(__file__).resolve().parents[3]
META = json.load(open(GUIDE / "guide/guides.json", encoding="utf-8"))
SPACE = {s["name"]: s for s in json.load(open(ROOT / "design/places/experiment/bunker_graph_v3.json", encoding="utf-8"))["spaces"]}

BASE = (
    "Straight top-down orthographic photo of one room of a real underground civil-defence shelter, ceiling removed, "
    "like a photographed architectural cutaway model / 3D floor plan seen from directly above. "
    "The attached image is the exact layout and must be followed precisely: the dark bands are the cut tops of thick "
    "concrete walls, the gaps in them are door openings, every block is a piece of furniture. Keep every wall, door "
    "opening and furniture piece at exactly the same position, size, shape and orientation as in the attached image; "
    "do not add, remove, move, rotate, swap or resize anything; keep the same framing and the same outline of the room. "
    "The flat dark area outside the walls is solid rock and concrete: keep it dark, plain and matte. "
    "Walls seen from above: the cut top of the wall is rough grey concrete, with a thin visible strip of the painted "
    "inner wall face along each wall. "
)
NO = (
    " Strictly no people, no text, no letters, no numbers, no signs, no papers, no documents, no books lying around, "
    "no clutter, no small loose objects on the floor, tables or beds, no extra furniture beyond the listed pieces, "
    "no second copy of any piece, no plants, no TV, no screens except where stated, no windows, no rust, no dirt, "
    "no grime, no stains, no blood, no red marks, no red decorative accents. "
    "Clean realistic materials with light, believable wear only."
)
ZONE = {
    "live": "Zone colour of this room: muted mustard ochre (#b08a3a) — on the door frames, on a lower wall panel about 1 m "
            "high along the walls, and in the upholstery; walls above the panel are warm grey painted concrete (#8a8275). "
            "No teal anywhere in this room.",
    "work": "Zone colour of this room: deep muted teal (#1f5c63) — on the door frames and on a lower wall panel about 1 m "
            "high along the walls; walls above the panel are light warm grey painted concrete. No ochre or orange paint.",
    "serv": "Zone colour of this room: muted olive (#5f5f40) — on the door frames and on a lower wall panel about 1 m "
            "high; walls above are warm grey painted concrete (#8a8275).",
}
LOOK = {
    "A": "Look: natural, true-to-life colours of a lived-in 2009 shelter. Walls painted warm grey concrete (#8a8275) "
         "with a lower wall panel about 1 m high in the zone colour; soft warm light from wall and ceiling lamps "
         "making gentle pools of light and soft shadows; neutral daylight-balanced photo.",
    "B": "Look: dark, moody, cinematic top-down battle-map photograph, deep teal-green colour grade over everything, "
         "dim room with warm amber pools of lamp light on the floor and furniture, deep soft shadows in the corners, "
         "strong contrast but every piece of furniture still clearly readable.",
    "C": "Look: industrial bunker, painted concrete walls in muted grey-teal, floor of worn painted concrete or "
         "linoleum with subtle walking wear, warm fluorescent and lamp light, crisp realistic shadows, slightly "
         "desaturated photo, utilitarian but tidy.",
    # выбор автора 07.12: как B (киношный, тёплые пятна света), но чуть светлее и без общей бирюзовой заливки —
    # у каждой комнаты свой цвет зоны; свет только от бра и торшеров, без потолочных ламп
    "B2": "Look: cinematic top-down photograph with real depth: a clear light-to-shadow gradient across the room, soft "
          "pools of light around the light sources described below, gentle falloff and soft shadows towards the "
          "corners and under furniture, subtle film-like contrast. Medium exposure: the whole room is clearly lit and "
          "every piece is readable — brighter than a dim night scene, darker than a flat daylight photo. Neutral colour "
          "grade — no overall teal or green tint; the zone colour stays a clear accent, distinct from other rooms. "
          "Rich but slightly muted colours. No visible ceiling lamps or overhead fixtures (the ceiling is removed).",
}
ROOM = {
    "Общая зона": "Room: the common room (dining and lounge) — the warmest, cosiest place of the shelter. Floor: warm "
        "wood-look linoleum. A large terracotta-red wool rug under the lounge. Sofas and armchairs in muted ochre and "
        "olive fabric; tables, chairs and cabinets in dark wood.",
    "Медкабинет": "Room: small medical room of the shelter — cleaner and lighter than the rest, light grey linoleum floor. "
        "Not an operating room: no surgical lamp, no hospital beds, no white tiles. The doctor's desk has one closed "
        "computer terminal on it and nothing else.",
    "Жилая 3": "Room: a small two-bed bedroom of the living block. Floor: wood-look linoleum. Beds with plain grey-blue "
        "blankets and white pillows, made neatly; furniture in dark wood.",
    "Коридор жилого блока": "This image shows ONLY a narrow, completely EMPTY curved corridor of the living block — no "
        "furniture of any kind, no beds, no benches, no shelves, no cabinets, nothing standing on the floor. Floor: "
        "wood-look linoleum with a subtle worn walking path along the middle. The light rectangles cutting through the "
        "thick walls on both sides are door openings into rooms that are NOT part of this image: draw each as an open "
        "doorway with a thin ochre door frame on BOTH walls of the corridor (inner and outer), every opening clearly visible as a dark gap in the wall; no door leaves sticking out into the corridor; keep everything beyond the openings dark. The open left end continues "
        "as an arch into the common room — keep it as plain floor fading out.",
}
# светильники — по описи (INVENTORY, «Вид») и по логике типа комнаты; только эти, количество точно (автор 07.12)
LIGHT = {
    "Общая зона": "Light sources — count them exactly: TWO brass floor lamps with warm fabric shades in the lounge (one "
        "at the end of each sofa) and FOUR brass wall sconces in total, spaced far apart along the long walls. Nothing "
        "else gives light: no table lamps, no side tables, no extra sconces. Warmest, cosiest light of the shelter; the "
        "dining area is a little less lit than the lounge. The coffee table is empty.",
    "Медкабинет": "Light sources (exactly these, no others): two plain flat white wall-mounted plafond lights, one on each "
        "long wall, giving clean neutral-white, slightly cool, strict clinical light. No floor lamps, no table lamps, "
        "no warm sconces.",
    "Жилая 3": "Light sources (exactly these, no others): two small brass wall sconces, one on the wall above the head of "
        "each bed, warm and soft. No floor lamps, no ceiling light.",
    "Коридор жилого блока": "Light sources (exactly these, no others): three plain round wall plafonds evenly spaced along "
        "the outer (longer) wall, warm-neutral light; the corridor gets a little darker between them.",
}
EN = {
    "длинный стол": "long dark-wood dining table with six wooden chairs around it", "ковёр": "large terracotta-red rug",
    "диван": "fabric sofa", "кресло": "fabric armchair", "журнальный столик": "low wooden coffee table",
    "книжный шкаф": "dark wooden bookcase", "тумба проигрывателя": "low cabinet with a vinyl record player on top",
    "полка пластинок": "small shelf of vinyl records", "доска объявлений": "notice board on the wall with a few blank pinned sheets",
    "кулер": "water cooler", "стол медика": "doctor's desk with one chair", "стеклянный шкаф": "glass-front medicine cabinet",
    "кушетка": "padded examination couch", "тумба копира": "small cabinet with an office copier on it",
    "щит ключей": "small key board on the wall", "раковина": "small wall sink", "кровать": "single bed",
    "тумбочка": "small bedside table", "шкаф": "wardrobe", "столик": "small table with one chair",
}
SKIP = {"стул", "спинка", "изголовье", "проигрыватель", "копир"}   # входят в соседнюю вещь


def where(b):
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    h = ["far left", "left", "centre-left", "centre", "centre-right", "right", "far right"][min(6, int(cx * 7))]
    v = ["very top", "top", "upper", "middle", "lower", "bottom", "very bottom"][min(6, int(cy * 7))]
    return f"{v} {h}"


def layout(room):
    items = [f for f in META[room].get("furn", []) if f["kind"] not in SKIP]
    if not items: return ""
    parts = [f"{EN.get(f['kind'], f['kind'])} at the {where(f['box'])}" for f in items]
    return (" Exact furniture list with positions in the attached image (each piece exactly once, nothing else): "
            + "; ".join(parts) + ".")


def doors(room):
    from tiles import doors_of
    ds = doors_of(room, META[room])
    if not ds: return ""
    return (f" Door openings ({len(ds)}, keep each one clearly open, cut through the full thickness of the wall, with a "
            f"door frame in the zone colour): " + "; ".join(f"at the {where((x, y, x, y))}" for x, y in ds) + ".")


def prompt(room, look):
    z = SPACE[room]["zone"]
    return (BASE + ROOM[room] + layout(room) + doors(room) + " " + ZONE.get(z, "") + " " + LIGHT.get(room, "") + " "
            + LOOK[look] + NO)


def main():
    out, model, look, rooms = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    jobs = [{"label": f"LK-{look}_{model}_{r}", "model": model, "prompt": prompt(r, look),
             "ref": str(GUIDE / "prep" / f"{r}.png"), "aspect": META[r]["aspect"]} for r in rooms]
    p = pathlib.Path(out); p.mkdir(parents=True, exist_ok=True)
    jf = p / f"job_LK-{look}_{model}.json"
    jf.write_text(json.dumps({"outDir": str(p), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf)


if __name__ == "__main__":
    main()
