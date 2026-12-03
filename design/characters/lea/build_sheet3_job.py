# Lea, sheet, the rest.  Run: python build_sheet3_job.py a|b -> LE_sheet3a_v1.json (3 x 18 cr.) / LE_sheet3b_v1.json (4 x 18 cr., needs a)
import json, sys
from build_sheet_job import BODY, EYES, HAIR, HEAD, HERE, LOCK, S, SCARF, SHIRT, job

TEETH = ("Her teeth are the teeth of Image 2: the same even natural off-white upper front teeth standing close together. Only the upper "
         "row is seen, the lower teeth are completely hidden behind the lower lip, between them the dark of the mouth. ")
J = {"a": [
    job("LE_head_profL_v3", LOCK + HAIR + HEAD + "A STRICT side profile: the camera exactly perpendicular to her gaze, nose pointing to the "
        "LEFT edge of the frame, only one eye seen. Image 2 shows her at three-quarters: the same nose - straight, slim, of ordinary "
        "medium length, with a small neat tip that does not stick out far; soft full lips, a delicate chin, a clear jaw line. A "
        "beautiful natural profile. Hair tucked behind the ear. " + SHIRT + SCARF, refs=("ANCHOR", "L34")),
    job("LE_expr_laugh_v1", LOCK + HAIR + HEAD + "Front view. She laughs shortly and quietly at a joke made beside the camera, taken by "
        "surprise: eyes slightly to the side, narrowed, small lines at the outer corners, cheeks lifted, head tipped a little; a real "
        "laugh, not a posed smile. Only the upper row of even natural off-white teeth standing close together is seen. " + SHIRT + SCARF),
    job("LE_expr_displeased_v2", LOCK + HAIR + HEAD + "Front view. She has heard something untrue and does not believe it, and says nothing: "
        "the lips closed and pressed thinner, one corner of the mouth drawn slightly in, the chin a little raised, the face turned a few "
        "degrees to the side while the eyes stay on the lens, narrowed a little, cold and attentive. It must read at a glance as quiet "
        "disapproval, acted with restraint. The forehead smooth, both eyebrows level and far apart. " + SHIRT + SCARF)],
     "b": [
    job("LE_expr_speak_v3", LOCK + HAIR + EYES + HEAD + "Front view, she is speaking quietly, mid-word, the mouth open about a centimetre. "
        + TEETH + "Attentive, eyes into the lens. " + SHIRT + SCARF, refs=("ANCHOR", "LAUGH")),
    job("LE_expr_speak34_v1", LOCK + HAIR + EYES + HEAD + "Three-quarter view, her nose pointing to the left edge of the frame, she is speaking "
        "to someone beside the camera, mid-word, quietly. " + TEETH + "Image 3 shows her in the same three-quarter view. " + SHIRT + SCARF,
        refs=("ANCHOR", "LAUGH", "L34")),
    job("LE_head_profR_v1", LOCK + HAIR + HEAD + "A STRICT side profile, her nose pointing to the RIGHT edge of the frame, only one eye seen. "
        "Image 2 shows her other profile: the same line of forehead, nose, lips and chin. The hair on this side hangs loose and covers the "
        "ear. The scarf knot is on the far side and is not seen from here. " + SHIRT + SCARF, refs=("ANCHOR", "PROF")),
    job("LE_body_side_v1", LOCK + HAIR + BODY + "Image 2 shows the same woman standing: keep the same clothes, shoes, figure and the same size of "
        "the head against the body. Exact side view of the whole body, her nose pointing to the left edge of the frame, the face as in "
        "Image 3. " + SCARF, "2:3", ("ANCHOR", "BODY", "PROF"))]}
if __name__ == "__main__":
    p = sys.argv[1]
    refs = {"ANCHOR": "LE_anchor_v1_2k", "L34": "LE_head_34L_v1"}
    if p == "b":
        refs |= {"LAUGH": "LE_expr_laugh_v1", "PROF": "LE_head_profL_v2c", "BODY": "LE_body_front_v1"}
    spec = {"outDir": S[:-1], "resolution": "2K", "aspect": "3:4", "refs": {k: S + v + ".png" for k, v in refs.items()}, "jobs": J[p]}
    (HERE / f"LE_sheet3{p}_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
