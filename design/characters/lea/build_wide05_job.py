# Lea, video 05, wide: the generator only adds the lower legs, shoes and contact shadows to the fragment _wide_low.png. 2K, 2 x 18 cr.
import json, pathlib
HERE = pathlib.Path(__file__).parent
D = "E:/Projects/bunker-media/references/characters/lea/"
P = ("Image 1 is the lower part of a real photograph. A woman sits with her legs crossed, but her trousers are cut off by a straight horizontal line below "
     "the knees. Complete the missing lower legs so that the photo looks whole; keep everything else in Image 1 exactly as it is: the same "
     "framing, the chair with its legs, wall, baseboard, carpet tiles, colours. The trousers continue downwards in the same faded dark grey cotton with the "
     "same seams and folds. The crossed upper leg goes down to the right along the line already visible and hangs in the air with the foot relaxed, toe "
     "pointing down to the right; the lower supporting leg goes straight down from its knee, its foot stands flat on the carpet in front of the "
     "chair. Straight trouser legs end above the ankle, bare ankles, plain worn black leather flat shoes as in Image 2. Natural "
     "proportions of a slim woman 171 cm tall: shin length equal to the thigh. Soft contact shadow under the standing shoe and a faint one from the legs. "
     "Real photo, natural texture, no smoothing. No text, no other objects.")
spec = {"outDir": D + "interview_m_v2", "resolution": "2K", "aspect": "16:9",
        "refs": {"LOW": D + "interview_m_v2/_wide_low.png", "BODY": D + "sheet_v1/LE_body_front_v1.png"},
        "jobs": [{"label": f"WL-{n}", "aspect": "16:9", "refs": ["LOW", "BODY"], "prompt": f"WL-{n} (label for the list only, do not draw it). " + P} for n in (1, 2)]}
(HERE / "LE_wide05.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
