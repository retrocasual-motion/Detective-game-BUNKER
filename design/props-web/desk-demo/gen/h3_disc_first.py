# h3_disc1.py <out json> — задание локальной модели: верх диска с надписью (4 зерна), маски износа (по 2 зерна)
import json, sys
R = 'E:/Projects/bunker-media/references/real/R23_disc/cdr/R23C-12.jpg'
top = ('Top-down orthographic studio photograph of a single white inkjet-printable CD-R disc, label side up, lying flat on a pure matte black background. '
       'The disc is perfectly centered and perfectly circular, its outer edge touches the four sides of the square frame. Same disc type as in <Picture 1>: matte cool-white printable coating '
       'from the hub to the edge, a small clear transparent polycarbonate hub with a thin silver mirror ring around the center hole, a very thin silver rim at the outer edge. '
       'No brand, no logo, no printed text anywhere on the disc. Across the upper half of the white area, one line of handwriting in a black permanent marker, slightly uneven human hand, '
       'ink a little darker at the ends of strokes, written in Russian Cyrillic letters exactly: \u00ab\u041f\u0440\u0438\u043b. 7 \u00b7 \u0421\u0435\u0440\u0432\u0435\u0440 VL-31\u00bb (without the quotation marks). No other writing. '
       'The lower half of the white area is empty. Light signs of handling: a few faint gray smudges, tiny scuffs and a few dust specks on the white coating, no stains, no yellowing. '
       'Soft even diffuse light from above, no glare, no hard shadow, sharp focus, photographic realism, high detail.')
scr = ('Dark-field macro photograph, straight top-down, of a perfectly flat glossy black acrylic sheet filling the whole square frame. On it, sparse light hairline scratches: '
       'a few long very thin straight scratches in random directions, several short fine curved arcs, a couple of tiny scuff clusters. The scratches glow thin and pale against pure black. '
       'Most of the surface is clean pure black. No dust, no fingerprints, no reflections, no highlights, no gradient, no text, no border. Sharp focus, photographic.')
fpr = ('Dark-field macro photograph, straight top-down, of a perfectly flat glossy black glass sheet filling the whole square frame. On it, three faint greasy human fingerprints with visible fine ridge pattern, '
       'one soft smeared thumb smudge, sparse tiny dust specks and two short thin lint fibers. Everything glows pale gray against pure black, low contrast. Most of the surface is clean pure black. '
       'No scratches, no reflections, no highlights, no gradient, no text, no border. Sharp focus, photographic.')
jobs = [{'label': 'top_s%d' % s, 'prompt': top, 'refs': [R], 'aspect': [1, 1], 'mp': 4, 'seed': s} for s in (1, 2, 3, 4)]
jobs += [{'label': 'scr_s%d' % s, 'prompt': scr, 'aspect': [1, 1], 'mp': 4, 'seed': s} for s in (1, 2)]
jobs += [{'label': 'fpr_s%d' % s, 'prompt': fpr, 'aspect': [1, 1], 'mp': 4, 'seed': s} for s in (1, 2)]
json.dump({'outDir': 'E:/Projects/bunker-media/probes/3d/desk_demo/gen81', 'jobs': jobs}, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
