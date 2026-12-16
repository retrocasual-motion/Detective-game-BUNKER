"""Фото сайта VAULTLINE по принятому бункеру: общая зона (SM26-T), жилая комната (SM34-Z8), дверь портала (BP1-A).
Локальная H3-Image, бесплатно. Запуск: python -X utf8 stay_jobs.py <метка|all> <seeds> → job.json; потом tools/comfy/h3_image.py"""
import json, pathlib, sys
G = pathlib.Path('E:/Projects/bunker-media/design_ui/web/vaultline/gen')
WALL = 'E:/Projects/bunker-media/case_frames/FINAL/24/24-08.png'
ARCH = (' The architecture follows <Picture 2>: a low vaulted concrete ceiling with ribs and a few cream-painted pipes along it. The walls are freshly painted, clean and even, warm cream-grey with a fine roller texture; '
        'below waist height runs a medium warm taupe-brown band with three thin ochre lines along its top edge. All walls are solid and continuous, deep underground.')
PHOTO = (' Inviting travel-brochure interior photograph, 2008, Canon EOS 5D on a tripod at seated eye level, 35 mm lens, straight verticals. Bright warm evening light: the lamps glow, and a large soft bounced light fills the whole room so every corner is open and readable, '
         'with gentle soft shadows and rich natural colours. Real fabric weave and wood grain. No people, no text, no letters, no television, no windows.')
J = dict(
 lounge=dict(refs=[str(G / 'ref_lounge.png'), WALL], prompt='Eye-level photograph of the same lounge corner that <Picture 1> shows from above, keeping its exact furniture and arrangement. The camera stands at the near edge of the rug beside the armchair and looks '
   'towards the corner. Along the left wall: a low open wooden crate-shelf packed with vinyl records, then a low dark wood shelf with a few record sleeves and books on top, then in the corner a narrow dark wood bookcase with books. On the far wall: a low dark wood cabinet with '
   'a silver record player on it, its lid open and a black record on the platter, and next to it a beige woven two-seat sofa with one cushion and a folded cream wool plaid, facing us, under a brass wall lamp with a round glass globe. On the right: the second beige two-seat sofa, seen from the side. '
   'In the left foreground, partly cropped by the frame: one mustard-ochre armchair turned towards the record player. An acoustic guitar leans beside the bookcase, a green potted plant stands next to it. The record player is clearly visible and close, the visual centre of the picture. A plain terracotta-red rug on a warm oak floor. Two brass globe wall lamps give pools of warm light.' + ARCH + PHOTO),
 room=dict(refs=[str(G / 'ref_room8.png'), WALL], prompt='Eye-level photograph of the same small bedroom that <Picture 1> shows from above, keeping its exact furniture and arrangement. The camera stands in the opposite corner and looks across the room to the bed. One single bed with a low dark wood frame, '
   'white linen, one white pillow and a folded grey-blue wool blanket across the foot; beside its head one small dark wood nightstand with a round glowing lamp; at the right edge of the frame a small dark wood desk with a wooden chair. Warm oak floor, '
   'the lamp gives a soft warm pool of light on the wall. One book and a plain mug on the nightstand, a beige armchair at the left edge.' + ARCH + PHOTO),
 portal=dict(refs=[str(G / 'hero_portal.png')], prompt='Keep <Picture 1> exactly as it is: same valley, sky, trees, concrete arch, lamp and light. Change only the door in the arch: one plain heavy dark olive-grey painted steel door leaf with a visible steel frame, two big hinges on the right side and one sturdy vertical lever handle on the left side. Real photograph.'),
)
which, seeds = sys.argv[1], [int(s) for s in sys.argv[2].split(',')]
jobs = [dict(label=f'{k}_s{s}', seed=s, aspect=[1072, 565], mp=2.4, **v) for k, v in J.items() if which in ('all', k) for s in seeds]
json.dump(dict(outDir=str(G), jobs=jobs), open(G / 'job.json', 'w', encoding='utf8'), ensure_ascii=False)
