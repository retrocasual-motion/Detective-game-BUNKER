# Nik in room IS, pose NW1, clothes 1 / 2 / 5 - only to compare him with the other characters side by side. nb2, 3 x 8 cr.
import json, pathlib
C = "E:/Projects/bunker-media/references/"
P = ("Image 1 is a fixed empty set seen through the camera for a medium shot: keep it exactly, the same framing and zoom, grey-lilac wall, the guest chair, light and colour; do not redraw the room, no window in the frame. "
     "Seat the man from Image 2 on that chair in exactly the pose of Image 3: leaning a little forward, forearms on his thighs, hands loosely clasped between his knees, looking straight into the lens, hard, closed, tired. Centred and square to the camera, the frame cuts at his knees. "
     "178 cm, 80 kg, dense build; his head is small in the frame, from chin to crown about 19 percent of the picture height, its top clearly below the top edge. His face is exactly the face of Image 2, with one single thin pale scar above his left eyebrow (right side of the picture). "
     "Clothes: {c} Forearms bare and clean, no tattoo at all. A thin steel ball chain at the neck, mostly hidden under the shirt. Sharp focus on the face, real skin with pores, unretouched documentary video still, soft slightly warm light of the room. Five fingers each. No watch, no rings, no glasses, no beard, no text, no logos.")
J = {1: "open faded dark-olive cotton overshirt with rolled sleeves over a washed black T-shirt, dark grey canvas trousers.",
     2: "heavy plain off-white T-shirt, dark olive canvas trousers.",
     5: "open worn brown waxed-canvas jacket with sleeves pushed up to the elbows over a grey T-shirt, dark jeans."}
R = [C + "locations/interview_set/v1/IS_M_window_empty.png", C + "characters/nik/types_v1/NK39_scar1.png", C + "characters/nik/outfits_v1/NW1.png"]
jobs = [{"label": f"NR{n}", "model": "nb2", "ref": R, "prompt": P.format(c=c)} for n, c in J.items()]
(pathlib.Path(__file__).parent / "NK_room.json").write_text(json.dumps({"outDir": C + "characters/nik/room_v1", "aspect": "16:9", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
