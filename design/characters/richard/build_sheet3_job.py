# Richard's turned heads photographed anew from small cleaned cut-outs (the way that gave the clean skin of the anchor). 2K, 3 x 18 cr.
import json, pathlib, re, cv2, numpy as np
H = pathlib.Path(__file__).parent; C = "E:/Projects/bunker-media/references/characters/richard/sheet_v1/"
src = (H / "build_anchor5_job.py").read_text(encoding="utf-8"); P = eval(re.search(r"^P = (\(.*?\"\))$", src, re.S | re.M).group(1))
P = P.replace("Image 1 shows the man. It is a small low-quality snapshot: use it only for the likeness, the age and the gaze, not for the light or framing.", "Image 1 shows the man from the needed side. It is a small low-quality snapshot: take from it the likeness, the age and the exact angle of the head. {v}")
P = P.replace("He is 56 years old", "He is 55 years old").replace("The gaze: calm, sober, steady, straight into the lens, eyes normally open", "The gaze: calm, sober, steady, along the direction of the face, eyes normally open").replace("front view, head straight, ", "").replace("The skin between the eyebrows is flat and smooth. ", "The skin between the eyebrows is flat and smooth. The skin of the cheek, the jaw and the neck is one calm clean surface with a single soft change from light to shadow. ")
assert "{v}" in P and "along the direction" in P and "front view" not in P
V = {"head_34L": ("head_34L_v2", "Three-quarter view, the face turned toward the LEFT edge of the frame by 45 degrees."), "head_34R": ("head_34R_v2", "Three-quarter view, the face turned toward the RIGHT edge of the frame by 45 degrees."),
     "head_profL": ("head_profL_v3", "Strict side view like on a coin, the nose points to the LEFT edge of the frame, only the near eye and the near eyebrow exist.")}
jobs, refs = [], {}
CALM = {"head_34L": ((330, 440, 45, 45), (275, 350, 45, 80)), "head_34R": ((180, 450, 50, 45), (195, 345, 40, 70)), "head_profL": ((215, 350, 45, 100), (225, 480, 45, 45), (160, 420, 45, 40))}   # cheek, jaw, neck: only the light stays
for k, (f, v) in V.items():
    a = cv2.imread(C + f"RH_{f}.png"); a = cv2.resize(a[100:1900, 150:1700], (496, 576), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(a.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); w = cv2.GaussianBlur(lab, (0, 0), 3)
    m = ((w[..., 1] > 6) & (w[..., 2] > 7) & (w[..., 0] > 25)).astype(np.float32); m = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5))), (0, 0), 2)[..., None]
    b = a.astype(np.float32)
    for _ in range(2): b = cv2.bilateralFilter(b, 0, 13, 4)
    z = np.zeros(b.shape[:2], np.float32)
    for x, y, rx, ry in CALM[k]: cv2.ellipse(z, (x, y), (rx, ry), 0, 0, 360, 1, -1)
    q = cv2.GaussianBlur(b * m, (0, 0), 9) / (cv2.GaussianBlur(m, (0, 0), 9)[..., None] + 1e-3); b += (q - b) * cv2.GaussianBlur(z, (0, 0), 8)[..., None] * .85
    cv2.imwrite(C + f"face_{k}.png", np.clip(b * m + a * (1 - m), 0, 255).astype(np.uint8)); refs[k] = C + f"face_{k}.png"
    l = f"RH_{k}_v5"; jobs.append({"label": l, "refs": [k], "prompt": P.format(l=l, v=v, e="soft medium-format film look, Kodak Portra 160, very fine grain, low contrast, neutral white balance.")})
(H / "RH_sheet_v3.json").write_text(json.dumps({"outDir": C[:-1], "resolution": "2K", "aspect": "3:4", "refs": refs, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
cv2.imwrite(".preview/rost/f.png", np.hstack([cv2.imread(r) for r in refs.values()]))
