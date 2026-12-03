import json, io, sys, os
BS = chr(92); W = lambda p: p.replace('/', BS)
D = "E:/Projects/bunker-media/probes/3d/desk_demo/"; G = D + "gen78/"; os.makedirs(G, exist_ok=True)
FLAT = ("Completely even shadowless light, as on a flatbed scanner: no highlights, no light gradients, no cast shadows. Orthographic, no perspective, no vignette. "
        "Photorealistic, extremely sharp, a real photograph. No text, no numbers, no logos. No white chips, no white marks, no white specks, no bright scratches. ")
STEEL = ("old office furniture sheet steel painted in dark graphite-grey semi-matte enamel (hex 47484B), with the fine orange-peel micro-texture of sprayed enamel. "
         "Thirty years of office use: the sheen is uneven - duller rubbed zones, slightly glossier zones polished by hands, very fine hairline scratches that are darker or duller than the paint, "
         "a few soft shallow dents, faint darker grime towards the edges and corners, a few tiny dark spots of bare metal only at the very edges. Subtle, low-contrast, believable. ")
CF = ("Flat technical texture photograph, seen exactly from the front, of two drawer fronts of an old steel office filing cabinet, stacked one above the other and filling the whole picture edge to edge: "
      "the picture shows ONLY the two drawer faces, separated by one thin dark horizontal gap exactly at the middle of the picture height. No cabinet body, no floor, no background. "
      "Each drawer front is a pressed panel, 42 cm wide and 27 cm high, with a softly rounded pressed rim, made of " + STEEL +
      "In the lower centre of each drawer front there is one small pressed-steel label holder, 8 cm wide and 3.5 cm high, holding a blank yellowed card. "
      "NO handles, NO pulls, NO locks, NO keyholes: the upper half of each drawer front is plain painted steel. The two drawers differ slightly in wear. ")
CS = ("Flat technical texture photograph, seen exactly from the front, of one single continuous flat side panel of an old steel office filing cabinet, filling the whole picture edge to edge: "
      "no edges, no seams, no rivets, no floor, no background - only the painted sheet. The area shown is 0.66 m wide and 1.17 m high. The panel is " + STEEL +
      "The tone varies gently in broad soft clouds so that no two areas look the same; slightly more grime and scuffs in the lower third, one long faint diagonal scuff at hip height. ")
BSP = ("Flat technical texture photograph, seen exactly from the front, of the spines of seven lever arch files (office ring binders) standing upright side by side in a tight row and filling the whole picture edge to edge: "
       "seven equal vertical spines, each exactly one seventh of the picture width and the full picture height; between them only hairline dark gaps. No shelf, no background. "
       "Each spine is grey board covered with coloured PVC-coated paper with a fine linen emboss. In the upper half of each spine there is a tall narrow paper label in a clear plastic pocket: "
       "blank, slightly yellowed, with faint ruled lines and no writing. Below the label, in the lower third, a round finger hole with a nickel ring. Along the very bottom edge a thin metal protective rail. "
       "Spine colours from left to right: very dark bottle green, dark graphite grey, dark mustard ochre, dark petrol blue-green, dark chocolate brown, black, dark olive. All colours deep, muted, desaturated. "
       "Used for years: rubbed corners, slightly scuffed edges, small creases and dull patches, labels at slightly different heights. ")
BCV = ("Flat technical texture photograph, seen exactly from the front, of the flat side cover of one lever arch file (office ring binder), filling the whole picture edge to edge: only the cover, no shelf, no background. "
       "The cover is 16 cm wide and 20 cm high: grey board covered with very dark bottle-green PVC-coated paper with a fine linen emboss. Near the right edge, in a vertical row, three small nickel rivets. "
       "Along the very bottom edge a thin metal protective rail. Used for years: rubbed corners, faint scuffs, a soft crease, dull patches, uneven sheen. Deep, muted colour. ")
spec = {"_about": "GEN78 — по отзыву автора 04.12: шкаф и папки справа «без материала» — фото-фактуры. CF — два фасада ящиков, CS — лист боковины, BSP — корешки семи папок, BCV — крышка первой папки. "
                  "Запуск: design/tools/kie/kie_batch.ps1 -JobFile <этот файл>.",
        "outDir": W(G)[:-1], "resolution": "2K", "aspect": "3:4", "refs": {},
        "jobs": [{"label": "CF1_drawers", "refs": [], "aspect": "3:4", "prompt": "CF1 (file label, not part of the image, never draw it). " + CF + FLAT},
                 {"label": "CS1_side", "refs": [], "aspect": "9:16", "prompt": "CS1 (file label, not part of the image, never draw it). " + CS + FLAT},
                 {"label": "BSP1_spines", "refs": [], "aspect": "3:2", "prompt": "BSP1 (file label, not part of the image, never draw it). " + BSP + FLAT},
                 {"label": "BCV1_cover", "refs": [], "aspect": "4:5", "prompt": "BCV1 (file label, not part of the image, never draw it). " + BCV + FLAT}]}
io.open(sys.argv[1], 'w', encoding='utf-8', newline='\n').write(json.dumps(spec, ensure_ascii=False, indent=1)); print('ok')
