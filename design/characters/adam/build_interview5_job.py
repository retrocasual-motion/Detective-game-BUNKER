# Roll 01 interview frame, round 5 (author 02.12): wide full-figure framing like the author's reference
# (woman on a guest chair against a plain office wall), stackable guest chair, cool grey wall of OW-B_2,
# warmer light of SK-B_2, taller skirting board, outlets, faint scuffs. 4K for the face in a wide frame.
# CH-A: dark brown wood skirting + wood-look laminate floor (as in the reference);
# CH-B: dark grey rubber cove base + grey commercial carpet tiles.
# Run: python -I build_interview5_job.py  ->  AD_interview_v5.json
import json, os

SHEET = "E:/Projects/bunker-media/references/characters/adam/sheet_v1/"
OUT = "E:/Projects/bunker-media/references/characters/adam/interview_v5"

LOCK = ("Image 1 shows the man. Keep his facial features exactly the same as Image 1: the long lean face "
        "with flat cheeks under the cheekbones, firm jaw and heavy chin, grey-blue eyes, eyebrows, nose, "
        "thin mouth, ears, hairline, skin with freckles and sun spots on the forehead, fine greying "
        "stubble, the short salt-and-pepper hair. He is lean: the face is not wider, fuller or younger "
        "than Image 1. He wears the same thin half-rim silver metal glasses as in Image 1. Image 2 shows "
        "his face lit by the warm soft light wanted here, Image 3 shows his clothes and lean build, "
        "Image 4 shows the wall colour. ")
SHOT = ("Simple interview video frame filmed in an ordinary office, autumn 2009. Camera on a tripod "
        "straight in front of him at chest height, wide full-figure shot: the whole man from head to "
        "shoes, the chair, a strip of the floor and a lot of empty wall around him, he is exactly in the "
        "centre. He sits upright and square to the camera on a classic stackable office guest chair: "
        "dark grey fabric padded seat and padded backrest, black tubular steel frame, four straight legs, "
        "no armrests. Knees together, both feet flat on the floor, hands resting on his thighs, five "
        "fingers on each hand. He looks straight into the lens, mouth closed, calm and firm. "
        "Light grey oxford button-down shirt, top button open, sleeves buttoned, dark charcoal wool "
        "trousers, plain black belt, plain black leather lace-up shoes. No coat. "
        "The wall behind him is a smooth painted office wall in cool mid-light grey, completely plain, "
        "about two metres behind him. Along the wall at floor level two plain white duplex power outlets "
        "with plain white cover plates, about 40 cm above the floor, one to the left and one to the right, "
        "far from the man, and one plain blank white cover plate between them. Very faint everyday scuffs "
        "low on the paint, barely visible. ")
LIGHT = ("Soft, slightly warm, even key light on him from near the camera, soft fill, his face clearly and "
         "evenly lit with natural warm skin; the wall stays neutral cool grey, evenly lit, no vignette, no "
         "halo, no shadow of him or the chair on the wall. Clean, sharp, realistic video frame, neutral "
         "colour, no grading. ")
FLOOR = {
    "CH-A": "A plain dark brown wooden skirting board about 10 cm tall along the bottom of the wall, and a "
            "wood-look laminate floor in grey-brown, slightly worn. ",
    "CH-B": "A plain dark grey rubber cove base about 10 cm tall along the bottom of the wall, as in "
            "American offices, and grey commercial carpet tiles on the floor, slightly worn. ",
}
NOT = ("No text, no logos, no sign, no plaque, no pictures, no plants, no other furniture, no lamps or "
       "stands, no date stamp. No jewelry, no rings, no watch, no tie, no pen in the shirt pocket, no "
       "badge, no keys. No other people.")

jobs = []
for label, floor in FLOOR.items():
    for n in (1, 2):
        name = f"AD_{label}_{n}"
        jobs.append({"label": name, "aspect": "16:9", "refs": ["ANCHOR", "WARM", "BODY", "WALL"],
                     "prompt": f"{name} (label for the list only, do not draw it). " + LOCK + SHOT + floor
                               + LIGHT + NOT})

job = {"outDir": OUT, "resolution": "4K", "aspect": "16:9",
       "refs": {"ANCHOR": SHEET + "AD_anchor_v3.png",
                "WARM": "E:/Projects/bunker-media/references/characters/adam/interview_v4/AD_SK-B_2.png",
                "BODY": SHEET + "AD_body_front_shirt_v3.png",
                "WALL": "E:/Projects/bunker-media/references/characters/adam/interview_v3/AD_OW-B_2.png"},
       "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AD_interview_v5.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(job, f, ensure_ascii=False, indent=2)
print(path, len(jobs))
