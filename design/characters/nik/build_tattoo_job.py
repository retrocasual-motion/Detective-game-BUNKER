# Nik's tattoo as a separate design. Real basis: Royal Engineers collar badge = grenade with nine flames over a scroll "UBIQUE"; corps badges are the usual British army tattoo. No readable letters (passport).
import json, pathlib
R = "E:/Projects/bunker-media/references/characters/nik/room_v1/NR1.png"
P = ("One picture split into two halves by a thin white line. LEFT half: a clean flat drawing of a tattoo design, black ink on white paper, front view, centred, nothing else. RIGHT half: macro photograph of the outer side of the left forearm of the man from the reference image (same skin, same dark hairs), with exactly the same design tattooed on it, {s} tall, a hand's width below the elbow, upright along the arm. "
     "The tattoo was done in 1990 by a cheap garrison-town tattooist: one needle, single colour, now twenty years old, blue-grey, lines slightly spread and soft under the skin, uneven fading, hairs growing over it; matte skin, real pores, soft window light. "
     "DESIGN: {d} Simple, few lines, believable, hand-drawn by a modest tattooist, not a modern illustration. No letters, no numbers, no text anywhere, no skull, no extra ornaments.")
G = "the British army engineers' flaming grenade: a plain round ball with a short neck band, out of which rise exactly nine separate pointed wavy flames fanning upward symmetrically"
J = [("4 cm", G + ". Outline only, flames left empty."),
     ("5 cm", G + ", and directly below the ball a small curved ribbon scroll that is completely empty. Outline with a little simple shading on the ball."),
     ("4 cm", G + ". Solid dark ball with one small highlight, flames drawn as bold dark strokes, like a rubber stamp."),
     ("5 cm", "the British army bomb-disposal sleeve badge: a simple old aircraft bomb seen from the side, pointing straight down, with tail fins at the top and two plain bands around its body. Outline only.")]
jobs = [{"label": f"NT{n}", "model": "nb2", "ref": R, "prompt": P.format(s=s, d=d)} for n, (s, d) in enumerate(J, 1)]
(pathlib.Path(__file__).parent / "NK_tattoo.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/nik/tattoo_v1", "aspect": "16:9", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
