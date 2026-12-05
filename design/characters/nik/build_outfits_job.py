# Nik: clothes, pose and tattoo with the chosen face NK39 (one scar). nb2 with a reference.
import json, pathlib
R = "E:/Projects/bunker-media/references/characters/nik/types_v1/NK39_scar1.png"
P = ("New photograph of exactly the same man as in the reference image: identical face, bone structure, nose, mouth, dark eyebrows, grey-blue eyes, short dark hair with first grey at the temples, weathered real skin, tired steady eyes, hard closed expression, no smile. Exactly one scar on the whole face: the single thin pale line above his left eyebrow (right side of the picture); the rest of the forehead is clean. "
     "He is 39, 178 cm, 80 kg, dense strong build, straight military bearing. Seated on a plain grey office chair, framed from the top of the head to the knees, camera at eye level, looks straight into the lens. {c} {p} "
     "On his left forearm an old army tattoo, small, one colour, blurred and faded to grey-blue after twenty years: {t}; no letters. On a thin steel ball chain at the neck two small round worn steel identity discs, blank. Clean strong working hands, five fingers each. "
     "Plain empty grey-lilac wall, single soft window light from the left, soft shadow on the wall. No watch, no rings, no glasses, no beard, no logos, no text. Natural colour, real fabric with washed seams.")
J = [("Open faded dark-olive cotton overshirt with rolled sleeves over a washed black T-shirt, dark grey canvas trousers.", "Leans forward, elbows on knees, hands loosely clasped between them.", "a swallow"),
     ("Heavy plain off-white T-shirt, slightly worn collar, dark olive canvas trousers.", "Sits upright and still, right hand closed around his left wrist in his lap.", "a swallow"),
     ("Charcoal waffle-knit henley, two buttons open, sleeves pushed up, black jeans.", "Leans back, shoulders square, left forearm resting on his thigh, right hand a loose fist on the other.", "a dagger with a laurel wreath"),
     ("Faded navy work shirt, open collar, sleeves rolled above the elbow, stone-grey canvas trousers.", "Forearms on thighs, fingertips together, head slightly lowered.", "a compass star"),
     ("Open worn brown waxed-canvas jacket with pushed-up sleeves over a grey T-shirt, dark jeans.", "Feet planted wide, forearms on thighs, hands hanging down relaxed.", "a dagger with a laurel wreath"),
     ("Dark bottle-green fine wool jumper with pushed-up sleeves, a grey T-shirt showing at the neck, dark trousers.", "Upright, one hand covering the other fist in his lap.", "a compass star")]
jobs = [{"label": f"NW{n}", "model": "nb2", "ref": R, "prompt": P.format(c=c, p=p, t=t)} for n, (c, p, t) in enumerate(J, 1)]
(pathlib.Path(__file__).parent / "NK_outfits.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/nik/outfits_v1", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
