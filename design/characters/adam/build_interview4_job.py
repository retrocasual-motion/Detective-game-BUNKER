# Roll 01 interview frame, round 4 (author 02.12): edit of AD_OW-B_2 -> warmer light like AD_OW-B_1,
# taller skirting board, one plain wall outlet, very faint office scuffs. Variants SK-A (painted wood
# skirting) and SK-B (dark grey rubber cove base, typical US office 2009).
# Run: python -I build_interview4_job.py  ->  AD_interview_v4.json
import json, os

V3 = "E:/Projects/bunker-media/references/characters/adam/interview_v3/"
ANCHOR = "E:/Projects/bunker-media/references/characters/adam/sheet_v1/AD_anchor_v3.png"
OUT = "E:/Projects/bunker-media/references/characters/adam/interview_v4"

KEEP = ("Edit Image 1. Keep the man exactly the same: face and facial features, glasses, hair, expression, "
        "gaze into the lens, pose, hands, shirt, trousers, the black office chair, the framing and the "
        "cool mid-light grey colour of the smooth painted office wall. Image 3 is his face reference: the "
        "face must stay identical, lean, not wider or younger. ")
LIGHT = ("Make the light a little warmer, like the light on the man in Image 2: a soft slightly warm key "
         "light on his face and shirt, natural warm skin, while the wall stays grey; still soft, even and "
         "clear, the face well lit, no deep shadows, no vignette, no shadow of him on the wall. ")
WALL = ("Make the wall look like a real ordinary office wall: add one plain white duplex power outlet with "
        "a plain white cover plate low on the wall, about 30 cm above the floor, to the right side of the "
        "frame, well away from the man; add very faint, barely visible everyday scuffs on the paint low "
        "near the skirting board, a couple of soft grey marks where chairs touched the wall, subtle, not "
        "dirty. ")
SKIRT = {
    "SK-A": "Make the skirting board along the bottom of the wall taller, about 12 cm, a plain painted "
            "wooden skirting board in an off-white grey slightly lighter than the wall, simple flat profile. ",
    "SK-B": "Make the skirting board along the bottom of the wall taller, about 10 cm, a plain dark grey "
            "rubber cove base like in American offices, matte, simple. ",
}
NOT = "No text, no logos, no sign, no plaque, no pictures, no other props, no date stamp, no other people."

jobs = []
for label, sk in SKIRT.items():
    for n in (1, 2):
        name = f"AD_{label}_{n}"
        jobs.append({"label": name, "aspect": "16:9", "refs": ["BASE", "WARM", "ANCHOR"],
                     "prompt": f"{name} (label for the list only, do not draw it). " + KEEP + LIGHT + WALL
                               + sk + NOT})

job = {"outDir": OUT, "resolution": "2K", "aspect": "16:9",
       "refs": {"BASE": V3 + "AD_OW-B_2.png", "WARM": V3 + "AD_OW-B_1.png", "ANCHOR": ANCHOR},
       "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AD_interview_v4.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(job, f, ensure_ascii=False, indent=2)
print(path, len(jobs))
