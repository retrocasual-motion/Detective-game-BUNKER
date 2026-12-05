# Kate Walsh, merge round 2 (03.12): KM-A drifted to the KF-A face, KM-B kept dark hair and too many freckles.
# Only the KF-H face as a person reference; from KF-A - a hair swatch without the face.
# KM-C: copper hair combed back; KM-D: copper hair with the KF-H fringe.
# Run: python -I build_merge2_job.py -> KT_merge_v2.json
import json, os

P = "E:/Projects/bunker-media/references/characters/kate/"
KEEP = ("Edit the photograph Image 1. Her face stays exactly the same: bone structure, strong jaw, warm brown eyes, "
        "nose, mouth, thick straight eyebrow shape, age 36, same framing, pose, sweater. Image 2 is only a colour "
        "swatch of hair, there is no person in it. ")
COLOR = ("IMPORTANT, the main change: her hair is now LIGHT COPPER GINGER like the swatch in Image 2 - a light, warm, "
         "orange-gold natural red, clearly a redhead at first glance; no dark brown, no mahogany, no burgundy "
         "anywhere, also in the bun and at the roots. The eyebrows become a matching soft ginger-brown, clearly "
         "lighter than now, same shape. ")
STYLE = {"KM-C": "Hairstyle: combed back softly from the forehead, no fringe, forehead open, a low loose bun at the "
                 "nape, a few short strands at the temples. ",
         "KM-D": "Hairstyle unchanged: the soft side-swept fringe and the low loose bun. "}
SKIN = ("Add light freckles: faint, small, pale ginger, gathered over the nose bridge and the upper cheeks, a few on "
        "the forehead, almost none on the chin and around the mouth; fair skin. Smooth skin between the eyebrows, no "
        "crease. No bluish spots under the eyes. Natural pink lips without lipstick, a barely visible kind smile. ")
NOT = "Real skin with pores, unretouched. Plain neutral light grey background. No earrings, no hairpins, no text."
jobs = [{"label": k, "aspect": "4:5", "refs": ["H", "HAIR"],
         "prompt": f"{k} (label for the list only, do not draw it). " + KEEP + COLOR + s + SKIN + NOT}
        for k, s in STYLE.items()]
job = {"outDir": P + "merge_v1", "resolution": "2K", "aspect": "4:5",
       "refs": {"H": P + "compare_v1/KF-H_port_n.png", "HAIR": P + "merge_v1/hair_swatch_A.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_merge_v2.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
