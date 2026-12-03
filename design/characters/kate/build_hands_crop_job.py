# Kate, video 04: author 03.12 chose the hands on the bag (KT_IS_M_4). Edit of the hands crop only (1 x 2K, 18 credits):
# the watch is worn turned around, so from this side only the strap and buckle are seen; a worn envelope corner in the
# pocket. The crop is put back by compose_video04.py. Run: python build_hands_crop_job.py -> KT_interview_m_v3.json
import json, os
from PIL import Image

D = "E:/Projects/bunker-media/references/characters/kate/interview_m_v1/"
Image.open(D + "KT_IS_M_4_c.png").convert("RGB").crop((2200, 2000, 3400, 2900)).resize((2400, 1800), Image.LANCZOS).save(
    D + "KT_IS_M_4_crop.png")
P = ("KT_IS_hands (label for the list only, do not draw it). Edit Image 1. Keep everything exactly as it is, pixel for pixel: "
     "the position, shape and size of both hands and all fingers, skin, sweater, sleeves, trousers, framing, light and "
     "colours. Change only three small things. 1) The wristwatch on the right side of the picture is worn turned around, its "
     "dial on the hidden inner side of the wrist: so remove the dial and the case completely; in their place the same thin "
     "dark leather strap simply goes around the back of the wrist, with a small plain steel buckle on it and a short strap "
     "end tucked in a loop. 2) The long low front panel of the bag at the bottom is a flat pocket: from its upper edge, in the "
     "right half of the panel, a small worn corner of an old paper envelope peeks out by about one fingernail, dull "
     "greyish-beige matte paper with a soft rubbed corner, nothing written, easily missed. 3) The pale scuff marks on the "
     "grey canvas are gone, the canvas is even, slightly faded. No text, no logos.")
job = {"outDir": D[:-1], "resolution": "2K", "aspect": "4:3", "refs": {"CROP": D + "KT_IS_M_4_crop.png"},
       "jobs": [{"label": "KT_IS_hands", "aspect": "4:3", "refs": ["CROP"], "prompt": P}]}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_interview_m_v3.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
