# Adam, meet video 01, MEDIUM shot generated anew (author 02.12: the medium shot is not a crop of the wide shot -
# a crop smooths the face; at this framing the face must carry the anchor's skin detail). Same method as Emma:
# Image 1 = IS_M_window_empty (plate IS_wide_empty_1 cut x1074 y200 3378x1900), Image 2 = anchor, Image 3 = body.
# Pose as the approved wide AD_IS_Wplace_1 (hands on thighs), so wide and medium cut together.
# 4K, 2 attempts. Run: python -I build_interview_m_job.py -> AD_interview_m_v1.json
import json, os
V1 = "E:/Projects/bunker-media/references/locations/interview_set/v1/"
SHEET = "E:/Projects/bunker-media/references/characters/adam/sheet_v1/"
P = ("Image 1 is a fixed empty set seen through the camera for a medium shot: keep it exactly - the same framing "
     "and zoom, the grey wall, the guest chair, light and colour; do not move or redraw anything in the room. "
     "Seat the man from Image 2 on that chair, centred, upright and square to the camera, knees together, hands "
     "resting on his thighs, the frame cutting at his knees, the top of his head a little below the top edge, "
     "looking straight into the lens, mouth closed, calm. His face must be exactly the face of Image 2, with the "
     "same amount of real detail as Image 2: long lean face, high cheekbones, firm heavy chin, straight nose, thin "
     "lips in a straight line, grey-blue attentive slightly tired eyes, light crow's feet, a light natural fold "
     "between the brows, a few thin lines on the forehead; light skin with visible pores, uneven tone, a few pale "
     "freckles and sun spots on the forehead; clean-shaven this morning, stubble barely visible. Salt-and-pepper "
     "hair, greyer at the temples, cut short, combed back and to the side without styling. The same thin "
     "half-rim dull silver glasses, narrow rectangular lenses, sitting a little low on the nose. Sharp focus on "
     "the face, unretouched documentary video still, no smoothing, no beauty filter, not younger, not wider. "
     "Clothes and build as Image 3: light-medium grey oxford button-down shirt, top button open, sleeves buttoned, "
     "dark charcoal wool trousers, black belt. He is lit by the same soft slightly warm light as the room in "
     "Image 1. Natural real hands with exactly five fingers each. No text, no logos, no rings, no watch, no "
     "keys, no other people.")
jobs = [{"label": f"AD_IS_M_{n}", "aspect": "16:9", "refs": ["PLATE_M", "ANCHOR", "BODY"],
         "prompt": f"AD_IS_M_{n} (label for the list only, do not draw it). " + P} for n in (1, 2)]
job = {"outDir": "E:/Projects/bunker-media/references/characters/adam/interview_m_v1", "resolution": "4K", "aspect": "16:9",
       "refs": {"PLATE_M": V1 + "IS_M_window_empty.png", "ANCHOR": SHEET + "AD_anchor_v3.png",
                "BODY": SHEET + "AD_body_front_shirt_v3.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AD_interview_m_v1.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
