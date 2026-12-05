# Tom Bernard: the cheapest face try-outs, twelve different types (z-image, 0.8 cr each).
import json, pathlib
P = ("Portrait photograph of an unknown 33-year-old American man of French descent, a car mechanic from a small Colorado town who coaches children's baseball; a one-of-a-kind private face, not an actor or a model. {t} "
     "Oval face with wide cheekbones, straight eyebrows set high above the eyes, a short nose with a rounded tip. Short haircut, light blond stubble of several days on the cheeks and chin. He looks into the lens, eyes slightly narrowed in a friendly way, the corners of the closed mouth a little raised, as if he is about to tell a story. "
     "Likeable, warm, human. The skin between the eyebrows is smooth. Real healthy skin, even in tone, a little weathered by the sun. Warm red-brown checked cotton shirt, open collar. "
     "Head and shoulders, front view, plain light-grey wall, soft window light, 85mm lens, the whole face sharp. No glasses, no hat, no jewellery, no text.")
T = ["Dark blond hair, grey-blue eyes, a generous mouth, laugh lines, ears that stick out a little.", "Light brown hair, hazel eyes, a strong wide jaw, thick neck, a slightly crooked smile.",
     "Sandy hair receding a little at the temples, green eyes with heavy lids, a long upper lip.", "Straw-blond hair cropped very short, pale blue eyes, full cheeks, a boyish look.",
     "Light brown wavy hair, brown eyes, thin lips, lean cheeks, deep smile folds.", "Dark blond tousled hair, blue-green eyes set wide apart, a small gap between the front teeth that is not visible now, soft chin.",
     "Ash-blond hair, deep-set grey eyes, sun wrinkles at the eyes, a square chin.", "Warm light-brown hair with a side part, large light-brown eyes with thick lashes, a full lower lip.",
     "Sandy hair with a cowlick over the forehead, narrow cheerful blue eyes, a broad forehead.", "Dark blond hair, hooded grey-green eyes, a strong nose bridge and a round tip, a calm wide mouth.",
     "Light brown hair, very light eyebrows, kind tired blue eyes, round shoulders, soft cheeks.", "Golden-brown hair, amber eyes, a tanned face with pale creases at the eyes, firm mouth."]
O = "E:/Projects/bunker-media/references/characters/tom/types_v1"
jobs = [{"label": f"TB{n}", "model": "z-image", "prompt": P.format(t=t)} for n, t in enumerate(T, 1)]
(pathlib.Path(__file__).parent / "TB_types1.json").write_text(json.dumps({"outDir": O, "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
