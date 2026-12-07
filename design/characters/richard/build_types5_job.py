# Richard Hale, round 5: the two faces with a really relaxed face (nano-banana-pro 1K, 18 cr each).
import json, pathlib
T = "E:/Projects/bunker-media/references/characters/richard/types_v4/"
P = ("{k} (label for the list only, do not draw it). New passport-like film portrait of the man from Image 1: exactly the same bones, eyes, nose, ears, mouth, hair and clothes, {w}. "
     "His face muscles are completely RELAXED, as in the moment before a conversation: the forehead is at rest, the eyebrows lie low and level, the skin between the eyebrows is flat and smooth without any vertical lines, the corners of the mouth are level, lips lightly closed. Not sad, not angry, not worried, not smiling. Only the gaze is steady and heavy, of a man who has seen something and does not speak of it. "
     "Ordinary age lines remain at the eyes and from the nose to the mouth. Even matte natural skin with pores, no spots or dots, not retouched. Chin without a cleft. "
     "Strictly frontal, eyes into the lens, even soft daylight, neutral white balance, plain light grey wall, 85mm lens, crisp. No text.")
jobs = [{"label": f"RP{r}-{n}", "refs": [f"M{r}"], "prompt": P.format(k=f"RP{r}-{n}", w=w)} for r, w in (("3", "53 years old, firm skin"), ("5", "53 years old, dry clear rested eyes, small folds under them")) for n in (1, 2)]
(pathlib.Path(__file__).parent / "RH_types5.json").write_text(json.dumps({"outDir": T.replace("v4", "v5"), "resolution": "1K", "aspect": "3:4", "refs": {"M3": T + "RN3-2.png", "M5": T + "RN5-1.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
