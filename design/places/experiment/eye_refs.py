"""V-B (автор 07.12): вид комнаты «на уровне глаз» до плитки карты — для комнат, которые игрок видит в материалах дела.

Принятый вид идёт в задание плитки вторым кадром (tile_rooms.py → look_ref), чтобы карта и фото дела показывали одну
комнату. Это эталон вида, не кадр дела: обычный день «до», без мелочи из описей (кружки, журналы, бумаги, ключи) —
её и состояние 13.10 добавляет потом сам кадр дела с проверкой detective-auditor.

  python eye_refs.py fix <папка выхода>            → job.json правок выбранных видов (FIX)
  python eye_refs.py <папка выхода> [<комната> …]   → job.json для design/tools/kie/kie_quick.py (nbpro, по 2 варианта)

Опора — серый кадр из 3D с камеры кадра дела (CAMERA_POINTS.md, bunker-media/blender/places_v2_1/cams), если
кадр показывает комнату целиком; стиль — принятый кабинет A2_v4 (ART-51), только качество и материалы.
SZ-B (08.12): комнаты меньше — все четыре вида заново по кадрам places_v3 (техническая — серый кадр «от двери»
dv_tehnicheskaya, render_doorviews), без филёнок; кабинет — тоже (эталон A2_v4 с филёнками больше не эталон стен).
Не делаем: узел связи (игрок видит только закрытую дверь — 24-03, 22-08), общая лестница (24-02 — крупный план
улики: стойка и новая плита; это отдельная работа над кадром дела).
"""
import json, sys, pathlib

CAMS = "E:/Projects/bunker-media/blender/places_v3/cams/"     # SZ-B + WG-1 (08.12): кадры дела по уменьшенным комнатам
STYLE = "E:/Projects/bunker-media/references/places/A2_coleoffice_v4.png"

GUIDE_TXT = (
    "The first attached image is a grey 3D layout render taken from exactly this camera: keep the exact camera "
    "position, height, angle, lens, perspective and framing, the walls of the room, and every grey block at exactly "
    "its position, size and shape; only turn the grey blocks into the real furniture named below. The render "
    "simplifies the ceiling as flat: in the photo it is the shelter's low barrel vault with ribs and painted pipes, "
    "springing from the top of the walls. ")
STYLE_TXT = (
    " The {n} attached image is an accepted photo of another room of the same shelter: match its photographic quality, "
    "colour grading, paint colours, materials and the ribbed vault with pipes, and its level of care and wear; take "
    "nothing of its layout, furniture or camera from it, and do NOT copy its framed wall panels — here the lower wall "
    "is flat paint with thin stripes only.")
BASE = (
    "Realistic eye-level photograph of a room of a real underground civil-defence shelter of the 1960s, renovated in "
    "2006–2008 and lived in for two weeks by eight people; 2009, natural believable photo, not a 3D render. "
    "Walls: painted concrete in light warm grey (#8a8275 family). " + "{BAND}" + "The door frames are in the zone colour. ")
# автор 08.12: «квадратики» филёнок на нижней части стены убрать — бункер; остаются только полосы
BAND = ("The lower part of the walls, about 1 m high, is simply painted in the zone colour — flat paint on flat "
        "concrete, with three thin horizontal stripes along its top edge (no text). Absolutely no wainscoting: no "
        "frames, no raised or recessed panels, no squares or rectangles, no mouldings on the walls. ")
NO = (
    " Strictly no people, no text, no letters, no numbers, no readable labels or markings, no papers lying around, "
    "no cups, no clocks, no posters, no maps, no windows to the outside, no extra furniture beyond the listed pieces, "
    "no red decorative accents, no blood, no dirt, no grime, no rust, no debris, no warning tape, no traces of any "
    "incident. Soft, real light with depth: gentle falloff into the corners, no flat even lighting, not sterile.")

ROOMS = {
    # SZ-B (08.12): комнаты меньше — опоры заново из places_v3; мебель по ring_model._small_furn; на пустые стены —
    # 1–2 нейтральные вещи (автор 08.12), без бумаг, часов и надписей (P-1: на фото дела лишний предмет — ложная улика)
    "Медкабинет": dict(
        guide=CAMS + "39-1.jpg", aspect="3:2",
        text="The medical room, about 4.4 by 4 m, photographed from its doorway with a wide lens: the cleanest and "
             "brightest room of the shelter, but still a lived-in bunker, not a hospital. Zone colour: deep muted teal "
             "(#1f5c63). Grey linoleum floor with a faint walking path from the door to the desk. Furniture as the "
             "blocks: along the far wall a padded examination couch with a plain light cover (left) and the doctor's "
             "wooden desk with a simple chair and a flat 2009 computer terminal (centre); in the far right corner a small "
             "office copier on a low cabinet; in the right foreground, close to the camera, a tall glass-fronted medical "
             "cabinet — factory-packed supplies, bandages and bottles on the upper shelf, two plain cardboard boxes on the "
             "middle shelf. No key board and no keys anywhere in this view. The only door of the room is behind the "
             "camera: no other doors, no openings in the walls. The floor has no stains, no water marks. On the "
             "otherwise empty walls only: a small wall sink with a soap dispenser and a paper-towel holder, and a pair of "
             "plain white wall sockets with a light switch. Light: two wall lamps, bright neutral-warm — the brightest "
             "room — with soft shadows; no operating lamp, no rows of beds, no white tiles."),
    "Радиопост": dict(
        guide=CAMS + "50-1.jpg", aspect="3:2",
        text="The shelter's radio post, about 4.6 by 3.7 m, photographed from beside its door: a quiet, muted working "
             "room, not a military control room. Zone colour: deep muted teal (#1f5c63). Floor: grey linoleum. "
             "Furniture as the blocks: in the left foreground the operator's desk with a simple chair, a flat 2009 "
             "computer terminal and a desk lamp; at the back a tall dark steel equipment rack with a radio receiver, a "
             "digital recorder and a power unit, with a small softly lit tuning dial (plain scale, no marks); on the "
             "right wall an interview window covered by a dense perforated steel sheet in an olive frame, and a small "
             "wall intercom unit below it. On the otherwise empty walls only: a thick black antenna cable coming out of "
             "the wall through a small steel gland near the ceiling and running down to the rack in a cable clip line, "
             "and one plain wall socket. Light: the desk lamp and the faint glow of the dial — dim and warm, intimate, "
             "the corners in soft shadow, everything still readable. No military consoles, no second receiver. The only "
             "door of the room is behind the camera: no other doors, no openings in the walls."),
    "Техническая": dict(
        guide=CAMS + "dv_tehnicheskaya.jpg", aspect="3:2",
        text="Wide photo from the doorway of the technical room — the pump room with the generator switchboard, about "
             "7 by 4.4 m: the shelter's 'machine heart', maintained and in daily use. Zone colour: muted olive "
             "(#5f5f40); painted concrete floor in grey. Contents as the blocks: on the left two water pumps on low "
             "concrete plinths, connected by painted pipes with valves and coloured bands; in the far left corner "
             "exactly one cylindrical steel day fuel tank; along the far wall a workbench with a few tools hung neatly above it; "
             "on the right wall, at the back, a large grey steel generator switchboard cabinet (closed doors, no "
             "readable markings), and nearer, at chest height, a small grey wall panel with a single push-button. On "
             "the otherwise empty walls only: one painted pipe with a hand valve and a round pressure gauge running into "
             "the wall, and a small light switch by the door. Light: plain round wall plafonds in wire cages, neutral "
             "and brighter than the living rooms, with real falloff and depth. The only door of the room is behind the "
             "camera: no other doors, no openings in the walls."),
    "Кабинет руководителя": dict(
        guide=CAMS + "24-08.jpg", aspect="3:2",
        text="The director's office, about 4.2 by 6 m, narrow and deep, photographed from its doorway: kept in order "
             "by its owner, but used every day for two weeks. Dark-wood plank floor; a large plain flat-woven beige rug "
             "with a thin grey-green border, flattened and slightly darker on the path from the door to the desk. Zone "
             "colour: deep muted teal (#1f5c63). Dark mahogany furniture, as the blocks: at the back, facing the door, a "
             "large pedestal desk with a tall high-back brown leather executive swivel chair behind it; on the desk exactly one flat-screen computer "
             "monitor with a keyboard, one closed laptop and a brass desk lamp, nothing else; on the left a tall dark "
             "mahogany cabinet with glass doors and plain dark ring binders inside (blank spines: no labels, no stickers); on the right a side table "
             "with a printer; next to it, against the right wall, a folding camp bed folded flat and standing upright "
             "leaning on the wall, a rolled-up dark sleeping bag on the floor at its foot (the camp bed is NOT set up); "
             "a dark travel bag on the floor at the left. On the back wall only a framed evacuation plan — a simple "
             "line drawing of a floor plan with no title and no text at all — and one plain wall switch. The only door "
             "of the room is behind the camera: the side walls and the back wall have no doors and no openings. The rug "
             "is clean: only flattened along the path, no dark spots, no smudges, no stains. Light: the brass desk lamp (main warm pool) and one dim plain wall "
             "plafond near the door; soft falloff into the corners."),
}


# правки выбранных видов (автор 07.12: медкабинет 1, радиопост 1, техническая 2) — одна правка генератором,
# остальное не трогать; проверять крупно
FIX = {
    # круги правок медкабинета: 1 — пятно на полу; 2 — лишняя дверь слева (склад открывается из общей зоны);
    # 3 — «key board» генератор понял как клавиатуру на стене. Радиопост: круг 1 снёс приёмник и блок питания,
    # круг 2 (точнее, от исходника) — только средний блок + оливковая рама окна, принят.
    "Медкабинет": ("../eyefix2/EYEFIX_Медкабинет.png",
        "Edit this photo. Remove the white computer-keyboard-like panel hanging on the wall to the left of the desk, "
        "above the teal wainscot: there is nothing on the wall there — the same painted concrete wall with its "
        "formwork joint lines continues. Change nothing else at all: same camera, same room, same furniture, same "
        "light, same colours."),
}


def prompt(room):
    r = ROOMS[room]
    t = BASE.replace("{BAND}", BAND) + (GUIDE_TXT if r["guide"] else "") + r["text"] + NO
    return t + STYLE_TXT.format(n="second" if r["guide"] else "only")


def fix_job(out):
    src = pathlib.Path(out).parent / "eye"
    jobs = [{"label": f"EYEFIX_{room}", "model": "nbpro", "prompt": t, "ref": [str(src / f)], "aspect": ROOMS[room]["aspect"]}
            for room, (f, t) in FIX.items()]
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    jf = out / "job_EYEFIX.json"
    jf.write_text(json.dumps({"outDir": str(out), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf, len(jobs), "jobs")


# R-B (автор 08.12): виды вышли «мультяшными, сглаженными» — эталон стиля был сгенерированной картинкой, в задании
# «свежевыкрашенная, ухоженная» и «no dirt», правка генератором сглаживала ещё. Проба: эталон — настоящее фото
# бункера (R2_bunker, скачал автор 23.11), тихий износ словами, без правок — всё нужное сразу в задании.
REAL = "E:/Projects/bunker-media/references/real/R2_bunker/R2_long_hall_1600.jpg"  # уменьшенная копия Long_Hall_(6109623185).jpg: загрузка оригинала обрывалась
PHOTO_TXT = (
    " The second attached image is a real documentary photo of a real underground shelter: match its photographic "
    "realism — real lens, real light falloff, natural noise in the shadows, real micro-texture and honest wear; take "
    "nothing of its layout, colours, furniture or camera from it. This must look like a real photo taken in 2009 on a "
    "digital SLR with a wide lens, available light only, slight vignetting: real micro-texture on every surface (wood "
    "grain and lacquer with tiny scratches, leather creases and shine on the armrests, woven rug fibres, concrete pores, "
    "slightly uneven paint with roller marks and small touch-ups). Not CGI, not a 3D render, not smooth, not airbrushed, "
    "not over-sharpened, no plastic look.")
WEAR = (
    " Quiet lived-in wear, believable and subtle: fine scuffs on the lower wall paint near the door and behind the "
    "chair, darkened edges where hands touch furniture, fine dust in the floor corners and on top of the cabinet, "
    "hairline cracks in the concrete. No white blotches, no white chips, no stains, no water marks, no rust.")
NO_P = (
    " Strictly no people, no text, no letters, no numbers, no readable labels or markings, no papers lying around, "
    "no cups, no clocks, no posters, no maps, no windows to the outside, no extra doors, no extra furniture beyond the "
    "listed pieces, no red decorative accents, no warning tape, no traces of any incident.")


def photo_prompt(room):
    r = ROOMS[room]
    return BASE.replace("{BAND}", BAND) + GUIDE_TXT + r["text"] + WEAR + NO_P + PHOTO_TXT


LIKED = {"Кабинет руководителя": "E:/Projects/bunker-media/places/experiment/gen/eye_photo/EYEP_kabinet_2_liked.jpg",  # копия EYEP_…_2.png, 1800 px
         # R-B, остальные три (автор 08.12): выбранные автором сглаженные виды eye_szb — только расстановка и кадр
         "Медкабинет": "E:/Projects/bunker-media/places/experiment/gen/eye_photo/LIKED_medkabinet_1.jpg",
         "Радиопост": "E:/Projects/bunker-media/places/experiment/gen/eye_photo/LIKED_radiopost_2.jpg",
         "Техническая": "E:/Projects/bunker-media/places/experiment/gen/eye_photo/LIKED_tehnicheskaya_1.jpg"}
LIKED_SMOOTH = {"Медкабинет", "Радиопост", "Техническая"}
LIKED_SMOOTH_TXT = (" The third attached image is an earlier take of this same room whose layout and composition the author "
                    "liked: keep its camera, composition and the placement of everything. Its rendering is too clean, smooth "
                    "and CG-like — do NOT copy that look; the photographic look comes from the second image and the text. "
                    "Where it differs from the text (doors, key board, stains), follow the text.")
LIKED_TXT = (" The third attached image is an earlier take of this same room that the author liked: keep its camera, "
             "composition, light and photographic look, but follow the text wherever they differ (door, rug, chair, "
             "plan, binders).")


def photo_job(out, rooms):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    jobs = [{"label": f"EYEP_{room}_{v}", "model": "nbpro",
             "prompt": photo_prompt(room) + (LIKED_SMOOTH_TXT if room in LIKED_SMOOTH else LIKED_TXT if room in LIKED else ""),
             "ref": [ROOMS[room]["guide"], REAL] + ([LIKED[room]] if room in LIKED else []),
             "aspect": ROOMS[room]["aspect"]} for room in rooms for v in (1, 2)]
    jf = out / "job_EYEP.json"
    jf.write_text(json.dumps({"outDir": str(out), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf, len(jobs), "jobs")


def main():
    if sys.argv[1] == "photo":
        return photo_job(sys.argv[2], sys.argv[3:] or list(ROOMS))
    if sys.argv[1] == "fix":
        return fix_job(sys.argv[2])
    out, rooms = pathlib.Path(sys.argv[1]), sys.argv[2:] or list(ROOMS)
    jobs = []
    for room in rooms:
        r = ROOMS[room]
        for v in (1, 2):
            jobs.append({"label": f"EYE_{room}_{v}", "model": "nbpro", "prompt": prompt(room),
                         "ref": ([r["guide"]] if r["guide"] else []) + [STYLE], "aspect": r["aspect"]})
    out.mkdir(parents=True, exist_ok=True)
    jf = out / "job_EYE.json"
    jf.write_text(json.dumps({"outDir": str(out), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf, len(jobs), "jobs")


if __name__ == "__main__":
    main()
