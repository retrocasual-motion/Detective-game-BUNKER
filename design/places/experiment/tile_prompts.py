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
    "no second copy of any piece, no plants, no musical instruments, no TV, no screens except where stated, no windows to the outside (an inner grille window only where stated), no rust, no dirt, "
    "no grime, no stains, no blood, no red marks, no red decorative accents, no warning tape, no debris, "
    "no traces of any incident. "
    "Clean realistic materials with light, believable wear only."
)
# автор 08.12: без филёнок — нижняя часть стены просто окрашена, только полосы
FLAT = " No wainscoting: no frames, no raised or recessed panels, no squares on the walls."
ZONE = {
    "live": "Zone colour of this room: muted mustard ochre (#b08a3a) — on the door frames, as flat paint on the lower part "
            "of the walls (about 1 m, with three thin stripes along its top), and in the upholstery; walls above are warm "
            "grey painted concrete (#8a8275). No teal anywhere in this room." + FLAT,
    "work": "Zone colour of this room: deep muted teal (#1f5c63) — on the door frames and as flat paint on the lower part "
            "of the walls (about 1 m, with three thin stripes along its top); walls above are light warm grey painted "
            "concrete. No ochre or orange paint." + FLAT,
    "serv": "Zone colour of this room: muted olive (#5f5f40) — on the door frames and as flat paint on the lower part of "
            "the walls (about 1 m, with three thin stripes along its top); walls above are warm grey painted concrete "
            "(#8a8275)." + FLAT,
}
LOOK = {
    "A": "Look: natural, true-to-life colours of a lived-in 2009 shelter. Walls painted warm grey concrete (#8a8275) "
         "with the lower metre flat-painted in the zone colour; soft warm light from wall and ceiling lamps "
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
# V-B (автор 07.12): если у комнаты есть принятый вид «на уровне глаз» (эталон или будущий кадр дела), он идёт
# вторым кадром — только материалы и цвета, не ракурс; так карта и фото дела показывают одну комнату
REF = (" The second attached image is the accepted eye-level photo of this very room: copy from it the materials, "
       "colours, floor, rug, wall paint, furniture style and the level of wear, so that both pictures clearly show the "
       "same room. Take nothing else from it: not its camera angle, not its perspective, not its framing and not its "
       "furniture positions — the view stays strictly straight top-down, and the layout comes only from the first image.")
REF_OTHER = (" The second attached image is the accepted eye-level look of the corridors of this same shelter (another "
             "corridor, not this one): copy from it the materials, the finish of walls and floor, the pipe, cable tray, "
             "lamps and drain channel and the level of care, with the accent colour named above instead of its teal. "
             "Take nothing else from it: not its camera angle, not its perspective, not its framing, not its doors, "
             "signs or layout — the view stays strictly straight top-down, and the layout comes only from the first image.")
# R-B (автор 08.12, «давай оба»): образец готовой плитки — как выглядят верх стен, проём (V1, картинка 111) и лампы;
# планировку, мебель и цвет зоны из него не брать
STYLE = pathlib.Path("E:/Projects/bunker-media/references/places/STYLE_tile_sample.jpg")
REF_STYLE = (" The {n} attached image is a sample of two finished tiles of this same map (other rooms): copy only how a "
             "finished tile looks — the rendering of the cut wall tops, the thin painted wall face, how a doorway looks "
             "(an empty dark gap through the wall with a thin frame, no door leaf), how wall lamps look and how their "
             "light falls. Take nothing else from it: not its layout, not its furniture, not its outline, not its zone "
             "colour, not its floor.")
# R-A: опора сама показывает проёмы и лампы — задание говорит, как их читать
GUIDE_MARKS = (" In the first image the dark, almost black gaps through the walls with thin coloured jambs are the doorways, "
               "exactly where they must be.")
LAMP_MARKS = (" The small bright round marks right at the walls in the first image are the wall lamps: exactly one wall lamp "
              "at each mark ({n} in total), none anywhere else.")
# что в комнате и какой свет — для всех помещений в tile_rooms.py (правила автора 07.12)
from tile_rooms import ROOMS, EN, SKIP


def where(b):
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    h = ["far left", "left", "centre-left", "centre", "centre-right", "right", "far right"][min(6, int(cx * 7))]
    v = ["very top", "top", "upper", "middle", "lower", "bottom", "very bottom"][min(6, int(cy * 7))]
    return f"{v} {h}"


def layout(room):
    items = [f for f in META[room].get("furn", []) if f["kind"] not in SKIP]
    if not items: return ""
    en = {**EN, **ROOMS[room].get("en", {})}
    parts = [f"{en.get(f['kind'], f['kind'])} at the {where(f['box'])}" for f in items]
    return (" Exact furniture list with positions in the attached image (each piece exactly once, nothing else): "
            + "; ".join(parts) + ".")


def doors(room):
    from tiles import doors_of
    ds = doors_of(room, META[room])
    if not ds: return ""
    # автор 07.12: косяки цветом зоны и пятна у дверей отвлекают — проём простой, без рамки и полотна
    # выбор автора 07.12 (вариант 1): дверей кодом не рисуем; проём — логичное продолжение комнаты, не чернота
    # итог 07.12: как при картинке 111 (автор: «один в один») — текст задания тех плиток без изменений
    # автор 08.12: «обращай внимание на двери» — генератор с видом «от двери» рисовал полотна, ступени, заливал проём:
    # правило V1 (картинка 111) теперь словами: тёмный разрыв, тонкая рамка цвета зоны, без полотна и порога
    return (f" Door openings ({len(ds)}, exactly this many, no other doors): " + "; ".join(f"at the {where((x, y, x, y))}" for x, y in ds)
            + ". Each door opening is an empty doorway cut through the full thickness of the wall: a dark, almost black "
              "gap (the unlit passage beyond), edged by a thin flat door frame in the zone colour. No door leaf at all — "
              "no open, ajar or closed door panel, no hinges, no handle, no threshold, no steps, no ramp; the gap is not "
              "filled with paint or floor.")


def prompt(room, look):
    r = ROOMS[room]
    if "part_of" in r:
        raise SystemExit(f"{room}: рисуется в плитке «{r['part_of']}», отдельного задания нет")
    z = r.get("zone", SPACE[room]["zone"])
    import shape_words
    shape = " " + shape_words.describe(room)
    lamps = shape_words.lamp_points(room, r["light"], META[room])
    marks = GUIDE_MARKS + (LAMP_MARKS.format(n=len(lamps)) if lamps else "")
    t = (BASE + r["desc"] + shape + layout(room) + doors(room) + marks + " " + ZONE.get(z, "") + " " + r["light"] + " "
         + LOOK[look] + NO)
    t = t.replace("The attached image", "The first attached image").replace("the attached image", "the first attached image")
    if r.get("look_ref"):
        t += (REF_OTHER if r.get("look_ref_other") else REF)
    t += REF_STYLE.format(n="third" if r.get("look_ref") else "second")
    return t


def main():
    out, model, look, rooms = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    jobs = [{"label": f"LK-{look}_{model}_{r}", "model": model, "prompt": prompt(r, look),
             "ref": [str(GUIDE / "prep" / f"{r}.png")] + ([ROOMS[r]["look_ref"]] if ROOMS[r].get("look_ref") else []) + [str(STYLE)],
             "aspect": META[r]["aspect"]} for r in rooms]
    p = pathlib.Path(out); p.mkdir(parents=True, exist_ok=True)
    jf = p / f"job_LK-{look}_{model}.json"
    jf.write_text(json.dumps({"outDir": str(p), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf)


if __name__ == "__main__":
    main()
