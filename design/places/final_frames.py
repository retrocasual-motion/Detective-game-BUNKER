"""Этап «чистовые материалы дела» (автор 08.12): задания на кадры 22, 24, 39, 50.

План и правила — .planning/2026-12-08-final-case-frames/task_plan.md. Кратко:
- первая картинка — серый рендер v3 с камеры кадра (ракурс, объектив, высота — контролируемо);
- вторая — принятый вид этого места (EYE_*, GEN86-1…): из него комната, вещи, обжитость и свет;
- вид эталона сохраняется (контраст, глубина света и тени, приятный свет), вспышка носителя — поверх, без пересвета;
- носитель — по источнику: Дэн (W210, 4:3, вспышка в лоб), эксперт бюро (D300, 3:2, ровно и резко);
- текст не генерируется; P-1 — без вещей, которые прочтут как улику сверх текста кадра.

  python final_frames.py <папка выхода> <кадр> [<кадр> …]   → job.json для design/tools/kie/kie_quick.py (nbpro 2K, 18 кр.)
"""
import json, sys, pathlib

CAMS = "E:/Projects/bunker-media/blender/places_v3/cams/"
REF = "E:/Projects/bunker-media/references/places/"

GEOM = (
    "The first attached image is a grey 3D layout render taken from exactly the camera of this case photo: keep its "
    "camera position, height, angle, lens, framing and aspect, the walls, and every grey block at exactly its position, "
    "size and shape, turning the blocks into the real things named below. The render simplifies the ceiling as flat: "
    "in the photo it is the shelter's low barrel vault with painted pipes, as in the second image. ")
ROOM = (
    "The second attached image is the accepted photo of this very place: copy from it the place itself — paint colours, "
    "the zone-coloured lower wall with three thin stripes along its top (flat paint, no panels; it reaches about 1.5 m, "
    "shoulder height — LV-15), floor, materials, "
    "furniture design, wear, lamps and their light, and all the ordinary lived-in details (switches, sockets, pipes, "
    "cables, small everyday things) — so that it is unmistakably the same place, real and lived in for two weeks. Its "
    "framing may differ: the framing comes from the first image. ")
LOOK = (
    "Keep the look of the accepted photo: pleasant practical light with real depth — contrast, light pools and soft "
    "falloff into the corners, deep but readable shadows, a slight retro feel; not a flat bright bunker, not "
    "overexposed, no light rays in haze, no blurred background, no teal-and-orange grading. ")
DAN = (
    "This is a photo from the shelter engineer's service camera — a 2009 consumer compact (Sony Cyber-shot W210 class) "
    "at its widest setting, 4:3, taken quickly by hand. {FLASH}The room's own lamps shape the light, so the photo stays "
    "contrasty with deep corners and is not washed out. Moderate compact-camera noise in the shadows, slight JPEG softness, horizon tilted by about 2 degrees. ")
EXPERT = (
    "This is a photo by the forensic photographer of the investigation bureau — a 2009 digital SLR (Nikon D300 class) "
    "with a wide-angle lens, 3:2, held level and straight, sharp from front to back; an external flash bounced to lift "
    "the shadows, while the place's own lamps still give pools and falloff, so the photo keeps contrast and depth and is "
    "not flat or overexposed. Fine clean detail, low noise. ")
# автор 08.12: вспышка — только где своего света мало
# DM-A (08.12): в шахте лестницы трубы, проводка, щитки и лампы уже стоят в 3D — копировать их, не добавлять своих
GEOM_SHAFT = GEOM.split(" The render simplifies")[0] + (
    " In this stair shaft the ceiling is a flat concrete slab, and the pipes, thin conduits, wall boxes, switches and "
    "lamps are already modelled in the first image: keep exactly those, at their positions and thickness (the heating "
    "register on the south wall, two thin pipes under the ceiling, thin conduits), add no other pipes or cables, and "
    "leave the wall behind the landing railing free of pipes even where another image has them. ")
# LT (автор 08.12, 22-02 → CF6M2): в шахте свет делится по носителю; без вспышки шахту не снимают.
# Генератор всё равно светит ровнее — после генерации свет выравнивается кодом: design/places/grade_mid_22-02.py
# (бюро: основа 0.15, вспышка 1.0, пятно на ближней площадке; Дэн — то же, но пятно уже и жёстче).
SHAFT_LIGHT = {
    "EXPERT": (
        "Light in the shaft: overall clearly dark — the shaft's own warm lamps give only dim pools on the walls around "
        "them; the bounced flash lifts just the near landing (the nearest 2–3 metres), with a soft falloff into darkness "
        "further away; the flight down and the corners stay in deep warm shadow. Not evenly lit. "),
    "DAN": (
        "Light in the shaft: dark, alarm-mode white lamps and red exit signs far away; the built-in flash hits only the "
        "nearest 1–3 metres hard and bright, with short hard shadows right behind things, and falls off fast into "
        "darkness. Not evenly lit. "),
}
# RS-B (автор 08.12): старая версия кадра как образец тянет за собой свои трубы и вещи (CF4) — вместо неё лист материалов
ROOM_BOARD = (
    "The second attached image is a material board: separate crops from the accepted photo of this very place on a dark "
    "background — the light painted concrete wall with formwork marks, the olive lower wall band with its light stripes "
    "(in the shaft the band reaches about 1.55 m, shoulder height, with the three stripes along its top — LV-15), "
    "a caged wall lamp, the linear wall lamp, the graphite steel chequer plate floor in warm lamplight. Take from it only "
    "colours, materials, wear, the lamp designs and the warm light; it is not a layout — do not copy its arrangement; it "
    "has no pipes and no objects. ")
# серия шахты (08.12): доска материалов из принятого 22-02 (CF6M2) — без труб, ленты и вещей дела
BOARD = "E:/Projects/bunker-media/case_frames/dm/ref_shaft_materials.png"
ROOM_BOARD_DAN = ROOM_BOARD.replace(
    "the lamp designs and the warm light", "and the lamp designs; its warm light is NOT the light of this photo (see below)")
# MK-B: указатели бюро и линейки (номера — вёрсткой)
MARK = "small yellow evidence marker tents with no numbers or writing"
RULER = "a plain steel forensic scale ruler with no writing"
# BR-B (08.12): излом — «просто сломано», без устройства
BREAK = ("its broken face is mostly rust-brown — an old oxidised crack with dried rust runs — with only a narrow strip of "
         "light grey granular fresh break along one edge; no scratches, no tool marks, no chips, nothing explained. ")
BREAK_3D = (
    "The third attached image shows grey 3D close-ups of two things in this photo: left, the remaining inner half of the "
    "broken cast mounting plate — half of its round socket, two grey-painted bolts, the broken edge (rust-brown = old "
    "oxidised crack, the light strip at one end = fresh break); right, the upper half of the torn typed sheet with its "
    "ragged torn edge (grey lines = lines of typing, unreadable). Make these two things in the photo with exactly these "
    "shapes, small as they are at this distance. ")
FLASH_ON = ("The built-in flash fires straight on: near surfaces a bit brighter, small hard highlights on glossy wood, "
            "leather and glass, short hard shadows just behind objects. ")
FLASH_OFF = "There is enough light in the room, so no flash: available light only. "
TAIL = (
    " No readable text anywhere: labels, screens, signs and notes stay blank or unreadable; no date stamp, no overlay. "
    "No people. Do not add papers with writing, notes, personal photos, extra doors or openings, blood, or anything that "
    "looks like a clue of an incident beyond what is listed. Nothing passes through anything: pipes, cables, railings "
    "and furniture never intersect each other or the walls. Not CGI, not a 3D render, real photographic micro-texture.")

F = {
    "24-08": dict(
        guide=CAMS + "24-08.jpg", room=REF + "eye/EYE_kabinet.jpg", aspect="4:3", src=DAN,
        text="13 October 2009, the morning of the incident; the director's office from its doorway, before it was "
             "sealed. Exactly what the engineer's photo shows: the large dark desk in the middle by the far wall with "
             "the brown leather executive chair behind it; on the desk a flat computer terminal with its screen "
             "switched off (black), a closed laptop, a closed blue ring-binder folder, the brass desk lamp (lit), a "
             "pen holder and a small desk telephone for internal calls; on the left the tall dark glass-fronted "
             "cabinet with plain binders (blank spines); on the back wall the framed evacuation plan (a plain line "
             "drawing, no text); on the right a side table with an office printer; on the floor by the cabinet, in the "
             "left foreground, a dark travel bag, unzipped and open. The beige rug and the dark plank floor as in the "
             "accepted photo. "),
    "39-1": dict(
        guide=CAMS + "39-1.jpg", room=REF + "eye/EYE_medkabinet.jpg", aspect="3:2", src=EXPERT,
        text="28 October 2009, the bureau's inspection of the shelter's medical room, general view from the doorway. "
             "Everything as in the accepted photo: the examination couch with a plain light cover on the left, the "
             "doctor's wooden desk with a chair and a flat computer terminal (on the desk also a tray with papers, a "
             "mug and a logbook, nothing readable), the small copier on a low cabinet in the corner, the tall "
             "glass-fronted medicine cabinet in the right foreground with factory-packed supplies on the upper shelf "
             "and two plain white cardboard boxes with a green stripe on the middle shelf. In addition, where the "
             "first image shows the brown panel on the right wall near the door: a wooden key board with six hooks "
             "in a row, above each hook a short strip of white sticking plaster (no writing visible); keys with "
             "identical bright red plastic tags hang on hooks 1, 2, 4, 5 and 6, and hook 3 is empty. "),
    "22-02": dict(
        guide=CAMS + "22-02.jpg", aspect="3:2", src=EXPERT, shaft=True,
        # пересъёмка под облегчённую шахту DM-A и поломку BR-B (08.12): свет и вид — с принятого пилота CFX3
        room="E:/Projects/bunker-media/case_frames/dm/ref_22-02_materials.png", room_text=ROOM_BOARD + BREAK_3D,
        extra=["E:/Projects/bunker-media/case_frames/dm/ref_22-02_break_3d.png"],
        text="28 October 2009, the bureau's inspection of the upper landing of the east service stair, general view "
             "from the north-west corner of the landing, ordinary lighting (no alarm). Exactly what the protocol "
             "says: the landing is cordoned off with yellow-and-black barrier tape stretched across the gap where the "
             "landing railing is missing — from the surviving landing post to the stair post at the corner; the "
             "corner post is gone, in its place the remaining inner half of the cast mounting plate with half of its "
             "socket, still bolted by two grey-painted bolts; its broken edge is rust-brown (an old oxidised crack) "
             "with only a narrow light strip of fresh break at one end; the top end of the stair handrail has come out of its socket and hangs down; the flight goes "
             "down into the shaft; on the stair post by the flight a clamp, and a steel strap from it to an anchor in "
             "the floor, torn at the clamp; on the landing floor, about 0.6 m from the edge of the opening, the upper "
             "half of a typed sheet of white paper, text side up, its ragged torn edge towards the opening, and a "
             "plain steel forensic scale ruler (no writing) beside it, and two small yellow evidence marker tents with no numbers. "
             "Nothing else on the landing floor. Landing and flight: graphite steel chequer plate; railing and posts "
             "olive; caged plafonds on the shaft wall; light grey concrete walls with the olive lower band as in the "
             "accepted photo. "),
    # ---- серия шахты (план 08.12; цена — в task_plan.md). Все: shaft=True, доска материалов, свет SHAFT_LIGHT ----
    "22-01": dict(
        guide=CAMS + "22-01.jpg", room=REF + "probe_gen92_zone_accents/AD-1_1_rabochaya_biryuza.png", aspect="3:2", src=EXPERT,
        extra=["E:/Projects/bunker-media/case_frames/FINAL/22/22-02.png"],
        # P-B, T-A (автор 11.12): пломба видна, подпись не читается; листка «РЕЖИМ ТРЕВОГИ» нет
        text="28 October 2009, the bureau's inspection, ordinary lighting (no alarm): the warm ceiling lamps are on, the red "
             "emergency lamps are off. The east service corridor seen from the bend, looking east, exactly as the first image: "
             "on the right the closed door of the director's office; across the gap between door leaf and frame, at "
             "handle height, a narrow strip of plain white paper — an official paper seal with a small illegible pen "
             "scribble — and a short piece of yellow-and-black barrier tape across the door; nothing else on that door, "
             "no notices. On the left, exactly opposite, the open door of the questionnaire room — inside, a shelf with "
             "stacks of blank forms and a table. Further on the left, the closed terracotta door of the utility room. "
             "At the far end the steel door to the stair landing stands open and, beyond it, the yellow-and-black "
             "barrier tape across the landing; the landing, its olive railing and the shaft wall look exactly as in "
             "the third image. Only the doors the first image shows. Direction signs: ochre plates with an arrow only, "
             "no words. "),
    "22-03": dict(
        guide=CAMS + "22-03.jpg", aspect="3:2", src=EXPERT, shaft=True, room=BOARD, room_text=ROOM_BOARD,
        text="28 October 2009, the bureau's inspection of the east service stair, ordinary lighting (no alarm). macro photo, kneeling on the second step of the flight, at the corner of the landing: the remaining inner "
             "half of the cast mounting plate with half of its round socket, held by grey-painted bolts with washers; "
             "" + BREAK + "Below it the steel chequer plate of the landing; at the bottom of the frame the flat steel strap and "
             "its anchor as in the first image. "),
    "22-04": dict(
        guide=CAMS + "22-04.jpg", aspect="3:2", src=EXPERT, shaft=True, room=BOARD, room_text=ROOM_BOARD,
        text="28 October 2009, the bureau's inspection of the east service stair, ordinary lighting (no alarm). close view, kneeling at the top of the flight: the olive stair post with a steel clamp made of two bolted "
             "half-rings; in the clamp's ears a short stub of the flat steel strap, sheared off with a straight clean "
             "edge, the edge bent towards the opening; the stair handrail rising diagonally; behind, the shaft wall in "
             "shade with a thin conduit, a caged lamp and a ventilation grille as in the first image. "),
    "22-05": dict(
        guide=CAMS + "22-05.jpg", aspect="3:2", src=EXPERT, shaft=True, room=BOARD, room_text=ROOM_BOARD,
        text="28 October 2009, the bureau's inspection of the east service stair, ordinary lighting (no alarm). macro photo, kneeling by the edge of the landing: an anchor in the steel chequer floor — a hex head painted "
             "grey with a washer, the paint intact, no tool marks — holding the flat steel strap lying on the floor; the "
             "strap runs off and ends in a bent torn end as in the first image; in the corner a bolt of the mounting "
             "plate. "),
    "22-06": dict(
        guide=CAMS + "22-06.jpg", aspect="3:2", src=EXPERT, shaft=True, room=BOARD, room_text=ROOM_BOARD,
        text="28 October 2009, the bureau's inspection of the east service stair, ordinary lighting (no alarm). camera pointing straight down at the landing floor: the upper half of a sheet of white typing paper, text "
             "side up, its lower edge ragged and torn exactly as in the first image; the grey lines in the first image are "
             "lines of typewriting, too small and soft to read; " + RULER + " lying beside it, parallel as in the first image. "
             "Ordinary white office paper, slightly creased, lying flat on the graphite steel chequer plate. "),
    "22-07": dict(
        guide=CAMS + "22-07.jpg", aspect="3:2", src=EXPERT, stain=True, shaft=True, room=BOARD, room_text=ROOM_BOARD,
        text="28 October 2009, the bureau's inspection of the east service stair, ordinary lighting (no alarm). camera held over the opening at the edge of the landing, looking down about five metres to the foot of "
             "the stair: the bare concrete floor of the foot; lying by the shaft wall, the bent olive corner post with a "
             "piece of handrail and rail; next to it the other half of the broken mounting plate; on the concrete a "
             "dried dark brown stain about 0.4 by 0.3 metres, matt and old, not glossy; two " + MARK + ", by the post and by "
             "the stain; the flight descending on the right. "),
    "22-08": dict(
        guide=CAMS + "22-08.jpg", aspect="3:2", src=EXPERT, stain=True, shaft=True, room=BOARD, room_text=ROOM_BOARD,
        text="28 October 2009, the bureau's inspection of the east service stair, ordinary lighting (no alarm). at the foot of the flight, looking west: the bare concrete floor of the foot with the dried dark brown "
             "stain and the corner post with its piece of handrail lying by the wall, two " + MARK + " by them; the open archway "
             "into the lower corridor, and about eight metres down it the closed door of the communications room; the "
             "flight on the left. "),
    "22-09": dict(
        guide=CAMS + "22-09.jpg", aspect="3:2", src=EXPERT, shaft=True, room=BOARD, room_text=ROOM_BOARD,
        text="28 October 2009, the bureau's inspection of the east service stair, ordinary lighting (no alarm). at the foot of the stair: the olive corner post lying on the concrete along the shaft wall, bent, with a "
             "1.4 m piece of handrail and rail still attached; worn paint, dents where it hit, no blood on it. "),
    "22-10": dict(
        guide=CAMS + "22-10.jpg", aspect="3:2", src=EXPERT, shaft=True, room=BOARD, room_text=ROOM_BOARD,
        text="28 October 2009, the bureau's inspection of the east service stair, ordinary lighting (no alarm). macro photo, kneeling on the concrete at the foot of the stair: the outer half of the broken cast mounting "
             "plate lying face up, with half of its round socket and grey-painted bolts as in the first image; " + BREAK + "The "
             "bare concrete floor around, dusty. "),
    "22-11": dict(
        guide=CAMS + "22-11.jpg", aspect="3:2", src=EXPERT, stain=True, shaft=True, room=BOARD, room_text=ROOM_BOARD,
        text="28 October 2009, the bureau's inspection of the east service stair, ordinary lighting (no alarm). camera pointing straight down at the concrete floor of the foot: a dried dark brown stain about 0.4 by 0.3 "
             "metres, matt, soaked into the concrete, uneven edges, no splashes, no shapes; " + RULER + " beside it, as in the "
             "first image. Nothing else. "),
    "22-12": dict(
        guide=CAMS + "22-12.jpg", aspect="3:2", src=EXPERT, shaft=True, room=BOARD, room_text=ROOM_BOARD,
        text="28 October 2009, the bureau's inspection of the east service stair, ordinary lighting (no alarm). from the foot of the flight looking up the whole steel flight: graphite steps, olive railing; at the top "
             "the landing with its broken corner — the gap in the railing, the yellow-and-black barrier tape — the open "
             "landing door and a red exit sign above it (blank, unlit letters unreadable); the stair post at the corner. "),
    "24-05": dict(
        guide=CAMS + "24-05.jpg", aspect="4:3", src=DAN, flash=True, shaft=True, room=BOARD, room_text=ROOM_BOARD_DAN,
        text="13 October 2009, about an hour after the body was found; the stair is in alarm mode. standing on the flight four steps below the landing, the whole landing: where the corner post stood, the "
             "broken mounting plate; no railing span; the end of the stair handrail hanging down; the opening; on the "
             "landing floor, nearer the opening, a sheet of white paper, off to the side and out of focus; the "
             "yellow-and-black barrier tape the engineer has just stretched; the stair post. No markers, no rulers. "),
    "24-06": dict(
        guide=CAMS + "24-06.jpg", aspect="4:3", src=DAN, flash=True, shaft=True, room=BOARD, room_text=ROOM_BOARD_DAN,
        text="13 October 2009, about an hour after the body was found; the stair is in alarm mode. crouching on the second step, close to the corner of the landing: the remaining half of the cast mounting "
             "plate; " + BREAK + "the old anchor heads of the plate painted grey, the paint intact; the flat steel strap as in the "
             "first image. No markers, no rulers. "),
    "24-07": dict(
        guide=CAMS + "24-07.jpg", aspect="4:3", src=DAN, flash=True, shaft=True, room=BOARD, room_text=ROOM_BOARD_DAN,
        text="13 October 2009, about an hour after the body was found; the stair is in alarm mode. standing on the flight below the stair post: the steel clamp on the post, the flat steel strap torn at the "
             "clamp with a straight edge; behind the post the stretched yellow-and-black barrier tape; the broken corner "
             "of the landing as in the first image. No markers, no rulers. "),

}


def prompt(k):
    f = F[k]
    light = SHAFT_LIGHT["DAN" if f["src"] is DAN else "EXPERT"] if f.get("shaft") else ""
    return (GEOM_SHAFT if f.get("shaft") else GEOM) + f.get("room_text", ROOM) + f["text"] + LOOK + light + f["src"].replace("{FLASH}", FLASH_ON if f.get("flash") else FLASH_OFF) + (TAIL.replace("blood, ", "fresh or glossy blood, ") if f.get("stain") else TAIL)


def main():
    out, ks = pathlib.Path(sys.argv[1]), sys.argv[2:]
    jobs = [{"label": f"CF_{k}", "model": "nbpro", "prompt": prompt(k), "ref": [F[k]["guide"], F[k]["room"]] + F[k].get("extra", []),
             "aspect": F[k]["aspect"]} for k in ks]
    out.mkdir(parents=True, exist_ok=True)
    jf = out / "job_CF.json"
    jf.write_text(json.dumps({"outDir": str(out), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf, len(jobs), "jobs", len(jobs) * 18, "cr")


if __name__ == "__main__":
    main()
