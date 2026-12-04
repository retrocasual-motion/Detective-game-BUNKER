# Richard Hale, round 3 (author 04.12: about 55, more lines, not kind, not cheerful - a man with a trauma: his daughter died in a crush, he could not hold her hand). 10 faces, 8 cr each.
import json, pathlib
P = ("{k} (label for the list only, do not draw it). Dramatic film casting portrait, close, head and shoulders, of an unknown American man of 55, a one-of-a-kind private face that does not resemble any actor, politician or public figure. "
     "Twenty years ago his little daughter died in a panicking crowd: he held her hand and could not keep it. Since then he has lived only for his work and decides for others without asking. It is all in the eyes: heavy, sleepless, grief turned into will. He does not smile, he is not friendly and not a villain: closed, hard, wounded, magnetic. {t} "
     "Grey hair combed back, clean-shaven. A face lived through: deep lines from the nose to the mouth, horizontal forehead lines, creases and tired folds under the eyes, slightly hollow cheeks, skin no longer tight at the jaw. Real matte skin with natural texture, even in colour: no freckles, moles, spots or dots. Chin without a cleft. No vertical groove between the eyebrows. "
     "Dark expensive suit jacket, {s} shirt, collar open, no tie. {p} Plain dark grey wall, one soft window light from the left, half of the face in shadow, 85mm lens, sharp eyes, muted natural colours. No glasses, no beard, no jewellery, no text, no logos.")
T = [("Long bony face, deep-set grey eyes, strong straight nose, thin lips.", "white", "Looks straight into the lens, lips closed, waiting for you to finish."),
     ("Broad heavy face, thick dark eyebrows, brown eyes, big nose, iron-grey hair.", "dark grey", "Looks from under the brows, very still."),
     ("Lean hawk-like face, aquiline nose, pale blue eyes, silver hair thinning at the temples.", "white", "Looks slightly past the camera, somewhere else."),
     ("Square worn face, broken nose, hooded eyes, coarse grey hair with darker parts, large ears.", "black", "Direct, almost a challenge."),
     ("Wavy steel-grey hair, dark brows, dark wet eyes, long nose, expressive mouth pressed together.", "white", "Holding back something he will not say."),
     ("Northern face, high cheekbones, light lashes, ice-grey eyes, ash hair, long upper lip.", "pale grey", "Cold calm, red rims of sleepless eyes."),
     ("Olive skin, black eyebrows, black-brown eyes, grey hair combed back tight, heavy lower lip.", "white", "Head a little lowered, eyes up."),
     ("Intellectual narrow face, hollow temples, green-grey eyes of different depth, crooked nose, dark grey longer hair.", "dark blue", "Listening to a distant sound."),
     ("Massive head, low straight brows, small piercing eyes, short thick grey hair pushed back, strong cheekbones.", "white", "Has already decided."),
     ("Once very handsome face that has burnt out, dark blue eyes, deep folds at the mouth, grey hair with a wave.", "light blue", "Looks at you and sees someone else.")]
jobs = [{"label": f"RM{n}", "model": "nb2", "prompt": P.format(k=f"RM{n}", t=t, s=s, p=p)} for n, (t, s, p) in enumerate(T, 1)]
(pathlib.Path(__file__).parent / "RH_types3.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/richard/types_v3", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
