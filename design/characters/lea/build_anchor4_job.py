# Lea Moreau, anchors round 4 (03.12): the author likes LE-P5 and LE-T1 - join the faces, shape closer to T; T1 a little younger, skin
# between the two (P5 too smooth, T1 too many lines). 4K, 4 x 24 cr.  Run: python build_anchor4_job.py -> LE_sheet_anchor4.json
import json, pathlib
from PIL import Image

HERE = pathlib.Path(__file__).parent
S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/"
for n in ("LE-T1", "LE-P5"):
    Image.open(S + n + ".png").convert("RGB").resize((1792, 2400), Image.LANCZOS).save(S + n + "_2k.png")
YOUNG = ("Edit this portrait. The same woman with exactly the same facial features, eye colour, black wavy hair, clothes, scarf, pose and "
         "framing as Image 1, only a few years YOUNGER: she is 30 and looks it. The lines beside the mouth and on the cheeks and the "
         "streaks on the forehead are gone, the cheeks are a little fuller and fresher. ")
BLEND = ("Make ONE woman out of two, who could be sisters. Image 1 gives the main part: the face shape, jaw, cheekbones, nose, the black "
         "wavy hair with the side parting, the clothes, the scarf, the pose. Image 2 gives the rest: ")
B = {"LE-M1": (["T"], YOUNG), "LE-M2": (["T"], YOUNG + "The expression is a touch softer. "),
     "LE-M3": (["T", "P"], BLEND + "the fresh even skin, the clear open eyes with their blue-grey colour, the calm lips. She is 30. "),
     "LE-M4": (["T", "P"], BLEND + "a little of the finer, clearer proportions of the lower face, the fullness of the lips and the freshness "
               "of the skin; the eyes are grey-green, between the two. She is 30. ")}
SKIN = ("SKIN, the middle between smooth and lined: real unretouched skin of a 30-year-old without make-up - fine visible pores, slightly "
        "uneven tone, a few barely visible freckles, the very first thin lines under the eyes and at their outer corners, a faint "
        "redness near the nostrils. Not airbrushed, not waxy; but no deep lines, no scars, no streaks on the forehead, no moles, no "
        "dark spots, no grey shadow on the jaw. The skin between the eyebrows is smooth and flat. ")
EYES = ("EYES: an old sadness hidden deep in the eyes: the face is composed, the lips keep a faint polite smile that does not reach the eyes; "
        "a soft moist shine, the upper lids a little heavier at the outer corners, a quiet distant gaze into the lens. No tears. ")
REST = ("Natural black hair, not blue. Face turned squarely to the camera, soft even frontal light on both sides of the face, plain light "
        "grey background, sharp focus. No earrings, no necklace, no text, no logos.")
jobs = [{"label": k, "aspect": "3:4", "refs": r, "prompt": f"{k} (label for the list only, do not draw it). " + t + SKIN + EYES + REST}
        for k, (r, t) in B.items()]
spec = {"outDir": S[:-1], "resolution": "4K", "aspect": "3:4", "refs": {"T": S + "LE-T1_2k.png", "P": S + "LE-P5_2k.png"}, "jobs": jobs}
(HERE / "LE_sheet_anchor4.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
