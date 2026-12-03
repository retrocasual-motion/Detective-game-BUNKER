# Mika, face L6 chosen by the author (04.12): three hairstyles in full length in 4 outfits (MO-A...D, 4K, 24 cr each), and seated in the interview room
# with a pen (RS-1/2/4, 2K, 18 cr each). Total 150 cr. Run: python build_outfits_job.py -> MK_outfits.json
import json, pathlib
HERE = pathlib.Path(__file__).parent
C = "E:/Projects/bunker-media/references/"
S = C + "characters/mika/sheet_v2/L6-"
FACE = ("She is 29, an adult with a slightly leaner, more experienced face than in the references, the same eyes, eyebrows, nose and lips; natural unpainted lips, calm poker face, sly eyes. "
        "Height 163 cm, 54 kg, ordinary slim build, natural proportions, not a fashion model. ")
HANDS = "Short nails with black polish, two thin silver rings on the right index and middle fingers, a cheap ballpoint pen in the right hand. "
REAL = ("Real unretouched photograph, RAW file, true detail in weave, seams, folds, hair and skin, fine grain; clothes are worn and ordinary, clean, of the year 2008. "
        "Not smoothed, not 3D, not an illustration. No glasses, no bag, no necklace, no text, no logos, no red or turquoise. ")
W = {"A": "an oversized washed-black hooded sweatshirt with the sleeves pushed up to the elbows, white T-shirt showing at the neck, loose faded blue jeans with turned-up hems, worn black canvas high-top sneakers with white toes",
     "B": "a worn soft black leather biker jacket, unzipped, over a grey marl hooded sweatshirt with the hood out, slim faded black jeans, worn black canvas high-top sneakers",
     "C": "a thin matte black nylon hooded windbreaker, half-zipped, slightly too big, gathered cuffs pushed up, over a grey T-shirt, wide stone-grey cargo trousers, worn grey running shoes",
     "D": "a big second-hand men's flannel shirt in muted navy and grey check, open, sleeves rolled, over a black hooded sweatshirt, loose black trousers, scuffed black lace-up boots"}
jobs = []
for k, w in W.items():
    jobs.append({"label": f"MO-{k}", "aspect": "16:9", "resolution": "4K", "refs": ["H1", "H2", "H4"], "prompt":
        f"MO-{k} (label for the list only, do not draw it). Costume fitting photograph for a film: the SAME woman shown three times side by side, full length from the top of the hair to the soles, "
        "equal height, standing on the same floor line, filling about 88 percent of the picture height, evenly spaced, not overlapping. Her face is exactly the one from the three references. The three figures differ only in hairstyle: "
        "LEFT - hair from Image 1 (long straight black hair, off-centre parting, no bangs); MIDDLE - hair from Image 2 (long layered hair with see-through bangs); "
        "RIGHT - hair from Image 3 (straight black bob with see-through bangs). "
        f"{FACE}All three wear the same clothes: {w}. Relaxed natural stance, weight on one leg, one hand in a pocket, looking at the camera. {HANDS}"
        f"Plain light neutral grey studio wall and floor, soft even daylight, 70 mm lens at chest height. {REAL}"})
HAIR = {1: "long straight black hair, off-centre parting, no bangs", 2: "long layered black hair with see-through bangs", 4: "straight black bob with see-through bangs"}
for n, h in HAIR.items():
    jobs.append({"label": f"RS-{n}", "aspect": "16:9", "resolution": "2K", "refs": [f"H{n}", "PLATE"], "prompt":
        f"RS-{n} (label for the list only, do not draw it). The woman from Image 1 (exactly her face and her hair: {h}) waits for an interview to start in 2008. {FACE}"
        "Image 2 is only a small sketch of the place: the same framing, the same plain grey office wall and grey upholstered guest chair with thin black frame, no armrests, in the same spot; photograph this place anew with real texture. "
        "Horizontal medium shot from the front, camera at chest height; she is in the middle, seen from the top of the head to just below the knees, empty wall on both sides; her head, chin to crown, is 19 percent of the picture height. "
        "She sits with one leg crossed over the other at the knee, leaning back, one forearm on the upper knee, idly turning the pen between her fingers, watching the person behind the camera. "
        f"She wears {W['A']}. {HANDS}One large soft light from the front left, outside the frame. Neutral true colours. {REAL}"})
(HERE / "MK_outfits.json").write_text(json.dumps({"outDir": C + "characters/mika/outfits_v1", "resolution": "4K", "aspect": "16:9",
    "refs": {"H1": S + "1.png", "H2": S + "2.png", "H4": S + "4.png", "PLATE": C + "characters/lea/interview_m_v2/_plate_small.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
