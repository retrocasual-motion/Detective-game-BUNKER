"""Пробные фото для четырёх стилей сайта VAULTLINE. Локальная H3-Image (бесплатно), не финал. python -X utf8 vaultline_jobs.py → job.json"""
import json, pathlib
O = pathlib.Path('E:/Projects/bunker-media/design_ui/web/vaultline/gen')
G = 'E:/Projects/bunker-media/places/experiment/gen/eye_photo3/'
PH = ' Real photograph from 2008, Canon EOS 5D, natural film-like contrast, real materials with fine texture, no text, no letters, no people.'
J = [
 dict(label='hero_portal', aspect=[1072, 565], mp=2.4, prompt='Wide corporate landscape photograph of a Colorado mountain valley at blue hour just before sunrise. On the right third a low concrete portal with a rounded arch is set into a grassy hillside, a plain heavy grey steel door in it, one small warm lamp above the door throws a soft golden pool on the gravel path. Dark pine forest, distant snow-dusted peaks, thin mist in the valley. The left half is open calm sky and dark slopes with lots of empty space.' + PH),
 dict(label='common_room', aspect=[1072, 565], mp=2.4, refs=[G + 'EYEP_Медкабинет_2.png'], prompt='Keep the architecture of <Picture 1>: the low vaulted concrete ceiling with ribs, painted pipes, and the painted lower wall band with three thin horizontal stripes on top. Turn the room into a spacious warm underground common room, brochure quality: the lower wall band is warm ochre yellow, dark wood floor with a large woven rug, two deep fabric sofas with folded wool plaids, brass floor lamps, a low table with mugs and books, a long wooden dining table with chairs in the back, a tall bookshelf with many books, two green plants. Both side walls are one solid continuous painted concrete surface from front to back, deep underground; all light comes from the brass floor lamps and three round wall lamps. Evenly woven plain rug. Soft warm light, inviting, bright enough to see every detail.' + PH),
 dict(label='cutaway', aspect=[1072, 565], mp=2.4, prompt='Flat vector-style editorial illustration from 2009, screen-print look with slight paper grain, limited palette of deep olive green, mustard yellow #C9A026, warm cream and dark charcoal. A cross-section of a mountain: above, a calm cream sky with a pale sun, simple pine trees and snow-capped ridges; below the surface, inside the dark earth layers, three separate cosy rounded-arch rooms side by side glowing warm yellow: the first with a bed and a lamp, the second with a long table and a kettle, the third with armchairs and a bookshelf. Clean shapes, lots of empty sky at the top, no text, no letters, no people.'),
]
T = dict(mug='a thick ceramic mug of steaming tea on a dark wooden table beside a brass lamp',
 bed='a neatly made single bed with a grey wool blanket and a white pillow against a concrete wall with an ochre lower band and three thin stripes, warm bedside lamp',
 chess='a chess game in progress on a low wooden table, seen from close, warm lamp light',
 soup='a bowl of tomato soup and sliced dark bread on a wooden table, seen from directly above',
 books='a row of well-read old paperback books on a wooden shelf with blank spines, warm side light',
 plant='a green potted fern under a warm lamp against a plain concrete wall',
 corridor='a clean quiet underground corridor with a vaulted ceiling, warm grey walls with three thin mustard stripes, soft round wall lamps',
 slippers='a pair of grey felt slippers on a woven rug beside a bed, low warm light',
 peaks='snow-dusted Colorado peaks at sunrise above a dark pine forest',
 pencils='an open blank notebook and two sharpened pencils on a wooden desk, soft warm light',
 kettle='a steel kettle with steam on a gas-free electric hob in a tidy small kitchen',
 pine='frost on pine needles very close, pale morning light')
J += [dict(label='t_' + k, aspect=[1, 1], mp=0.8, prompt='Square close photograph: ' + v + '. Simple composition, one subject, shallow depth of field.' + PH) for k, v in T.items()]
import sys  # python vaultline_jobs.py common_room 2,3 — только названный кадр с другими номерами пробы
if len(sys.argv) > 1:
    J = [dict(j, label=f"{j['label']}_s{s}", seed=int(s)) for j in J if j['label'] == sys.argv[1] for s in sys.argv[2].split(',')]
json.dump(dict(outDir=str(O), jobs=J), open(O / 'job.json', 'w', encoding='utf8'), ensure_ascii=False)
