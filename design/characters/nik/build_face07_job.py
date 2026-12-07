# Video 07: the head of NK_IS_M_4 re-photographed with the real skin of the anchor (2K, 2 x 18 cr.), pasted back by finish07.py.
import json, pathlib, cv2
C = "E:/Projects/bunker-media/references/characters/nik/"; a = cv2.imread(C + "interview_m_v1/NK_IS_M_4.png"); k = a.shape[1] / 1920
cv2.imwrite(C + "interview_m_v1/_head.png", a[int(100 * k):int(430 * k), int(800 * k):int(1130 * k)])
P = ("Image 1 is a crop from a video frame: the skin on it is too smooth. Photograph exactly the same picture again as a real sharp photograph: the same framing, the same position and size of the head, eyes, nose, mouth, ears, hair outline, collar, the same wall, light and colours - every contour stays in place. "
     "Only the surface becomes real: take the skin from Image 2 (the same man): visible pores, slightly uneven tone, fine lines, hint of stubble on the jaw and above the lip, single hairs, grey hairs at the temples. Matte, not oily, not pink, not retouched. He looks straight into the lens, hard, closed, tired. "
     "One thin pale scar line above his LEFT eyebrow (right side of the picture), about 2 cm, as in Image 2; no other scars, the left half of the forehead is clean. The skin between the eyebrows is flat and smooth: no vertical crease, no dent. No text.")
jobs = [{"label": f"NK_face07_{n}", "refs": ["HEAD", "ANCHOR"], "prompt": P} for n in (1, 2)]
(pathlib.Path(__file__).parent / "NK_face07.json").write_text(json.dumps({"outDir": C + "interview_m_v1", "resolution": "2K", "aspect": "1:1", "refs": {"HEAD": C + "interview_m_v1/_head.png", "ANCHOR": C + "sheet_v1/NK_anchor_v1_2k.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
