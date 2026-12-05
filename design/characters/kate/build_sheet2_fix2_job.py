# Kate, sheet part 2, second fixes (2 x 2K, 36 cr.): displeased_v2 was a caricature with a crease, tired_v2 looked ill.
# Run: python -I build_sheet2_fix2_job.py -> KT_sheet2_fix2_v1.json
import json, pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_sheet2_fix_job import HERE, S, job

jobs = [
    job("KT_expr_displeased_v3", "Front view. A restrained disapproval, acted the way a good film actor does it, with very "
        "little: the lips are closed and slightly pressed, the corners of the mouth a little down, the head turned a few "
        "degrees away while the eyes stay on the lens, a level, cool, unconvinced look, lower eyelids slightly tightened. "
        "The forehead is completely relaxed and smooth, both eyebrows stay level and far apart as in Image 1; the chin is "
        "smooth, not wrinkled. "),
    job("KT_expr_tired_v3", "Front view. Ordinary tiredness at the end of a long shift, she is healthy and awake: eyes open "
        "but soft, upper eyelids only slightly heavier than in Image 1, light shadows under the eyes, the mouth closed and "
        "relaxed, a faint kind half-smile, the gaze resting a little below the camera, shoulders a little dropped, two or "
        "three more strands out of the bun. "),
]
spec = {"outDir": S[:-1], "resolution": "2K", "aspect": "3:4", "refs": {"ANCHOR": S + "KT_anchor_v1_2k.png"}, "jobs": jobs}
(HERE / "KT_sheet2_fix2_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
