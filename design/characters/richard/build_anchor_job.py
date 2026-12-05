# Richard's anchor: the third face with the quiet sad gaze (RG1-1 / RG1-2). 4K, 2 x 24 cr.
import json, pathlib
C = "E:/Projects/bunker-media/references/characters/richard/"
P = ("{l} (label for the list only, do not draw it). Image 1 shows the man: keep his face exactly, a strict likeness: long narrow face, high forehead with receding temples, straight long nose, thin closed mouth, pale blue-grey eyes, grey hair combed back, large ears. He is 54 years old and looks exactly as old as in Image 1, not older. "
     "He is the founder of a company who lost his daughter twenty years ago and never speaks of it. Keep the gaze of Image 1: steady, into the lens, upper lids a little heavy, an old grief visible only deep in the eyes; they are dry, not red. The rest of the face is calm and closed, the mouth level, no smile. "
     "New photograph, a portrait for a character sheet: front view, head and shoulders, head straight, the head about 45 percent of the picture height, neutral light grey seamless background, very soft large window light from the left, the other side of the face falls gently into shadow, low contrast, no flash, no highlights on the forehead and the nose, 85mm lens, tack sharp. "
     "Real unretouched matte dry skin: fine pores, slightly uneven tone, thin natural lines at the eyes and mouth, a hint of shaved stubble, single fine hairs; not smoothed, no shine, no spots, no moles, no freckles. "
     "The skin between the eyebrows is flat and smooth: no vertical line, no crease, no dent, no frown; the eyebrows are relaxed and apart. The chin is smooth and rounded, no cleft, no dimple. "
     "Clothes: an expensive charcoal wool suit jacket with fine weave, white cotton shirt with the collar open by one button, no tie. No glasses, no beard, no text, no logos.")
jobs = [{"label": l, "refs": [r], "prompt": P.format(l=l)} for l, r in (("RA-1", "G1"), ("RA-2", "G2"))]
(pathlib.Path(__file__).parent / "RH_anchor.json").write_text(json.dumps({"outDir": C + "sheet_v1", "resolution": "4K", "aspect": "3:4", "refs": {"G1": C + "gaze_v1/RG1-1.png", "G2": C + "gaze_v1/RG1-2.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
