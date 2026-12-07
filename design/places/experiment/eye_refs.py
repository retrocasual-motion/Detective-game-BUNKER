"""V-B (автор 07.12): вид комнаты «на уровне глаз» до плитки карты — для комнат, которые игрок видит в материалах дела.

Принятый вид идёт в задание плитки вторым кадром (tile_rooms.py → look_ref), чтобы карта и фото дела показывали одну
комнату. Это эталон вида, не кадр дела: обычный день «до», без мелочи из описей (кружки, журналы, бумаги, ключи) —
её и состояние 13.10 добавляет потом сам кадр дела с проверкой detective-auditor.

  python eye_refs.py fix <папка выхода>            → job.json правок выбранных видов (FIX)
  python eye_refs.py <папка выхода> [<комната> …]   → job.json для design/tools/kie/kie_quick.py (nbpro, по 2 варианта)

Опора — серый кадр из 3D с камеры кадра дела (CAMERA_POINTS.md, bunker-media/blender/places_v2_1/cams), если
кадр показывает комнату целиком; стиль — принятый кабинет A2_v4 (ART-51), только качество и материалы.
Не делаем: узел связи (игрок видит только закрытую дверь — 24-03, 22-08), общая лестница (24-02 — крупный план
улики: стойка и новая плита; это отдельная работа над кадром дела).
"""
import json, sys, pathlib

CAMS = "E:/Projects/bunker-media/blender/places_v2_1/cams/"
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
    "nothing of its layout, furniture or camera from it.")
BASE = (
    "Realistic eye-level photograph of a room of a real underground civil-defence shelter of the 1960s, renovated in "
    "2006–2008 and lived in for two weeks by eight people; 2009, natural believable photo, not a 3D render. "
    "Walls: painted concrete in light warm grey (#8a8275 family), a lower wall panel about 1 m high and the door "
    "frames in the zone colour. ")
NO = (
    " Strictly no people, no text, no letters, no numbers, no readable labels or markings, no papers lying around, "
    "no cups, no clocks, no posters, no maps, no windows to the outside, no extra furniture beyond the listed pieces, "
    "no red decorative accents, no blood, no dirt, no grime, no rust, no debris, no warning tape, no traces of any "
    "incident. Soft, real light with depth: gentle falloff into the corners, no flat even lighting, not sterile.")

ROOMS = {
    "Медкабинет": dict(
        guide=CAMS + "39-1.jpg", aspect="3:2",
        text="The medical room, photographed from its doorway with a wide lens: the cleanest and brightest room of the "
             "shelter, but still a lived-in bunker, not a hospital. Zone colour: deep muted teal (#1f5c63) on the lower "
             "wall panel and door frames. Grey linoleum floor with a faint walking path from the door to the desk. "
             "Furniture, left to right as the blocks: a medical examination couch with a plain light cover along the "
             "left wall; the doctor's wooden desk facing the door, with a simple chair and a flat 2009 computer terminal; "
             "in the back right corner a small office copier on a low cabinet; on the right a tall glass-fronted medical "
             "cabinet — factory-packed supplies, bandages and bottles on the upper shelf, two plain cardboard boxes on "
             "the middle shelf; a small key board on the wall near the door, far and not detailed; a small sink with a "
             "soap dispenser. Light: two wall lamps, bright neutral-warm — the brightest room — with soft shadows; no "
             "operating lamp, no rows of beds, no white tiles."),
    "Радиопост": dict(
        guide=CAMS + "50-1.jpg", aspect="3:2",
        text="The shelter's radio post, photographed from beside its door: a quiet, muted working room, not a military "
             "control room. Zone colour: deep muted teal (#1f5c63) on the lower wall panel and door frames. Floor: "
             "grey linoleum. Furniture as the blocks: on the left a tall dark steel equipment rack with a radio "
             "receiver, a recorder and a power unit, with a small softly lit tuning dial (plain scale, no marks); next "
             "to it, in the wall, an interview window covered by a dense perforated steel sheet in an olive frame, and "
             "a small wall intercom unit beside it; on the right the operator's desk with a simple chair, a flat 2009 "
             "computer terminal and a desk lamp. Light: the desk lamp and the faint glow of the dial — dim and warm, "
             "intimate, the corners in soft shadow, everything still readable. No military consoles, no second "
             "receiver."),
    "Техническая": dict(
        guide=None, aspect="3:2",
        text="Wide photo from the doorway of the technical room — the pump room with the generator switchboard, a long "
             "room about 11.6 by 5.7 m: the shelter's 'machine heart', tidy, maintained and freshly painted. Zone "
             "colour: muted olive (#5f5f40) on the lower wall panel and door frames; painted concrete floor in grey. "
             "Contents: a large grey steel generator switchboard cabinet on the side wall (closed doors, no readable "
             "markings); a small wall panel with a single push-button about 4 m from the door; two pumps on low "
             "concrete plinths, connected by painted pipes with valves and coloured bands; a cylindrical steel day tank; "
             "a workbench along the wall with a few tools hung neatly above it; a flat 2009 terminal near the entrance. "
             "Light: plain round wall plafonds in wire cages, neutral and brighter than the living rooms, with real "
             "falloff and depth."),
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
    t = BASE + (GUIDE_TXT if r["guide"] else "") + r["text"] + NO
    return t + STYLE_TXT.format(n="second" if r["guide"] else "only")


def fix_job(out):
    src = pathlib.Path(out).parent / "eye"
    jobs = [{"label": f"EYEFIX_{room}", "model": "nbpro", "prompt": t, "ref": [str(src / f)], "aspect": ROOMS[room]["aspect"]}
            for room, (f, t) in FIX.items()]
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    jf = out / "job_EYEFIX.json"
    jf.write_text(json.dumps({"outDir": str(out), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf, len(jobs), "jobs")


def main():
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
