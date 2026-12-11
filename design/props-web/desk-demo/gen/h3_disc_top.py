# h3_disc2.py <out json> — верх диска, вторая проба: живой почерк маркером, без кавычек
import json, sys
R = 'E:/Projects/bunker-media/references/real/R23_disc/cdr/R23C-12.jpg'
top = ('Top-down orthographic studio photograph of a single white inkjet-printable CD-R disc, label side up, lying flat on a pure matte black background. '
       'The disc is perfectly centered and perfectly circular and fills the square frame almost edge to edge. Same disc type as in <Picture 1>: matte cool-white printable coating '
       'from the hub to the edge, a small clear transparent polycarbonate hub around the center hole, a very thin silver rim at the outer edge. '
       'No brand, no logo, no printed text anywhere on the disc. Across the upper half of the white area there is one line written by hand with a thick black permanent marker. '
       'The handwriting reads: \u041f\u0440\u0438\u043b. 7 \u00b7 \u0421\u0435\u0440\u0432\u0435\u0440 VL-31 '
       'It is real hurried handwriting of a tired police clerk, not a font: letters of uneven size and spacing, the baseline drifts slightly, strokes about two millimetres thick with visible streaks, '
       'ink pooled into darker dots where strokes start and end, a few strokes slightly dry and grayish, the same marker look as the handwriting in <Picture 1>. '
       'No quotation marks, no brackets, no underline, no other writing. The lower half of the white area is empty. '
       'Very light signs of handling: two or three very faint gray smudges and a few tiny dust specks on the white coating, no stains, no yellowing. '
       'Soft even diffuse light from above, no glare, no hard shadow, sharp focus, photographic realism, high detail.')
jobs = [{'label': 'top2_s%d' % s, 'prompt': top, 'refs': [R], 'aspect': [1, 1], 'mp': 4, 'seed': s} for s in (11, 12, 13, 14, 15, 16)]
json.dump({'outDir': 'E:/Projects/bunker-media/probes/3d/desk_demo/gen81', 'jobs': jobs}, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
