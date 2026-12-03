# Lea, face P (LE-P2, black hair): only the look is changed, on a face fragment; the fragment goes back by place_eyes() - 2 x 2K, 36 cr.
# Run: python build_eyes_job.py            -> LE_eyes_v1.json
#      python build_eyes_job.py place      -> LE-P5.png, LE-P6.png
import json, pathlib, sys
import cv2
import numpy as np

HERE = pathlib.Path(__file__).parent
S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/"
X0, Y0, X1, Y1 = 1160, 1260, 2360, 2860
BASE = ("Edit this close-up portrait. Keep the same woman and everything else exactly: framing, face shape, skin with its pores, hair, "
        "eyebrows, nose, eye colour, light, colours. Change only the feeling in her eyes: ")
V = {"LE-P5": "she hides a deep old grief. The eyes are open and look into the lens, softly moist and shining along the lower lid, the upper "
              "lids heavier toward the outer corners, the lower lids relaxed, faint tired shadows under the eyes; the gaze is far "
              "away. The lips stay calm with no smile. ",
     "LE-P6": "she has been grieving for a year and nobody here knows. The eyes look into the lens but do not take part in the polite "
              "expression of the face: wet shine in the eyes, slightly reddened rims, the outer ends of the upper lids and of the eyebrows "
              "sink a little, as in a quietly sad person. She is awake and attentive, not sleepy. The lips almost keep their "
              "polite shape. "}
REST = "No tears, no frown, no crease between the eyebrows, no make-up, no text."


def place():
    im = cv2.imread(S + "LE-P2.png")
    w, h = X1 - X0, Y1 - Y0
    src = im[Y0:Y1, X0:X1]
    g = lambda a: cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (0, 0), 4)
    for k in V:
        new = cv2.resize(cv2.imread(S + k + "_face.png"), (w, h), interpolation=cv2.INTER_LANCZOS4)
        cc, W = cv2.findTransformECC(g(src), g(new), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE, (3, 100, 1e-6), None, 5)
        new = cv2.warpAffine(new, W, (w, h), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(float)
        m = np.zeros((h, w))
        cv2.ellipse(m, (w // 2 - 2, 780), (450, 620), 0, 0, 360, 1, -1)
        m = cv2.GaussianBlur(m, (0, 0), 60)[..., None]
        low = lambda a: cv2.GaussianBlur(a.astype(float), (0, 0), 90)             # keep the colour of the portrait
        new += low(src) - low(new)
        out = im.copy()
        out[Y0:Y1, X0:X1] = np.clip(src * (1 - m) + new * m, 0, 255).astype(np.uint8)
        cv2.imwrite(S + k + ".png", out)
        print(k, "ecc %.3f" % cc)


if __name__ == "__main__":
    if "place" in sys.argv:
        place()
    else:
        cv2.imwrite(S + "_LE-P2_face.png", cv2.imread(S + "LE-P2.png")[Y0:Y1, X0:X1])
        jobs = [{"label": k + "_face", "aspect": "3:4", "refs": ["F"], "prompt": BASE + t + REST} for k, t in V.items()]
        spec = {"outDir": S[:-1], "resolution": "2K", "aspect": "3:4", "refs": {"F": S + "_LE-P2_face.png"}, "jobs": jobs}
        (HERE / "LE_eyes_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
