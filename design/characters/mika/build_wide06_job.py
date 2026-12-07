# Mika, video 06, wide: the generator only adds the lowered leg, its shoe and contact shadows to _wide_low.png. 2K, 2 x 18 cr.
import json, pathlib
HERE = pathlib.Path(__file__).parent
D = "E:/Projects/bunker-media/references/characters/mika/"
P = ("Image 1 is the lower part of a real photograph. A young woman sits on a chair, one foot on the seat. Her other leg (on the right) is cut off by a straight horizontal line at the front edge of the seat. "
     "Complete this one missing lower leg so that the photo looks whole; keep everything else in Image 1 exactly as it is: the same framing, the sneaker on the seat, the hand, the chair and its legs, wall, baseboard, "
     "socket, carpet tiles, colours. The knee of the missing leg bends over the front edge of the seat and covers that part of the edge; the loose faded blue jeans continue straight down in front of the chair with the same denim, "
     "natural folds at the knee, a wide leg with the hem above the ankle as on the other leg. The foot stands flat on the carpet in front of the chair, pointing a little to the right, in the same worn black canvas high-top sneaker "
     "with a white toe as the one on the seat, plain canvas without any badge. She is 163 cm tall: the shin is as long as her thigh, the sole rests on the carpet between the front legs of the chair, slightly lower in the picture than their feet. "
     "The seat is one even dark grey fabric. Soft contact shadow under the shoe and a faint one from the leg. Real photo, natural texture, no smoothing. No text, no logos, no other objects.")
spec = {"outDir": D + "interview_m_v1", "resolution": "2K", "aspect": "16:9",
        "refs": {"LOW": D + "interview_m_v1/_wide_low.png", "BODY": D + "sheet_v2/MK_body_front_v1c.png"},
        "jobs": [{"label": f"WM-{n}", "aspect": "16:9", "refs": ["LOW", "BODY"], "prompt": f"WM-{n} (label for the list only, do not draw it). " + P} for n in (1, 2)]}
(HERE / "MK_wide06.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
