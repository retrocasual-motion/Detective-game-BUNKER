# Kate, sheet part 2, fixes (4 x 2K, 72 cr.): high - the first one was a glare from below the brows; displeased and tired -
# hardly different from neutral; laugh - other teeth than in speak_v1.
# Run: python -I build_sheet2_fix_job.py -> KT_sheet2_fix_v1.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
S = "E:/Projects/bunker-media/references/characters/kate/sheet_v1/"
LOCK = ("Image 1 shows the woman. Keep her facial features exactly the same as Image 1: face shape, jaw and chin, brown "
        "eyes, thick straight red-brown eyebrows, nose, mouth, ears, the same freckles, the same auburn-red hair with the "
        "soft side-swept fringe and the low bun. Age 36. The skin between the eyebrows is smooth and flat: no crease, no "
        "dent. Fair skin with pores and uneven tone, no make-up, no smoothing. ")
HEAD = ("Identity reference photograph, neutral light grey seamless studio background, the same soft even light as Image 1, "
        "85mm lens, sharp, unretouched, head and shoulders, the same size of the head as in Image 1. ")
TOP = "The same moss green fine-knit sweater over a white T-shirt. "
NOT = "No earrings, no necklace, no glasses, no pen, no hairpins, no text, no logos."


def job(label, prompt, refs=("ANCHOR",)):
    return {"label": label, "aspect": "3:4", "refs": list(refs),
            "prompt": f"{label} (label for the list only, do not draw it). " + LOCK + HEAD + prompt + TOP + NOT}


jobs = [
    job("KT_head_high_v2", "HIGH ANGLE: the camera hangs near the ceiling in front of her and looks steeply down, 45 degrees. "
        "She does not know about it: she looks straight ahead along the floor of the room, NOT at the camera, the head is "
        "held level. So we see mostly the top of her head and the hair parting, the forehead, the upper eyelids with the "
        "eyes cast below the lens, the nose from above covering part of the mouth, a small foreshortened chin, the tops of "
        "both shoulders and the grey floor behind her. Relaxed, calm face. "),
    job("KT_expr_displeased_v2", "Front view. She has just heard something she strongly disagrees with and holds back an "
        "answer: lips pressed tight and thin, one corner of the mouth pulled sideways, chin slightly tensed, head drawn a "
        "little back and tilted, one eyebrow raised, a cool direct look. It must read clearly at a glance as disapproval. "
        "The eyebrows are not drawn together. "),
    job("KT_expr_tired_v2", "Front view. The end of a night without sleep: upper eyelids half lowered, eyes a little red "
        "and watery from tiredness, soft shadows under them, the face slack, lips slightly parted on an exhale, the head "
        "sunk a little to one side, shoulders dropped, several strands fallen out of the bun, the gaze down and past the "
        "camera. It must read clearly at a glance as tiredness. No tears. "),
    job("KT_expr_laugh_v2", "Front view. She laughs shortly and warmly at a joke made beside the camera, eyes slightly to "
        "the side, narrowed, small lines at the outer corners, cheeks lifted, head tipped a little back; a real laugh, not "
        "a posed smile. Her teeth are exactly the teeth of Image 2: the same even natural off-white front teeth standing "
        "close together, no gap between them, not yellow. ", ("ANCHOR", "SPEAK")),
]
spec = {"outDir": S[:-1], "resolution": "2K", "aspect": "3:4",
        "refs": {"ANCHOR": S + "KT_anchor_v1_2k.png", "SPEAK": S + "KT_expr_speak_v1.png"}, "jobs": jobs}
(HERE / "KT_sheet2_fix_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
