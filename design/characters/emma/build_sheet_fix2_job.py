# Emma sheet v1, fix 2 (author 02.12): laugh_v2 reads "villainous" - she should laugh only a little,
# holding most of it in. Two attempts. Run: python -I build_sheet_fix2_job.py -> EM_sheet_v1_fix2.json
import json, os, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("s", os.path.join(here, "build_sheet_job.py"))
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
FACE = ("The face must stay exactly as Image 1 even with the expression: the same narrow long face, the same jaw "
        "and chin, the same age 38-40; not rounder, not younger. ")
LAUGH = ("Head and shoulders, front view, a restrained, suppressed laugh: something amused her and she is trying "
         "not to laugh out loud, holding most of it in. Lips stay together or only slightly parted, the corners "
         "of the mouth pulled up and pressed, a small breath of laughter through the nose, cheeks lifted a little, "
         "eyes softened and crinkled at the corners, glance dropping down and slightly to the side, head tilted "
         "down a touch. Warm, a little embarrassed, human. Not a wide grin, no big row of teeth, not smug, not "
         "sinister, not a villain's smile. ")
jobs = [s.job(f"EM_expr_laugh_v3_{n}", s.LOCK + FACE + s.STUDIO_HEAD + LAUGH + s.TOP + s.NOT, "3:4") for n in (1, 2)]
out = {"outDir": s.spec["outDir"], "resolution": "2K", "aspect": "3:4", "refs": {"ANCHOR": s.spec["refs"]["ANCHOR"]}, "jobs": jobs}
path = os.path.join(here, "EM_sheet_v1_fix2.json")
json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
