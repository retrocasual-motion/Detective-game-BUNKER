# One young Richard (about 35) for both the newspaper and the old film, with exactly the eyes of the present one (author). nb2, 3 x 8 cr.
import json, pathlib, cv2
C = "E:/Projects/bunker-media/references/characters/richard/"; E = C + "young_v1/eyes_now.png"
cv2.imwrite(E, cv2.resize(cv2.imread(C + "sheet_v1/RH_anchor_v3.png")[1600:2020, 1130:2560], None, fx=.9, fy=.9, interpolation=cv2.INTER_AREA))
P = ("{l} (label for the list only, do not draw it). Edit the portrait in Image 1: replace only his eyes. Image 2 shows the eyes of the same man many years later; repeat them one to one: the same almond shape and size of the opening, the same upper lids with the fold that lowers a little toward the outer corners, the same lower lids, the same irises - light grey-green with a soft yellow-green ring around the pupil and a thin darker rim -, the same direct, calm, slightly sad gaze, the same straight eyebrows above them at the same distance. "
     "Only the age differs: the skin around the eyes is that of a man of 35, with at most one faint line at the outer corners. "
     "Everything else of Image 1 stays: face, nose, mouth, hair, {h}light, background, framing. Natural photograph, smooth between the eyebrows, no text.")
J = [("RYE-1", "RY31-3", "coat, "), ("RYE-2", "RY37-2", "jacket, "), ("RYE-3", "RY37-2", "jacket, ")]
(pathlib.Path(__file__).parent / "RH_young4.json").write_text(json.dumps({"outDir": C + "young_v1", "aspect": "3:4", "jobs": [{"label": l, "model": "nb2", "ref": [C + "young_v1/" + r + ".png", E], "prompt": P.format(l=l, h=h)} for l, r, h in J]}, ensure_ascii=False, indent=2), encoding="utf-8")
