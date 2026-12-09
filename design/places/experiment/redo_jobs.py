"""Переделка Технической, Шлюза и Узла связи (автор 08.12: «мыльно», «пустая комната», «15 % полезного»).

Одна генерация с нуля на плитку — без цепочки правок (правило: правки мест — одной правкой от лучшей исходной,
не цепочкой; цепочка замыливает). Наполнение — только из INVENTORY («Мебель», «Можно») и того, что логично для
устройства комнаты «как построено» (P-1: без личных вещей, бумаг и следов событий).

  python redo_jobs.py <папка> h3 [seeds=1,2,3,4] [mp=6]   — задание для design/tools/comfy/h3_image.py
  python redo_jobs.py <папка> nbpro [n=2]                 — задание для design/tools/kie/kie_quick.py (18 кр. за кадр)

Опоры: gen/prep/<комната>.png + дорисованные кодом блоки новой мебели → gen/prep_redo/<комната>.png.
"""
import json, math, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from PIL import Image, ImageDraw, ImageFilter
import tile_prompts as tp
from tile_rooms import ROOMS

STYLE = tp.GUIDE / "final" / "LK-H3_Кухня.png"          # принятая плитка (TILES_LOOK.md)
PREP2 = tp.GUIDE / "prep_redo"

# блок: (подпись, центр x, центр y в долях кадра, длина, глубина в долях ширины кадра, угол°, цвет)
GREY, DARK, WOOD, TEAL = (150, 150, 146), (58, 58, 56), (120, 84, 52), (70, 120, 118)
NODE_A = -20.3      # направление верхней (длинной) стены узла связи в опоре
R = {
    "Техническая": dict(
        desc=("Technical room — the machine heart of the shelter, exactly as in the second image (same room seen from the "
              "door): a tall grey two-door steel generator switchboard cabinet, two green electric water pumps with their "
              "motors standing on a raised grey concrete plinth, one UPRIGHT cylindrical steel fuel tank (seen from above "
              "as a circle with a small hatch on top), a wooden workbench with a pegboard of hand tools on the wall above "
              "it, light grey pipes with flanges, red hand-wheel valves and a round pressure gauge running along the walls "
              "at floor level and into the pumps. Clean, evenly painted grey concrete floor, smooth and quiet: no rust marks, "
              "no stains, no wet or dark patches. The top wall is solid along its whole length (the small light box on it is "
              "a wall panel with a button, not a door): the only doorway of this room is in the right wall."),
        furn=None,
        erase=[(.150, .575, .272, .835, (.32, .70)), (.555, .135, .648, .205, (.60, .25))],
        add=[("бак", .212, .705, .112, .112, None, GREY), ("панель", .60, .172, .035, .022, 0, (200, 200, 196))]),
    "Шлюз": dict(   # автор 08.12: «слишком армейский» — жильцы обычные люди, вещи гражданские; цвет зоны — приглушённая олива
        desc=("Airlock entrance room of a private shelter where ordinary civilians live — it looks like the entrance hall "
              "of a home, nothing military: no army crates, no uniforms, no parkas, no combat boots, no camouflage, no "
              "military olive drab. The doorway in the right wall is the heavy blast door to the tunnel: a massive closed "
              "steel door leaf painted the same warm light grey as the walls, set flush in a thick steel frame with heavy "
              "hinge blocks and two lever bolts (no wheel); it closes the whole opening. Painted grey concrete floor, smooth "
              "and even. The zone colour is a muted, greyish khaki olive (#5f5f40) — dull and soft, never a saturated or "
              "bright green."),
        furn=["plain wooden bench at the top right, along the top wall",
              "low wooden shoe rack at the bottom left, along the bottom wall, with ordinary everyday shoes of different "
              "kinds: a pair of white sneakers, a pair of dark running shoes, brown leather boots, a pair of short black "
              "rubber rain boots",
              "small door control panel on the wall (no readable text) at the lower right",
              "wooden wall rail of coat hooks at the top left, along the top wall, with three ordinary everyday jackets of "
              "different muted colours: a navy windbreaker, a beige raincoat, a grey zip hoodie",
              "a few stacked plain brown cardboard boxes and one clear plastic storage bin with water bottles (no labels, "
              "no text) at the lower centre-right, near the bottom wall",
              "ordinary dark grey doormat on the floor in front of the blast door at the right"],
        add=[("пальто", .275, .19, .13, .035, 0, GREY), ("коробки", .62, .74, .17, .1, 0, (150, 120, 85)),
             ("коврик", .71, .48, .1, .27, 0, DARK)]),
    "Узел связи": dict(
        desc=("Communications room — the only link to the outside: a long narrow equipment room of a 1960s telephone "
              "line node, equipment along the walls, the middle of the room free. Grey-green linoleum floor, smooth and even. In the bottom wall there are only two small square steel hatch covers (about 40 cm, set flush, low in the wall): small plates, not doors, not cabinets, not openings. The only doorway is at the bottom left."),
        furn=["desk with a telephone, a computer terminal and one chair at the top right",
              "row of three tall grey steel telephone line equipment racks with small indicator lamps, side by side along the top wall at the centre-left",
              "main distribution frame: a long low steel frame with rows of small terminal blocks and neat bundled wires, along the left end wall",
              "low steel battery rack with two rows of large lead-acid batteries (standby power of the line) along the bottom wall between the two hatches",
              "tall grey two-door steel spare-parts cabinet at the right end, against the right wall below the lamp",
              "long black rubber floor mat in front of the equipment racks, parallel to them"],
        add=[("стойки", .312, .42, .14, .07, NODE_A, GREY), ("кросс", .214, .66, .2, .045, 60.7, GREY),
             ("батареи", .596, .642, .1, .055, -20.8, DARK), ("шкаф", .849, .498, .07, .06, 78.5, GREY),
             ("коврик", .413, .456, .30, .035, NODE_A, (40, 40, 40))]),
}
ADD = (" CAMERA: strictly orthographic, straight down from the ceiling: wall tops are thin bands, no inner wall face is "
       "seen as a tall surface, no perspective. Exactly the doorways and wall lamps described, no others. IMAGE QUALITY: a "
       "crisp, sharp, detailed photograph of real objects — sharp edges, real material textures (painted steel, wood, "
       "concrete, rubber), small believable details on every piece of equipment; every object stands firmly on the floor "
       "with a crisp dark contact shadow and its own clear shadow; nothing fades, melts or dissolves into the floor; no "
       "soft, blurry, smudged, airbrushed or painted-over areas; walls are straight and solid with crisp edges.")
STYLE_TXT = (" The {n} attached image is one finished tile of this same map (another room, the kitchen): copy only how a "
             "finished tile looks — the rendering of the cut wall tops, the thin painted wall face, how a doorway looks, "
             "how wall lamps look and how their light falls, the brightness and the photographic quality. Take nothing "
             "else from it: not its layout, not its furniture, not its outline, not its zone colour, not its floor.")


def quad(cx, cy, L, D, ang, W, H):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
    c = (cx * W, cy * H); l, d = L * W / 2, D * W / 2
    return [(c[0] + sx * l * ux + sy * d * vx, c[1] + sx * l * uy + sy * d * vy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def shape(d, cx, cy, L, D, ang, W, H, off=0, **kw):
    if ang is None:     # круг (вертикальный бак): L — диаметр в долях ширины
        r = L * W / 2; d.ellipse((cx * W - r + off, cy * H - r + off, cx * W + r + off, cy * H + r + off), **kw)
    else:
        d.polygon([(x + off, y + off) for x, y in quad(cx, cy, L, D, ang, W, H)], **kw)


def guide(room):
    im = Image.open(tp.GUIDE / "prep" / f"{room}.png").convert("RGB"); W, H = im.size
    if R[room].get("erase"):    # убрать блок опоры: внутри пола — плавный цвет пола вокруг (нормированное размытие)
        import numpy as np
        from scipy import ndimage
        import tiles
        fl = np.asarray(tiles.room_mask(room, tp.META[room], 0, size=(W, H))) > 0
        m = Image.new("L", im.size, 0); dm = ImageDraw.Draw(m)
        for x0, y0, x1, y1, _ in R[room]["erase"]:
            dm.rectangle((x0 * W, y0 * H, x1 * W, y1 * H), fill=255)
        hole = (np.asarray(m) > 0) & fl
        known = (fl & ~hole).astype(np.float32)
        a = np.asarray(im, np.float32)
        den = ndimage.gaussian_filter(known, 25) + 1e-6
        fill = np.stack([ndimage.gaussian_filter(a[..., c] * known, 25) / den for c in range(3)], -1)
        a = np.where(hole[..., None], fill, a)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    sh = Image.new("L", im.size, 0); ds = ImageDraw.Draw(sh)
    for _, cx, cy, L, D, ang, col in R[room]["add"]:
        shape(ds, cx, cy, L, D, ang, W, H, off=6, fill=120)
    im = Image.composite(Image.new("RGB", im.size, (20, 20, 20)), im, sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    for _, cx, cy, L, D, ang, col in R[room]["add"]:
        shape(d, cx, cy, L, D, ang, W, H, fill=col, outline=tuple(max(0, c - 40) for c in col))
    PREP2.mkdir(exist_ok=True); p = PREP2 / f"{room}.png"; im.save(p); return p


def prompt(room, n_look):
    t = tp.prompt(room, "B2")
    t = t.replace(ROOMS[room]["desc"], R[room]["desc"])
    if R[room]["furn"]:
        t = re.sub(r" Exact furniture list with positions in the first attached image \(each piece exactly once, nothing else\): [^.]*\.",
                   " Exact furniture list with positions in the first attached image (each piece exactly once, nothing else): "
                   + "; ".join(R[room]["furn"]) + ".", t)
    t = re.sub(r" The (second|third) attached image is a sample of two finished tiles.*$", "", t, flags=re.S)
    t += STYLE_TXT.format(n="third" if n_look else "second") + ADD
    return t


def main():
    out, mode = pathlib.Path(sys.argv[1]), sys.argv[2]
    opt = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
    jobs = []
    for room in R:
        g = guide(room) if R[room]["add"] else tp.GUIDE / "prep" / f"{room}.png"
        look = [ROOMS[room]["look_ref"]] if ROOMS[room].get("look_ref") else []
        pr = prompt(room, len(look))
        if mode == "h3":
            import h3_jobs
            pr3 = h3_jobs.tags(pr, len(look))
            mp = float(opt.get("mp", 6))
            for s in [int(x) for x in opt.get("seeds", "1,2,3,4").split(",")]:
                jobs.append({"label": f"RD_H3_{s}_{room}", "prompt": pr3, "refs": [str(g)] + look + [str(STYLE)], "mp": mp,
                             "seed": s, "aspect": [tp.META[room]["w"], tp.META[room]["h"]]})
        else:
            for k in range(int(opt.get("n", 2))):
                jobs.append({"label": f"RD_NB_{k + 1}_{room}", "model": "nbpro", "prompt": pr,
                             "ref": [str(g)] + look + [str(STYLE)], "aspect": tp.META[room]["aspect"]})
    out.mkdir(parents=True, exist_ok=True)
    jf = out / f"job_redo_{mode}.json"
    jf.write_text(json.dumps({"outDir": str(out), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf, len(jobs))


if __name__ == "__main__":
    main()
