# Roll 01 (meet video, day 1): four background/setting variants IV-A..IV-D for the interview frame.
# Clean high-quality first frame for video; camcorder wear is added later in Remotion (ART-55).
# Run: python -I build_interview_job.py  ->  AD_interview_v1.json
import json, os

SHEET = "E:/Projects/bunker-media/references/characters/adam/sheet_v1/"
OUT = "E:/Projects/bunker-media/references/characters/adam/interview_v1"

LOCK = ("Image 1 shows the man. Keep his facial features exactly the same as Image 1: the long lean face "
        "with flat cheeks under the cheekbones, firm jaw and heavy chin, eyes, eyebrows, nose, thin mouth, "
        "ears, hairline, skin with freckles and sun spots on the forehead, fine greying stubble, the short "
        "salt-and-pepper hair. He is lean: do not make the face wider, fuller or heavier than Image 1. "
        "The vertical crease between the eyebrows stays a light thin natural line. "
        "He wears the same thin half-rim silver metal glasses as in Image 1. "
        "Image 2 shows how his mouth looks when he speaks; Image 3 shows his clothes and build. ")
SHOT = ("Frame from a simple on-site interview video, autumn 2009: the camera on a tripod straight opposite "
        "him at his eye level, medium shot from just below the knees to a little above the head, he is "
        "centred. He sits upright on a plain chair, knees together, feet on the floor, hands loosely "
        "clasped on his thigh, body turned a few degrees to the side, face to the camera, looking straight "
        "into the lens, in the middle of a short sentence, mouth slightly open, calm and firm. "
        "Light grey oxford button-down shirt, top button open, sleeves buttoned, dark charcoal wool "
        "trousers, plain black belt, plain black leather lace-up shoes. No coat. "
        "Clean, sharp, natural high-quality video frame with neutral white balance and true skin tones, "
        "no yellow or orange cast, no cinematic grading, no shallow-focus bokeh, no film look. "
        "Nothing else in the frame: no plants, no props, no table, no microphone stand, no lamps in the frame. ")
NOT = ("No date stamp, no timestamp, no text, no letters, no logos, no subtitles. No jewelry, no rings, "
       "no watch, no tie, no pen in the shirt pocket, no badge, no lanyard, no keys in hands. No other people.")

VARIANTS = {
    "IV-A": ("A corner of the common room of an underground facility used as a makeshift interview spot: "
             "behind him a smooth wall painted warm light grey-white, evenly lit; high on the wall at the top "
             "edge of the frame a small plain dark plaque with nothing written on it (a logo will be added "
             "later). A plain light wooden chair. Soft even light from two softboxes outside the frame, "
             "gentle shadow behind him on the wall."),
    "IV-B": ("A cheap light grey paper backdrop hung in a room of an underground facility as a makeshift "
             "studio: the paper fills the whole background and curves down onto the floor under the chair, "
             "a few soft wrinkles and a faint scuff on the paper where people walked. A plain black "
             "stackable office chair. Soft even light from two softboxes outside the frame, light falls off "
             "slightly toward the frame edges."),
    "IV-C": ("Bright soft off-white seamless background with no visible horizon line, like a simple white "
             "photo backdrop, but lit cheaply: slightly uneven, a little greyer at the corners, a soft "
             "shadow of the chair on the floor. A plain light wooden chair with a straight back."),
    "IV-D": ("Behind him a bare painted concrete wall of an underground facility in cool light grey, visible "
             "formwork lines and fine pores of the concrete, evenly lit; at the very top edge of the frame "
             "the bottom of a small plain dark plaque with nothing written on it. A simple black metal "
             "frame chair with a dark seat. Soft even light from a large softbox outside the frame, soft "
             "shadow behind him on the wall."),
}

jobs = []
for label, setting in VARIANTS.items():
    for n in (1, 2):
        name = f"AD_{label}_{n}"
        jobs.append({"label": name, "aspect": "16:9", "refs": ["ANCHOR", "SPEAK", "BODY"],
                     "prompt": f"{name} (label for the list only, do not draw it). " + LOCK + SHOT
                               + setting + " " + NOT})

job = {"outDir": OUT, "resolution": "2K", "aspect": "16:9",
       "refs": {"ANCHOR": SHEET + "AD_anchor_v3.png",
                "SPEAK": SHEET + "AD_expr_speak_v1.png",
                "BODY": SHEET + "AD_body_front_shirt_v3.png"},
       "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AD_interview_v1.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(job, f, ensure_ascii=False, indent=2)
print(path, len(jobs))
