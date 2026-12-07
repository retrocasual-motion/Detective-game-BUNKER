# Portraits of Dan, Nik, Lea, Gabriel: the accepted portrait is made small (old dots vanish) and photographed again sharp. Same face, clean skin. 6.5 cr. each.
import json, pathlib, sys
import cv2
C = "E:/Projects/bunker-media/references/characters/"; O = C + "skin_refresh_v1/"
V = {"DN": ("dan/sheet_v1/DN_anchor_v1c", "a heavy fair-skinned man of 42 with thin short hair, clean-shaven, calm, slightly rosy cheeks", 560), "NK": ("nik/sheet_v1/NK_anchor_v1", "a lean man of 41 with a thin pale scar on the forehead, clean-shaven", 440),
     "LE": ("lea/sheet_v1/LE_anchor_v1", "a woman with wavy black hair and pale clear skin", 440), "GB": ("gabriel/sheet_v1/GB_anchor_v1", "a brown-skinned man of 34 with short pure black hair without grey", 440)}
P = ("Sharpen this soft picture into a real sharp photograph of the same person ({w}). Full frontal face, looking straight into the lens. Keep the composition, face shape, features, age, expression, hair outline, clothes, plain empty wall, light and colours exactly the same and in the same place; only the fine surface is new: "
     "real dry matte human skin with fine visible pores and natural soft unevenness, not retouched, not airbrushed, no make-up, no oily shine, no separate dots, specks and flakes, single hairs, clear irises. Unretouched RAW photograph, no text.")
if __name__ == "__main__":
    jobs = []
    for k in sys.argv[2:] or V:
        im = cv2.imread(O + k + "_ref_full.png") if pathlib.Path(O + k + "_ref_full.png").exists() else cv2.imread(C + V[k][0] + ".png"); w = V[k][2]
        s = cv2.resize(im, (w, round(w * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA); cv2.imwrite(O + k + "_in5.png", cv2.resize(s, None, fx=1080 / w, fy=1080 / w, interpolation=cv2.INTER_CUBIC))
        jobs.append({"label": f"{k}_{sys.argv[1]}", "model": "seedream-edit", "ref": O + k + "_in5.png", "prompt": P.format(w=V[k][1])})
    (pathlib.Path(__file__).parent / "portrait_clean.json").write_text(json.dumps({"outDir": O, "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
