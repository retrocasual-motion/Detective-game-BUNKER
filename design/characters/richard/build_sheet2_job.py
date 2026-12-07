# Richard's sheet, retakes: a true profile and a natural mouth. 2K, 2 x 18 cr.
import json, pathlib
H = pathlib.Path(__file__).parent; s = json.loads((H / "RH_sheet_v1.json").read_text(encoding="utf-8")); j = {x["label"]: x for x in s["jobs"]}
def re(k, old, new):
    x = dict(j[f"RH_{k}_v1"]); assert old in x["prompt"]; x["prompt"] = x["prompt"].replace(old, new).replace(f"RH_{k}_v1", f"RH_{k}_v2"); x["label"] = f"RH_{k}_v2"; return x
s["jobs"] = [re("head_profL", "Exact 90 degree side profile, only one eye visible, his nose pointing to the LEFT edge of the frame,",
                "Strict side view like on a coin: the camera stands exactly at his shoulder, forehead, nose, lips and chin draw one clean outline against the background, only the near eye and the near eyebrow exist in the picture; his nose points to the LEFT edge of the frame. The skin of the cheek, jaw and neck is as clear and even as in Image 1, soft medium-format film look,"),
             re("expr_speak", "mouth a little open, only the edges of natural upper teeth visible,", "the lips just parted by a few millimetres as on the sound 'eh', behind them the lower edges of the upper front teeth in soft shadow, the lower teeth hidden by the lower lip,")]
(H / "RH_sheet_v2.json").write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")
