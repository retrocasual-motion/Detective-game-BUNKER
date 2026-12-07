# Kate Walsh, hairstyles round 3 (03.12): author likes HR-G among the buns, but also wants medic hairstyles that are
# not buns. Same diptych (front + three-quarter back) as round 2.
# Run from this folder: python build_hair3_job.py -> KT_hair_v3.json
import json, os
import build_hair2_job as base

MEDIC = ("She is a working medic: the hair is quick to do, stays out of her face when she bends over a patient, the short "
         "side-swept fringe lies to the side; a few tiny natural flyaways. There is NO BUN anywhere, not in the left "
         "half and not in the right half. The hairstyle is the same in both halves: ")
STYLE = {
    "HR-H": "a blunt chin-length bob, the ends just touching the jaw line, tucked behind both ears, the neck completely "
            "free; thick, slightly wavy, plainly cut, not styled. ",
    "HR-I": "shoulder-length hair gathered into a short stubby ponytail at the back of the head at ear level, tied with "
            "a plain dark hair tie; the tail is only about 10 cm long, hangs straight down behind and does not reach "
            "the collar; from the front no tail is visible. ",
    "HR-J": "one firm French braid woven close to the head from the crown straight down the middle of the back of the "
            "head, ending in a short tied tail just below the nape that stays behind her back; from the front the hair "
            "is simply smooth to the sides with no tail visible. ",
}
jobs = [{"label": k, "aspect": "3:2", "refs": ["K"],
         "prompt": f"{k} (label for the list only, do not draw it). " + base.KEEP + MEDIC + s + base.NOT}
        for k, s in STYLE.items()]
job = {"outDir": base.P + "hair_v3", "resolution": "2K", "aspect": "3:2",
       "refs": {"K": base.P + "merge_v1/KM-B1.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_hair_v3.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
