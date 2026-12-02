import json, io, sys, os
BS = chr(92); W = lambda p: p.replace('/', BS)
D = "E:/Projects/bunker-media/probes/3d/desk_demo/"; G = D + "gen76/"; os.makedirs(G, exist_ok=True)
R = "E:/Projects/bunker-media/references/real/R22_desk_feedback/"
FLAT = ("Completely even shadowless light, as on a flatbed scanner: no highlights, no gradients, no cast shadows. Photorealistic, extremely sharp, a real macro photograph of a real object. "
        "No brand names, no logos, no text, no stickers, no dust dots, no white specks, no white chips, no white marks. ")
MB = ("Flat technical texture photograph of the FRONT of a 19-inch office LCD monitor from about 2008: only the display head, without the stand, seen exactly from the front (orthographic, no perspective at all), "
      "centred on a plain white background and filling most of the picture. The head is 41.4 cm wide and 35 cm high (aspect about 5:4) with rounded outer corners of 7 mm radius. "
      "A plain flat bezel of black matte finely textured ABS plastic: 19 mm wide at the top and at both sides, 30 mm wide at the bottom. No buttons, no LED, no logo, no text, no sticker anywhere on the bezel. "
      "The screen is switched off and is a perfectly uniform flat dark blue-grey rectangle (hex 20242C) without any reflection. "
      "The monitor has been used in an office for years: soft polished rub marks along the lower bezel and near the corners where hands grab it, a few faint hairline scratches in random directions, "
      "slightly uneven sheen from matte to satin, a little dark grime in the step between bezel and screen. The wear is subtle and low-contrast. " + FLAT)
MF = ("Flat technical texture photograph of the stand base plate of an office LCD monitor from about 2008, seen exactly from above (orthographic, no perspective): "
      "a flat rounded-rectangle plate 25 cm wide and 19 cm deep with corner radius 3 cm, of black matte finely textured ABS plastic with softly rounded edges. The neck of the stand is removed: "
      "no hole, no screws, no socket - just the plain plate. It fills most of the picture width, centred on a plain white background. "
      "Used for years: soft shiny rub marks, a few fine hairline scratches in random directions, slightly uneven sheen from matte to satin, a faint thin film of settled dust toward the back edge (a soft haze, not dots). "
      "The wear is subtle and low-contrast. " + FLAT)
PH = ("Reference image 1 is a flat technical photograph of a black telephone handset in two views on white. Reproduce this image exactly: the same two views in the same positions and sizes, the same shapes and outlines, "
      "the same plain white background. Change only the surface of the plastic. It is smooth satin black plastic that hands have held for years: in the middle of the back a soft, slightly glossier polished area where the palm rests, "
      "toward both ends the plastic stays more matte; a few faint hairline scratches in random directions; a very slight uneven sheen and faint smudges. The wear is subtle, barely visible, low-contrast. "
      "No leather grain, no regular texture pattern. " + FLAT)
GS = ("Reference image 1 shows the glass: a low ribbed (fluted) whisky tumbler with a thin base. Reference image 2 shows the light and the mood to reproduce: amber liquid glowing from a strong warm backlight, "
      "bright refracted streaks in the ribs. Make a photograph of the glass of reference 1 seen exactly from the side at the height of the glass (straight-on, as if orthographic: the rim is a straight horizontal line, "
      "no ellipse visible), standing on a pure black surface against a pure black background. The glass is 40 percent full of whisky and holds two large clear ice cubes, one of them breaking the surface. "
      "A strong warm lamp behind and to the left makes the whisky glow: bright yellow-orange hot spots at the bottom and near the edges, deep red-amber in the middle, uneven, with refracted vertical streaks from the ribs; "
      "the ice cubes show as paler, clearer shapes with bright edges. Thin bright highlights on the rim and on the ribs of the empty upper part. The glass fills about 80 percent of the picture height, centred. "
      "Nothing else in the picture. Photorealistic studio product photograph, extremely sharp. No brand names, no text.")
GC = ("Photograph looking exactly straight down (top view, orthographic) at a matte pure black tabletop. At the left edge of the picture stands a ribbed (fluted) whisky tumbler with amber whisky, "
      "seen from above as a circle about one sixth of the picture width. A single low warm lamp far off to the left shines through the glass and throws onto the black table, to the right of the glass, "
      "a long vivid amber-orange caustic light pattern: bright focused streaks and hot spots fanning out from the base of the glass, striped by the ribs, fading to deep red at the far end. "
      "Everything else is pure black. No other objects, no text. Photorealistic, sharp, as in a physically accurate render of glass caustics.")
FW = ("Flat technical texture photograph, seen exactly from the front, of one single continuous surface of solid beech wood under an aged warm honey-brown varnish (a little darker and browner than fresh beech). "
      "The grain runs horizontally along the full width. The surface shown is 1.65 m wide and 0.93 m high, so at this scale the grain is fine and long. No plank joints, no large knots, no frame: the wood fills the whole picture edge to edge. "
      "It is thirty-year-old office woodwork: the varnish is unevenly worn - duller rubbed patches, slightly darker grime in places, small dents, fine scratches along and across the grain, a few darker stains; "
      "the tone varies gently across the surface so that no two areas look the same. No rings, no paint. " + FLAT)
WL = ("Reference image 1 is a close photograph of a painted office wall: keep exactly this paint, its colour and its fine roller texture. Make a flat technical texture photograph of a much larger area of the same wall: "
      "3.2 m wide and 1.8 m high, seen exactly from the front, filling the whole picture edge to edge. At this scale the fine texture is tiny and soft. An old wall, repainted several times, so the paint is slightly uneven: "
      "broad faint roller bands, a few slightly darker and slightly glossier patches, soft scuffs, a couple of filled and repainted spots, one very faint hairline crack. All of it low-contrast and subtle, with soft edges. "
      "No objects, no sockets, no skirting board, no hard-edged stains. " + FLAT)
spec = {"_about": "GEN76 — карты по отзыву автора 02.12 (ART-130): MB1 — рамка монитора анфас, MF1 — пластина ножки сверху, PH2 — трубка с лёгким износом (правка PH1), "
                  "GS1 — стакан сбоку с виски и льдом на чёрном (карта свечения жидкости), GC1 — каустика на чёрном столе сверху (накладка), FW1 — дерево рамы доски без повтора, "
                  "WL1 — большой участок стены с неровной покраской. Запуск: design/tools/kie/kie_batch.ps1 -JobFile <этот файл>.",
        "outDir": W(G)[:-1], "resolution": "4K", "aspect": "1:1",
        "refs": {"PH1": W(D) + "gen74" + BS + "PH1_handset.png", "GL2": W(D) + "gen72" + BS + "GL2_glass_thin_base.png", "R22": W(R) + "R22-02_glass.png", "WK": W(D) + "tex" + BS + "wall_k_a.jpg"},
        "jobs": [{"label": "MB1_monitor_front", "refs": [], "aspect": "5:4", "resolution": "4K", "prompt": "MB1 (file label, not part of the image, never draw it). " + MB},
                 {"label": "MF1_monitor_foot", "refs": [], "aspect": "4:3", "resolution": "2K", "prompt": "MF1 (file label, not part of the image, never draw it). " + MF},
                 {"label": "PH2_handset_worn", "refs": ["PH1"], "aspect": "4:3", "resolution": "4K", "prompt": "PH2 (file label, not part of the image, never draw it). " + PH},
                 {"label": "GS1_glass_side", "refs": ["GL2", "R22"], "aspect": "1:1", "resolution": "2K", "prompt": "GS1 (file label, not part of the image, never draw it). " + GS},
                 {"label": "GC1_caustic", "refs": ["R22"], "aspect": "16:9", "resolution": "2K", "prompt": "GC1 (file label, not part of the image, never draw it). " + GC},
                 {"label": "FW1_frame_wood", "refs": [], "aspect": "16:9", "resolution": "4K", "prompt": "FW1 (file label, not part of the image, never draw it). " + FW},
                 {"label": "WL1_wall", "refs": ["WK"], "aspect": "16:9", "resolution": "4K", "prompt": "WL1 (file label, not part of the image, never draw it). " + WL}]}
io.open(sys.argv[1], 'w', encoding='utf-8', newline='\n').write(json.dumps(spec, ensure_ascii=False, indent=1)); print('ok')
