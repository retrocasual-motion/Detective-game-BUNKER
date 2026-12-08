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
Задание — <папка>/job_recipe.json для design/tools/comfy/h3_image.py. Опора — gen/prep_recipe/<комната>.png.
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
    where = "; ".join(f"at the {tp.where((x, y, x, y))}" for x, y in ds)
    return (f" The room has exactly {NUMW[n]} doorway{'s' if n != 1 else ''} ({where}), exactly where <Picture 1> shows "
            "the black gap in the wall: an empty opening through the full thickness of the wall, showing the dark unlit "
            "passage beyond, framed by a thin flat door frame in the zone colour.")


def prompt(room, style_n, eye_n=None):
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
         " The blocks of <Picture 1> are, one by one: " + "; ".join(r["furn"]) + ". "
         f"The floor is {r['floor']}, clean, uniform in colour and free for walking between the pieces. "
         "From each doorway a clear free path at least one metre wide leads straight into the room. "
         "Every piece stands flush against its wall and parallel to it, exactly as the blocks in <Picture 1>. "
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
         "sits on a crisp dark contact shadow. Moderate exposure with slight cinematic contrast: every piece stays "
         "readable, the dimmest corners are soft grey-brown, never black. "
         "Materials photographed sharply as real objects: clean intact painted steel with light wear only on edges and handles, wood "
         "grain, matte concrete, rubber, small believable details on the equipment such as switches, bolts, hinges, "
         "indicator lamps and cable ties. Every surface is free of lettering. ")
    t += (f"<Picture {style_n}> is a finished tile of another room of this same map: match its camera, the way it "
          "renders wall tops and doorways, its light mood, depth and contrast, its colour grade and its photographic "
          "sharpness; its furniture, outline and zone colour belong to that other room.")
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
        pr = prompt(room, 2, 3 if eye else None)
        for mp in mps:
            for s in [int(x) for x in opt.get("seeds", "1,2,3,4").split(",")]:
                jobs.append({"label": f"RC_{mp:g}_{s}_{room}", "prompt": pr, "refs": refs, "mp": mp, "seed": s,
                             "steps": int(opt.get("steps", 6)), "aspect": [tp.META[room]["w"], tp.META[room]["h"]]})
    out.mkdir(parents=True, exist_ok=True)
    jf = out / "job_recipe.json"
    jf.write_text(json.dumps({"outDir": str(out), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf, len(jobs))


if __name__ == "__main__":
    main()
