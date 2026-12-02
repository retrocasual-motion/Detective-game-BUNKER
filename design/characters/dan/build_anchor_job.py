# Dan, phase 1 anchor (03.12): studio identity portrait from probe DG-A (author's choice; = DF-B face,
# "the most average"), face pleasant as a cast actor, the rest an ordinary working man (author 03.12), type "the fixer". 3 attempts, 4K.
# Run: python -I build_anchor_job.py -> DN_sheet_anchor.json
import json, os
M = "E:/Projects/bunker-media/references/characters/dan/"
PROMPT = ("Image 1 shows the man. Create a studio identity reference portrait of the same man. Keep his facial "
          "features exactly the same as Image 1: the round face, jaw and chin, small grey eyes, eyebrows, nose, "
          "mouth, ears, the balding hairline with a receding front and thinning crown, the short sides. Head and "
          "shoulders, front view, facing the camera straight, eyes into the lens, calm composed neutral "
          "expression, mouth closed, no smile - a steady businesslike look of a man who does the job he is "
          "given. American man, 41, looks about 40, big and heavy-set, a thick neck. Only his face should read "
          "like a well-cast character actor - an interesting, memorable face that is not unpleasant to look at; "
          "everything else is an ordinary working man: ordinary skin with pores, uneven tone, small "
          "imperfections and squint lines at the eyes (no red nose, no broken veins, no puffy eyes); shaved this "
          "morning; an ordinary short haircut, not fresh from the barber. Not groomed, not polished, not "
          "glamorous. Neutral mid-grey seamless studio background, soft even frontal light from a large softbox "
          "with gentle fill, no dramatic shadows, 85mm lens, sharp focus on the whole face, very high detail of "
          "real skin, unretouched. Clothes as in Image 1: a worn muted blue-grey plaid flannel work shirt, collar "
          "open; over it a faded olive canvas work vest with many pockets, faded on the shoulders, frayed edges, "
          "an old washed-out grease mark - a working man's vest; no patch, no label, no brand mark. No text, no "
          "logos, no glasses, no jewelry, no earrings, no necklace.")
jobs = [{"label": f"DN-anchor-{n}", "aspect": "3:4", "refs": ["FACE"],
         "prompt": f"DN-anchor-{n} (label for the list only, do not draw it). " + PROMPT} for n in (1, 2, 3)]
job = {"outDir": M + "sheet_v1", "resolution": "4K", "aspect": "3:4",
       "refs": {"FACE": M + "probes_v3/DG-A.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DN_sheet_anchor.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
