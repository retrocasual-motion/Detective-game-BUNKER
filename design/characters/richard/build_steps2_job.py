# Newspaper photo of 14.12.1987, round 2: complete emptiness right after the crush on the narrow stairway to the car park. Black-and-white press photos, nb2, 5 x 8 cr.
import json, pathlib
C = "E:/Projects/bunker-media/references/characters/richard/"
P = ("{l} (label for the list only, do not draw it). Real black-and-white news photograph by a local newspaper photographer, Saturday 12 December 1987, American suburb, Kodak Tri-X 400 pushed, honest grain, deep greys, slightly imperfect reportage framing, {v} "
     "Place: the narrow stairway that leads from a side exit of a shopping centre down to the car park: {s} An hour ago a crowd ran down here in panic, people died, and his nine-year-old daughter was one of them. He held her hand and could not keep it. "
     "The man of Image 1, 33 years old, sits on these steps. {p} "
     "He is completely emptied: he does not cry, does not act, does not pose; the face is slack and grey, the eyelids heavy, the mouth a little open, the eyes see nothing, as if he has not yet understood. He does not notice the photographer. "
     "His face is clearly seen and is recognised at first sight as the man of Image 1: long straight nose, straight level eyebrows, light eyes, thick dark wavy hair, now dishevelled over the forehead. The head takes about a quarter of the picture height. "
     "Open dark wool winter coat pulled off one shoulder, white shirt with a torn-off upper button, no tie. Ordinary body proportions. Five fingers on each hand. No blood, no bodies, no readable text, no signs, no logos, no border.")
S1 = "straight flight of worn concrete steps between two close brick walls, a steel pipe handrail, a bare fluorescent tube above, the bright winter daylight of the car park at the bottom."
S2 = "outdoor concrete steps along a blank brick wall of the shopping centre, steel pipe handrail, thin dirty snow at the edges, parked 1980s cars far behind, out of focus."
V = [("taken from below with a 50mm lens.", S1 + " On the steps around him lie things people lost: a single shoe, a woollen scarf, crushed paper shopping bags, Christmas wrapping paper.", "He sits in the middle of the flight, alone, arms lying on his knees, both hands open and empty."),
     ("taken from the side through the handrail with an 85mm lens, close.", S1, "He looks down at the open palm of his right hand, the hand that held her; the other hand hangs. Face in three-quarter view."),
     ("taken with an 85mm lens from a few steps away.", S2, "Firemen and a policeman walk past him, only their blurred legs and coats in the foreground and behind; everything moves, only he is still. A grey blanket that somebody laid over his shoulders is slipping off. He looks straight ahead through everybody."),
     ("taken after dark with a direct on-camera flash, hard light on his face, the background falls into black.", S2, "He sits against the brick wall, the back of the head leaning on it, the face toward the camera, the hands lie forgotten on the steps."),
     ("taken with an 85mm lens, from slightly below.", S1, "He sits bent forward and holds in both hands a small child's knitted mitten; he does not look at it, he looks ahead into nothing.")]
jobs = [{"label": f"RT-{i}", "model": "nb2", "ref": C + "sheet_v1/face_young.png", "prompt": P.format(l=f"RT-{i}", v=v, s=s, p=p)} for i, (v, s, p) in enumerate(V, 1)]
(pathlib.Path(__file__).parent / "RH_steps2.json").write_text(json.dumps({"outDir": C + "steps_v2", "aspect": "3:2", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
