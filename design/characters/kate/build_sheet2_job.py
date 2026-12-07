# Kate, sheet part 2 (phases 2-4 of CHARACTER_SHEET_PROCESS.md): the remaining views and expressions, 2K, 8 x 18 cr.
# Height and weight - SCALE.md (169 cm, 62 kg). The medical bag: take it from the roll 04 frame, not generated here.
# Run: python -I build_sheet2_job.py -> KT_sheet2_v1.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
S = "E:/Projects/bunker-media/references/characters/kate/sheet_v1/"
LOCK = ("Image 1 shows the woman. Keep her facial features exactly the same as Image 1: face shape, jaw and chin, "
        "brown eyes, thick straight red-brown eyebrows, nose, mouth, ears, the same freckles in the same places and "
        "density, the same auburn-red hair with the soft side-swept fringe. Age 36. The skin between the eyebrows is "
        "smooth and flat: no crease, no dent. Fair skin with pores and uneven tone, no make-up, no smoothing. ")
BUN = ("Hair gathered into a low loose bun at the nape, a little toward her right side, held by a plain dark hair "
       "elastic, a few short strands loose by the ears. ")
HEAD = ("Identity reference photograph for a character sheet. Neutral light grey seamless studio background, the same "
        "soft even frontal light as Image 1, no dramatic shadows, 85mm lens, sharp focus, very high detail of real "
        "skin, unretouched. Head and shoulders, the head about 38 percent of the picture height. ")
TOP = "Plain fine-knit crew-neck sweater in muted moss green over a white T-shirt, worn for years, clean. "
BODY = ("Full-length identity reference photograph, head to shoes fully in frame with space above and below, the camera "
        "at chest height, 50mm lens, neutral light grey seamless studio, soft even light, everything sharp, unretouched. "
        "Image 2 shows the same woman standing: keep the same clothes, shoes, figure and the same size of the head "
        "against the body. She is 169 cm tall, 62 kg, ordinary healthy build, narrow shoulders. Standing freely, arms "
        "relaxed at her sides, empty hands. " + TOP + "The knitted sleeves are pushed up to the middle of the forearms "
        "(pushed, bunched knit, not rolled or folded). Dark grey plain trousers, plain worn dark flat shoes. On the left "
        "wrist a thin dark watch strap with the buckle on the outer side; no watch dial is seen. ")
NOT = "No earrings, no necklace, no rings, no glasses, no pen or pencil, no hairpins, no badge, no text, no logos."


def job(label, prompt, aspect="3:4", refs=("ANCHOR",)):
    return {"label": label, "aspect": aspect, "refs": list(refs),
            "prompt": f"{label} (label for the list only, do not draw it). " + prompt + NOT}


jobs = [
    job("KT_head_profL_v1", LOCK + HEAD + "Exact side profile, her nose pointing to the LEFT edge of the frame: the left "
        "ear, the fringe, the line of nose, lips and chin, the low bun at the nape in profile. Image 2 shows her other "
        "profile: the same nose line, the same bun and hair colour. " + TOP, refs=("ANCHOR", "SIDE")),
    job("KT_head_high_v1", LOCK + BUN + HEAD + "The camera is above her, looking down at about 35 degrees, as from a "
        "security camera on a ceiling but sharp: the top of the head and the parting, forehead, freckled nose; she looks "
        "straight ahead, not up at the lens, calm. " + TOP),
    job("KT_expr_laugh_v1", LOCK + BUN + HEAD + "Front view, she is laughing at something said beside her: an honest short "
        "laugh, mouth open, ordinary slightly uneven teeth, eyes narrowed with small lines at the outer corners, cheeks "
        "lifted; not a posed smile. " + TOP),
    job("KT_expr_displeased_v1", LOCK + BUN + HEAD + "Front view, quietly displeased: lips pressed together, one corner "
        "pulled in, eyelids a little lowered, eyes into the lens; she does not agree but says nothing. The eyebrows stay "
        "apart and level, the skin between them smooth. " + TOP),
    job("KT_expr_tired_v1", LOCK + BUN + HEAD + "Front view, tired after a bad night: heavier eyelids, slight shadows "
        "under the eyes, the mouth soft and closed, a few more strands out of the bun, gaze slightly past the lens. No "
        "tears, no drama. " + TOP),
    job("KT_expr_speak34_v1", LOCK + BUN + HEAD + "Three-quarter view, her nose pointing to the right edge of the frame, "
        "she is speaking to someone beside the camera, caught mid-word, warm and quick, head slightly tilted. Image 2 "
        "shows her in the same three-quarter view. " + TOP, refs=("ANCHOR", "R34")),
    job("KT_body_34_v1", LOCK + BUN + BODY + "Three-quarter view, body turned 45 degrees, her nose pointing to the right "
        "edge of the frame. ", "2:3", ("ANCHOR", "BODY", "R34")),
    job("KT_body_side_v1", LOCK + BUN + BODY + "Exact side view of the whole body, her nose pointing to the right edge of "
        "the frame. ", "2:3", ("ANCHOR", "BODY", "SIDE")),
]
spec = {"outDir": S[:-1], "resolution": "2K", "aspect": "3:4",
        "refs": {"ANCHOR": S + "KT_anchor_v1_2k.png", "SIDE": S + "KT_head_profR_v1.png",
                 "R34": S + "KT_head_34R_v1.png", "BODY": S + "KT_body_front_v1p.png"}, "jobs": jobs}
(HERE / "KT_sheet2_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
