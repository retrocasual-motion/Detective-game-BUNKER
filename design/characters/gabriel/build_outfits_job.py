# Gabriel (face GB9): clothes and pose try-outs on the chair of the interview room. The real seated size comes from Adam on the same chair. nano-banana-2, 8 cr.
import json, pathlib
C = "E:/Projects/bunker-media/references/characters/"; R = [C + "nik/interview_m_v1/_adam.png", C + "gabriel/types_v1/GB9.png"]
P = ("Edit Image 1. Replace the seated man with the man from Image 2: the same face, short wavy black hair with a few grey hairs at the temples, warm brown skin, clean-shaven. He is 173 cm, strong, with broad shoulders and a strong neck; he is a little shorter than the man in Image 1, natural proportions, legs neither long nor thick. "
     "Keep the room, the camera, the light, and the armless chair exactly the same size and in the same place. He sits in the exact middle of the seat, the black chair legs and the back posts stay visible on both sides of him. No armrests. "
     "Clothes: {c} The T-shirt is old, soft and faded from many washes, with no print. {p} Big sinewy working hands, veins, short nails, one beige sticking plaster around the left index finger. "
     "Gentle polite face, attentive eyes, looks into the camera. The skin between the eyebrows is smooth. Natural skin, not smoothed. No jewellery, no chain, no watch, no beard, no text, no logos.")
A = "Both hands rest on his thighs, the fingers slightly spread, the back straight, a little shy, like a guest."
B = "He leans forward a little, the forearms on his thighs, rubbing the plaster on his finger with the other hand."
D = "One hand rests on his thigh, the other is raised at chest height in a small friendly wave to the camera, a warm closed-lip smile."
V = [("a faded forest-green T-shirt with the short sleeves rolled up once, dark work trousers, worn tan work boots.", A),
     ("a faded mustard-yellow T-shirt under an open light-blue denim work shirt with sleeves rolled above the elbows, dark grey trousers, worn boots.", B),
     ("an off-white faded T-shirt under an open sage-green work shirt with sleeves rolled above the elbows, sand-coloured work trousers, worn boots.", A),
     ("a faded cobalt-blue T-shirt with the short sleeves rolled up once, sand-coloured carpenter trousers, worn boots.", D),
     ("a faded green T-shirt under an open cream canvas shirt with sleeves rolled above the elbows, blue jeans, worn boots.", B),
     ("a faded mustard-yellow T-shirt with the short sleeves rolled up once, blue jeans, worn boots.", D)]
jobs = [{"label": f"GW{n}", "model": "nb2", "ref": R, "prompt": P.format(c=c, p=p)} for n, (c, p) in enumerate(V, 1)]
(pathlib.Path(__file__).parent / "GB_outfits.json").write_text(json.dumps({"outDir": C + "gabriel/outfits_v1", "aspect": "4:5", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
