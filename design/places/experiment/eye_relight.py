"""Свет опорных видов «от двери» (L-A, автор 08.12: «забыл про киношность… плоско», выбор «2, генератор»).

Генератор (nbpro, 18 кр.) пересвечивает принятый фото-вид R-B: меняется только свет — источники
с формой и спадом, глубина, своды в тени. Результат — references/places/eye/EYE_*.png.
Запуск: python eye_relight.py <outdir> [метки…] > job.json; затем design/tools/kie/kie_quick.py job.json.
Проверка до показа: средняя яркость около 60/255 (медкабинет светлее), разброс заметно выше прежнего.
"""
import json, sys

SRC = "E:/Projects/bunker-media/places/experiment/gen/eye_light/"   # src_*.jpg — уменьшенные копии принятых фото-видов
JOBS = [
 {
  "label": "EYEL_kabinet",
  "model": "nbpro",
  "prompt": "Relight this photo — change ONLY the lighting, keep everything else exactly: same camera, framing, room, every object, its position, shape, colour and texture, the same grain and fine detail. Make it a cinematic, low-key, moody evening shot of a real underground office, lit only by its own lamps, with real depth: the brass desk lamp is the main light — a warm, clearly shaped pool of light on the desk top, the chair and the wall just behind it, falling off smoothly into shadow; the small wall plafond near the cabinet on the left is dim and warm, with a soft fan of light on the wall around it fading down the wall; the ceiling lights are off. The barrel vault and pipes go into deep warm shadow toward the top, only the ribs near the lamps catch soft highlights. The corners of the room, the floor near the camera and the near left and right edges of the frame are dark, the rug is lit in a soft gradient from the desk toward the camera, the back wall has a gradient from the lamp pool to darker edges. Shadows are deep but not black, slightly cooler than the warm lamp light; the overall picture is clearly darker than now, average brightness about a quarter of full white, but everything still readable. No haze, no smoke, no lens flares, no new light sources, nothing added or removed.",
  "ref": [
   "E:\\Projects\\bunker-media\\places\\experiment\\gen\\eye_light\\src_kabinet.jpg"
  ],
  "aspect": "3:2"
 },
 {
  "label": "EYEL_Медкабинет",
  "model": "nbpro",
  "prompt": "Relight this photo — change ONLY the lighting, keep everything else exactly: same camera, framing, room, every object, its position, shape, colour and texture, the same grain and fine detail. Make it a cinematic, moody shot of a real underground room, lit only by its own fixtures, with real depth: the two wall lamps high on the side walls and the small plafond on the back wall are the light sources — each throws a clear fan of neutral-warm light on its wall and onto the furniture below it, fading downward and sideways. This is the brightest room of the shelter: everything is clearly visible, but with gradients — the couch, desk and copier lit, the glass cabinet in the right foreground partly in shadow. Overall a bit darker than now, about a third of full white. The light is motivated: every bright area sits next to one of these sources and falls off smoothly with distance; nothing near the camera is brighter than the area around the sources — the floor and the near edges of the frame are in soft shadow. The barrel vault and pipes go into shadow toward the top, only ribs near the lamps catch soft highlights; corners are dark. Shadows are deep but not black, slightly cooler than the lamp light. No haze, no smoke, no lens flares, no new light sources, nothing added or removed.",
  "ref": [
   "E:\\Projects\\bunker-media\\places\\experiment\\gen\\eye_light\\src_Медкабинет.jpg"
  ],
  "aspect": "3:2"
 },
 {
  "label": "EYEL_Радиопост",
  "model": "nbpro",
  "prompt": "Relight this photo — change ONLY the lighting, keep everything else exactly: same camera, framing, room, every object, its position, shape, colour and texture, the same grain and fine detail. Make it a cinematic, moody shot of a real underground room, lit only by its own fixtures, with real depth: the desk lamp is the main light — a warm, clearly shaped pool on the desk, the keyboard and the wall behind it, falling off into shadow; the small dial of the receiver in the rack glows faintly warm and lights only its immediate surroundings; the ceiling light is off. The rack, the interview window and the far corners sit in soft dim light. Clearly darker than now, about a quarter of full white, everything still readable. The light is motivated: every bright area sits next to one of these sources and falls off smoothly with distance; nothing near the camera is brighter than the area around the sources — the floor and the near edges of the frame are in soft shadow. The barrel vault and pipes go into shadow toward the top, only ribs near the lamps catch soft highlights; corners are dark. Shadows are deep but not black, slightly cooler than the lamp light. No haze, no smoke, no lens flares, no new light sources, nothing added or removed.",
  "ref": [
   "E:\\Projects\\bunker-media\\places\\experiment\\gen\\eye_light\\src_Радиопост.jpg"
  ],
  "aspect": "3:2"
 },
 {
  "label": "EYEL_Техническая",
  "model": "nbpro",
  "prompt": "Relight this photo — change ONLY the lighting, keep everything else exactly: same camera, framing, room, every object, its position, shape, colour and texture, the same grain and fine detail. Make it a cinematic, moody shot of a real underground room, lit only by its own fixtures, with real depth: the caged round wall plafonds are the light sources — each throws a clear fan of neutral light on its wall and the equipment below it (pumps, tank, workbench, switchboard), fading down and sideways into darker stretches of wall between them. A working room, brighter than the living rooms but with strong gradients; the middle of the floor and the foreground are dimmer. Clearly darker than now, about a quarter to a third of full white. The light is motivated: every bright area sits next to one of these sources and falls off smoothly with distance; nothing near the camera is brighter than the area around the sources — the floor and the near edges of the frame are in soft shadow. The barrel vault and pipes go into shadow toward the top, only ribs near the lamps catch soft highlights; corners are dark. Shadows are deep but not black, slightly cooler than the lamp light. No haze, no smoke, no lens flares, no new light sources, nothing added or removed.",
  "ref": [
   "E:\\Projects\\bunker-media\\places\\experiment\\gen\\eye_light\\src_Техническая.jpg"
  ],
  "aspect": "3:2"
 }
]


def main():
    out, labels = sys.argv[1], sys.argv[2:]
    jobs = [j for j in JOBS if not labels or j["label"] in labels]
    print(json.dumps({"outDir": out, "jobs": jobs}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
