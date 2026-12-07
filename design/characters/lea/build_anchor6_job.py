# Lea Moreau, anchors round 6 (03.12): the author chose LE-X2, but the blend lost quality. X2 is now only the likeness; the portrait is
# shot anew. A second reference is a bare patch of real skin (cheek and nose of LEA-T, no eyes) - texture only. 4K, 4 x 24 cr.
# Run: python build_anchor6_job.py -> LE_sheet_anchor6.json
import json, pathlib
from PIL import Image

HERE = pathlib.Path(__file__).parent
C = "E:/Projects/bunker-media/references/characters/lea/"
S = C + "sheet_v1/"
x = Image.open(S + "LE-X2.png").convert("RGB")
x.resize((1792, 2400), Image.LANCZOS).save(S + "LE-X2_2k.png")
x.crop((950, 760, 2700, 3093)).resize((1500, 2000), Image.LANCZOS).save(S + "LE-X2_face.png")
Image.open(C + "probes_v3/LEA-T.png").convert("RGB").crop((1330, 2060, 2330, 2560)).save(S + "_skin_ref.png")
WHO = ("A brand-new photograph of the woman shown in {}. It is the same person: the same face shape, jaw and chin, blue-grey eyes and their "
       "shape and spacing, the same eyebrows, nose, lips and half-profile of the hairline; anyone who knows her recognises her at once. The "
       "reference is a soft, low-quality picture: take only the likeness from it, NOT its softness, smoothness, painted hair or colours. ")
SHOT = ("Medium-format studio portrait, 100 megapixels, 110 mm lens at f/8, tack sharp from the tip of the nose to the ears, natural colour, "
        "head and shoulders, she faces the camera squarely at eye level, head level, centred, the head about 40 percent of the picture "
        "height, neutral light grey seamless backdrop, large soft frontal light with a gentle natural modelling of the face. ")
EYES = ("EYES: she is 31, a widow who tells nobody about it. Her face is composed and kind, the lips closed and almost smiling out of "
        "politeness, but deep in the eyes there is grief: a slight moist shine along the lower lid, upper lids a little heavy at the outer "
        "corners, a still, distant look into the lens. Crisp irises with visible fibres, one soft window reflection in each eye, single real "
        "eyelashes. No tears, no frown, brow relaxed, the skin between the eyebrows smooth. ")
SKIN = ("SKIN: completely real and unretouched, no make-up: clearly visible pores on the nose, cheeks, chin and forehead, fine peach fuzz on the "
        "cheeks and jaw, thin natural lines under the eyes and at their outer corners, faint expression lines, subtle redness around the "
        "nostrils and on the cheeks, small veins barely seen at the eyelids, uneven tone, a few tiny pale freckles, dry texture of the lips. "
        "Natural slight shine on the nose and forehead. Not smooth, not waxy, not painted, not HDR; but she is young, no deep wrinkles. ")
HAIR = ("HAIR: natural black hair to the shoulders, loose waves, side parting, thousands of separate strands, flyaways, baby hair at the "
        "hairline. ")
WEAR = ("She wears a charcoal grey (not purple) washed cotton shirt with a small collar buttoned up, visible weave; an old soft silk scarf, "
        "muted faded ochre with a thin brown border, close around the neck, tied in a small knot at the side, on the right side of the "
        "picture. No earrings, no necklace, no text, no logos.")
TEX = ("The last image is only a sample of real skin texture: give her skin the same level of detail, pores and fine lines; take nothing else "
       "from it. ")
V = {"LE-R1": (["X"], WHO.format("Image 1")), "LE-R2": (["F", "X"], WHO.format("Image 1 (close) and Image 2")),
     "LE-R3": (["X", "SKIN"], WHO.format("Image 1") + TEX), "LE-R4": (["F", "X", "SKIN"], WHO.format("Image 1 (close) and Image 2") + TEX)}
jobs = [{"label": k, "aspect": "3:4", "refs": r, "prompt": f"{k} (label for the list only, do not draw it). " + t + SHOT + EYES + SKIN + HAIR + WEAR}
        for k, (r, t) in V.items()]
spec = {"outDir": S[:-1], "resolution": "4K", "aspect": "3:4",
        "refs": {"X": S + "LE-X2_2k.png", "F": S + "LE-X2_face.png", "SKIN": S + "_skin_ref.png"}, "jobs": jobs}
(HERE / "LE_sheet_anchor6.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
