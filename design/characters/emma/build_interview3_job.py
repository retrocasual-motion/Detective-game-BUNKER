# Emma, meet video 02, round 3 (author 02.12): CA-A read as angry and its face drifted. New edit of EM_IS_Wplace_2
# (chosen face) -> arms folded loosely and comfortably, relaxed, not closed. The head is then pasted back from
# Wplace_2 by code (headpaste), so the face stays exactly the chosen one. 4K, 2 attempts:
# RA-A: arms loosely folded at the waist, forearms resting on each other; RA-B: the same, lower, resting on the lap.
# Run: python -I build_interview3_job.py -> EM_interview_v3.json
import json, os
IV = "E:/Projects/bunker-media/references/characters/emma/interview_v1/"
SHEET = "E:/Projects/bunker-media/references/characters/emma/sheet_v1/"
KEEP = ("Image 1 is the final frame: keep it exactly - the same room, wall, chair, carpet, camera position, framing "
        "and zoom, light and colour; do not move the camera closer. Do not touch her head: the face, hair, "
        "expression and gaze stay exactly as in Image 1, unretouched, with the same real skin texture, not "
        "smoothed. The same white shirt, dark navy blazer worn and unbuttoned, navy trousers, the same scale "
        "and seated position. Change only her arms and hands: ")
RELAX = ("she sits relaxed and at ease, as if simply comfortable while waiting for the next question - "
         "shoulders dropped and soft, not raised, back resting lightly against the chair. Calm and neutral, "
         "not cross, not defensive, not tense. Natural real hands with exactly five fingers each, fingers "
         "soft and relaxed, not gripping; the small watch with a light dial on a thin brown strap on her left "
         "wrist stays visible. Both blazer sleeves alike, with natural soft folds. No text, no logos, no rings, "
         "no earrings, no necklace.")
jobs = [
    {"label": "EM_RA-A", "aspect": "16:9", "refs": ["BASE", "ANCHOR"],
     "prompt": "EM_RA-A (label for the list only, do not draw it). " + KEEP +
               "her arms are folded loosely at the waist, low, below the chest: forearms simply resting one on "
               "the other, her left forearm on top, hands lying loosely on the opposite forearms near the "
               "elbows, nothing squeezed. " + RELAX},
    {"label": "EM_RA-B", "aspect": "16:9", "refs": ["BASE", "ANCHOR"],
     "prompt": "EM_RA-B (label for the list only, do not draw it). " + KEEP +
               "her arms are folded loosely and low, the crossed forearms resting on her lap on top of her "
               "thighs, her left forearm on top, hands lying loosely, the elbows relaxed close to her sides. "
               + RELAX},
]
job = {"outDir": "E:/Projects/bunker-media/references/characters/emma/interview_v3", "resolution": "4K", "aspect": "16:9",
       "refs": {"BASE": IV + "EM_IS_Wplace_2.png", "ANCHOR": SHEET + "EM_anchor_v1.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "EM_interview_v3.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
