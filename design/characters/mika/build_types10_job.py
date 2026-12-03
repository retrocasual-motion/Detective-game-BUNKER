# Mika, types round 10 (04.12): long black hair (first reference) and a bob with wispy bangs, rings, black nails, sporty glasses or none (second reference).
# Types in words only, no photos of real people uploaded. 14 x seedream 6.5 + 14 x z-image 0.8. Run: python build_types10_job.py
import json, pathlib
HERE = pathlib.Path(__file__).parent
K = ("heart-shaped face, sculpted high cheekbones, smooth fair skin, dark heavy-lidded almond eyes, straight defined black eyebrows, slim straight high-bridged nose, "
     "full soft coral lips, small pointed chin")
S = ("narrow angular face, sharp cheekbones and jawline, light tan skin, long monolid eyes, straight low eyebrows, slim nose, full firm well-cut lips, long neck")
L = "very long jet-black glossy straight hair, parted slightly off centre, loose over the shoulders down to the chest"
B = "jet-black blunt straight bob just above the shoulders, thin see-through bangs, one ear showing"
BARE = "No glasses at all, bare eyes."
SP = "She wears narrow wraparound sports glasses of the 2000s, black half-frame, lightly smoke-tinted lenses through which her eyes are visible."
SQ = "She wears narrow rectangular black-framed glasses of the 2000s with clear lenses."
DK = "She wears narrow black wraparound sports sunglasses of the 2000s with dark lenses."
R = "Two thin silver rings on her right hand, short nails painted matte black, the hand is visible near her face."
hand, front, side, low = ("cheek resting in her palm, elbow on the table, looking into the camera", "facing the camera, looking straight into it",
                          "head turned three-quarters, looking past the camera", "head slightly lowered, looking into the camera from under her brows")
V = [(K, L, BARE, hand, ""), (K, L, BARE, front, ""), (K, L, BARE, low, ""), (K, L, BARE, side, ""), (S, L, BARE, hand, R), (S, L, BARE, front, ""),
     (S, B, BARE, front, ""), (S, B, BARE, hand, R), (S, B, BARE, low, ""), (K, B, BARE, hand, R),
     (S, B, SP, front, ""), (S, B, SP, hand, R), (S, B, SQ, hand, R), (S, B, DK, side, "")]
P = ("Close head-and-shoulders film still of a strikingly beautiful Japanese-American woman, 28. {face}. Hair: {hair}. {gl} Pose: {pose}. {r} "
     "She is a fearless undercover reporter with a perfect poker face: calm, cool, a bit bored, lips closed, she knows more than she says, sly eyes. "
     "Loose plain black hooded sweatshirt over a white T-shirt. Plain dark grey background, soft cinematic light from the front left. "
     "Candid photograph, 85 mm, natural skin texture with pores, stray hairs, fine grain, muted colours. Clear skin, no moles, no freckles, no tattoos, no necklace, no text, no logos.")
jobs = [{"label": f"MY-{i}{m[0]}", "model": m, "prompt": " ".join(P.format(face=f, hair=h, gl=g, pose=p, r=r).split())}
        for i, (f, h, g, p, r) in enumerate(V, 1) for m in ("seedream", "z-image")]
(HERE / "MK_types10.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/mika/types_v10", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
