# Emma, replacing the cardigan (author 02.12): edits of EP-B_full (face, hair, shirt, trousers stay).
# KD-A cashmere V-neck jumper, KD-B navy blazer worn, KD-C blazer over shoulders, KD-D leather folder, no top layer.
# Run: python -I build_coat_job.py -> EM_coat_v1.json
import json, os
SRC = "E:/Projects/bunker-media/references/characters/emma/probes_v1/EP-B_full.png"
OUT = "E:/Projects/bunker-media/references/characters/emma/coat_v1"
KEEP = ("Keep the woman exactly as in Image 1: the same face and features, same brown hair in a low bun, same "
        "expression and gaze, same white shirt with its collar, same navy trousers, same watch on a brown strap, "
        "same pose, same framing, light and grey background. Change only what is described. Ordinary real "
        "clothes, well kept but lived-in. No rings, no earrings, no necklace, no badge, no text, no logos.")
EDIT = {
 "KD-A": "Remove the cardigan from her shoulders. She now wears a fine-gauge navy cashmere V-neck jumper over the "
         "white shirt, the shirt collar out over the neckline, cuffs of the shirt just showing at the wrists; "
         "the jumper is of very good quality: smooth, even, soft drape, no pilling.",
 "KD-B": "Remove the cardigan. She now wears a well-cut single-breasted dark navy wool blazer over the white "
         "shirt, worn normally with arms in the sleeves, unbuttoned; good fabric and tailoring, a slightly "
         "darker navy than the trousers, plain, no brooch.",
 "KD-C": "Replace the cardigan with a well-cut dark navy wool blazer draped over her shoulders, arms NOT in the "
         "sleeves, the empty sleeves hanging at her sides; good fabric and tailoring, plain.",
 "KD-D": "Remove the cardigan completely: just the white shirt and navy trousers. Under her left arm, pressed to "
         "her side, she holds a closed dark brown leather A4 document folder of good quality with a zip, "
         "slightly worn at the corners; nothing written on it.",
}
jobs = [{"label": k, "aspect": "2:3", "refs": ["SRC"],
         "prompt": f"{k} (label for the list only, do not draw it). Edit Image 1. " + v + " " + KEEP}
        for k, v in EDIT.items()]
job = {"outDir": OUT, "resolution": "2K", "aspect": "2:3", "refs": {"SRC": SRC}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "EM_coat_v1.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
