# Interview set, step 2 (02.12): medium plate IS_M_empty from AD_IS_M1_1 (man removed) and the pipeline test
# "character from the sheet placed into the empty plate" (AD_IS_place) - the way every other character
# will be made, so the room stays one to one.
# Run: python -I build_interview_set2_job.py  ->  interview_set_v2.json
import json, os

V1 = "E:/Projects/bunker-media/references/locations/interview_set/v1/"
SHEET = "E:/Projects/bunker-media/references/characters/adam/sheet_v1/"
OUT = V1

EMPTY = ("Edit Image 1. Remove the man completely: the guest chair stands empty in exactly the same place, "
         "its dark grey padded seat and padded backrest and black tube frame visible; where his body was, "
         "show the same plain grey wall continuing naturally. Keep everything else exactly the same: "
         "camera, framing, wall colour, light and its falloff. No person, no shadow of a person, no new "
         "objects. No text, no logos.")
PLACE = ("Image 1 is a fixed empty set: keep it exactly, pixel for pixel - the same camera, framing, grey "
         "wall, chair, light, colour; change nothing in the room. Seat the man from Image 2 on that chair, "
         "centred, upright and square to the camera, knees together, hands resting on his thighs, looking "
         "straight into the lens, mouth closed, calm. His face and features exactly as Image 2 (lean, not "
         "wider or younger), the same thin half-rim silver glasses; his clothes and build as Image 3: light "
         "grey oxford button-down shirt, top button open, dark charcoal trousers, black belt. He is lit by "
         "the same soft slightly warm light as the room in Image 1, the scale of his body fits the chair. "
         "No text, no logos, no rings, no watch, no other people.")

jobs = []
for n in (1, 2):
    jobs.append({"label": f"IS_M_empty_{n}", "aspect": "16:9", "refs": ["M1"],
                 "prompt": f"IS_M_empty_{n} (label for the list only, do not draw it). " + EMPTY})
for n in (1, 2):
    jobs.append({"label": f"AD_IS_Wplace_{n}", "aspect": "16:9", "refs": ["WPLATE", "ANCHOR", "BODY"],
                 "prompt": f"AD_IS_Wplace_{n} (label for the list only, do not draw it). " + PLACE})

job = {"outDir": OUT, "resolution": "4K", "aspect": "16:9",
       "refs": {"M1": V1 + "AD_IS_M1_1.png", "WPLATE": V1 + "IS_wide_empty_1.png",
                "ANCHOR": SHEET + "AD_anchor_v3.png", "BODY": SHEET + "AD_body_front_shirt_v3.png"},
       "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "interview_set_v2.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(job, f, ensure_ascii=False, indent=2)
print(path, len(jobs))
