# Mika, the author's two favourites L6 (types_v10/MY-3z) and B1 (MY-7s) x hairstyles (04.12). 2K, 8 x 18 cr.
# The third reference photo (a real actress) gives only the hairstyle, in words. Run: python build_l6b1_job.py -> MK_l6b1.json
import json, pathlib
import cv2
import numpy as np

HERE = pathlib.Path(__file__).parent
R = pathlib.Path("E:/Projects/bunker-media/references/characters/mika")
D = R / "sheet_v2"
D.mkdir(exist_ok=True)
# dots on the cheeks and nose are model noise: remove them from the sources (boxes are shares of a 1000 px wide frame)
for n, f, boxes in (("L6", "MY-3z", [(635, 455, 675, 485)]), ("B1", "MY-7s", [(315, 520, 480, 640), (480, 510, 590, 570), (590, 520, 700, 640), (330, 890, 380, 930)])):
    im = cv2.imread(str(R / "types_v10" / (f + ".png")))
    s = im.shape[1] / 1000
    L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)[..., 0]
    k = int(15 * s) | 1
    hat = cv2.morphologyEx(L, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))).astype(int) - L
    m = np.zeros(L.shape, np.uint8)
    for x0, y0, x1, y1 in boxes:
        q = tuple(slice(int(a * s), int(b * s)) for a, b in ((y0, y1), (x0, x1)))
        m[q] = (hat[q] > 9) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    cv2.imwrite(str(D / f"_{n}.png"), cv2.inpaint(im, m, 4, cv2.INPAINT_TELEA))
OWN = {"L6": "the same long straight black hair as in Image 1, off-centre parting, no bangs, loose over the shoulders",
       "B1": "the same blunt black bob with thin see-through bangs as in Image 1"}
NEW = ("long softly layered hair falling below the shoulders, very dark brown, almost black; airy see-through bangs reaching the eyelashes, longer strands framing the cheeks, "
       "slightly tousled flicked-out ends")
front, turn = "She faces the camera, eyes into the lens.", "Her head and shoulders are turned about 30 degrees, eyes back to the camera."
P = ("Image 1 shows a woman. Take a NEW photograph of exactly this woman: the same person, the same face shape, eyes, eyebrows, nose and lips; she is an adult of 29. "
     "Hair: {hair}. {pose} Expression: calm poker face, lips closed, a barely noticeable sly glint in the eyes: an undercover reporter who has already understood everything. "
     "Loose plain black hooded sweatshirt, hood on the back, white T-shirt. Plain neutral mid-grey background, soft daylight from the front left, neutral white balance. "
     "Head and shoulders, 85 mm lens at eye level, the head about 45 percent of the picture height. No glasses. "
     "Real unretouched photograph, RAW file: living skin with visible pores, slightly uneven tone, faint lines under the eyes, natural unpainted lips, stray hairs, fine grain; "
     "not smoothed, not plastic, not 3D. No make-up, no freckles, no moles, no jewellery. Smooth between the eyebrows. No text, no logos.")
jobs = []
for f, o in (("L6", "B1"), ("B1", "L6")):
    swap = "a blunt straight black bob just above the shoulders with thin see-through bangs" if f == "L6" else "long straight black hair, off-centre parting, no bangs, loose over the shoulders"
    for i, (h, p) in enumerate(((OWN[f], front), (NEW, front), (NEW, turn), (swap, front)), 1):
        jobs.append({"label": f"{f}-{i}", "aspect": "3:4", "refs": [f], "prompt": f"{f}-{i} (label for the list only, do not draw it). " + P.format(hair=h, pose=p)})
(HERE / "MK_l6b1.json").write_text(json.dumps({"outDir": str(D).replace("\\", "/"), "resolution": "2K", "aspect": "3:4",
    "refs": {n: str(D / f"_{n}.png") for n in ("L6", "B1")}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
