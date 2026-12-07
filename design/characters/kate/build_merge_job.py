# Kate Walsh, merge round (03.12): author - face of KF-H with the hair and freckles of KF-A.
# KM-A: hair fully from KF-A (combed back, no fringe); KM-B: KF-A colour, KF-H fringe. Edits of the KF-H portrait.
# Run: python -I build_merge_job.py -> KT_merge_v1.json
import json, os

P = "E:/Projects/bunker-media/references/characters/kate/"
KEEP = ("Edit Image 1. Keep this woman's face exactly: the same face shape and jaw, the same warm brown eyes, the same "
        "nose, the same mouth, the same eyebrow shape and thickness, age 36; same framing, pose, sweater and light. "
        "She must be recognisably the woman of Image 1, not the woman of Image 2. ")
FRECKLES = ("Change the skin: give her the natural freckles and the fair Irish skin tone of Image 2 - soft light-brown "
            "freckles of different sizes over the nose, cheeks and forehead, a few on the neck, irregular and "
            "natural, not painted dots. ")
BROWS = "The eyebrows become red-brown to match the hair, a little softer, not black and not drawn on. "
HAIR = {"KM-A": "Change the hair: take the hair of Image 2 - the same light natural copper red, combed back softly "
                "from the forehead with no fringe, a low loose bun at the nape, a few short strands at the temples. ",
        "KM-B": "Change the hair colour to the light natural copper red of Image 2; keep the hairstyle of Image 1 with "
                "its soft side-swept fringe and the low loose bun. "}
NOT = ("The skin between the eyebrows and the forehead above is smooth - no vertical crease, no dent. No bluish spots "
       "under the eyes, only ordinary slight tiredness. Real skin with pores, unretouched. Plain neutral light grey "
       "background. No earrings, no hairpins, no pen, no text.")
jobs = [{"label": k, "aspect": "4:5", "refs": ["H", "A"],
         "prompt": f"{k} (label for the list only, do not draw it). " + KEEP + h + FRECKLES + BROWS + NOT}
        for k, h in HAIR.items()]
job = {"outDir": P + "merge_v1", "resolution": "2K", "aspect": "4:5",
       "refs": {"H": P + "compare_v1/KF-H_port_n.png", "A": P + "compare_v1/KF-A_port_n.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_merge_v1.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
