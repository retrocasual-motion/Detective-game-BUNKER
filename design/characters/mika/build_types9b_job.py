# Mika, types round 9b (04.12): closer to the references - fair skin, softer Japanese features, calm weary look. Seedream, 12 x 6.5 cr. Run: python build_types9b_job.py
import json, pathlib
HERE = pathlib.Path(__file__).parent
K = ("a soft heart-shaped face, fair skin, smooth high forehead, gently full cheeks, small rounded chin, dark sleepy heavy-lidded eyes, straight soft black eyebrows, "
     "slim straight nose, small full lips")
S = ("a pale delicate face, small sharp jaw, narrow monolid eyes, thin straight eyebrows half hidden by the bangs, small straight nose, small firm lips slightly parted at rest")
B = "jet-black chin-length bob with thin uneven see-through bangs to the eyebrows, ends slightly messy"
L = "jet-black very long straight hair, loose, off-centre parting, some strands falling over the cheek"
M = "jet-black straight hair to the shoulders, off-centre parting, strands falling over the cheek"
C = "jet-black chin-length bob, off-centre parting, no bangs, one side tucked behind the ear"
hand, low, side = "cheek resting in her palm, elbow on the table, eyes to the camera", "head slightly lowered, eyes to the camera over the top of the glasses", "head turned a little aside, eyes to the camera"
V = [(K, L, hand), (K, L, low), (K, M, hand), (K, M, side), (K, C, hand), (K, C, low), (K, B, hand), (K, B, side), (S, B, low), (S, B, side), (S, B, hand), (S, C, side)]
P = ("TV broadcast close-up of a Japanese woman, 28, at a late-night card table, frame from a real telecast, head and shoulders fill the frame. She has {face}. Hair: {hair}. {pose}. "
     "Beautiful in a natural, unposed way. Calm cold poker face: tired, patient, sees through everyone, gives nothing away, lips closed. "
     "Thin round metal glasses. Oversized long-sleeved sand-coloured hooded sweatshirt, white T-shirt. Plain dark grey blurred background. Low soft light from the front left, "
     "gentle shadows, muted colours. Real skin: pores, faint shadows under the eyes, uneven tone, natural lips. "
     "Not a fashion photo. Bare hands, no rings, no jewellery, no make-up, no eyeliner, no nail polish, no tattoos, no moles, no freckles, no text, no logos, no cards.")
jobs = [{"label": f"MX-{i}", "model": "seedream", "prompt": P.format(face=f, hair=h, pose=p)} for i, (f, h, p) in enumerate(V, 1)]
(HERE / "MK_types9b.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/mika/types_v9", "aspect": "3:4", "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
