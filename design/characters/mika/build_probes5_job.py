# Mika, face probes v5 (04.12): v4 was full of character but plain ("RAW, unretouched" light). Here the light of v3 (actress headshot) + the
# living curious look of v4 + the haircut of N. 4K, 6 x 24 cr. Run: python -I build_probes5_job.py -> MK_probes_v5.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
WHO = ("Headshot of a leading young Japanese-American film actress, 27 years old, famous for her exquisite luminous beauty and her mischievous "
       "curiosity; here she plays a clever young reporter. Photographed by a master portrait photographer for a film magazine: a "
       "living moment in the middle of a conversation, not a passport pose. Feminine, delicate jaw, slender neck. ")
SHOT = ("She looks into the lens, camera at eye level, 105 mm lens, tight head and shoulders, the "
        "head about half of the picture height, plain light grey background, large soft beauty light from slightly above the "
        "lens with a gentle fill from below, a soft catchlight in the eyes, crisp focus on eyes and skin. ")
SKIN = ("Photograph of a real person: clear healthy fair skin with fine visible pores, slight natural unevenness, tiny fine lines "
        "under the eyes when seen close, soft peach fuzz, single stray hairs; a trace of mascara, no other make-up. Not "
        "airbrushed, not plastic, not 3D, not anime. No moles, no blemishes. The forehead and the skin between the eyebrows are "
        "smooth: no crease, no dent. ")
WEAR = ("She wears a baggy worn hooded sweatshirt of a faded sand colour over a white T-shirt. Round glasses, clear lenses without "
        "reflections. The year is 2009. ")
NOT = "No earrings, no necklace, no piercings, no headphones, no coloured strands, no tattoos, no hands. No text, no logos."
N = ("Short tousled glossy black hair, full of air, with uneven strands falling over the forehead to the eyebrows and feathery ends at the "
     "neck")
F = {
    "MIKA-AA": f"{N}. Heart-shaped face, large shining upturned eyes, one eyebrow a little raised, a sly half-smile: she has just guessed "
               "something. Thin black round glasses. ",
    "MIKA-AB": f"{N}. Fine oval face, very big dark eyes wide with interest, small lovely nose, full lips slightly parted as if about to ask. "
               "Thin gold round glasses. ",
    "MIKA-AC": f"{N}. Head tilted to one side, listening; high cheekbones, long almond eyes, dimples, a warm amused closed smile. Dark "
               "tortoiseshell round glasses with a medium frame. ",
    "MIKA-AD": f"{N}. Looks over the top of small thin round metal glasses slipped slightly down the nose, chin lowered a little, playful and "
               "attentive, beautiful expressive eyebrows. ",
    "MIKA-AE": "Very short elegant black pixie cut with a tiny uneven fringe, graceful head and neck, huge expressive eyes, elfin face, curious "
               "smile. Thin dark round glasses. ",
    "MIKA-AF": f"{N}, a bit longer and wavy. Strikingly photogenic bold features: defined eyebrows, wide full mouth with a beginning laugh "
               "showing the edge of even teeth, sparkling eyes. Thin bronze round glasses. ",
}
jobs = [{"label": k, "aspect": "3:4", "refs": [],
         "prompt": f"{k} (label for the list only, do not draw it). " + WHO + t + SHOT + SKIN + WEAR + NOT}
        for k, t in F.items()]
spec = {"outDir": "E:/Projects/bunker-media/references/characters/mika/probes_v5", "resolution": "4K", "aspect": "3:4",
        "refs": {}, "jobs": jobs}
(HERE / "MK_probes_v5.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
