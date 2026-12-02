# Roll 01 interview frame, round 3 (author 02.12): edit of AD_IL-A_1 (best face) -> plain black office
# chair with a backrest, smooth office wall white-grey leaning to grey, neutral even light (grading later).
# Run: python -I build_interview3_job.py  ->  AD_interview_v3.json
import json, os

BASE = "E:/Projects/bunker-media/references/characters/adam/interview_v2/AD_IL-A_1.png"
ANCHOR = "E:/Projects/bunker-media/references/characters/adam/sheet_v1/AD_anchor_v3.png"
OUT = "E:/Projects/bunker-media/references/characters/adam/interview_v3"

KEEP = ("Edit Image 1. Keep the man exactly the same: his face and facial features, glasses, hair, "
        "expression, gaze straight into the lens, head position, shirt, trousers, belt and build; Image 2 "
        "is his face reference, the face must stay identical to it, lean, not wider or younger. Keep the "
        "camera, the eye-level straight-on framing from just below the knees to a little above the head, "
        "and his upright seated posture square to the camera. ")
CHAIR = ("Replace the large armchair with a plain ordinary black office chair: black fabric seat and a "
         "medium-height black fabric backrest, slim black metal frame, no armrests; the backrest is only "
         "partly visible behind his back and shoulders. Since there are no armrests, his hands now rest "
         "naturally on his thighs, fingers relaxed, five fingers on each hand, no ring. ")
LIGHT = ("Neutral, even, soft interview light so his face is clearly and evenly visible: a large soft key "
         "from slightly left of the camera, soft fill from the right, gentle natural modelling, no deep "
         "shadows on the face; neutral white balance, true natural skin tones, no colour grading, no "
         "vignette, no halo, no shadow of him or the chair on the wall. Realistic, clean, sharp video "
         "frame. ")
NOT = "No text, no logos, no sign, no plaque, no pictures on the wall, no props, no date stamp, no other people."

WALLS = {
    "OW-A": ("Replace the concrete wall with a smooth painted office wall (drywall) in light grey with a "
             "slight warm white undertone, a faint natural matte paint texture, completely plain and "
             "empty; about two metres behind him, evenly lit, a touch darker than his shirt. "),
    "OW-B": ("Replace the concrete wall with a smooth painted office wall (drywall) in a cool mid-light "
             "grey, clearly grey rather than white, faint matte paint texture, a thin plain skirting "
             "board at the very bottom edge if it shows, completely plain and empty; about two metres "
             "behind him, evenly lit. "),
}

jobs = []
for label, wall in WALLS.items():
    for n in (1, 2):
        name = f"AD_{label}_{n}"
        jobs.append({"label": name, "aspect": "16:9", "refs": ["BASE", "ANCHOR"],
                     "prompt": f"{name} (label for the list only, do not draw it). " + KEEP + CHAIR + wall
                               + LIGHT + NOT})

job = {"outDir": OUT, "resolution": "2K", "aspect": "16:9",
       "refs": {"BASE": BASE, "ANCHOR": ANCHOR}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AD_interview_v3.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(job, f, ensure_ascii=False, indent=2)
print(path, len(jobs))
