# Mika J3, second portrait round (04.12): JA/JB came out older and plainer than J3. Moles are removed from the source first, then 4 x 24 cr.
# JC - colour reference, front; JD - colour reference, head a little turned and tilted as in the still. Run: python build_j3b_job.py -> MK_j3b.json
import json, pathlib
import cv2
import numpy as np

HERE = pathlib.Path(__file__).parent
D = pathlib.Path("E:/Projects/bunker-media/references/characters/mika/sheet_v1")
im = cv2.imread(str(D / "_j3_color.png"))
m = np.zeros(im.shape[:2], np.uint8)
for x, y in ((728, 552), (622, 432), (238, 371), (1007, 886), (1184, 857), (1035, 1105), (991, 1195), (768, 1327), (1043, 853), (560, 493), (415, 455)):
    cv2.circle(m, (int(150 + x / 1.6), int(250 + y / 1.6)), 9, 255, -1)
out = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA)
cv2.imwrite(str(D / "_j3_clean.png"), out)
P = ("Image 1 is a film still of a woman. Take a NEW photograph of exactly this woman, the same person at {age}: keep her charm and her beauty, the same oval face narrowing to a "
     "small soft chin, high cheekbones, long almond eyes with a knowing look, straight soft dark eyebrows, slim nose, full well-shaped rosy lips. A casting portrait of a "
     "film actress playing a young investigative reporter. {pose} "
     "Expression: lips closed, one corner of the mouth just slightly raised, a small sly half-smile, eyes a little narrowed, clever, as if she already knows the answer. "
     "Black chin-length bob, side parting, clean, combed, light and a little wavy, one side behind the ear. She looks rested, fresh, tidy. "
     "Thin round metal glasses sitting properly, clear lenses without reflections. Clean baggy sand-beige hooded sweatshirt, the hood on the back, plain white "
     "T-shirt with a round neck. Plain neutral light grey background. Soft window light from the front left with gentle shadow on the other cheek, neutral white balance. "
     "Head and shoulders, 85 mm lens at eye level, the head about 45 percent of the picture height. "
     "Real unretouched photograph, RAW file: young living skin with fine visible pores and slightly uneven tone, single stray hairs, fine grain; not smoothed, not plastic. "
     "Clear even forehead, smooth between the eyebrows. No moles, no freckles, no scars, no piercings, no earrings, no necklace, no lipstick. No text, no logos.")
POSE = {"JC": "She faces the camera squarely, head straight, eyes into the lens.",
        "JD": "Her head is very slightly turned and tilted, chin a touch down, eyes into the lens, as in Image 1 but calmer."}
jobs = [{"label": f"{l}-{n}", "aspect": "3:4", "refs": ["J3"],
         "prompt": f"{l}-{n} (label for the list only, do not draw it). " + P.format(pose=POSE[l], age=a)}
        for l in POSE for n, a in ((1, "26 years old"), (2, "24 years old"))]
(HERE / "MK_j3b.json").write_text(json.dumps({"outDir": str(D).replace("\\", "/"), "resolution": "4K", "aspect": "3:4",
    "refs": {"J3": str(D / "_j3_clean.png")}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
