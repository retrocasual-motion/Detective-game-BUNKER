# Emma sheet v1 fixes (author 02.12): laugh (face went rounder/younger) and displeased 3/4 (too weak).
# Run: python -I build_sheet_fix_job.py -> EM_sheet_v1_fix.json
import json, os, importlib.util
spec = importlib.util.spec_from_file_location("s", os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_sheet_job.py"))
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
FACE = ("The face must stay exactly as Image 1 even with the expression: the same narrow long face, hollow under the "
        "cheekbones, the same jaw and chin, the same age 38-40; not rounder, not fuller, not younger. ")
jobs = [
    s.job("EM_expr_laugh_v2", s.LOCK + FACE + s.STUDIO_HEAD +
          "Head and shoulders, front view, a brief genuine laugh she tries to hold back: mouth open, upper teeth "
          "visible, eyes narrowed with fine lines at the corners, cheeks lifted only a little, head tilted down "
          "slightly, natural, not a big grin. " + s.TOP + s.NOT, "3:4"),
    s.job("EM_expr_displeased34_v2", s.LOCK + FACE + s.STUDIO_HEAD +
          "Head and shoulders, three-quarter view, the left side of her face toward the camera, clearly angry with "
          "someone just off camera: eyebrows pulled hard together and down, a short vertical fold between them, "
          "eyes narrowed and fixed, lips pressed thin and tight, jaw set, nostrils tense, chin slightly up. "
          "A cold, hard, unmistakably displeased look, controlled, no shouting, not sad. " + s.TOP + s.NOT, "3:4"),
]
out = {"outDir": s.spec["outDir"], "resolution": "2K", "aspect": "3:4", "refs": {"ANCHOR": s.spec["refs"]["ANCHOR"]}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "EM_sheet_v1_fix.json")
json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
