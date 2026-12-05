# Nik, round 2: eight more faces, nano-banana-2 only (seedream made fresh scars and painted eyes). Run, then kie_quick.py NK_types2.json
import json, pathlib
P = ("Film still portrait of a British character actor, 39, cast as a quiet former army engineer. {t} A magnetic, memorable, genuinely attractive face with asymmetry and life in it, the kind of actor you keep watching; not a model, not a thug, not a mugshot. "
     "Very short buzz cut, clean-shaven, broad nose. One thin old healed scar, a pale hairline just above his LEFT eyebrow (right side of the picture), barely visible; no other scars. {e} Relaxed forehead, smooth skin between the eyebrows. "
     "{c}, a thin ball chain going under the collar. Head and shoulders filling the frame, plain muted grey-lilac wall, large soft window light from the left with a real shadow side, 85mm lens, sharp eyes. Natural skin with pores and fine lines, unretouched. No glasses, no earrings, no text, no logos.")
T = [("Long face, high cheekbones, deep-set grey-green eyes, dark brown hair, full lower lip.", "He looks into the lens with quiet irony, one corner of the mouth almost smiling.", "Washed charcoal crew-neck T-shirt"),
     ("Broad face, strong jaw, heavy eyelids, soft brown eyes, dark hair.", "Gentle and sad, as if he is about to say something and decides not to.", "Faded olive army-surplus T-shirt"),
     ("Lean fox-like face, sharp cheekbones, light blue-grey eyes, sandy hair, weathered skin.", "Alert, still, reading you.", "Worn dark green crew-neck jumper"),
     ("Black British man, son of Jamaican parents, beautiful strong bone structure, warm dark eyes, smooth forehead.", "Calm and closed, a man who prefers silence.", "Faded olive army-surplus T-shirt"),
     ("Mixed-heritage man from Birmingham, light brown skin, freckles on the nose, hazel eyes, black hair.", "Serious and kind, chin level.", "Washed charcoal crew-neck T-shirt"),
     ("Rugged Northern face, nose broken long ago, blue eyes with sun lines, dark blond hair, strong neck.", "Tired half-smile in the eyes only.", "Ecru heavy cotton henley, worn"),
     ("Dark Celtic type, black hair, thick straight eyebrows, pale skin, pale green eyes, strong chin.", "Intense, controlled, not aggressive.", "Washed navy work shirt, open collar"),
     ("Slim tense face, large pale grey eyes, slightly protruding ears, light brown hair, thin lips.", "Vulnerable under the discipline, sleepless.", "Grey marl T-shirt, old and soft")]
jobs = [{"label": f"NK{n}", "model": "nb2", "prompt": P.format(t=t, e=e, c=c)} for n, (t, e, c) in enumerate(T, 13)]
(pathlib.Path(__file__).parent / "NK_types2.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/nik/types_v1", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
