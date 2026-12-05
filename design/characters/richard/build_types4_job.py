# Richard Hale, round 4: RM3 (younger, frontal) and RM5 (calmer) in the same neutral light. 3 frames each, 8 cr.
import json, pathlib
T = "E:/Projects/bunker-media/references/characters/richard/types_v3/"
P = ("{k} (label for the list only, do not draw it). Photograph the man from Image 1 again: the same person, the same bones, eyes, nose, ears and mouth. {w} "
     "Strictly FRONTAL portrait, head straight, both ears visible, eyes into the lens, head and shoulders, the head fills about half of the height. Relaxed neutral face, lips closed, no smile, no frown, no sadness played: only deep in the eyes there is something old and heavy. "
     "Grey hair combed back, clean-shaven. Real matte skin with pores and natural lines, even in tone: no spots, dots, moles or freckles. Smooth flat skin between the eyebrows. Chin without a cleft. "
     "Dark charcoal suit jacket, white shirt, collar open, no tie. Even soft daylight from the front left, neutral white balance, true skin colour, plain light grey wall, 85mm lens, sharp. No glasses, jewellery, text, logos.")
W = {"RM3": "He is younger here: 53, the skin is firmer, the neck smooth, fewer folds under the eyes, hair a little thicker with darker grey in it; still lean, with clear lines from the nose to the mouth.",
     "RM5": "He is 54, rested and composed: the eyes are dry and clear, not red, the brows lie level, not raised in the middle; the lines of his age stay."}
jobs = [{"label": f"{r.replace('RM', 'RN')}-{n}", "model": "nb2", "ref": T + r + ".png", "prompt": P.format(k=f"{r.replace('RM', 'RN')}-{n}", w=w)} for r, w in W.items() for n in (1, 2, 3)]
(pathlib.Path(__file__).parent / "RH_types4.json").write_text(json.dumps({"outDir": T.replace("v3", "v4"), "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
