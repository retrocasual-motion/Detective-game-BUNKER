# Newspaper photo of 14.12.1987: the man on the steps (young Richard, nobody's name under it). Composition try-outs, nb2, 4 x 8 cr.
import json, pathlib, cv2
C = "E:/Projects/bunker-media/references/characters/richard/"; F = C + "sheet_v1/face_young.png"
cv2.imwrite(F, cv2.resize(cv2.imread(C + "sheet_v1/RHY_anchor_v1_2k.png")[150:1700, 250:1560], (760, 900), interpolation=cv2.INTER_AREA))
P = ("{l} (label for the list only, do not draw it). A real black-and-white press photograph, December 1987, 35mm Tri-X film, available winter daylight, natural grain, taken by a local newspaper photographer from a few metres away, {v} "
     "The man of Image 1, 33 years old, sits alone on the concrete steps of an outdoor stairway that leads from a shopping centre down to the parking lot. It is after a disaster; nothing of it is shown, only his state. {p} "
     "His face must be recognised at first sight as the man of Image 1: the same long straight nose, straight level eyebrows, light eyes, narrow mouth, thick dark wavy hair brushed back, now a little dishevelled. {g} "
     "He wears an open dark wool winter coat, a white shirt without a tie, dark trousers, black leather shoes. Ordinary body proportions, about 186 cm tall, the head not too large. Plain concrete, a steel handrail, a bare wall; the steps are empty. Quiet, respectful, not posed, not theatrical. "
     "Five fingers on each hand. No other people, no blood, no objects on the steps, no signs, no text, no logos, no border.")
V = [("standing lower on the stairs, at the man's eye level, 85mm lens.", "He leans forward, forearms on his knees, hands hanging loose between them.", "His head is raised, he looks past the camera at nothing; the whole face is visible, in three-quarter view."),
     ("standing lower on the stairs, at the man's eye level, 50mm lens, the stairway is seen around him.", "He sits bent a little, elbows on his knees, one hand holds the other.", "He looks straight in the direction of the camera without seeing it; the whole face is visible."),
     ("from the side through the handrail, 85mm lens.", "He sits upright against the wall, hands open on his thighs.", "His face is turned toward the camera by three quarters, the eyes lowered but open."),
     ("from the parking lot below, 105mm lens, the steps rise behind him.", "He sits on one of the lower steps, forearms on his knees, hands empty.", "The head is slightly lowered, the eyes look ahead under the eyebrows; the whole face is visible.")]
jobs = [{"label": f"RS-{i}", "model": "nb2", "ref": F, "prompt": P.format(l=f"RS-{i}", v=v, p=p, g=g)} for i, (v, p, g) in enumerate(V, 1)]
(pathlib.Path(__file__).parent / "RH_steps1.json").write_text(json.dumps({"outDir": C + "steps_v1", "aspect": "3:2", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
