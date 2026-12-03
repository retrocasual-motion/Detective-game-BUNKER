# Lea, video 05 re-shot (04.12): the author - LE_IS_M_v2 looks generated, smoothed, the lower part "like an egg". A chain of edits and
# the smooth plate as Image 1 made it painted. Here a new photograph: RA - anchor + small plate, RB - anchor only, room in words. 4 x 24 cr.
# Run: python build_real05_job.py -> LE_real05.json
import json, pathlib
from PIL import Image

HERE = pathlib.Path(__file__).parent
C = "E:/Projects/bunker-media/references/"
OUT = C + "characters/lea/interview_m_v2"
pathlib.Path(OUT).mkdir(exist_ok=True)
Image.open(C + "locations/interview_set/v1/IS_M_window_empty.png").convert("RGB").resize((800, 450), Image.LANCZOS).save(OUT + "/_plate_small.png")
ROOM_A = ("Image 2 is only a small sketch of the place: the same framing, the same plain grey office wall and the same grey upholstered "
          "guest chair with thin black frame and no armrests, standing in the same spot; photograph this place anew with real texture. ")
ROOM_B = ("Place: a plain painted light cool-grey office wall, nothing on it; a simple grey upholstered guest chair with a low back, thin black "
          "steel frame, no armrests; the chair is centred, the top of its back at the height of her waist. ")
P = ("Real unretouched photograph, shot on a full-frame camera with a 50 mm lens at f/5.6 on a tripod, RAW file, true detail everywhere from "
     "hair to knees, fine natural sensor grain. The woman from Image 1 (exactly her face, hair, eyes, age and skin) waits for an interview "
     "to start in 2009. {room}Horizontal medium shot from the front, the camera at chest height; she is in the middle, seen from the top of "
     "the head down to just below the knees, a lot of empty wall on both sides; her head, chin to crown, is 19 percent of the picture height "
     "and there is some wall above it. "
     "POSE: she sits the way real people sit, back lightly against the chair, one leg crossed over the other at the knee: the upper knee and thigh "
     "point a little to the side, both knees and the gap between the thighs are readable, real anatomy. One hand rests on the upper "
     "knee, the other loosely holds her own forearm. Slim 171 cm, 53 kg. "
     "CLOTHES are worn and ordinary: a loose charcoal grey washed cotton shirt, crumpled at the elbows and at the waist, visible weave, uneven "
     "seams, a little lint, the top button open; faded dark grey-black straight cotton trousers with visible twill texture, sharp "
     "creases fanning out from the hip and behind the knee, seams, slightly lighter worn thighs, never a smooth black shape; an old thin silk "
     "scarf in faded ochre with a thin brown border, small knot on the left side of her neck (right side of the picture), soft crumpled "
     "short ends. "
     "SKIN: hands and face of a living woman of 32: pores, fine lines, knuckle wrinkles, faint veins and tendons, slightly "
     "uneven redness at the fingers, short plain nails. No rings. Calm closed mouth, a quiet hidden sadness in the eyes; smooth between the "
     "eyebrows. LIGHT: one large soft window-like light from the front left, gentle natural shadows on the right side of the face, under "
     "the arms, in the folds and a faint soft one on the wall. Neutral true colours, not purple, not pink. "
     "Not an illustration, not 3D, no airbrushing, no smoothing, no beauty filter. No watch, earrings, necklace, glasses, notebook, "
     "pencil, bag, badge, text or logos.")
jobs = [{"label": f"{k}{n}", "aspect": "16:9", "refs": refs, "prompt": f"{k}{n} (label for the list only, do not draw it). " + P.format(room=room)}
        for k, refs, room in (("RA-", ["ANCHOR", "PLATE"], ROOM_A), ("RB-", ["ANCHOR"], ROOM_B)) for n in (1, 2)]
spec = {"outDir": OUT, "resolution": "4K", "aspect": "16:9",
        "refs": {"ANCHOR": C + "characters/lea/sheet_v1/LE_anchor_v1_2k.png", "PLATE": OUT + "/_plate_small.png"}, "jobs": jobs}
(HERE / "LE_real05.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
