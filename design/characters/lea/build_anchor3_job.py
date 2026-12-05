# Lea Moreau, anchors round 3 (03.12): face P did not take the sadness; the look is copied from LE-T2. 4K, 2 x 24 cr.
# Run: python build_anchor3_job.py -> LE_sheet_anchor3.json
import json
from PIL import Image
from build_anchor2_job import HERE, KEEP, REST, S

Image.open(S + "LE-T2.png").convert("RGB").resize((1792, 2400), Image.LANCZOS).save(S + "LE-T2_2k.png")
LOOK = ("change the LOOK of her eyes clearly. Image 2 is another woman and shows only the expression wanted: a deep hidden sadness, upper "
        "eyelids lowered over the top of the iris and heavier at the outer corners, moist shining eyes, a gaze that goes through the "
        "viewer. Give the woman of Image 1 the same look with her own blue-grey eyes and her own face; take nothing else from Image 2. ")
V = {"LE-P3": "The lips are calm and closed without a smile, their corners level. ",
     "LE-P4": "She tries to hide it with a small polite smile of the lips only; her eyes do not smile. Soft tired shadows under the eyes. "}
jobs = [{"label": k, "aspect": "3:4", "refs": ["P", "LOOK"],
         "prompt": f"{k} (label for the list only, do not draw it). " + KEEP + LOOK + t + REST} for k, t in V.items()]
spec = {"outDir": S[:-1], "resolution": "4K", "aspect": "3:4", "refs": {"P": S + "LE-anchor-P_2k.png", "LOOK": S + "LE-T2_2k.png"},
        "jobs": jobs}
(HERE / "LE_sheet_anchor3.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
