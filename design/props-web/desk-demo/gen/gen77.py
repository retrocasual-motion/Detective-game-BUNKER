import json, io, sys, os
BS = chr(92); W = lambda p: p.replace('/', BS)
D = "E:/Projects/bunker-media/probes/3d/desk_demo/"; G = D + "gen77/"; os.makedirs(G, exist_ok=True)
FLAT = ("Completely even shadowless light, as on a flatbed scanner: no highlights, no gradients, no cast shadows. Photorealistic, extremely sharp, a real photograph of real wood. "
        "No text, no dust dots, no white specks, no white chips, no white marks. ")
BASE = ("Flat technical texture photograph, seen exactly from the front, of one single continuous surface of solid wood. The grain runs horizontally along the full width. "
        "The surface shown is 1.65 m wide and 0.93 m high, so at this scale the grain is fine and long. No plank joints, no knots, no frame: the wood fills the whole picture edge to edge. "
        "Very important: NO dark flecks, NO dark dashes, NO dark streaks, NO dark pore lines, NO speckles of any kind - the figure of the wood is soft and tonal only. "
        "The tone varies gently and irregularly across the whole surface in broad soft clouds, so that no two areas look the same and nothing repeats. "
        "Thirty-year-old office woodwork: the varnish is slightly unevenly worn - a few duller rubbed patches, a few soft shallow dents, very fine hairline scratches. Subtle, low-contrast, expensive-looking. ")
FA = BASE + "Wood: hard maple under an aged amber-brown satin varnish - very fine, almost figureless grain with a faint silky shimmer; colour a calm medium honey-brown (not orange, not yellow). " + FLAT
FB = BASE + "Wood: alder stained a medium walnut brown under a satin varnish - soft, quiet, barely visible grain, the stain slightly cloudy and uneven; colour a calm neutral medium brown (not red, not orange). " + FLAT
FC = BASE + "Wood: aged cherry under an old satin varnish - fine smooth grain with a gentle soft waviness, warm deep brown with a slight red-brown undertone, darker and richer than honey; no sapwood stripes. " + FLAT
CO = ("Reference image 1 is a crop of a film still: a bentwood coat stand with a beige trench coat hanging on it, standing in the dim corner of a detective's office. "
      "Make a clean, sharp, photorealistic photograph of exactly this subject: the same dark bentwood coat stand with curved hooks, the same single beige-grey trench coat with belt hanging on it, "
      "seen from the same angle (slightly from the right, camera at about 1.4 m height). The whole stand is visible from the top hooks down to its feet on the floor, centred, filling about 90 percent of the picture height. "
      "Behind it is only a plain, perfectly uniform, dark warm grey-brown painted wall (hex 1E1716) and the same dark floor - no other objects, no window, no furniture, no pictures. "
      "Light: dim, soft, warm light coming from the right side as from a desk lamp two metres away; the right side of the coat catches a soft warm light, the folds are deep, the left side falls into darkness. "
      "Low-key, moody, realistic cloth: heavy cotton gabardine with natural creases. Year 2008. No text, no logos.")
spec = {"_about": "GEN77 — по отзыву автора 03.12: FW2-A/B/C — другое дерево для рамы доски (без тёмных штрихов, неоднородное), CO1/CO2 — вешалка с пальто картинкой для угла комнаты. "
                  "Запуск: design/tools/kie/kie_batch.ps1 -JobFile <этот файл>.",
        "outDir": W(G)[:-1], "resolution": "4K", "aspect": "16:9",
        "refs": {"TGC": W(G) + "_ref_coat.png"},
        "jobs": [{"label": "FW2A_maple", "refs": [], "aspect": "16:9", "resolution": "4K", "prompt": "FW2-A (file label, not part of the image, never draw it). " + FA},
                 {"label": "FW2B_alder", "refs": [], "aspect": "16:9", "resolution": "4K", "prompt": "FW2-B (file label, not part of the image, never draw it). " + FB},
                 {"label": "FW2C_cherry", "refs": [], "aspect": "16:9", "resolution": "4K", "prompt": "FW2-C (file label, not part of the image, never draw it). " + FC},
                 {"label": "CO1_coat", "refs": ["TGC"], "aspect": "9:16", "resolution": "2K", "prompt": "CO1 (file label, not part of the image, never draw it). " + CO},
                 {"label": "CO2_coat", "refs": ["TGC"], "aspect": "9:16", "resolution": "2K", "prompt": "CO2 (file label, not part of the image, never draw it). " + CO + " The coat hangs a little more open, the belt hangs loose."}]}
io.open(sys.argv[1], 'w', encoding='utf-8', newline='\n').write(json.dumps(spec, ensure_ascii=False, indent=1)); print('ok')
