# Richard's anchor from ONE small cut-out each (two references brought the old sorrow back). 4K, 2 x 24 cr.
import json, pathlib, re, cv2
H = pathlib.Path(__file__).parent; C = "E:/Projects/bunker-media/references/characters/richard/"
src = (H / "build_anchor3_job.py").read_text(encoding="utf-8"); P = eval(re.search(r"^P = (\(.*?\"\))$", src, re.S | re.M).group(1))
P = P.replace("They are small low-quality snapshots: use them only", "It is a small low-quality snapshot: use it only").replace("plain neutral light grey seamless background", "plain light warm-grey seamless background")
jobs, refs = [], {}
for l, g in (("RA-7", "RW6"), ("RA-8", "RW2")):
    a = cv2.imread(C + "gaze_v2/" + g + ".png")[30:850, 150:760]; f = C + "sheet_v1/face_" + g + ".png"; cv2.imwrite(f, cv2.resize(a, (427, 574), interpolation=cv2.INTER_AREA))
    refs[g] = f; jobs.append({"label": l, "refs": [g], "prompt": P.format(l=l, i="Image 1 shows the man and his exact expression.")})
(H / "RH_anchor4.json").write_text(json.dumps({"outDir": C + "sheet_v1", "resolution": "4K", "aspect": "4:5", "refs": refs, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
