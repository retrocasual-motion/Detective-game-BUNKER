# Roll 01 interview frame, round 2 (author 02.12): concrete wall texture of IV-D_1, black larger chair,
# sits square and looks into the lens, no plaque, softer and slightly more cinematic light (IL-A..IL-C).
# Run: python -I build_interview2_job.py  ->  AD_interview_v2.json
import json, os

SHEET = "E:/Projects/bunker-media/references/characters/adam/sheet_v1/"
IV1 = "E:/Projects/bunker-media/references/characters/adam/interview_v1/"
OUT = "E:/Projects/bunker-media/references/characters/adam/interview_v2"

LOCK = ("Image 1 shows the man. Keep his facial features exactly the same as Image 1: the long lean face "
        "with flat cheeks under the cheekbones, firm jaw and heavy chin, grey-blue eyes, eyebrows, nose, "
        "thin mouth, ears, hairline, skin with freckles and sun spots on the forehead, fine greying "
        "stubble, the short salt-and-pepper hair. He is lean: do not make the face wider, fuller, younger "
        "or heavier than Image 1. The crease between the eyebrows stays a light thin natural line. "
        "He wears the same thin half-rim silver metal glasses as in Image 1. Image 3 shows his clothes "
        "and build. ")
SET = ("Image 2 shows the place: use the same bare painted concrete wall with its texture, formwork "
       "lines and fine pores, but remove the dark plaque from the wall completely, the wall is empty. "
       "Interview video for a volunteer programme, autumn 2009, filmed by a small company crew. "
       "Camera on a tripod straight in front of him at eye level, medium shot from just below the knees "
       "to a little above the head, centred. He sits square to the camera, upright, in a black "
       "upholstered office armchair with black armrests, a bit larger than a simple chair, knees "
       "together, feet flat, forearms on the armrests, hands relaxed. He looks straight into the lens, "
       "mouth closed, calm, attentive, firm, about to speak. "
       "Light grey oxford button-down shirt, top button open, sleeves buttoned, dark charcoal wool "
       "trousers, plain black belt, plain black leather lace-up shoes. No coat. "
       "Realistic documentary interview look, a little cinematic in mood but believable, natural skin "
       "with true tones, no yellow cast, no glossy commercial look, no heavy colour grading, no lens "
       "flare. Nothing else in the frame: no plaque, no sign, no lamps, no stands, no props. ")
NOT = ("No hard shadow of the man or the chair on the wall. No date stamp, no timestamp, no text, no "
       "letters, no logos, no subtitles. No jewelry, no rings, no watch, no tie, no pen in the shirt "
       "pocket, no badge, no keys. No other people.")

LIGHT = {
    "IL-A": ("Light: one large soft diffused key light from the front-left at about 40 degrees, gentle "
             "fill from the right, so his face is modelled softly; he sits about two metres in front of "
             "the wall, the wall is lit less than him and falls off gently into a slightly darker grey "
             "toward the edges and corners, no visible shadow of him on the wall."),
    "IL-B": ("Light: soft frontal key slightly above the camera, low fill; a soft separate pool of light "
             "on the wall behind him, brightest around his shoulders and darker toward the frame edges "
             "and the top, a faint soft rim light from behind on his hair and shoulders separates him "
             "from the wall; no shadow of him on the wall."),
    "IL-C": ("Light: moody low-key documentary light: a large soft key from the front-right at about 45 "
             "degrees, little fill, the far side of his face in soft shadow; the concrete wall is cool "
             "dim grey and darker than him, a slight cool tone on the wall against neutral skin; a soft "
             "hair light from behind; no shadow of him on the wall."),
}

jobs = []
for label, light in LIGHT.items():
    for n in (1, 2):
        name = f"AD_{label}_{n}"
        jobs.append({"label": name, "aspect": "16:9", "refs": ["ANCHOR", "WALL", "BODY"],
                     "prompt": f"{name} (label for the list only, do not draw it). " + LOCK + SET
                               + light + " " + NOT})

job = {"outDir": OUT, "resolution": "2K", "aspect": "16:9",
       "refs": {"ANCHOR": SHEET + "AD_anchor_v3.png",
                "WALL": IV1 + "AD_IV-D_1.png",
                "BODY": SHEET + "AD_body_front_shirt_v3.png"},
       "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AD_interview_v2.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(job, f, ensure_ascii=False, indent=2)
print(path, len(jobs))
