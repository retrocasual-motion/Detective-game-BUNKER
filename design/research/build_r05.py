"""Сборка ролика 05 Леи: куски 1080p, каты по концу речи + 1 с, русские субтитры (ASS, жёлто-оранжевые, без фона)."""
import subprocess, os, sys
import cv2, numpy as np
from clean_voice import clean
FF = "C:/Program Files/Shutter Encoder/app/Library/ffmpeg.exe"
# куски со следом от кольца: ring_mark.py <1080_v3/PN.mp4> <ring/PN.mp4> PN
D = "E:/Projects/bunker-media/references/locations/interview_set/flow/r05/ring"
OUT = sys.argv[1]

# (файл, длина куска, [(начало, конец, текст)], [(a, b, k)]) — время внутри исходного куска.
# Последнее — паузы под вопрос интервьюера: тихий участок a..b доигрывается назад и снова вперёд
# с замедлением k; границы — целые кадры, (b-a)·k тоже, иначе речь отстаёт от губ (Лея просто молчит и смотрит), пауза растёт на 2·(b−a)·k секунд.
PIECES = [
    ("P1.mp4", 8.9, [(2.2, 4.1, "Мне смотреть в камеру или на вас?"),
                     (5.3, 6.3, "Хорошо."),
                     (7.2, 8.4, "Лея Моро.")], []),
    ("P2.mp4", 8.0, [(1.5, 4.55, "Из Франции. В Америке живу уже несколько лет."),
                     (5.2, 6.4, "Преподаю рисование."),
                     (6.5, 7.85, "В основном взрослым.")], [(7 / 24, 19 / 24, 1.0), (111 / 24, 121 / 24, 1.5)]),
    ("P3a.mp4", 7.0, [(1.25, 5.25, "Хочу понять, каково это — месяц без внешнего мира."),
                      (5.3, 6.95, "Без новостей, без телефона.")], [(1 / 24, 7 / 24, 1.5), (14 / 24, 22 / 24, 1.0)]),
    ("P3b.mp4", 7.0, [(1.1, 2.75, "И порисовать, наверное."),
                      (2.8, 5.4, "Сама давно не рисовала."),
                      (5.45, 6.95, "Может, там получится.")], []),
    ("P4.mp4", 7.7, [(3.9, 5.65, "Мама, наверное."),
                     (5.75, 7.3, "Она во Франции.")], []),
    ("P5.mp4", 7.0, [(1.3, 3.4, "Не нужно. Всё хорошо."),
                     (5.1, 6.1, "Merci.")], [(5 / 24, 17 / 24, 1.0)]),
]
# после какого куска и за сколько кадров закрыть рот перед катом
EASE = {1: 8, 2: 6, 4: 14}


def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


# &HAABBGGRR: цвет F2B840 (жёлто-оранжевый), обводка — тонкая тёмная полупрозрачная, без подложки
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 0", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
       "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
       "MarginR, MarginV, Encoding",
       "Style: Sub,Arial,38,&H0040B8F2,&H0040B8F2,&H90000000,&H00000000,0,0,0,0,100,100,0.3,0,1,1.4,0,2,80,80,56,204",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
parts = []
t0 = 0.0
tmp = os.path.join(D, "_tmp"); os.makedirs(tmp, exist_ok=True)
for i, (f, cut, cues, holds) in enumerate(PIECES):
    shift = lambda t: t + sum(2 * (y - x) * k for x, y, k in holds if t >= y)
    for a, b, text in cues:
        ass.append(f"Dialogue: 0,{ts(t0 + shift(a))},{ts(t0 + shift(min(b, cut)))},Sub,,0,0,0,,{text}")
    p = os.path.join(tmp, f"p{i}.mp4")
    segs = []  # (a, b, k, задом наперёд)
    pos = 0.0
    for x, y, k in holds:
        segs += [(pos, y, 1, False), (x, y, k, True), (x, y, k, False)]
        pos = y
    segs.append((pos, cut, 1, False))
    fc = []
    for n, (x, y, k, rev) in enumerate(segs):
        L = round((y - x) * k * 24) / 24; e = 1e-3        # e: граница чуть раньше кадра, чтобы trim его не терял
        slow = f",setpts={k}*PTS,minterpolate=fps=24:mi_mode=mci" if k != 1 else ""
        fc.append(f"[0:v]trim={max(0, x - e):.4f}:{y - e:.4f},setpts=PTS-STARTPTS{',reverse' if rev else ''}{slow},fps=24[v{n}]")
        fc.append(f"[0:a]atrim={x}:{y},asetpts=PTS-STARTPTS{',areverse' if rev else ''}"
                  f"{f',atempo={1 / k:.4f}' if k != 1 else ''},apad,atrim=0:{L:.5f}[a{n}]")
    fc.append("".join(f"[v{n}][a{n}]" for n in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]")
    subprocess.run([FF, "-v", "error", "-y", "-i", os.path.join(D, f), "-filter_complex", ";".join(fc),
                    "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", p], check=True)
    parts.append(p)
    t0 += shift(cut)


def ease_into_next(p, nxt, n):
    """Последние n кадров куска (уже без речи) плавно подводим к первому кадру следующего: рот успевает закрыться."""
    b = cv2.VideoCapture(nxt).read()[1]; gb = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    c = cv2.VideoCapture(p); fr = []
    while True:
        ok, f = c.read()
        if not ok:
            break
        fr.append(f)
    h, w = gb.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    for i in range(n):
        k = (i + 1) / (n + 1); k = k * k * (3 - 2 * k)
        a = fr[-n + i]; ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
        fab = dis.calc(ga, gb, None); fba = dis.calc(gb, ga, None)
        wa = cv2.remap(a, xx - k * fab[..., 0], yy - k * fab[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        wb = cv2.remap(b, xx - (1 - k) * fba[..., 0], yy - (1 - k) * fba[..., 1], cv2.INTER_CUBIC,
                       borderMode=cv2.BORDER_REPLICATE)
        fr[-n + i] = cv2.addWeighted(wa, 1 - k, wb, k, 0)
    out = p.replace(".mp4", "e.mp4")
    pr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "24",
                           "-i", "-", "-i", p, "-map", "0:v", "-map", "1:a",
                           # без accurate_rnd кадр темнеет на ~1 % — на кате мигнёт яркость
                           "-vf", "scale=flags=accurate_rnd+full_chroma_int+bicubic", "-c:v", "libx264", "-crf", "15",
                           "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", out], stdin=subprocess.PIPE)
    for f in fr:
        pr.stdin.write(f.tobytes())
    pr.stdin.close(); pr.wait()
    return out


for i, n in EASE.items():
    parts[i] = ease_into_next(parts[i], parts[i + 1], n)
assf = os.path.join(tmp, "subs.ass")
open(assf, "w", encoding="utf-8").write("\n".join(ass) + "\n")
lst = os.path.join(tmp, "list.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
nosub = OUT.replace(".mp4", "_nosub.mp4")
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(tmp, "raw.mp4")],
               check=True)
# снять свой гул каждого куска и положить общий тихий фон
# звук каждого куска — ровно по числу его кадров, иначе к концу ролика речь уезжает от губ
xs, bounds = [], [0.0]
for p in parts:
    n = int(round(cv2.VideoCapture(p).get(7) * 2000))      # 48000 / 24
    a = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", p, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)[:n]
    xs.append(np.pad(a, (0, n - len(a)))); bounds.append(bounds[-1] + n / 48000)
x = np.concatenate(xs)
subprocess.run([FF, "-v", "error", "-y", "-i", os.path.join(tmp, "raw.mp4"), "-f", "f32le", "-ar", "48000", "-ac", "1",
                "-i", "-", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ac", "2", nosub],
               input=clean(x, bounds).astype(np.float32).tobytes(), check=True)
# фильтр subtitles: путь с двоеточием экранируем
esc = assf.replace("\\", "/").replace(":", "\\:")
subprocess.run([FF, "-v", "error", "-y", "-i", nosub, "-vf", f"subtitles='{esc}'",
                "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "copy", OUT], check=True)
print("total", round(t0, 2), "s ->", OUT)
