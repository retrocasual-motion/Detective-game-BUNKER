# RW2 has the right gaze but looks 47: age him to 54 without touching the eyes. nb2, 8 cr each.
import json, pathlib
T = "E:/Projects/bunker-media/references/characters/richard/gaze_v2/"
P = ("{k} (label for the list only, do not draw it). Edit this portrait: make the man {n} years older, he is 54. Add thin natural crow's feet, soft folds under the eyes, a few faint horizontal lines on the forehead, slightly deeper lines from the nose to the mouth, slightly looser skin along the jaw, more grey in the hair. "
     "Do not change his gaze: eyes open exactly as now, calm, steady, dry, with the same quiet trace of sadness; eyebrows level and relaxed, flat smooth skin between them. Remove the thin white lines on the cheek, jaw and forehead. Same face, framing, clothes, light. Natural skin with pores, no spots. No text.")
jobs = [{"label": k, "model": "nb2", "ref": T + "RW2.png", "prompt": P.format(k=k, n=n)} for k, n in (("RW5", 6), ("RW6", 8))]
(pathlib.Path(__file__).parent / "RH_gaze3.json").write_text(json.dumps({"outDir": T.rstrip("/"), "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
