# Kate Walsh, hairstyles round 2 (03.12): author - she is a medical worker, only the bun was liked.
# All hair secured and off the collar, fringe out of the eyes, nothing but a hair tie; must differ from Emma's smooth
# low bun. Each picture is a diptych: front + three-quarter back (Emma and Kate are similar mainly from behind).
# Run: python -I build_hair2_job.py -> KT_hair_v2.json
import json, os

P = "E:/Projects/bunker-media/references/characters/kate/"
KEEP = ("Two photographs of the same woman side by side, equal halves, the same plain light grey background, soft even "
        "light, the same head size in both. She is the woman of Image 1: keep her face, eyes, eyebrows, all freckles, "
        "red-auburn hair colour and the moss green sweater exactly. LEFT: head and shoulders strictly frontal, sitting "
        "upright, looking into the lens, as in Image 1. RIGHT: the same woman turned away, seen from behind at a "
        "three-quarter angle, so the hairstyle at the back of the head is clearly visible. ")
MEDIC = ("She is a working medic: the hair is done quickly but securely, all of it gathered up, nothing touches the "
         "collar, the short side-swept fringe lies to the side and does not fall into her eyes; only a few tiny "
         "natural flyaways. New hairstyle in both halves: ")
STYLE = {
    "HR-E": "a compact twisted bun high on the BACK of the head, above the level of the ears (not on top of the head, "
            "not at the nape), held by a plain dark hair tie; from the front only its upper edge shows behind the "
            "crown. Slightly uneven, made without a mirror. ",
    "HR-F": "one braid coiled into a flat firm bun in the middle of the back of the head, at the level of the ears, the "
            "braided texture clearly visible, held by a plain dark hair tie; from the front the bun is not visible. ",
    "HR-G": "a ponytail at the level of the top of the ears, pulled only halfway through a plain dark hair tie, so it "
            "makes a short folded loop with the blunt ends sticking out a little; practical, everyday, a bit careless. ",
}
NOT = "No pen, no hairpins, no clips, no headband, no earrings, no badge, no text, no letters, no border."
jobs = [{"label": k, "aspect": "3:2", "refs": ["K"],
         "prompt": f"{k} (label for the list only, do not draw it). " + KEEP + MEDIC + s + NOT} for k, s in STYLE.items()]
job = {"outDir": P + "hair_v2", "resolution": "2K", "aspect": "3:2", "refs": {"K": P + "merge_v1/KM-B1.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_hair_v2.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
