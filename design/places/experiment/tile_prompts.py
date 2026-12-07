"""Задания на генерацию плиток карты (GR-B): опора-рендер комнаты + вид (LK-…) + что в комнате по описи.

  python tile_prompts.py <папка выхода> <модель nb2|seedream-edit|nbpro> <вид A|B|C> <комната> [<комната> …]
печатает путь к job.json для design/tools/kie/kie_quick.py (nb2, seedream-edit) — цена до запуска там же.

Мебель — только из design/places/INVENTORY.md (раздел комнаты: «Мебель», «Можно» встроенное, «Нет»).
Личных вещей, бумаг, мелочи нет: на карте для проверки версий лишний предмет — ложная улика (P-1).
"""
import json, sys, pathlib

GUIDE = pathlib.Path("E:/Projects/bunker-media/places/experiment/gen")
META = json.load(open(GUIDE / "guide/guides.json", encoding="utf-8"))

BASE = (
    "Straight top-down orthographic photo of one room of a real underground civil-defence shelter, ceiling removed, "
    "like a photographed architectural cutaway model / 3D floor plan seen from directly above. "
    "The attached image is the exact layout and must be followed precisely: the dark bands are the cut tops of thick "
    "concrete walls, the gaps in them are door openings, every block is a piece of furniture. Keep every wall, door "
    "opening and furniture piece at exactly the same position, size, shape and orientation as in the attached image; "
    "do not add, remove, move, rotate or resize anything; keep the same framing and the same outline of the room. "
    "The flat dark area outside the walls is solid rock and concrete: keep it dark, plain and matte. "
    "Walls seen from above: the cut top of the wall is rough grey concrete, with a thin visible strip of the painted "
    "inner wall face along each wall. "
)
NO = (
    " Strictly no people, no text, no letters, no numbers, no signs, no papers, no documents, no books lying around, "
    "no clutter, no small loose objects on the floor, tables or beds, no extra furniture, no plants, no TV, no screens "
    "except where stated, no windows, no rust, no dirt, no grime, no blood, no red decorative accents. "
    "Clean realistic materials with light, believable wear only."
)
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
}
ROOM = {
    "Общая зона": "Room: the common room (dining and lounge) — the warmest, cosiest place of the shelter, living zone colour "
        "ochre. Floor: warm wood-look linoleum. Right part: dining area — two long dark-wood tables, each with six "
        "simple wooden chairs (the small squares). Upper middle: lounge on a large terracotta-red wool rug — two fabric "
        "sofas, two armchairs, a low wooden coffee table. Along the upper wall: a dark wooden bookcase, a low cabinet with "
        "a vinyl record player and a shelf of records. A water cooler near the opening. A notice board on a wall with "
        "only blank pinned sheets. Brass wall lights and a floor lamp give warm light. Empty floor elsewhere.",
    "Медкабинет": "Room: small medical room of the shelter, work zone colour teal — cleaner and lighter than the rest: light "
        "painted walls, teal door frame and teal lower wall panel, neutral light, light grey linoleum floor. Furniture "
        "exactly as the blocks: a doctor's desk with one closed computer terminal and a chair, a glass-front medicine "
        "cabinet, a padded examination couch, a small cabinet with an office copier on it, a small key board on the wall "
        "by the door, a small wall sink. Not an operating room: no surgical lamp, no hospital beds, no white tiles.",
    "Жилая 3": "Room: a small two-bed bedroom of the living block, zone colour ochre. Floor: wood-look linoleum. Two single "
        "beds along the long walls with plain grey-blue blankets and white pillows, two small bedside tables, a wardrobe, "
        "a small table with one chair by the door. Warm bedside wall lamps. Ochre door frame.",
    "Коридор жилого блока": "Corridor of the living block, zone colour ochre: wood-look linoleum with a subtle worn walking "
        "path along the middle, warm ceiling lamps in a row, ochre door frames on the side door openings.",
}


def prompt(room, look):
    return BASE + ROOM[room] + " " + LOOK[look] + NO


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
