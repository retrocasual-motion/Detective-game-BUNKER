# Gabriel Silva: cheap face try-outs, ten different types (nano-banana-2, 8 cr each).
import json, pathlib
P = ("Casting portrait, medium close-up, of an unknown 34-year-old Mexican man, a one-of-a-kind private face that does not resemble any actor or public figure. A furniture maker who owns a small workshop and is saving money for his sister. {t} "
     "Black hair, broad cheekbones, warm brown skin, clean-shaven with a hint of shadow. Attractive in a natural, human way; gentle and polite, and his eyes are more attentive than his smile: he understands more than he shows. Solid build, broad shoulders, strong neck. "
     "The skin between the eyebrows is flat and smooth, no crease, no frown. Healthy real skin with visible pores, small unevenness, faint lines at the eyes, not retouched. {c} {p} "
     "Plain empty grey-lilac wall, big soft window light from the left, gentle shadows, 85mm lens, sharp eyes. No beard, no moustache, no glasses, no jewellery, no chain, no hat, no moles, no text, no logos.")
T = [("Thick straight hair combed back loosely, an oval face, dark brown eyes, straight nose, full calm mouth.", "Faded sage-green T-shirt.", "Looks into the lens, the start of a shy smile."),
     ("Short wavy hair falling on the forehead, a square face, deep-set black eyes, a slightly wide nose with indigenous features, strong jaw.", "Washed ochre work shirt, sleeves rolled.", "Looks into the lens calmly, patiently."),
     ("Short dense curls, a long lean face, hollow cheeks under high cheekbones, light brown eyes, an aquiline nose.", "Faded denim shirt over a white T-shirt.", "Three-quarter turn, glances at the lens, listening."),
     ("Short neat hair with a low hairline, a round broad face, kind almond-shaped eyes with heavy lids, a soft wide nose, dimples.", "Faded green T-shirt.", "A warm open smile with closed lips, eyes watchful."),
     ("Medium-length hair tucked behind the ears, strong Zapotec features, broad nose, wide-set dark eyes, proud mouth.", "Cream cotton shirt, open collar.", "Chin slightly up, quiet dignity."),
     ("Short hair with a side part, thick eyebrows, long eyelashes, hazel-brown eyes, a nose with a small bump, full lower lip, strong chin.", "Faded mustard T-shirt.", "Head tilted a little, a polite half-smile."),
     ("Buzzed sides and textured top, a compact square face, narrow dark eyes with smile lines, a nose slightly crooked, sun-weathered skin.", "Washed green work shirt.", "Looks from slightly under the eyebrows, tired and kind."),
     ("Thick messy hair, a heart-shaped face with very wide cheekbones and a narrower chin, large dark melancholic eyes, short straight nose.", "Faded off-white T-shirt.", "Looks past the camera, worried, thinking about home."),
     ("Short wavy hair with two or three grey hairs at the temple, a broad strong face, straight black eyebrows, calm brown eyes, a wide mouth.", "Faded olive-green T-shirt.", "Looks straight at you, reserved, nothing hidden but nothing told."),
     ("Short hair, darker skin, sculpted face, broad forehead, very dark attentive eyes, flat wide cheekbones, defined lips.", "Faded light-blue chambray shirt, open collar.", "The trace of a smile on one side, observing.")]
jobs = [{"label": f"GB{n}", "model": "nb2", "prompt": P.format(t=t, c=c, p=p)} for n, (t, c, p) in enumerate(T, 1)]
(pathlib.Path(__file__).parent / "GB_types1.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/gabriel/types_v1", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
