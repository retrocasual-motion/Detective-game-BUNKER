# Dan, anchor fix (03.12): author chose DN-anchor-3; remove the vertical dent / crease between the brows
# (author: "the same mistake again"), make the vest a little neater (anchor vests came out ragged).
# Edit of DN-anchor-3, 2 attempts, 4K. Run: python -I build_anchor_fix_job.py -> DN_sheet_anchor_fix.json
import json, os
M = "E:/Projects/bunker-media/references/characters/dan/sheet_v1/"
P = ("Edit Image 1. Keep the man exactly the same: the same face, eyes, nose, mouth, ears, the balding hairline, "
     "skin texture with pores and uneven tone, expression, gaze into the lens, head size and position, studio "
     "background and light, framing. Change only two things. 1) The area between the eyebrows above the nose: "
     "make it smooth and calm - remove the vertical crease and the dent between the brows completely, no "
     "furrow, no hollow, the brows relaxed; keep the faint horizontal forehead lines. 2) The vest: the same faded "
     "olive canvas work vest, worn and softly faded on the shoulders, pocket edges slightly worn, but intact - "
     "no holes, no torn fringe, no shredded threads, armholes neatly finished; an old faint washed-out mark is "
     "fine. The same plaid flannel shirt. No text, no logos, no patch.")
jobs = [{"label": f"DN-anchor-3fix-{n}", "aspect": "3:4", "refs": ["BASE"],
         "prompt": f"DN-anchor-3fix-{n} (label for the list only, do not draw it). " + P} for n in (1, 2)]
job = {"outDir": M.rstrip("/"), "resolution": "4K", "aspect": "3:4", "refs": {"BASE": M + "DN-anchor-3.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DN_sheet_anchor_fix.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
