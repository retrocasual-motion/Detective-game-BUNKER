# Richard's anchor, second try: only a small cut-out face goes in, so the camera has to photograph skin and cloth anew. 4K, 2 x 24 cr.
import json, pathlib, cv2
C = "E:/Projects/bunker-media/references/characters/richard/"
for g in ("RG1-1", "RG1-2"):
    a = cv2.imread(C + "gaze_v1/" + g + ".png")[30:850, 150:760]; cv2.imwrite(C + "sheet_v1/face_" + g + ".png", cv2.resize(a, (427, 574), interpolation=cv2.INTER_AREA))
P = ("{l} (label for the list only, do not draw it). Image 1 is a small low-quality snapshot that shows who the man is: use it only for the likeness and the gaze, not for the skin, light or framing. Strict likeness: long narrow face, high forehead with receding temples, straight long nose, thin closed mouth, pale blue-grey eyes, grey hair combed back, large ears, 54 years old, not older. "
     "The gaze: steady, into the lens, upper lids a little heavy, an old grief hidden deep in the eyes; dry, not red. The rest of the face is calm and closed, mouth level, no smile. "
     "Take a completely new studio photograph on a medium-format camera, 110mm lens, f/8, extremely sharp from the eyelashes to the jacket: portrait from the middle of the chest up, both shoulders fully in the picture, front view, head straight, the head about 42 percent of the picture height, plain light warm-grey seamless background, very soft large window light from the left, gentle shadow on the other side, low contrast, no flash. "
     "Real unretouched matte skin photographed at full resolution: distinct fine pores on the nose, cheeks and forehead, fine natural lines at the eyes and mouth, tiny shaved stubble, single crisp hairs; neutral natural colour; not smoothed, not painted, no streaks, no spots, no moles. "
     "The skin between the eyebrows is flat and smooth: no vertical line, no crease, no dent, no frown. The chin is smooth and rounded, no cleft. "
     "Clothes: an expensive tailored dark charcoal suit jacket of smooth fine worsted wool, plain, with crisp hand-finished lapels, not denim, not coarse; a white fine cotton poplin shirt, collar open by one button, no tie. No glasses, no beard, no text, no logos.")
jobs = [{"label": l, "refs": [r], "prompt": P.format(l=l)} for l, r in (("RA-3", "G1"), ("RA-4", "G2"))]
(pathlib.Path(__file__).parent / "RH_anchor2.json").write_text(json.dumps({"outDir": C + "sheet_v1", "resolution": "4K", "aspect": "4:5", "refs": {"G1": C + "sheet_v1/face_RG1-1.png", "G2": C + "sheet_v1/face_RG1-2.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
