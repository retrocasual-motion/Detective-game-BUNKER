# Young Richard, 1987: the try-outs looked 37, now truly 31-33. nb2, 3 x 8 cr.
import json, pathlib
C = "E:/Projects/bunker-media/references/characters/richard/young_v1/"
P = ("{l} (label for the list only, do not draw it). Edit the portrait in Image 1: the same man, but he is only 31 years old. Keep his identity: face shape, long straight nose, straight level eyebrows, narrow mouth, grey-green eyes, ears, the wave of the dark-brown hair brushed back. "
     "Change only the age: rounder fuller cheeks, softer jaw, fresh even skin, smooth forehead and smooth skin around the eyes, {h} no grey hair. The expression stays quiet and drained, the gaze steady and empty; no tears, no frown. "
     "Plain light grey background, soft daylight, the dark grey wool coat and the white shirt stay. The skin between the eyebrows is flat and smooth. Natural photograph, not smoothed like a doll, no text.")
J = [("RY31-1", "RY33-4", "the hair a little shorter at the neck, ears half covered,"), ("RY31-2", "RY33-3", "the hair a little shorter at the neck,"), ("RY31-3", "RY33-1", "the hair full at the sides, ears free,")]
(pathlib.Path(__file__).parent / "RH_young2.json").write_text(json.dumps({"outDir": C[:-1], "aspect": "3:4", "jobs": [{"label": l, "model": "nb2", "ref": C + r + ".png", "prompt": P.format(l=l, h=h)} for l, r, h in J]}, ensure_ascii=False, indent=2), encoding="utf-8")
