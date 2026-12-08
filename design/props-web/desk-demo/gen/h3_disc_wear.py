import json, sys
dust = ('Dark-field macro photograph, straight top-down, of a perfectly flat glossy black glass sheet filling the whole square frame. On it, only household dust: '
        'unevenly scattered tiny dust specks of different sizes, a few small clusters, four or five short thin curled lint fibers. The dust glows pale gray against pure black. '
        'Large areas are completely clean pure black. No fingerprints, no scratches, no smudges, no reflections, no highlights, no gradient, no text, no border. Sharp focus, photographic.')
jobs = [{'label': 'dust_s%d' % s, 'prompt': dust, 'aspect': [1, 1], 'mp': 4, 'seed': s} for s in (1, 2)]
json.dump({'outDir': 'E:/Projects/bunker-media/probes/3d/desk_demo/gen81', 'jobs': jobs}, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
