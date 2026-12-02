# Emma, meet video 02, round 2 (author 02.12): edit of EM_IS_Wplace_2 (chosen face) -> arms crossed on the chest
# like the author's pose reference. CA-A: pose reference given as Image 3 (pose only); CA-B: words only.
# 4K, 2 attempts. Run: python -I build_interview2_job.py -> EM_interview_v2.json
import json, os
IV = "E:/Projects/bunker-media/references/characters/emma/interview_v1/"
SHEET = "E:/Projects/bunker-media/references/characters/emma/sheet_v1/"
EDIT = ("Image 1 is the final frame: keep it exactly - the same room, wall, chair, carpet, camera, framing, light "
        "and colour, the same woman with exactly the same face, hair, expression, gaze into the lens, the same "
        "white shirt, dark navy blazer and navy trousers, the same scale and seated position. Her face must stay "
        "exactly as in Image 1 and Image 2 (narrow long face, not younger, not prettier, not wider). Change only "
        "her arms: she now sits with her arms crossed over her chest, forearms folded horizontally just below "
        "the chest, her left forearm on top so the small watch with a light dial on a thin brown strap on her "
        "left wrist stays visible, her left hand resting on her right upper arm, the right hand tucked under her "
        "left arm. The blazer stays on and unbuttoned, with natural folds at the elbows and sleeves pushed up a "
        "little by the pose; the shirt cuffs show a little. Shoulders straight, posture upright and composed, "
        "calm, a little guarded, not hostile. Natural real hands with exactly five fingers each. No text, no "
        "logos, no rings, no earrings, no necklace.")
POSE = (" Image 3 is only a reference for the arm pose (how the arms are crossed); take nothing else from it - "
        "not the drawing style, the person, the face, the hair or the clothes.")
jobs = [
    {"label": "EM_CA-A", "aspect": "16:9", "refs": ["BASE", "ANCHOR", "POSE"],
     "prompt": "EM_CA-A (label for the list only, do not draw it). " + EDIT + POSE},
    {"label": "EM_CA-B", "aspect": "16:9", "refs": ["BASE", "ANCHOR"],
     "prompt": "EM_CA-B (label for the list only, do not draw it). " + EDIT},
]
job = {"outDir": "E:/Projects/bunker-media/references/characters/emma/interview_v2", "resolution": "4K", "aspect": "16:9",
       "refs": {"BASE": IV + "EM_IS_Wplace_2.png", "ANCHOR": SHEET + "EM_anchor_v1.png",
                "POSE": IV + "ref_pose_arms_crossed.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "EM_interview_v2.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
