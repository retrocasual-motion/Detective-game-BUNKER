# Lea Moreau, anchors round 7 (03.12): with LE-X2 as a normal reference the generator copies its softness and pink colour (LE-R1..R4).
# Here X2 goes in small and black-and-white - only the likeness is left; the first LEA-P / LEA-T give the photographic quality. 4K, 4 x 24.
# Run: python build_anchor7_job.py -> LE_sheet_anchor7.json
import json, pathlib
from PIL import Image
from build_anchor6_job import C, EYES, HAIR, S, SKIN

HERE = pathlib.Path(__file__).parent
x = Image.open(S + "LE-X2.png").convert("L")
x.crop((800, 560, 2850, 3293)).resize((600, 800), Image.LANCZOS).save(S + "_X2_bw.png")
LIKE = ("Image 1 is a small old black-and-white print of a woman. Take a NEW colour photograph of exactly this woman today: the same face shape, "
        "jaw and chin, the same eyes, their shape and spacing, eyebrows, nose, lips and hairline; anyone who knows her recognises her at once. "
        "Her eyes are blue-grey. ")
QUAL = ("Image 2 shows ANOTHER woman: take from it only the photographic quality - the natural skin colour, the real skin detail, the crisp "
        "eyes and the fine hair - not her face. ")
SHOT = ("A natural colour photograph on a medium-format camera, 110 mm lens, tack sharp on the eyes and skin, head and shoulders, she faces "
        "the camera squarely at eye level, head level, centred, the head about 40 percent of the picture height, plain neutral light grey "
        "backdrop, large soft window light from the front. Neutral white balance, healthy natural skin colour, not pink. ")
WEAR = ("She wears a charcoal grey washed cotton shirt with a small collar buttoned up and an old soft silk scarf, muted faded ochre with a thin "
        "brown border, close around the neck, tied in a small knot at the side, on the right side of the picture, short ends. No earrings, no "
        "necklace, no text, no logos.")
V = {"LE-Q1": ["BW"], "LE-Q2": ["BW", "P"], "LE-Q3": ["BW", "T"], "LE-Q4": ["BW", "P"]}
jobs = [{"label": k, "aspect": "3:4", "refs": r, "prompt": f"{k} (label for the list only, do not draw it). " + LIKE +
         (QUAL if len(r) > 1 else "") + SHOT + EYES + SKIN + HAIR + WEAR} for k, r in V.items()]
spec = {"outDir": S[:-1], "resolution": "4K", "aspect": "3:4",
        "refs": {"BW": S + "_X2_bw.png", "P": C + "probes_v3/LEA-P_2k.png", "T": C + "probes_v3/LEA-T_2k.png"}, "jobs": jobs}
(HERE / "LE_sheet_anchor7.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
