# Экраны вещей в руках для лёгкой страницы (итерация 58): вырезки из принятых макетов интерфейса.
# Экран не работает — это картинка, чтобы видеть свечение экрана при свете комнаты; интерфейс делает игра.
#   python lite_screens.py [папка макетов] [папка демо]
import sys, os
from PIL import Image
src = sys.argv[1] if len(sys.argv) > 1 else 'E:/Projects/bunker-media/design_ui/pc'
out = os.path.join(sys.argv[2] if len(sys.argv) > 2 else 'E:/Projects/bunker-media/probes/3d/desk_demo', 'screens'); os.makedirs(out, exist_ok=True)
# макет, рамка экрана на макете, размер картинки, имя
SCREENS = [
    ('S41_lock.png', (696, 62, 1224, 940), (480, 800), 'phone48_lock.jpg'),       # телефон 48: экран блокировки
    ('S22_BG-3.png', (272, 70, 1650, 932), (1280, 800), 'laptop47_login.jpg'),    # ноутбук 47: экран входа
    ('S43_A-play.png', (330, 150, 1292, 872), (640, 480), 'camera24_play.jpg'),   # камера 24: просмотр кадра
]
for f, box, size, name in SCREENS:
    im = Image.open(os.path.join(src, f)).convert('RGB').crop(box).resize(size, Image.LANCZOS); im.save(os.path.join(out, name), quality=90)
    print(name, im.size, os.path.getsize(os.path.join(out, name)) // 1024, 'КБ')
