# Richard's anchor: the fifth face (RQ5-3: age, lines) with the quiet gaze of RW2. Small cut-outs only, skin and cloth are photographed anew. 4K, 2 x 24 cr.
import json, pathlib, cv2
C = "E:/Projects/bunker-media/references/characters/richard/"
for n, g in (("RW2", "gaze_v2/RW2"), ("RQ5-3", "types_v6/RQ5-3")):
    a = cv2.imread(C + g + ".png")[30:850, 150:760]; cv2.imwrite(C + "sheet_v1/face_" + n + ".png", cv2.resize(a, (427, 574), interpolation=cv2.INTER_AREA))
P = ("{l} (label for the list only, do not draw it). {i} They are small low-quality snapshots: use them only for the likeness and the gaze, not for the skin, light or framing. Strict likeness: strong regular face, straight medium-low forehead, thick wavy dark-grey hair brushed back with lighter grey temples, straight nose, full level eyebrows, grey-green eyes, closed mouth. "
     "He is 54 years old: thin crow's feet, soft natural folds under the eyes, lines from nose to mouth, a few faint lines on the forehead; not younger, not older. "
     "The gaze: calm, sober, steady, straight into the lens, eyes normally open, clean and dry; only a trace of an old sadness deep in them. The rest of the face is neutral and closed, mouth level, no smile, no frown. "
     "Take a completely new studio photograph on a medium-format camera, 110mm lens, f/8, extremely sharp from the eyelashes to the jacket: portrait from the middle of the chest up, both shoulders fully in the picture, front view, head straight, the head about 42 percent of the picture height, plain neutral light grey seamless background, very soft large window light from the left, gentle shadow on the other side, low contrast, no flash, neutral white balance. "
     "Real unretouched matte skin photographed at full resolution: distinct fine pores, fine natural lines, single crisp hairs, freshly shaved; natural colour; not smoothed, not painted, no streaks, no spots, no moles, no dots. "
     "The skin between the eyebrows is flat and smooth: no vertical line, no crease, no dent. The chin is smooth and rounded, no cleft, no dimple. "
     "Clothes: an expensive tailored dark charcoal suit jacket of smooth fine worsted wool, plain, with crisp lapels, not denim, not coarse; a white fine cotton poplin shirt, collar open by one button, no tie. No glasses, no beard, no text, no logos.")
I = {"RA-5": "Both images show the same man. Image 1 gives his face, hair and age; Image 2 gives his gaze.", "RA-6": "Both images show the same man. Image 1 gives his gaze and expression; Image 2 gives his age and the lines of his face."}
jobs = [{"label": l, "refs": r, "prompt": P.format(l=l, i=I[l])} for l, r in (("RA-5", ["OLD", "GAZE"]), ("RA-6", ["GAZE", "OLD"]))]
(pathlib.Path(__file__).parent / "RH_anchor3.json").write_text(json.dumps({"outDir": C + "sheet_v1", "resolution": "4K", "aspect": "4:5", "refs": {"OLD": C + "sheet_v1/face_RQ5-3.png", "GAZE": C + "sheet_v1/face_RW2.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
