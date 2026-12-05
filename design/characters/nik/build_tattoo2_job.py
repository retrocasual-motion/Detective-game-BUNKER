# Tattoo, round 2: nine flames (seven = Royal Artillery), flames of NT3 + ball of NT2; without / with the scroll UBIQUE, as on the real badge.
import json, pathlib
D = "E:/Projects/bunker-media/references/characters/nik/tattoo_v1/"
P = ("One picture split into two halves by a thin white line, same layout as the reference images. LEFT half: a clean flat drawing of a tattoo, black ink on white paper. RIGHT half: macro photograph of the same man's outer left forearm (same skin and hairs as in the references) with exactly the same design tattooed, {s} tall. "
     "DESIGN: the collar badge of British army engineers. A round ball and short neck band drawn as in Image 1: outline, a little simple shading. The flames are exactly those of Image 2: nine separate pointed flames, one in the middle and four on each side, slim outlines, compact, no taller than the ball with the neck. {d} "
     "Twenty-year-old cheap single-needle tattoo: blue-grey, soft slightly spread lines, uneven fading, hairs over it, matte real skin with pores. No numbers, no other ornaments.")
J = [("3.5 cm", "No ribbon, no letters, nothing below the ball."),
     ("4.5 cm", "Directly below the ball a small curved ribbon scroll with the single word UBIQUE in plain small capitals; on the skin the letters are blurred with age and only just legible.")]
jobs = [{"label": f"NT{n}", "model": "nb2", "ref": [D + "NT2.png", D + "NT3.png"], "prompt": P.format(s=s, d=d)} for n, (s, d) in enumerate(J, 5)]
(pathlib.Path(__file__).parent / "NK_tattoo2.json").write_text(json.dumps({"outDir": D[:-1], "aspect": "16:9", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
