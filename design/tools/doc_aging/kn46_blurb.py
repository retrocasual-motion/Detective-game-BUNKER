"""Роман Кейт (46, п. 2): аннотация на задней обложке. Печать рисует код, NB3 даёт только чистую книгу.
python -X utf8 design/tools/doc_aging/kn46_blurb.py   → 46/things/show_A1…A4.jpg
"""
import cv2, numpy as np
from playwright.sync_api import sync_playwright
D = 'E:/Projects/bunker-media/probes/doc_aging/46/things/'
TEXT = ['Когда-то Джудит Хэмптон дала подруге слово: придёт срок рожать — она будет рядом. И вот за ней прислали. Англичанку в горах не ждут, '
        'а в провожатые ей достался Йен Мейтленд, вождь клана, который не привык ни просить, ни объяснять. Путь долгий, оба упрямы, '
        'и Джудит всё меньше уверена, что хочет обратно домой.',
        'Но есть ещё одна причина, по которой она едет на север. О ней не знает никто, и лучше бы так и осталось.']
W, H = 1050, 1700                                          # 10 точек на миллиметр
# углы задней обложки (без корешкового паза) в кадре 1080 × 806, отступ текста сверху (мм), цвет печати, светлая по тёмному
V = {'A1': ([[611, 137], [936, 110], [997, 645], [655, 686]], 54, '#3a2b1c', 0), 'A2': ([[618, 108], [968, 108], [968, 691], [618, 691]], 24, '#26243a', 0),
     'A3': ([[630, 112], [968, 112], [968, 682], [630, 682]], 66, '#f0dfb4', 1), 'A4': ([[611, 127], [943, 127], [943, 664], [611, 664]], 24, '#33210f', 0)}
HTML = '''<body style="margin:0;width:1050px;height:1700px;background:%s;color:%s;font:38px/1.4 Georgia,serif">
<div style="position:absolute;left:125px;width:800px;top:%dpx;hyphens:auto" lang=ru><p style="margin:0 0 42px;text-align:center;font:italic 46px Georgia">Шотландия,
конец XII века</p><p style="margin:0 0 30px;text-align:justify">%s</p><p style="margin:0;text-align:justify">%s</p></div>
<div style="position:absolute;left:125px;top:1545px;font:27px Georgia;letter-spacing:3px">ИСТОРИЧЕСКИЙ РОМАН</div></body>'''

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': W, 'height': H})
        for k, (q, top, ink, dark) in V.items():
            pg.set_content(HTML % ('#000' if dark else '#fff', '#fff' if dark else '#000', top * 10, *TEXT))
            t = cv2.imdecode(np.frombuffer(pg.screenshot(), np.uint8), 0).astype(np.float32) / 255
            a = t if dark else 1 - t                        # покрытие краской
            im = cv2.imread(f'{D}nb3_TN46-{k}b.jpg'); s = im.shape[1] / 1080
            M = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), np.float32(q) * s)
            a = cv2.warpPerspective(cv2.GaussianBlur(a, (0, 0), .7), M, im.shape[1::-1], flags=cv2.INTER_AREA)[..., None] * .9
            c = np.float32([int(ink[i:i + 2], 16) for i in (5, 3, 1)]); f = im.astype(np.float32)
            lum = cv2.GaussianBlur(f.mean(-1), (0, 0), 25)[..., None]; x0, y0 = (np.float32(q).mean(0) * s).astype(int)
            f = f * (1 - a) + c * np.clip(lum / lum[y0, x0], .6, 1.25) * a
            cv2.imwrite(f'{D}show_{k}.jpg', np.clip(f, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
        b.close()
