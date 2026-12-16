# hand_meas.py <метка> — яркость короба в руках (крышка, перёд) против папки дела в руках (белый ярлык, картон): среднее по самым светлым 10 % участка
import sys, numpy as np
from PIL import Image
tag = sys.argv[1]
def mx(f, box):
    a = np.asarray(Image.open(f).convert('RGB').crop(box)).reshape(-1, 3).astype(float); l = a.sum(1); return a[l >= np.percentile(l, 90)].mean(0).round()
for lamp in (1, 0):
    print('лампа', lamp, 'короб: крышка', mx('hand/hand_%s_%d_a.png' % (tag, lamp), (500, 260, 1000, 520)), 'перёд', mx('hand/hand_%s_%d_a.png' % (tag, lamp), (450, 600, 1050, 760)), '| папка: ярлык', mx('hand/cmp_fold_%d.png' % lamp, (700, 270, 940, 390)), 'картон', mx('hand/cmp_fold_%d.png' % lamp, (580, 420, 860, 660)))
