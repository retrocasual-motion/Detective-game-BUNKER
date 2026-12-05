# Kate Walsh, hairstyles (03.12): author chose KM-B1; from behind Emma and Kate both have a low bun - make them differ.
# HR-A = KM-B1 as is (low loose bun); HR-B high messy bun; HR-C ponytail; HR-D loose braid over the shoulder.
# Run: python -I build_hair_job.py -> KT_hair_v1.json
import json, os

P = "E:/Projects/bunker-media/references/characters/kate/"
KEEP = ("Edit the photograph Image 1. Change ONLY how the hair is gathered. Keep everything else exactly: her face, "
        "eyes, eyebrows, every freckle, expression, skin, the red-auburn hair colour, the soft side-swept fringe, "
        "framing, head position, sweater, light, background. ")
STYLE = {
    "HR-B": "The low bun at the nape is gone. Instead the hair is twisted up quickly into a messy, loose bun high on "
            "the BACK of the head, held by a plain dark hair tie; its upper part is visible behind the top of her "
            "head, uneven, with ends sticking out; short strands fall by the ears and on the neck. Done in ten "
            "seconds without a mirror. ",
    "HR-C": "The low bun at the nape is gone. Instead a simple medium-high ponytail tied with a plain dark hair tie; "
            "its slightly wavy end falls forward over her right shoulder onto the sweater; short strands by the ears. ",
    "HR-D": "The low bun at the nape is gone. Instead one loose, slightly untidy braid that comes over her right "
            "shoulder and lies on the front of the sweater, ending just below the collarbone, tied with a plain "
            "dark hair tie; short strands by the ears. ",
}
NOT = ("The hair at both temples and near the ears is the same red-auburn, no black patches. No pen, no hairpins, no "
       "clips, no earrings, no text.")
jobs = [{"label": k, "aspect": "4:5", "refs": ["K"],
         "prompt": f"{k} (label for the list only, do not draw it). " + KEEP + s + NOT} for k, s in STYLE.items()]
job = {"outDir": P + "hair_v1", "resolution": "2K", "aspect": "4:5", "refs": {"K": P + "merge_v1/KM-B1.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_hair_v1.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
