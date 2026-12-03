# Lea, expr_speak_v2 has the right face but blocky teeth: only the mouth fragment is edited and put back.
# Run: python fix_speak.py job -> LE_speak_crop.json (1 x 18 cr.);  python fix_speak.py paste -> LE_expr_speak_v2c.png
import json, pathlib, sys
import cv2
import numpy as np

HERE = pathlib.Path(__file__).parent
S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/"
X, Y, W, H = 560, 1010, 600, 600            # fragment: nose to chin
im = cv2.imread(S + "LE_expr_speak_v2.png")
if sys.argv[1] == "job":
    cv2.imwrite(S + "_speak_crop.png", cv2.resize(im[Y:Y + H, X:X + W], (1600, 1600), interpolation=cv2.INTER_CUBIC))
    p = ("LE_speak_crop (label for the list only, do not draw it). Edit Image 1, a close-up of a speaking woman's mouth. Change ONLY what is "
         "inside the open mouth: clean natural upper front teeth of normal shape and size, even, off-white, close together, their lower edges "
         "seen below the upper lip; below them the soft dark of the mouth and a hint of the tongue; no lower teeth. Keep the lips, skin, nose, "
         "chin, light, colour, framing and sharpness exactly as they are. Image 2 shows the same woman's teeth.")
    spec = {"outDir": S[:-1], "resolution": "2K", "aspect": "1:1", "refs": {"CROP": S + "_speak_crop.png", "LAUGH": S + "LE_expr_laugh_v1.png"},
            "jobs": [{"label": "LE_speak_crop", "aspect": "1:1", "refs": ["CROP", "LAUGH"], "prompt": p}]}
    (HERE / "LE_speak_crop.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
else:
    new = cv2.resize(cv2.imread(S + "LE_speak_crop.png"), (W, H), interpolation=cv2.INTER_AREA)
    old = im[Y:Y + H, X:X + W]
    g = lambda a: cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (0, 0), 2).astype(np.float32)
    M = np.eye(2, 3, dtype=np.float32)
    cc, M = cv2.findTransformECC(g(old), g(new), M, cv2.MOTION_AFFINE, (3, 300, 1e-6), None, 5)
    new = cv2.warpAffine(new, M, (W, H), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros((H, W), np.float32)
    cx, cy, rx, ry = map(int, sys.argv[2].split(","))
    cv2.ellipse(m, (cx, cy), (rx, ry), 0, 0, 360, 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 9)[..., None]
    ring = (m[..., 0] > .05) & (m[..., 0] < .6)
    new = new + (old[ring].mean(0) - new[ring].mean(0)) if ring.any() else new
    im[Y:Y + H, X:X + W] = np.clip(old * (1 - m) + new * m, 0, 255)
    cv2.imwrite(S + "LE_expr_speak_v2c.png", im)
    print("ecc", round(cc, 4))
