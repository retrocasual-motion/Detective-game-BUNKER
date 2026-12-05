# Richard Hale: the chosen third face (RQ3-1) with the quiet sadness of RM1 / of the original RM3. nb2, 8 cr each.
import json, pathlib, cv2
T = "E:/Projects/bunker-media/references/characters/richard/"; O = pathlib.Path(T + "gaze_v1"); O.mkdir(exist_ok=True)
for q, (x0, y0, x1, y1) in {"RM1": (270, 400, 650, 520), "RM3": (240, 360, 560, 500)}.items():   # only the eyes, so no other face leaks in
    cv2.imwrite(str(O / ("eyes_" + q + ".png")), cv2.resize(cv2.imread(T + "types_v3/" + q + ".png")[y0:y1, x0:x1], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
P = ("{k} (label for the list only, do not draw it). Edit the portrait in Image 1: change only his gaze. Image 2 is a close detail of eyes that shows the mood to copy: {m} "
     "Keep the man of Image 1 exactly: same face, age, nose, mouth, hair, ears, his own pale blue-grey eyes, clothes, framing, light. Forehead relaxed, eyebrows level, the skin between the eyebrows smooth and flat without folds, the mouth closed and neutral, eyes dry and not red. "
     "The grief is old and hidden, seen only deep in the eyes; the rest of the face gives nothing away. Frontal, eyes into the lens. Natural skin. No text.")
M = {"1": "upper lids slightly lowered, heavy and still, the gaze steady and direct, dark in the depth of the sockets, small soft catchlights.",
     "3": "tired pale eyes that look through the viewer at something far away, upper lids lowered at the outer corners, lower lids a little heavy."}
jobs = [{"label": f"RG{m}-{i}", "model": "nb2", "ref": [T + "types_v6/RQ3-1.png", str(O / f"eyes_RM{m}.png").replace("\\", "/")], "prompt": P.format(k=f"RG{m}-{i}", m=M[m])} for m in "13" for i in (1, 2)]
(pathlib.Path(__file__).parent / "RH_gaze.json").write_text(json.dumps({"outDir": str(O).replace("\\", "/"), "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
