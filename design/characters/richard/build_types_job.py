# Richard Hale: cheap face try-outs, twelve different types (nano-banana-2, 8 cr each).
import json, pathlib
P = ("{k} (label for the list only, do not draw it). Close casting portrait, head and shoulders, of an unknown American man about 60, a one-of-a-kind private face that does not resemble any actor, politician or public figure. He founded a company out of a private grief and truly believes in it; people trust him within a minute. {t} "
     "GREY HAIR COMBED BACK from the forehead, a clearly visible vertical DIMPLE (cleft) IN THE CHIN, clean-shaven. Magnetic, calm and warm like a lead actor cast for a serious film, never a villain. A well-kept sixty: real age lines at the eyes and mouth, real skin with pores, slight redness and a few age spots, not retouched, not waxy. "
     "The skin between the eyebrows is flat and smooth: no vertical crease, no dent, no frown. Expensive dark {c} suit jacket, {s} shirt with the collar open, NO TIE. {p} "
     "Plain flat light grey wall and nothing else behind him, one soft light from the left, the other cheek in gentle shadow, 85mm lens, sharp eyes. No glasses, beard, moustache, jewellery, badge, text or logos.")
T = [("Long noble face, high forehead, straight long nose, pale blue eyes, thin calm mouth, silver hair a little long at the neck.", "navy", "white", "Looks into the lens, the beginning of a kind smile."),
     ("Broad strong face, thick steel-grey hair, dark eyebrows, brown eyes, a slightly hooked nose, full lower lip.", "charcoal", "pale blue", "Direct steady look, listening."),
     ("Lean weathered face of a former rower, sunken cheeks, grey-green eyes, large ears, thin silver hair.", "dark grey", "white", "Half-smile on one side, tired eyes."),
     ("Soft rounded face, thick white wavy hair, rosy cheeks, light hazel eyes, short straight nose, dimpled wide chin.", "navy", "cream", "Warm closed-mouth smile like a family doctor."),
     ("Square jaw, deep-set dark blue eyes, heavy eyelids, broad nose once broken, dense iron-grey hair with a widow's peak.", "black-blue", "white", "Looks from under heavy lids, very calm."),
     ("Narrow intelligent face, very high cheekbones, aquiline nose, light grey eyes, smooth silver hair with a deep receding hairline at the temples.", "charcoal", "white", "Head tilted a little, attentive."),
     ("Olive skin, black eyebrows under salt-and-pepper hair, warm dark eyes, strong straight nose, expressive wide mouth.", "dark brown", "white", "About to speak, reassuring."),
     ("Tall face with freckled fair skin, hair once red now sandy-white, light lashes, blue-grey eyes, long upper lip.", "dark green-grey", "pale blue", "Gentle sad eyes, polite smile."),
     ("Rugged handsome face, deep smile lines, crinkled eyes, thick grey hair with a wave over the forehead line, strong nose.", "navy", "white", "Smiling with the eyes only."),
     ("Fine-featured elegant face, long eyelashes, dark grey hair with white temples, brown-green eyes, a small scarless soft mouth.", "charcoal", "light grey", "Quiet grief under perfect manners."),
     ("Big head, heavy brow, silver hair thick as a mane, wide-set light eyes, broad cheekbones, short wide nose.", "black-blue", "white", "Confident, open, chin level."),
     ("Ordinary likeable face, slightly asymmetric, crooked smile, pale brown eyes with bags under them, thin grey hair neatly combed back.", "dark grey", "white", "Looks at you as if he already knows your name.")]
jobs = [{"label": f"RH{n}", "model": "nb2", "prompt": P.format(k=f"RH{n}", t=t, c=c, s=s, p=p)} for n, (t, c, s, p) in enumerate(T, 1)]
(pathlib.Path(__file__).parent / "RH_types.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/richard/types_v1", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
