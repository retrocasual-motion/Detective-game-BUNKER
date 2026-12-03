# Lea Moreau, anchors round 5 (03.12): LE-M1 (T younger) is good - forehead streaks and moles are cleaned on a face fragment (18 cr.);
# LE-M3/M4 did not take anything from P5, so two real blends are shot anew (2 x 4K, 48 cr.).
# Run: python build_anchor5_job.py          -> LE_sheet_anchor5a.json (4K), LE_sheet_anchor5b.json (2K)
#      python build_anchor5_job.py place    -> LE-M7.png (clean M1)
import json, pathlib, sys
import cv2
import numpy as np
from build_anchor4_job import SKIN, EYES, REST, S
from PIL import Image

HERE = pathlib.Path(__file__).parent
# 3:4 -> 1380 x 1840
X0, Y0, X1, Y1 = 1120, 960, 2500, 2800                    # face of LE-M1c, 3:4
SHOT = ("A new photograph: identity reference portrait, she faces the camera squarely, head level, looks into the lens, 85 mm lens, head and "
        "shoulders, the head about 40 percent of the picture height, plain neutral light grey background. ")
WEAR = ("Wavy natural black hair to the shoulders, side parting, a little tousled. Charcoal cotton shirt with a small collar buttoned up; an "
        "old silk scarf, muted faded ochre, tied in a small knot at the side of the neck, on the right side of the picture. ")
V = {"LE-M5": ("A woman of 30 who is the daughter-like mix of the women in Image 1 and Image 2: anyone who knows either of them sees the "
               "likeness. From Image 1: the soft oval face shape, jaw and chin, the cheeks, the smile. From Image 2: the eyes with their "
               "blue-grey colour and shape, the eyebrows, the nose, the fuller lips. "),
     "LE-M6": ("A woman of 30 whose face is exactly half-way between the faces in Image 1 and Image 2, as if the two portraits were morphed "
               "together: every feature - eyes, eyebrows, nose, lips, jaw - is the average of the two; the face shape a little closer to "
               "Image 1; grey-green-blue eyes. ")}


def place():
    im = cv2.imread(S + "LE-M1c.png")
    w, h = X1 - X0, Y1 - Y0
    src = im[Y0:Y1, X0:X1]
    g = lambda a: cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (0, 0), 4)
    new = cv2.resize(cv2.imread(S + "LE-M7_face.png"), (w, h), interpolation=cv2.INTER_LANCZOS4)
    cc, W = cv2.findTransformECC(g(src), g(new), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE, (3, 100, 1e-6), None, 5)
    new = cv2.warpAffine(new, W, (w, h), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(float)
    m = np.zeros((h, w))
    cv2.ellipse(m, (w // 2, h // 2), (w // 2 - 130, h // 2 - 130), 0, 0, 360, 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 50)[..., None]
    low = lambda a: cv2.GaussianBlur(a.astype(float), (0, 0), 120)
    new += low(src) - low(new)
    im[Y0:Y1, X0:X1] = np.clip(src * (1 - m) + new * m, 0, 255).astype(np.uint8)
    cv2.imwrite(S + "LE-M7.png", im)
    print("ecc %.3f" % cc)


if __name__ == "__main__":
    if "place" in sys.argv:
        place()
    else:
        cv2.imwrite(S + "_LE-M1_face.png", cv2.imread(S + "LE-M1c.png")[Y0:Y1, X0:X1])
        Image.open(S + "LE-M1c.png").resize((1792, 2400), Image.LANCZOS).save(S + "LE-M1c_2k.png")
        jobs = [{"label": k, "aspect": "3:4", "refs": ["M", "P"],
                 "prompt": f"{k} (label for the list only, do not draw it). " + t + SHOT + SKIN + EYES + WEAR + REST} for k, t in V.items()]
        json.dump({"outDir": S[:-1], "resolution": "4K", "aspect": "3:4", "refs": {"M": S + "LE-M1c_2k.png", "P": S + "LE-P5_2k.png"},
                   "jobs": jobs}, open(HERE / "LE_sheet_anchor5a.json", "w", encoding="utf-8"), indent=2)
        clean = ("Retouch this close-up portrait by hand, minimally. Keep everything exactly the same: framing, face, features, expression and "
                 "look of the eyes, hair, light, colours, pores and natural texture of the skin, the thin lines under the eyes. Change only: "
                 "remove the whitish vertical streaks in the middle of the forehead above the eyebrows, so that the forehead has the same even "
                 "porous skin as the rest; remove the single dark dots and moles on the forehead, cheeks and chin. No smoothing of the rest.")
        json.dump({"outDir": S[:-1], "resolution": "2K", "aspect": "3:4", "refs": {"F": S + "_LE-M1_face.png"},
                   "jobs": [{"label": "LE-M7_face", "aspect": "3:4", "refs": ["F"], "prompt": clean}]},
                  open(HERE / "LE_sheet_anchor5b.json", "w", encoding="utf-8"), indent=2)
