# Lea Moreau, face probes v2 (03.12): the author likes LEA-C and LEA-E but wants a really beautiful woman, with honest skin
# (pores, fine lines). Four from C and E, two new faces of the same type. 4K, 6 x 24 cr. - skin must be judged close up.
# Run: python -I build_probes2_job.py -> LE_probes_v2.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
P = "E:/Projects/bunker-media/references/characters/lea/probes_v1/"
SHOT = ("Portrait photograph, 85 mm lens, camera exactly at eye level, she faces the camera squarely and looks into the "
        "lens, head and shoulders, the head about 40 percent of the picture height, centred, plain light grey seamless "
        "background, soft even slightly warm light, everything on the face in sharp focus. ")
WHO = "A French woman of 32 who teaches drawing, slender, a thin face, dark hair down to the shoulders, worn loose. "
BEAUTY = ("She is truly BEAUTIFUL, the kind of face a director casts as the lead of a French film and people turn to look "
          "at: harmonious proportions, large expressive eyes with natural dark lashes, fine high cheekbones, a clean "
          "graceful jawline, a straight elegant nose, naturally full well-drawn lips, a long neck. Calm, intelligent, warm "
          "and attentive, a hint of a smile in the eyes; not sad, not cold, not dangerous, not posing. ")
SKIN = ("Her beauty is natural and the photograph is NOT retouched: the real skin of a 32-year-old woman without make-up - "
        "clearly visible pores on the nose, cheeks and forehead, fine soft lines under the eyes and at their outer corners, "
        "a faint line beside the mouth, faint horizontal lines on the forehead, slightly uneven tone, a little redness "
        "around the nostrils, tiny facial hairs catching the light, natural texture of the lips, a few flyaway hairs. No "
        "smoothing, no plastic or waxy skin, no beauty filter. The skin between the eyebrows is smooth and flat: no "
        "vertical crease, no dent. ")
WEAR = ("A plain loose charcoal cotton shirt with a small collar, buttoned up to the collarbones, worn for years, clean; an "
        "old soft silk scarf around the neck, muted faded ochre with a thin brown border, tied in a small knot at the side. ")
NOT = ("No earrings, no necklace, no rings, no glasses, no pencil, no hairpins, no beret, no moles. No text, no logos.")
KEEP = "Image 1 shows the type of woman: keep her recognisable - {} - but make the face clearly more beautiful. "
F = {
    "LEA-G": (["C"], KEEP.format("the blunt dark hair with the long soft fringe, hazel-green eyes, light skin") +
              "The face is thinner than in Image 1, the hair dark brown, not blue-black, natural and slightly uneven. "),
    "LEA-H": (["E"], KEEP.format("light blue-grey eyes against dark brown hair, fair skin, delicate thin face, side parting") +
              "Here she faces the camera squarely. "),
    "LEA-I": (["C", "E"], "A new woman who looks like a beautiful sister of the women in Image 1 and Image 2: the hair with the "
              "long soft fringe from Image 1, in natural dark brown, the delicate thin face and light blue-grey eyes from "
              "Image 2. "),
    "LEA-J": (["C", "E"], "A new woman who looks like a beautiful sister of the women in Image 1 and Image 2: the fine dark "
              "brown hair with a side parting from Image 2, the wide-set hazel-green eyes and fuller lips of Image 1, a thin "
              "face with high cheekbones. "),
    "LEA-K": ([], "Grey-green eyes slightly upturned at the outer corners, soft dark eyebrows, a small natural gap of light at "
              "the parted fringe (curtain bangs), dark brown slightly wavy hair, fair skin with a few barely visible "
              "freckles on the nose. "),
    "LEA-L": ([], "Big dark blue eyes under straight dark eyebrows, very fine bones, a short upper lip with a clear cupid's "
              "bow, almost black hair tucked behind one ear, parted on the side, fair skin. "),
}
jobs = [{"label": k, "aspect": "3:4", "refs": r,
         "prompt": f"{k} (label for the list only, do not draw it). " + SHOT + WHO + t + BEAUTY + SKIN + WEAR + NOT}
        for k, (r, t) in F.items()]
spec = {"outDir": "E:/Projects/bunker-media/references/characters/lea/probes_v2", "resolution": "4K", "aspect": "3:4",
        "refs": {"C": P + "LEA-C.png", "E": P + "LEA-E.png"}, "jobs": jobs}
(HERE / "LE_probes_v2.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
