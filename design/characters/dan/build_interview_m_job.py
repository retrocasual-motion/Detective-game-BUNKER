# Dan, meet video 03, MEDIUM shot generated anew (rule of 02.12: not a crop of a wide shot).
# Same method as Adam and Emma: Image 1 = IS_M_window_empty (plate IS_wide_empty_1 cut x1074 y200 3378x1900),
# Image 2 = anchor (DN_anchor_v1c, 2K copy), Image 3 = body, Image 4 = hands (hands_v4, so the hands are his type).
# Pose from the passport: sits solidly, a little hunched, hands on his knees; the new watch visible on the left
# wrist, not prominent (hint DA-A). 4K, 2 attempts. Run: python build_interview_m_job.py -> DN_interview_m_v1.json
import json, os

V1 = "E:/Projects/bunker-media/references/locations/interview_set/v1/"
SHEET = "E:/Projects/bunker-media/references/characters/dan/sheet_v1/"
P = ("Image 1 is a fixed empty set seen through the camera for a medium shot: keep it exactly - the same framing "
     "and zoom, the grey wall, the guest chair, light and colour; do not move or redraw anything in the room. "
     "Seat the man from Image 2 on that chair, centred and square to the camera, sitting solidly with his weight "
     "down, shoulders a little rounded, knees apart, his big hands resting on his knees, the frame cutting at his "
     "knees, the top of his head a little below the top edge, looking straight into the lens with a level calm "
     "businesslike look, mouth closed, the corners of the mouth neither up nor down. His face must be exactly the "
     "face of Image 2, with the same amount of real detail as Image 2: round face, full cheeks, soft chin, short "
     "thick neck, small grey-blue eyes with light squint lines, the balding hairline with a receding front, a few "
     "sparse hairs on the bare front of the scalp and short dark-blond sides; shaved this morning; light skin with "
     "visible pores and uneven tone, no red nose. The area between the eyebrows is smooth: no vertical crease, no "
     "dent above the nose. Sharp focus on the face, unretouched documentary video still, no smoothing, no beauty "
     "filter, not younger, not slimmer. Clothes and build as Image 3: about 185 cm, broad, heavy-set with a small "
     "belly; worn muted blue-grey plaid flannel shirt, sleeves down and buttoned at the wrists; over it the faded "
     "olive canvas work vest with many pockets, worn but intact, the pockets a little full with only shapeless "
     "bulges, no readable object, no stains on the vest; worn khaki work trousers. Hands as Image 4: fleshy, "
     "thick fingers, smooth backs, veins barely visible, clean fingers, only a thin dark line under some nails, "
     "exactly five fingers each. On his left wrist, just below the shirt cuff, the new polished steel watch on a "
     "steel bracelet, dark dial - visible but small in the frame, not lit or turned toward the camera. He is lit by "
     "the same soft slightly warm light as the room in Image 1. No text, no logos, no patch, no rings, no keys, no "
     "radio, no tape measure, no glasses, no other people.")
jobs = [{"label": f"DN_IS_M_{n}", "aspect": "16:9", "refs": ["PLATE_M", "ANCHOR", "BODY", "HANDS"],
         "prompt": f"DN_IS_M_{n} (label for the list only, do not draw it). " + P} for n in (1, 2)]
job = {"outDir": "E:/Projects/bunker-media/references/characters/dan/interview_m_v1", "resolution": "4K",
       "aspect": "16:9",
       "refs": {"PLATE_M": V1 + "IS_M_window_empty.png", "ANCHOR": SHEET + "DN_anchor_v1c_2k.png",
                "BODY": SHEET + "DN_body_front_v1.png", "HANDS": SHEET + "DN_hands_v4.png"},
       "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DN_interview_m_v1.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
