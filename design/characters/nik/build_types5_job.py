# Nik, round 4 (author 04.12: round 3 is too kind and soft; NK32 is the closest; a hard man back from the army with a sad past).
import json, pathlib
R = "E:/Projects/bunker-media/references/characters/nik/types_v1/NK32.png"
E_ = ("New photograph of the same man as in the reference image: same bone structure, nose, mouth, dark eyebrows, grey-blue eyes, dark hair with first grey. Not a copy of that photo: new pose, newly shot. He is 39, a former army combat engineer who has seen men die and carries guilt. "
      "{t} Hard, closed, disciplined, yet still attractive; not a villain, not a thug: the hardness is in stillness and in tired eyes, and under it there is grief. Leaner than in the reference, weathered real skin with pores, faint lines at the eyes, slight shadows under them, a firm jaw. "
      "Clean-shaven with a hint of shadow. One thin old pale scar just above his left eyebrow. The skin between the eyebrows is flat and smooth, no crease, no frown. Fitted plain washed T-shirt, {c}, thin steel ball chain at the neck, dense strong shoulders. "
      "Plain empty grey-lilac wall, single soft window light from the left, the other side of the face falls into shadow, 85mm lens, sharp eyes. No smile, no beard, no glasses, no text, no logos.")
A = [("Hair cropped to one centimetre. Looks straight into the lens, level and unblinking, gives nothing away.", "charcoal"),
     ("Hair as in the reference, slightly shorter at the sides. Three-quarter turn, eyes on the lens, jaw set, wary.", "faded olive"),
     ("Hair two centimetres, pushed forward. Head slightly lowered, looks from under level eyebrows, exhausted and steady.", "dark grey"),
     ("Hair cropped very short at the sides, two centimetres on top. Looks past the camera, far away, remembering; lips pressed together.", "navy"),
     ("Hair one and a half centimetres. Upright, chin level, as if standing in front of an officer, cold polite distance, a flicker of pain in the eyes.", "washed black")]
N = ("Casting portrait, medium close-up, of an unknown 39-year-old British man, a one-of-a-kind private face that does not resemble any actor or public figure. A former army combat engineer who has seen men die and carries guilt. {t} "
     "Hard, closed, disciplined and magnetic; not a villain, not a thug: hardness in stillness and tired eyes, grief under it. Lean strong face, weathered real skin with pores, faint lines at the eyes, clean-shaven with a hint of shadow, slightly broad nose, dense shoulders. One thin old pale scar just above his left eyebrow. "
     "The skin between the eyebrows is flat and smooth, no crease, no frown. Washed plain T-shirt, thin steel ball chain. Plain empty grey-lilac wall, single soft window light from the left, the other side in shadow, 85mm lens, sharp eyes. No smile, no beard, no glasses, no text, no logos.")
B = ["Short dark hair, straight dark eyebrows, pale grey eyes, hollow cheeks, strong chin. Looks straight into the lens.",
     "Short dark hair with grey at the temples, deep-set blue-grey eyes, a nose once broken, wide jaw. Three-quarter turn, eyes on the lens.",
     "Very short black hair, heavy-lidded dark green eyes, high cheekbones, a firm full mouth. Looks slightly down and away, then back at you."]
jobs = [{"label": f"NK{n}", "model": "nb2", "ref": R, "prompt": E_.format(t=t, c=c)} for n, (t, c) in enumerate(A, 37)]
jobs += [{"label": f"NK{n}", "model": "nb2", "prompt": N.format(t=t)} for n, t in enumerate(B, 42)]
(pathlib.Path(__file__).parent / "NK_types5.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/nik/types_v1", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
