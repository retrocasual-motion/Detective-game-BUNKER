# Roll 01 interview frame, round 6 (author 02.12): edit of AD_CH-B_1 (carpet, outlets low and horizontal)
# -> the guest chair from the author's reference (four separate legs, no armrests, no sled loops),
# fewer outlets (OL-A: one on the left; OL-B: one near each side edge), remove the brown stain by the shoes.
# Run: python -I build_interview6_job.py  ->  AD_interview_v6.json
import json, os

BASE = "E:/Projects/bunker-media/references/characters/adam/interview_v5/AD_CH-B_1.png"
ANCHOR = "E:/Projects/bunker-media/references/characters/adam/sheet_v1/AD_anchor_v3.png"
OUT = "E:/Projects/bunker-media/references/characters/adam/interview_v6"

KEEP = ("Edit Image 1. Keep the man exactly the same: face and facial features, glasses, hair, expression, "
        "gaze into the lens, his seated pose, hands on his thighs, shirt, trousers, shoes; Image 2 is his "
        "face reference, the face stays identical, lean, not wider or younger. Keep the camera, the wide "
        "centred framing, the grey wall, the grey rubber skirting board, the grey carpet tiles and the "
        "soft light exactly the same. ")
CHAIR = ("Replace the chair completely. The old chair has side loops and armrests: remove them entirely. "
         "The new chair is a plain American office guest stacking chair: a small padded seat and a small "
         "padded rectangular backrest, both upholstered in dark grey fabric; a thin black tubular steel "
         "frame with four separate straight legs ending in small black plastic glides, two front legs and "
         "two back legs, no crossbar loops, no sled base; the two back legs continue straight up as two "
         "thin black tubes that hold the backrest; absolutely no armrests. From the front you see the "
         "front edge of the grey seat under his thighs, the two front legs going straight down beside his "
         "calves, the back legs further behind, and the top corners of the grey backrest peeking out "
         "beside his waist, narrower than his shoulders. Open space between his arms and the chair sides. ")
CLEAN = "Remove the brown stain on the carpet near his shoes: the carpet there is clean grey like the rest. "
OUTLETS = {
    "OL-A": ("Outlets: keep only one plain white duplex power outlet, mounted horizontally just above the "
             "skirting board on the left part of the wall, near the left edge of the frame; remove all "
             "other outlets and cover plates. "),
    "OL-B": ("Outlets: keep exactly two plain white duplex power outlets, mounted horizontally just above "
             "the skirting board, one near the left edge of the frame and one near the right edge; remove "
             "all other outlets and cover plates, nothing near the man. "),
}
NOT = "No text, no logos, no other props, no date stamp, no other people. No rings, no watch."

jobs = []
for label, ol in OUTLETS.items():
    for n in (1, 2):
        name = f"AD_{label}_{n}"
        jobs.append({"label": name, "aspect": "16:9", "refs": ["BASE", "ANCHOR"],
                     "prompt": f"{name} (label for the list only, do not draw it). " + KEEP + CHAIR + CLEAN
                               + ol + NOT})

job = {"outDir": OUT, "resolution": "4K", "aspect": "16:9",
       "refs": {"BASE": BASE, "ANCHOR": ANCHOR}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AD_interview_v6.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(job, f, ensure_ascii=False, indent=2)
print(path, len(jobs))
