# Mika, the "sly" expression again (author 04.12: v1 looked like a villain's smile; a light sly look is needed). 2 x 18 cr.
import json, pathlib
from build_sheet_job import C, H, job
S = C + "sheet_v2/"
M = ("Friendly and playful, not evil, not smug, not seductive: the eyebrows are relaxed and NOT lowered, the chin is level, the head is not bowed, the lips are closed and almost neutral with only the faintest hint of amusement in the corners, no smirk, both cheeks relaxed. ")
jobs = [job("MK_expr_sly_v2", H + "Front view. A light sly look, all of it in the eyes: the lower lids lifted a little, a warm spark, as if she has just guessed your secret and finds it funny. Eyes into the lens. " + M),
        job("MK_expr_sly_v3", H + "Head turned very slightly away, the eyes glance back sideways into the lens: a light sly sidelong look of a curious girl who has noticed something and keeps it to herself, one eyebrow raised by a hair. " + M)]
(pathlib.Path(__file__).parent / "MK_sly.json").write_text(json.dumps({"outDir": S[:-1], "resolution": "2K", "aspect": "3:4", "refs": {"ANCHOR": S + "MK_anchor_v1_2k.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
