# Kate, phase 1 anchor (03.12): face KM-B1 (author), hairstyle = middle variant of hair round 3. Its front showed a low
# bun and its back a short ponytail, so two anchors: KT-anchor-1 ponytail (nothing seen from the front), -2 low bun.
# 4K, 3:4, the same framing as the anchors of Emma and Dan. Run: python -I build_anchor_job.py -> KT_sheet_anchor.json
import json, os

M = "E:/Projects/bunker-media/references/characters/kate/"
PROMPT = (
    "Image 1 shows the woman. Create a studio identity reference portrait of the same woman. Keep her facial features "
    "exactly the same as Image 1: face shape, jaw and chin, brown eyes, thick straight red-brown eyebrows, nose, mouth, "
    "ears, the same freckles in the same places and the same density, and the same dark auburn-red hair colour with the "
    "soft side-swept fringe. Age 36, an Irish medic. Framing: front view, the camera exactly at eye level, head upright "
    "and perfectly straight, shoulders square, from the top of the head down to the lower chest; the head is about 38 "
    "percent of the picture height, with clear space above it; centred. Eyes into the lens, a calm neutral kind "
    "expression, mouth closed. ")
HAIR = {
    1: "Hair: gathered at the back into a short ponytail that is completely hidden behind her head and neck - from the "
       "front only the fringe, the smooth sides and a couple of short strands by the ears are visible; both sides of the "
       "neck are free, plain background is visible beside the neck. ",
    2: "Hair: gathered into a low loose bun at the nape, a part of it visible beside the neck on the left side of the "
       "picture, exactly as in Image 1; a couple of short strands by the ears. "}
REST = (
    "The hair at the temples is the same auburn-red, with no black patches. The skin between the eyebrows is smooth and "
    "flat - no vertical crease, no dent, no furrow. Fair skin with pores and an uneven tone, slight tiredness under the "
    "eyes but no bluish or purple spots; natural lips without lipstick; no make-up. Neutral light grey seamless studio "
    "background, soft even frontal light, no dramatic shadows, 85mm lens, sharp focus on the whole face, very high "
    "detail of real skin, unretouched. Clothes: plain fine-knit crew-neck sweater in muted moss green over a white "
    "T-shirt, worn for years, clean, no stains. No earrings, no necklace, no glasses, no pen, no hairpins, no badge, no "
    "text, no logos.")
REF = {1: "TAIL", 2: "BUN"}
jobs = [{"label": f"KT-anchor-{n}", "aspect": "3:4", "refs": [REF[n]],
         "prompt": f"KT-anchor-{n} (label for the list only, do not draw it). " + PROMPT + HAIR[n] + REST} for n in (1, 2)]
job = {"outDir": M + "sheet_v1", "resolution": "4K", "aspect": "3:4",
       "refs": {"TAIL": M + "merge_v1/KM-B1_nobun.png", "BUN": M + "merge_v1/KM-B1.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_sheet_anchor.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
