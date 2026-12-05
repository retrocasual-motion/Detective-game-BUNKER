# Mika, the chosen type J3 (types_v8/MV-2s) as a portrait (04.12): neutral background, only a touch of the sly smile, a little younger and neater. 4K, 4 x 24 cr.
# JA - colour reference, JB - small black-and-white likeness (keeps the skin fresh, as with Lea). Run: python build_j3_job.py -> MK_j3.json
import json, pathlib
from PIL import Image

HERE = pathlib.Path(__file__).parent
R = pathlib.Path("E:/Projects/bunker-media/references/characters/mika")
D = R / "sheet_v1"
D.mkdir(exist_ok=True)
im = Image.open(R / "types_v8/MV-2s.png").convert("RGB")
k = im.width / 480
c = im.crop([int(v * k) for v in (50, 20, 420, 513)])
c.resize((1110, 1479), Image.LANCZOS).save(D / "_j3_color.png")
c.convert("L").resize((480, 640), Image.LANCZOS).save(D / "_j3_bw.png")
P = ("{ref} Take a NEW studio portrait of exactly this woman: the same person, the same face shape, cheekbones, almond eyes with that clever, knowing look, the same "
     "eyebrows, nose and full lips, the same black chin-length bob with a side parting, one side tucked behind the ear. "
     "Japanese-American, she looks 28, a little younger and fresher than in Image 1, rested, neat: hair clean and combed, tidy ends with a "
     "slight natural wave. She faces the camera squarely, head straight, eyes into the lens, 85 mm lens at eye level, head and "
     "shoulders, the head about 45 percent of the picture height. Expression: calm and friendly, lips closed, only a barely noticeable sly smile in one corner of the "
     "mouth, attentive cunning eyes that notice everything. Plain neutral light grey background, soft even daylight from the front left. "
     "Thin round metal glasses sitting properly, clear lenses without reflections. Clean baggy sand-beige hooded sweatshirt, the hood on the "
     "back, over a plain white T-shirt with a round neck; no holes, no stains. "
     "Real unretouched photograph, RAW file, full-frame camera: living skin with visible pores, slightly uneven tone, very fine lines under the eyes, natural "
     "matte lips without lipstick, single stray hairs, fine grain. Not smoothed, not plastic, not 3D. No moles, no freckles, no scars, no piercings, no "
     "earrings, no necklace, no make-up. Smooth between the eyebrows. No text, no logos.")
A = "Image 1 is a film still of a woman."
B = "Image 1 is a small old black-and-white print, only for the likeness of a woman; do not copy its blur, light or lack of colour. Her hair is black, eyes dark brown, skin light warm."
jobs = [{"label": f"{l}-{n}", "aspect": "3:4", "refs": [r], "prompt": f"{l}-{n} (label for the list only, do not draw it). " + P.format(ref=t)}
        for l, r, t in (("JA", "COLOR", A), ("JB", "BW", B)) for n in (1, 2)]
(HERE / "MK_j3.json").write_text(json.dumps({"outDir": str(D).replace("\\", "/"), "resolution": "4K", "aspect": "3:4",
    "refs": {"COLOR": str(D / "_j3_color.png"), "BW": str(D / "_j3_bw.png")}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
