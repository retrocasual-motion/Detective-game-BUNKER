# Mika, accepted 04.12: face L6, the bob (hair 4), outfit MO-A, the pose of RS-4. Anchor portrait MA-1/2 and the roll 06 frame MF-1/2/3. 4K, 5 x 24 cr.
# Run: python build_final_job.py -> MK_final.json
import json, pathlib
HERE = pathlib.Path(__file__).parent
C = "E:/Projects/bunker-media/references/characters/mika/"
(pathlib.Path(C) / "interview_m_v1").mkdir(exist_ok=True)
SKIN = ("Real unretouched photograph, RAW file, full-frame camera, true detail everywhere, fine natural grain: living skin with visible fine pores and slightly uneven tone, faint lines under the eyes, "
        "natural unpainted muted pink lips, single stray hairs. Not smoothed, not plastic, not 3D, no beauty filter. No glasses, no earrings, no necklace, no moles, no freckles, no make-up. "
        "Smooth between the eyebrows. No text, no logos. Neutral true colours. ")
A = ("Take a NEW studio portrait of exactly the woman from Image 1 (the same face shape, eyes, straight eyebrows, nose, full lips, the same black straight bob just above the shoulders with thin "
     "see-through bangs); Image 2 shows the same woman in another photograph. She is 28, youthful but clearly an adult. Faces the camera, head straight, eyes into the lens, lips closed, calm poker face "
     "with a barely noticeable sly glint. Oversized washed-black hooded sweatshirt with black drawstrings, hood on the back, white T-shirt at the neck. Plain neutral light grey background, soft daylight from "
     "the front left. Head and shoulders, 85 mm at eye level, the head about 45 percent of the picture height. ")
F = ("Photograph Image 1 again as a new sharp 4K frame of the same scene: the same woman, pose, clothes, chair, framing and proportions, the chair frame in exactly the same spot. Her face and hair are exactly those of Image 2. {look} "
     "Her foot stands on the front edge of the seat, the forearm rests on the raised knee, the relaxed right hand holds one ordinary ballpoint pen pointing down; the other forearm lies on the other thigh. "
     "Two hands with five fingers each, two legs. Short nails with slightly chipped black polish. Rings: two separate thin plain silver rings, one on the right index finger and one on the right thumb; NO rings on the "
     "left hand, no ring on any ring finger. Barely noticeable faint smudge of blue ink on the side of the right middle finger. "
     "Washed-black cotton hooded sweatshirt with visible knit texture, lint and folds, sleeves pushed up; faded loose blue jeans with visible denim twill, seams, worn knees; white T-shirt hem showing a little; worn "
     "black canvas high-top sneakers without any badge, star or logo: the ankle is plain canvas. The wall is plain painted light cool-grey, smooth, nothing on it, with a soft natural shadow. "
     "One large soft light from the front left, outside the frame. ")
LOOK = {1: "She looks straight into the lens.", 2: "She looks a little past the camera, at the interviewer, exactly as in Image 1.", 3: "She looks straight into the lens, chin slightly down, one corner of the mouth barely raised."}
jobs = [{"label": f"MA-{n}", "aspect": "3:4", "refs": ["FACE", "POSE"], "prompt": f"MA-{n} (label for the list only, do not draw it). " + A + SKIN} for n in (1, 2)]
jobs += [{"label": f"MF-{n}", "aspect": "16:9", "refs": ["POSE", "FACE"], "prompt": f"MF-{n} (label for the list only, do not draw it). " + F.format(look=l) + SKIN} for n, l in LOOK.items()]
(HERE / "MK_final.json").write_text(json.dumps({"outDir": C + "interview_m_v1", "resolution": "4K", "aspect": "16:9",
    "refs": {"FACE": C + "sheet_v2/L6-4.png", "POSE": C + "outfits_v1/RS-4.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
