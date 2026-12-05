# Nik, round 1: twelve different faces on cheap models (choosing the type). Run: python build_types_job.py, then kie_quick.py NK_types1.json
import json, pathlib
P = ("Casting photograph of a British man, 39, a former army engineer. {t} Very short buzz cut, clean-shaven, a broad nose, one thin old pale scar just above his LEFT eyebrow (on the right side of the picture). "
     "A face with strong presence, attractive in a rough, real way, the kind a casting director remembers; not a model, not a thug. Calm, guarded, a little tired eyes looking straight into the lens, mouth closed, smooth between the eyebrows, upright posture. "
     "{c}, a thin ball chain disappearing under the collar. Head and shoulders, plain light grey wall, soft daylight from the left, 85mm lens, sharp. Real skin with pores, fine lines and uneven tone, unretouched documentary photograph, 2009. No glasses, no earrings, no text, no logos.")
T = [("seedream", "Lean weathered face, pale blue deep-set eyes, light brown hair.", "Plain faded olive T-shirt"),
     ("seedream", "Broad open face like an amateur boxer, nose broken once, warm brown eyes, dark blond hair.", "Plain grey marl T-shirt"),
     ("seedream", "Welsh type: black hair, thick dark eyebrows, grey-green eyes, strong cheekbones.", "Plain navy crew-neck sweater"),
     ("seedream", "Scottish type: reddish stubbly hair, fair freckled skin, light eyes, square jaw.", "Plain dark green work shirt"),
     ("seedream", "Black British man of Jamaican descent, high forehead, calm dark eyes, defined jaw.", "Plain faded olive T-shirt"),
     ("seedream", "Mixed-heritage British man, light brown skin, hazel eyes, long face, full eyebrows.", "Plain charcoal henley shirt"),
     ("seedream", "Narrow sad face, large heavy-lidded grey eyes, hollow cheeks, dark brown hair.", "Plain washed black T-shirt"),
     ("seedream", "Handsome rugged face, strong jaw, sun lines around blue eyes, first grey at the temples.", "Plain sand-coloured work shirt"),
     ("nb2", "Lean hard face, prominent cheekbones, pale grey eyes, dark hair.", "Plain faded olive T-shirt"),
     ("nb2", "Boyish face grown older, slightly protruding ears, blue eyes, sandy hair.", "Plain grey marl T-shirt"),
     ("nb2", "Dark Cornish type, deep-set green eyes, crooked nose, black hair, tanned skin.", "Plain navy crew-neck sweater"),
     ("nb2", "Stocky Northern English type, short strong neck, kind tired brown eyes, brown hair.", "Plain dark green work shirt")]
jobs = [{"label": f"NK{n}", "model": m, "prompt": P.format(t=t, c=c)} for n, (m, t, c) in enumerate(T, 1)]
(pathlib.Path(__file__).parent / "NK_types1.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/nik/types_v1", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
