# Portraits with dots or soapy skin are photographed again (Seedream 4.5 edit 4K, 6.5 cr each): the accepted portrait, made small, gives only the identity. See SKIN.md.
import json, pathlib, cv2
H = pathlib.Path(__file__).parent; C = "E:/Projects/bunker-media/references/characters/"; O = C + "skin_refresh_v1/"; pathlib.Path(O).mkdir(exist_ok=True)
V = {"DN": ("dan/sheet_v1/DN_anchor_v1c", "American man, 42, heavy, thick neck, fair skin a little ruddy on the cheeks, light eyebrows, short brown receding hair. Skin: even, calm, clean-shaven, no spots, no dark smudges", "washed olive-brown work vest over a blue-grey plaid flannel shirt"),
     "LE": ("lea/sheet_v1/LE_anchor_v1", "woman, 35, blue-green eyes, a barely visible closed smile, wavy black shoulder-length hair. Skin: clear, matte, one even tone, no freckles, no dots", "dark grey washed denim shirt, mustard-yellow silk neckerchief tied on the side"),
     "MK": ("mika/sheet_v2/MK_anchor_v1", "East Asian woman, 26, dark brown eyes, straight black chin-length bob with a thin see-through fringe. Skin: clear, matte, even, with real fine texture, not airbrushed", "the same clothes as in Image 1"),
     "NK": ("nik/sheet_v1/NK_anchor_v1", "British man, 41, strong face, grey-blue eyes, full dark eyebrows, short dark-brown hair, a thin pale old scar that goes up from the eyebrow on the right side of the picture, exactly as in Image 1. Skin: even, matte, shaved yesterday evening, without spots and blotches; the area between the eyebrows is smooth", "brown waxed-cotton jacket with a darker corduroy collar, grey T-shirt, thin chain at the neck"),
     "GB": ("gabriel/sheet_v1/GB_anchor_v1", "Latin American man, 34, warm brown skin, dark brown eyes, short black hair without grey, a faint friendly closed smile. Skin: even, matte, without spots, dots and oily shine; a light trace of shaving", "plain mustard-yellow cotton T-shirt without lettering")}
P = ("Image 1 shows the person; use it only for the identity. Take a completely new photograph of the same person: identical face shape, eyes, eyelids, eyebrows, nose, mouth, chin, ears, hairline, hairstyle and expression; not younger, not prettier. {d}. "
     "Head and shoulders, front view, looking into the lens, the same framing as Image 1, the top of the hair inside the picture. Plain light grey studio background, soft even frontal light from a large softbox outside the picture, 85mm lens, f/11, the whole face equally sharp from the nose to the ears. "
     "The same real fine skin texture on the forehead, nose, cheeks, chin and neck, no retouching, no make-up. Clothes: {c}. Unretouched RAW studio photograph, neutral white balance. No text, no logos, no studio equipment in the picture.")
HAIR = {"LE": " The wavy hair falls forward along both cheeks and covers both ears, as in Image 1.", "MK": " The straight hair hangs forward along the cheeks and covers both ears completely, the fringe is as in Image 1; narrow soft face, cool closed look from under the fringe.", "DN": " The chin is round and smooth.", "NK": " The forehead is relaxed."}
jobs = []
for k, (p, d, c) in V.items():
    a = cv2.imread(C + p + ".png"); cv2.imwrite(O + k + "_ref.png", cv2.medianBlur(cv2.resize(a, (1080, round(1080 * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA), 3))
    jobs.append({"label": k + "_P1", "model": "seedream-edit", "ref": O + k + "_ref.png", "prompt": P.format(d=d, c=c)})
# round 2: a small cleaned cut-out instead of the full picture, otherwise the old spots are copied; no word "softbox" - it gets into the picture
P2 = P.replace("a large softbox outside the picture", "the front").replace("the same framing as Image 1, the top of the hair inside the picture", "portrait from the middle of the chest, the top of the hair well inside the picture").replace(", no studio equipment in the picture", "")
for k in ("DN", "LE", "MK", "NK"):
    a = cv2.imread(O + k + "_ref.png"); n = 600; a = cv2.resize(a, (n, round(n * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)
    for _ in range(2 if k in ("DN", "NK") else 1): a = cv2.bilateralFilter(a, 0, 18, 4)
    cv2.imwrite(O + k + "_ref2.png", a[:round(a.shape[0] * .78)])
    jobs.append({"label": k + "_P2", "model": "seedream-edit", "ref": O + k + "_ref2.png", "prompt": P2.format(d=V[k][1] + "." + HAIR[k].rstrip("."), c=V[k][2])})
# round 3: no filters on the reference (bilateral steps were copied onto the face) - only a tiny picture, where the old spots cannot be seen
P3 = P2.replace("Image 1 shows the person; use it only for the identity.", "Image 1 is a tiny soft low-quality snapshot of the person; use it only for the identity, take neither its softness nor its light.")
for k in ("DN", "LE", "NK"):
    a = cv2.imread(O + k + "_ref.png"); a = cv2.resize(a, (400, round(400 * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA); a = a[:round(a.shape[0] * .8)]
    cv2.imwrite(O + k + "_ref3.png", cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC))
    jobs.append({"label": k + "_P3", "model": "seedream-edit", "ref": O + k + "_ref3.png", "prompt": P3.format(d=V[k][1] + "." + HAIR[k].rstrip("."), c=V[k][2])})
# round 4: Dan from his very first accepted try-out (other framing, no spots yet); Nik - identity from the portrait, skin from NK_P3; Lea - her new clean face with the old hair
a = cv2.imread(C + "dan/probes_v3/DG-A.png")[20:400, 520:880]; cv2.imwrite(O + "DN_ref4.png", cv2.resize(a, None, fx=2.4, fy=2.4, interpolation=cv2.INTER_CUBIC))
jobs.append({"label": "DN_P4", "model": "seedream-edit", "ref": O + "DN_ref4.png", "prompt": P3.format(d=V["DN"][1] + ". Round heavy cheeks, small calm eyes", c=V["DN"][2])})
for k, q in (("NK", "NK_P3"), ("LE", "LE_P1")):
    if (f := pathlib.Path(O + q + ".png")).exists(): cv2.imwrite(O + q + "_s.png", cv2.resize(cv2.imread(str(f)), (1080, 1443), interpolation=cv2.INTER_AREA))
END = "Plain light grey wall behind, soft even light from the front, 85mm lens, f/11, the whole face equally sharp. Portrait from the middle of the chest, the top of the hair well inside the picture. Clothes: {c}. Unretouched RAW studio photograph, neutral white balance. No text, no logos, no lamps."
jobs.append({"label": "NK_P4", "model": "seedream-edit", "ref": [O + "NK_ref.png", O + "NK_P3_s.png"], "prompt": "Take a new photograph of the man of Image 1: exactly his face, his 41 years, strong cheekbones, the lines on his forehead and at his eyes, full dark eyebrows, tired steady gaze, and the same thin pale straight scar that starts above the eyebrow on the right side of the picture and runs up the forehead. Image 2 shows only how the surface of his skin should look: clean, matte, even, without spots, dots and blotches; do not take the younger face from it. " + END.format(c=V["NK"][2])})
jobs.append({"label": "LE_P4", "model": "seedream-edit", "ref": [O + "LE_P1_s.png", O + "LE_ref.png"], "prompt": "Take a new photograph of the woman of Image 1: exactly the same face, eyes, barely visible closed smile and the same clear natural skin. Her hair is exactly as in Image 2: wavy, black, falling forward along both cheeks, the ears are hidden under the hair. " + END.format(c=V["LE"][2])})
import sys; jobs = [j for j in jobs if not sys.argv[1:] or j["label"][-2:] in sys.argv[1:]]
(H / "skin_refresh.json").write_text(json.dumps({"outDir": O, "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
