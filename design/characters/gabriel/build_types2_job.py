# Gabriel, round 1b: round 1 gave one stock "worker" type; here more distinct, charismatic faces, tight framing.
import json, pathlib
P = ("Close casting portrait, head and shoulders fill the frame, of an unknown 34-year-old Mexican man, a one-of-a-kind private face that does not resemble any actor or public figure. He builds furniture by hand. {t} "
     "Black hair, broad cheekbones, clean-shaven. Magnetic and likeable like a lead in an independent film, yet a real working man: gentle on the surface, sharp and guarded underneath, carrying a worry he does not share. Strong neck, broad shoulders. "
     "The skin between the eyebrows is flat and smooth, no crease, no frown. Real healthy skin with pores and slight unevenness, not retouched. {c} {p} "
     "Plain flat grey-lilac wall and nothing else behind him, single soft light from the left, the other cheek in gentle shadow, 85mm lens, sharp eyes. No window in the frame, no beard, no moustache, no glasses, no jewellery, no chain, no text, no logos.")
T = [("Collar-length wavy hair pushed back by hand, one strand loose, a lean angular face, large dark eyes, strong straight nose, expressive mouth.", "Faded forest-green T-shirt.", "Looks into the lens, quiet, about to say something and deciding not to."),
     ("Thick curly hair, olive skin, light brown almost amber eyes, a broad nose, full lips, a strong wide jaw.", "Faded rust-brown T-shirt.", "A slow crooked half-smile, eyes serious."),
     ("Short hair brushed forward, very wide cheekbones, narrow dark eyes, aquiline nose, a lean jaw, sun-tanned skin.", "Faded sage-green T-shirt.", "Three-quarter turn, eyes on the lens, listening to a conversation he pretends not to follow."),
     ("Dense straight hair parted in the middle and tucked back, oval face, long eyelashes, soft black eyes, wide gentle mouth.", "Faded sand-coloured T-shirt.", "Head lowered a little, looks up, shy and warm."),
     ("Short tousled hair, lighter warm skin with faint freckles on the nose, hazel eyes, thick eyebrows, a nose once slightly broken, strong chin.", "Faded moss-green T-shirt.", "Direct open look, lips pressed, hopeful and tired."),
     ("Short black waves with a few early grey hairs, deep bronze skin, heavy-lidded eyes, wide cheekbones, square chin with a soft line, smile lines.", "Faded ochre T-shirt.", "Laughing a moment ago, the smile is leaving but the eyes have already gone serious.")]
jobs = [{"label": f"GB{n}", "model": "nb2", "prompt": P.format(t=t, c=c, p=p)} for n, (t, c, p) in enumerate(T, 11)]
(pathlib.Path(__file__).parent / "GB_types2.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/gabriel/types_v1", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
