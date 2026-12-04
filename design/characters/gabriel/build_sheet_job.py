# Gabriel's sheet, 2K, 13 x 18 cr. The T-shirt is always generated blank: the lettering of the workshop is put on by code.
import json, pathlib
C = "E:/Projects/bunker-media/references/characters/gabriel/"
ID = ("Image 1 shows the man. Keep his face exactly, a strict likeness: face shape, cheekbones, nose, mouth, dark eyebrows, brown eyes, short black hair with a few grey hairs at the temples, warm brown skin. 34 years old, not older, shaved with a hint of stubble. Smooth between the eyebrows, no crease, no dent. Real matte skin with fine pores, not smoothed, not oily, no shine. ")
HD = ("Identity reference photograph for a character sheet. Neutral light grey seamless background, very soft window light from the front left, 85mm lens, tack sharp, real skin and hair, unretouched. Head and shoulders, the head about 40 percent of the picture height. The same plain faded mustard-yellow cotton T-shirt. ")
NO = " No beard, no moustache, no glasses, no earrings, no chain, no moles, no tattoo, no watch, no rings, no print on the T-shirt, no text, no logos."
BD = ("Full-length identity reference photograph, head to shoes fully in frame with space above and below, camera at chest height, 50mm lens, neutral light grey seamless studio, soft even light, everything sharp, unretouched. He is 173 cm tall, 77 kg, sturdy, with broad shoulders and strong forearms, an ordinary worker's build, not a bodybuilder; his height is seven and a half heads. A modest, friendly stance, arms hanging, hands open. "
      "Clothes as in Image 2: plain faded mustard-yellow T-shirt with the short sleeves rolled up once, worn blue jeans, old brown leather work boots. One beige sticking plaster around his LEFT index finger and nowhere else. Five fingers on each hand. ")
H = {"head_34L": "Three-quarter view, his face turned toward the LEFT edge of the frame by 45 degrees, eyes follow the face direction.",
     "head_34R": "Three-quarter view, his face turned toward the RIGHT edge of the frame by 45 degrees, eyes follow the face direction.",
     "head_profL": "Exact 90 degree side profile, only one eye visible, his nose pointing to the LEFT edge of the frame.",
     "head_profR": "Exact 90 degree side profile, only one eye visible, his nose pointing to the RIGHT edge of the frame.",
     "head_back34": "Seen from behind, three-quarter back view: short neat nape, an ear, a little of the cheek and jaw, the T-shirt collar.",
     "head_high": "The camera hangs near the ceiling in front of him and looks steeply down, 50 degrees, like a security camera but sharp: mostly the top of the head, the face strongly foreshortened, shoulders, the toes of his boots far below. He looks straight ahead, not at the camera.",
     "expr_speak": "Front view, caught mid-word in a polite short sentence: mouth a little open, only the edges of natural slightly uneven upper teeth visible, kind eyes into the lens.",
     "expr_smile": "Front view, a warm shy real smile with a little of the natural upper teeth, the eyes narrow a little. Not an advertising grin.",
     "expr_worry": "Front view, quiet worry about somebody close: the eyes a little wider and sad, lips pressed softly; the eyebrows stay level, the forehead smooth.",
     "expr_fear": "Front view, fear he tries to hide: the eyes wide and fixed a little past the camera, lips slightly parted, the neck tense, the skin a little paler; no grimace."}
jobs = [{"label": f"GB_{k}_v1", "refs": ["ANCHOR"], "prompt": f"GB_{k}_v1 (label for the list only, do not draw it). " + ID + HD + v + NO} for k, v in H.items()]
jobs += [{"label": f"GB_{k}_v1", "aspect": "2:3", "refs": ["ANCHOR", "CLOTHES"], "prompt": f"GB_{k}_v1 (label for the list only, do not draw it). " + ID + BD + v + NO} for k, v in
         {"body_front": "Front view, facing the camera.", "body_34": "Three-quarter view, body turned toward the left edge of the frame."}.items()]
jobs += [{"label": "GB_hands_v1", "aspect": "4:3", "refs": ["ANCHOR"], "prompt": "GB_hands_v1 (label for the list only, do not draw it). The hands and forearms of the man in Image 1. Close-up identity reference photograph, plain light grey table, soft even daylight, 100mm macro lens, sharp, unretouched. "
          "He sits opposite the camera: both bare forearms come in from the TOP edge, palms down, fingers pointing to the BOTTOM. Big sinewy hands of a 34-year-old carpenter, warm brown skin, strong fingers with slightly thick joints, faint veins, short clean nails with a trace of dirt under two of them, dry skin on the knuckles. "
          "One beige fabric sticking plaster around the index finger of his LEFT hand, which is on the RIGHT side of the picture. No other plasters, no scars, no spots. Exactly five fingers on each hand. No watch, no rings, no text."}]
(pathlib.Path(__file__).parent / "GB_sheet_v1.json").write_text(json.dumps({"outDir": C + "sheet_v1", "resolution": "2K", "aspect": "3:4", "refs": {"ANCHOR": C + "sheet_v1/GB_anchor_v1_2k.png", "CLOTHES": C + "outfits_v1/GW6.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), len(jobs) * 18)
