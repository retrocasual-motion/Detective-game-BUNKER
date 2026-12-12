"""Сборка ролика 05 Леи: куски 1080p, каты по концу речи + 1 с, русские субтитры (ASS, жёлто-оранжевые, без фона)."""
import subprocess, os, sys
FF = "C:/Program Files/Shutter Encoder/app/Library/ffmpeg.exe"
D = "E:/Projects/bunker-media/references/locations/interview_set/flow/r05/1080_v2"
OUT = sys.argv[1]

# (файл, длина куска, [(начало, конец, текст)]) — время внутри куска
PIECES = [
    ("P1.mp4", 8.9, [(2.2, 4.1, "Мне смотреть в камеру или на вас?"),
                     (5.3, 6.3, "Хорошо."),
                     (7.2, 8.4, "Лея Моро.")]),
    ("P2.mp4", 11.5, [(2.5, 5.9, "Из Франции. В Америке живу уже несколько лет."),
                      (7.95, 9.2, "Преподаю рисование."),
                      (9.45, 10.9, "В основном взрослым.")]),
    ("P3a.mp4", 10.25, [(2.35, 5.95, "Хочу понять, каково это — месяц без внешнего мира."),
                        (7.1, 9.6, "Без новостей, без телефона.")]),
    ("P3b.mp4", 10.4, [(1.05, 2.55, "И порисовать, наверное."),
                       (2.6, 5.7, "Сама давно не рисовала."),
                       (7.6, 9.7, "Может, там получится.")]),
    ("P4.mp4", 8.15, [(3.4, 5.25, "Мама, наверное."),
                      (6.05, 7.5, "Она во Франции.")]),
    ("P5.mp4", 7.7, [(2.15, 4.3, "Не нужно. Всё хорошо."),
                     (6.15, 7.2, "Merci.")]),
]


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
for i, (f, cut, cues) in enumerate(PIECES):
    for a, b, text in cues:
        ass.append(f"Dialogue: 0,{ts(t0 + a)},{ts(t0 + min(b, cut))},Sub,,0,0,0,,{text}")
    p = os.path.join(tmp, f"p{i}.mp4")
    subprocess.run([FF, "-v", "error", "-y", "-i", os.path.join(D, f), "-t", f"{cut:.2f}",
                    "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", p], check=True)
    parts.append(p)
    t0 += cut
assf = os.path.join(tmp, "subs.ass")
open(assf, "w", encoding="utf-8").write("\n".join(ass) + "\n")
lst = os.path.join(tmp, "list.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
nosub = OUT.replace(".mp4", "_nosub.mp4")
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", nosub], check=True)
# фильтр subtitles: путь с двоеточием экранируем
esc = assf.replace("\\", "/").replace(":", "\\:")
subprocess.run([FF, "-v", "error", "-y", "-i", nosub, "-vf", f"subtitles='{esc}'",
                "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "copy", OUT], check=True)
print("total", round(t0, 2), "s ->", OUT)
