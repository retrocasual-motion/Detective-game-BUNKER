# Richard Hale, the author's real choice: the fifth face (RQ5-3) with the quieter sadness of the third (RQ3-1). nb2, 8 cr each.
import json, pathlib, cv2
T = "E:/Projects/bunker-media/references/characters/richard/"; O = pathlib.Path(T + "gaze_v2"); O.mkdir(exist_ok=True)
a = cv2.imread(T + "types_v6/RQ3-1.png"); h, w = a.shape[:2]; cv2.imwrite(str(O / "eyes_RQ3-1.png"), cv2.resize(a[370:500, 270:630], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
K = ("Keep the man of Image 1 exactly: same face and age, nose, mouth, chin, wavy dark-grey hair, his own grey-green eyes, clothes, framing. Eyebrows level and relaxed, flat smooth skin between them without folds, the mouth closed and neutral. "
     "A trace of old sadness remains only deep in the eyes. Frontal, eyes into the lens, natural skin, no stray white lines on the jaw. No text.")
A = "{k} (label for the list only, do not draw it). Edit the portrait in Image 1: change only his gaze, it is too sorrowful now. Image 2 is a close detail of calm eyes that shows the amount of feeling to copy, not the eye colour: open, clear and steady, the upper lids a little higher, the lower lids relaxed, the whites clean and dry, the shadows under the eyes lighter. " + K
B = "{k} (label for the list only, do not draw it). Edit the portrait in Image 1: change only his gaze, it is too sorrowful now. Make it calm, sober and attentive, a man who listens and does not show what he thinks: eyes a little more open, whites clean and dry without redness, the outer corners of the eyes and eyebrows not drooping, the bags under the eyes much softer. " + K
S, E = T + "types_v6/RQ5-3.png", str(O / "eyes_RQ3-1.png").replace("\\", "/")
jobs = [{"label": k, "model": "nb2", "ref": r, "prompt": p.format(k=k)} for k, p, r in (("RW1", A, [S, E]), ("RW2", A, [S, E]), ("RW3", B, S), ("RW4", B, S))]
(pathlib.Path(__file__).parent / "RH_gaze2.json").write_text(json.dumps({"outDir": str(O).replace("\\", "/"), "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
