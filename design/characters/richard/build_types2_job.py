# Richard Hale, round 2 (author 04.12: early fifties, no notch in the chin, no dots on the skin). 14 faces.
import json, pathlib
P = ("{k} (label for the list only, do not draw it). Casting portrait for a serious film, head and shoulders, of an unknown American man of 51, a one-of-a-kind private face that does not resemble any actor, politician or public figure. A founder people follow: bright, charming, certain he is doing good, with an old grief he never mentions. {t} "
     "In his prime, fit and youthful for his age, attractive in a natural human way; only light lines at the eyes. Hair combed back, clean-shaven. Clean even healthy skin with a fine natural texture: no freckles, no moles, no spots, no dots, no blotches. Smooth rounded chin. Smooth between the eyebrows. "
     "Dark expensive jacket, open-collar {s} shirt without a tie. {p} Plain light grey wall, soft window light from the left, 85mm lens, sharp eyes, natural colours. No glasses, no beard, no jewellery, no text, no logos.")
T = [("Dark hair greying only at the temples, an angular face, clear grey eyes, a straight nose.", "white", "The trace of a smile, fully focused on you."),
     ("Thick salt-and-pepper hair with loose volume, warm brown eyes, strong dark eyebrows, a wide expressive mouth.", "pale blue", "Relaxed, has just laughed."),
     ("Dark blond hair turning silver, light blue eyes, a lean sportsman's face, high cheekbones.", "white", "Calm direct look, slightly raised chin."),
     ("Black hair with one silver streak from the forehead, pale skin, deep dark eyes, a thin refined nose.", "black", "Attentive, unreadable, gentle."),
     ("Chestnut hair with grey sides, hazel eyes with soft lids, a broad open friendly face, a strong neck.", "light grey", "Kind half-smile, trustworthy."),
     ("Short silver hair, tanned skin, bright eyes, dark lashes, a sculpted face that looks younger than the hair.", "white", "Three-quarter turn, eyes on the lens, amused."),
     ("Wavy dark grey hair reaching the ears, an artistic long face, green-grey eyes, a slightly crooked nose.", "dark blue", "Thoughtful, listening."),
     ("Greying dark hair with a high widow's peak, almond-shaped dark eyes, Mediterranean features, full lips.", "white", "Quiet confidence, lips closed.")]
jobs = [{"label": f"RK{n}", "model": "nb2", "prompt": P.format(k=f"RK{n}", t=t, s=s, p=p)} for n, (t, s, p) in enumerate(T, 1)]
jobs += [{"label": f"RK{n}", "model": "seedream", "prompt": P.format(k="", t=t, s=s, p=p).replace(" (label for the list only, do not draw it). ", "")} for n, (t, s, p) in enumerate((T[0], T[1], T[2], T[4], T[5], T[6]), 9)]
(pathlib.Path(__file__).parent / "RH_types2.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/richard/types_v2", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
