# Mika, types round 9 (04.12): the author's two references (card players on TV): a cool unreadable face. Only the type, hair, look and pose are taken in words;
# the photos are of real people, so they are not uploaded and nobody's face is copied. Cheap models, 8 looks x (nb2 + seedream). Run: python build_types9_job.py
import json, pathlib

HERE = pathlib.Path(__file__).parent
K = ("heart-shaped face with a smooth high forehead, wide soft cheekbones and a small chin, heavy-lidded dark almond eyes set wide, straight dark defined "
     "eyebrows, slim straight nose, full soft lips with a slight pout")
S = ("pale narrow face with a small sharp jaw, long monolid eyes, low straight eyebrows, delicate straight nose, small firm well-drawn lips, corners a touch down")
BANG = "jet-black straight chin-length bob with thin wispy see-through bangs to the eyebrows"
V = [(K, "jet-black very long straight hair, loose, parted a little off centre, falling over one shoulder", "cheek resting on her hand, elbow on a table"),
     (K, "jet-black straight hair to the collarbones, parted in the middle, tucked behind one ear", "head slightly lowered, looking at you from under her brows"),
     (K, "jet-black straight blunt chin-length bob, parted off centre, no bangs", "cheek resting on her hand, elbow on a table"),
     (K, BANG, "head slightly lowered, looking at you from under her brows"),
     (S, BANG, "facing the camera, chin slightly down"),
     (S, BANG + ", glasses slid a little down her nose", "looking at you over the rims"),
     (S, "jet-black short bob to the cheekbones, slightly uneven, nape short, side-swept thin fringe", "head turned a little, eyes back at the camera"),
     ("pale heart-shaped face with a small sharp chin, long dark heavy-lidded eyes, straight low eyebrows, slim nose, full calm lips", BANG, "cheek resting on her hand, elbow on a table")]
P = ("Film still, close head-and-shoulders portrait of a strikingly attractive Japanese-American woman, 28, an undercover investigative journalist: {face}. Hair: {hair}. "
     "Pose: {pose}. Expression: a cool poker face, lips closed, unimpressed, a little bored, she has already caught you lying and waits for you to slip; a hint of slyness only in the eyes. "
     "Thin round metal glasses, clear lenses. Clean oversized sand-beige hooded sweatshirt, sleeves pushed up, white T-shirt under it. "
     "Plain neutral grey background, soft side light with gentle contrast. Candid documentary photograph, 85 mm lens, real skin with pores and slightly uneven tone, "
     "stray hairs, fine grain, not retouched, not plastic. No visible make-up, no jewellery, no rings, no nail polish, no tattoos, no moles, smooth between the eyebrows. No text, no logos.")
jobs = [{"label": f"MW-{i}{m[0]}", "model": m, "prompt": P.format(face=f, hair=h, pose=p)} for i, (f, h, p) in enumerate(V, 1) for m in ("nb2", "seedream")]
(HERE / "MK_types9.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/mika/types_v9", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
