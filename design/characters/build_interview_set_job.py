# Interview set (IS) for all meet videos 14 (author 02.12): one fixed room for every character.
# Base = AD_OL-A_2_left (author's choice, variant 1). Makes:
#  - IS_wide_empty: the same frame with the man removed (empty chair) -> plate for every character;
#  - AD_IS_M1 / AD_IS_M2: Adam with the camera closer (two framings) for lip-sync quality.
# Run: python -I build_interview_set_job.py  ->  interview_set_v1.json
import json, os

BASE = "E:/Projects/bunker-media/references/characters/adam/interview_v6/AD_OL-A_2_left.png"
ANCHOR = "E:/Projects/bunker-media/references/characters/adam/sheet_v1/AD_anchor_v3.png"
OUT = "E:/Projects/bunker-media/references/locations/interview_set/v1"

EMPTY = ("Edit Image 1. Remove the man completely: the guest chair stands empty in exactly the same place, "
         "same size, same angle, with its dark grey seat and backrest and four black tube legs fully "
         "visible; where his body was, show the plain grey wall, the skirting board and the carpet tiles "
         "continuing naturally. Keep everything else exactly the same: camera position, lens and framing, "
         "the wall colour, the skirting board, the single outlet on the left, the grey carpet tiles, the "
         "soft slightly warm light and its falloff. No person, no shadow of a person, no new objects. "
         "No text, no logos.")

ROOM = ("Keep the room exactly as in Image 1: the same cool mid-light grey office wall, the same grey "
        "rubber skirting board and trim line, the same grey carpet tiles, the same guest chair (dark grey "
        "seat and backrest, black tube frame, four legs, no armrests), the same soft slightly warm light "
        "from near the camera and the same neutral colour. Keep the man exactly the same: face (Image 2 is "
        "his face reference: lean, identical, not wider or younger), glasses, hair, expression, gaze into "
        "the lens, seated pose, hands on his thighs, shirt, trousers. The camera stays straight in front "
        "of him at the same height and simply moves closer on the same axis; the man stays centred. "
        "No text, no logos, no rings, no watch, no other people.")
CLOSER = {
    "AD_IS_M1": "Edit Image 1. New framing: medium shot from just above his knees to a little above his "
                "head; the top corners of the chair backrest visible beside his waist; a band of plain "
                "wall around him; the floor and skirting board are out of frame. ",
    "AD_IS_M2": "Edit Image 1. New framing: medium close-up from his belt to a little above his head, his "
                "face larger in the frame, plain wall around him; the chair barely visible behind his "
                "waist. ",
}

jobs = []
for n in (1, 2):
    jobs.append({"label": f"IS_wide_empty_{n}", "aspect": "16:9", "refs": ["BASE"],
                 "prompt": f"IS_wide_empty_{n} (label for the list only, do not draw it). " + EMPTY})
for label, frame in CLOSER.items():
    for n in (1, 2):
        name = f"{label}_{n}"
        jobs.append({"label": name, "aspect": "16:9", "refs": ["BASE", "ANCHOR"],
                     "prompt": f"{name} (label for the list only, do not draw it). " + frame + ROOM})

job = {"outDir": OUT, "resolution": "4K", "aspect": "16:9",
       "refs": {"BASE": BASE, "ANCHOR": ANCHOR}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "interview_set_v1.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(job, f, ensure_ascii=False, indent=2)
print(path, len(jobs))
