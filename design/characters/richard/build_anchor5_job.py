# Richard's anchor with clean even skin, a touch older: the small face is the average of RW2 and RW6 (same man, aligned), cleaned before it goes to the generator. 4K, 2 x 24 cr.
import json, pathlib, cv2, numpy as np
H = pathlib.Path(__file__).parent; C = "E:/Projects/bunker-media/references/characters/richard/"
a, b = (cv2.imread(C + "gaze_v2/" + n + ".png").astype(np.float32) for n in ("RW2", "RW6")); f = a * .5 + b * .5
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
def zone(*els, s=8):
    m = np.zeros(f.shape[:2], np.float32)
    for x, y, rx, ry in els: cv2.ellipse(m, (x, y), (rx, ry), 0, 0, 360, 1, -1)
    return G(m, s)[..., None]
f += (G(f, 14) - f) * zone((458, 385, 26, 42), (307, 339, 9, 9), s=5) * .85              # between the eyebrows, the mole
skin = zone((450, 330, 165, 100), (340, 570, 80, 130), (560, 570, 70, 130), (450, 735, 110, 60), (450, 850, 120, 70), s=14)
f += (cv2.bilateralFilter(f, 0, 16, 5) - f) * skin
out = np.clip(f, 0, 255).astype(np.uint8)[30:850, 150:760]; cv2.imwrite(C + "sheet_v1/face_mid.png", cv2.resize(out, (427, 574), interpolation=cv2.INTER_AREA))
P = ("{l} (label for the list only, do not draw it). Image 1 shows the man. It is a small low-quality snapshot: use it only for the likeness, the age and the gaze, not for the light or framing. Strict likeness: strong regular face, straight forehead, thick wavy dark-grey hair brushed back with lighter grey temples, straight nose, full level eyebrows, grey-green eyes, closed mouth. "
     "He is 56 years old: soft crow's feet, light folds under the eyes, soft lines from nose to mouth, two or three faint lines across the forehead. "
     "The gaze: calm, sober, steady, straight into the lens, eyes normally open, clean and dry; only a trace of an old sadness deep in them. The rest of the face is neutral and closed, mouth level, no smile, no frown. "
     "Take a completely new studio photograph for a magazine cover: medium-format camera, 110mm lens, f/8, portrait from the middle of the chest up, both shoulders fully in the picture, front view, head straight, the head about 42 percent of the picture height, plain light warm-grey seamless background; a very large soft window light from the front left, the shadow side of the face falls off softly; {e} "
     "His complexion is the one of a rich, well-groomed man after a careful magazine retouch: clean, clear, calm skin of one even natural colour on forehead, cheeks, chin, jaw and neck, with smooth continuous transitions from light to shadow; the natural lines of his age stay, the texture between them is very fine and uniform. Perfectly close-shaved this morning. Natural, not waxy, not glossy, no make-up. "
     "The skin between the eyebrows is flat and smooth. The chin is smooth, rounded and relaxed. "
     "Clothes: an expensive tailored dark charcoal suit jacket of smooth fine worsted wool, plain, with crisp lapels; a white fine cotton poplin shirt, collar open by one button, no tie. No glasses, no beard, no text, no logos.")
E = {"RA-9": "low contrast, neutral white balance.", "RA-10": "soft medium-format film look, Kodak Portra 160, very fine grain, low contrast, neutral white balance."}
jobs = [{"label": l, "refs": ["FACE"], "prompt": P.format(l=l, e=e)} for l, e in E.items()]
(H / "RH_anchor5.json").write_text(json.dumps({"outDir": C + "sheet_v1", "resolution": "4K", "aspect": "4:5", "refs": {"FACE": C + "sheet_v1/face_mid.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
