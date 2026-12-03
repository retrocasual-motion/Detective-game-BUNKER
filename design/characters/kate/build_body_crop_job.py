# Kate, full-length frames: three small fragments are edited instead of the whole frame (3 x 1K, 54 cr.) - the scribble on
# the foot (not in the canon) and the watch case on the outer wrist. clean_body.py puts the fragments back.
# Run: python build_body_crop_job.py -> KT_body_crop_v1.json
import json, pathlib
from PIL import Image

HERE = pathlib.Path(__file__).parent
S = "E:/Projects/bunker-media/references/characters/kate/sheet_v1/"
CROPS = {"KT_bc_feetF": ("KT_body_front_v1p", (640, 2190, 1060, 2505)), "KT_bc_feetS": ("KT_body_side_v1", (660, 2200, 1040, 2485)),
         "KT_bc_wrist": ("KT_body_side_v1", (740, 1310, 940, 1460))}
KEEP = ("Edit this photograph. Keep everything else exactly the same: framing, position and size of everything, light, colours, "
        "softness, grain. Change only one thing: ")
FEET = KEEP + ("the small dark scribble drawn on the skin of the foot above the shoe is removed; plain clean skin of the same "
               "tone there. No tattoo, no writing, no marks on the skin.")
WRIST = KEEP + ("the small metal watch case in the middle of the strap is replaced by a continuous plain dark brown leather strap of "
                "the same width with a small plain steel buckle: the watch face is on the other side of the wrist and is not "
                "seen. No dial, no case, no text.")
if __name__ == "__main__":
    for k, (f, b) in CROPS.items():
        im = Image.open(S + f + ".png").convert("RGB").crop(b)
        im.resize((1200, 900), Image.LANCZOS).save(S + f"_{k}.png")
    jobs = [{"label": k, "aspect": "4:3", "refs": [k], "prompt": WRIST if k.endswith("wrist") else FEET} for k in CROPS]
    spec = {"outDir": S[:-1], "resolution": "1K", "aspect": "4:3", "refs": {k: S + f"_{k}.png" for k in CROPS}, "jobs": jobs}
    (HERE / "KT_body_crop_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    print([((b[2] - b[0]) / (b[3] - b[1])) for _, b in CROPS.values()])
