# Emma, meet video 02, MEDIUM shot generated anew (author 02.12: the medium shot is not a crop of the wide shot -
# a crop loses face detail; at this framing the face must carry the anchor's skin detail).
# Image 1 = the medium window of the fixed plate (IS_M_window_empty = IS_wide_empty_1 cut x1074 y200 3378x1900),
# so the camera does not have to "move closer" and the room is not redrawn. Arms: crossed, relaxed (author RA-A).
# 4K, 2 attempts. Run: python -I build_interview_m_job.py -> EM_interview_m_v1.json
import json, os
V1 = "E:/Projects/bunker-media/references/locations/interview_set/v1/"
SHEET = "E:/Projects/bunker-media/references/characters/emma/sheet_v1/"
P = ("Image 1 is a fixed empty set seen through the camera for a medium shot: keep it exactly - the same framing "
     "and zoom, the grey wall, the guest chair, light and colour; do not move or redraw anything in the room. "
     "Seat the woman from Image 2 on that chair, centred, square to the camera, the frame cutting at her knees, "
     "the top of her head a little below the top edge, looking straight into the lens, mouth closed, calm, "
     "neutral and at ease. Her face must be exactly the face of Image 2, with the same amount of real detail as "
     "Image 2: narrow long face, grey-green eyes, thin straight nose, mouth, jaw and chin, skin with visible "
     "pores, fine lines at the eyes, soft nasolabial folds, slight shadows under the eyes, natural uneven tone, "
     "little or no makeup, a couple of fine flyaway hairs; the medium brown hair smoothly back in a low bun. "
     "Sharp focus on the face, unretouched documentary video still, no smoothing, no beauty filter, not "
     "younger, not prettier, not wider. Clothes as Image 3: white cotton shirt with a turn-down collar, top "
     "button open, the dark navy wool blazer worn and unbuttoned, navy trousers. Her arms are crossed over her "
     "chest in a relaxed, comfortable way, the way a person folds arms simply because it is comfortable while "
     "waiting: forearms lying loosely across her body just under the chest, her left forearm on top, each hand "
     "resting softly against the opposite upper arm, partly tucked near the armpit, fingers soft and relaxed, "
     "not gripping; shoulders dropped and soft, elbows relaxed close to her sides, back resting lightly against "
     "the chair. Calm, not cross, not defensive, not tense. The small watch with a light cream dial on a thin "
     "brown leather strap on her left wrist is visible. Both blazer sleeves alike, natural soft folds. Natural "
     "real hands with exactly five fingers each. She is lit by the same soft slightly warm light as the room in "
     "Image 1. No text, no logos, no rings, no earrings, no necklace, no other people.")
jobs = [{"label": f"EM_IS_M_{n}", "aspect": "16:9", "refs": ["PLATE_M", "ANCHOR", "BODY"],
         "prompt": f"EM_IS_M_{n} (label for the list only, do not draw it). " + P} for n in (1, 2)]
job = {"outDir": "E:/Projects/bunker-media/references/characters/emma/interview_m_v1", "resolution": "4K", "aspect": "16:9",
       "refs": {"PLATE_M": V1 + "IS_M_window_empty.png", "ANCHOR": SHEET + "EM_anchor_v1.png",
                "BODY": SHEET + "EM_body_front_blazer_v1.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "EM_interview_m_v1.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
