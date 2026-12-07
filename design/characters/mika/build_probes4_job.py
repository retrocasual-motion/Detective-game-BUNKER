# Mika, face probes v4 (04.12): the author - none of M, N, O, P, G, K; "more interesting, curious"; the haircut of N is liked (not needed
# everywhere). The passport-like pose made them dull: here a living moment, a distinct face and look for each. 4K, 8 x 24 cr.
# Run: python -I build_probes4_job.py -> MK_probes_v4.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
WHO = ("Portrait of a young Japanese-American woman, 28 years old, the unforgettable lead of an independent film: beautiful in her own "
       "unusual way, quick-witted, endlessly curious about people, she seems about to ask you a question. ")
SHOT = ("Her face is turned to the camera, the eyes look into the lens; 85 mm lens at f/2.8, eye level, head and shoulders, the head about half "
        "of the picture height, plain light grey wall, soft window light from the front left with gentle natural shadows. ")
SKIN = ("Real unretouched photograph, RAW file from a full-frame camera, fine grain: living skin with pores, slight uneven tone, first fine "
        "lines under the eyes, natural lip texture, flyaway hairs; almost no make-up. Not airbrushed, not plastic, not 3D, not anime. No "
        "moles. The skin between the eyebrows is smooth: no crease, no dent. ")
WEAR = ("She wears a baggy worn hooded sweatshirt of a faded sand colour over a white T-shirt. Round glasses, clear lenses without "
        "reflections. The year is 2009. ")
NOT = "No earrings, no necklace, no piercings, no headphones, no coloured strands, no tattoos, no hands. No text, no logos."
N = "Short tousled black crop with uneven strands falling over the forehead and feathery ends at the neck"
F = {
    "MIKA-Q": f"{N}. Fox-like face: high cheekbones, narrow chin, long upturned eyes with a sly warm sparkle, one corner of the mouth higher "
              "than the other. Small thin black round glasses. ",
    "MIKA-R": f"{N}. Big round wide-open dark eyes, small nose, short upper lip with the two front teeth just visible, eyebrows slightly "
              "raised in lively interest. Thin gold round glasses. ",
    "MIKA-S": "Very short boyish crop, beautiful head shape and long neck, thick straight black eyebrows, full lips, calm amused look. Round "
              "dark tortoiseshell glasses, rather thick frame. ",
    "MIKA-T": f"{N}. Half American: light brown eyes, a strong straight nose, wide expressive mouth, soft dimples, the head tilted a "
              "little as she listens. Thin dark round glasses slightly slipped down. ",
    "MIKA-U": "Uneven short black bob cut by herself at home, the fringe too short above the eyebrows, round soft face, heavy-lidded intelligent "
              "eyes, a secret half-smile. Small round steel glasses. ",
    "MIKA-V": f"{N}. Lean angular striking face, deep-set bright eyes, strong jawline, thin lively eyebrows, about to laugh. Round clear plastic "
              "glasses frame. ",
    "MIKA-W": "Short wavy black hair swept back as if by the hand, open forehead, wide-set large eyes, a small bump on the nose, sensitive "
              "mouth, a direct fearless look. Thin black round glasses. ",
    "MIKA-X": f"{N}, messy after a walk in the wind. Broad cheekbones, sunlit tan skin, narrow smiling eyes, a big open grin with slightly "
              "imperfect teeth. Thin bronze round glasses. ",
}
jobs = [{"label": k, "aspect": "3:4", "refs": [],
         "prompt": f"{k} (label for the list only, do not draw it). " + WHO + t + SHOT + SKIN + WEAR + NOT}
        for k, t in F.items()]
spec = {"outDir": "E:/Projects/bunker-media/references/characters/mika/probes_v4", "resolution": "4K", "aspect": "3:4",
        "refs": {}, "jobs": jobs}
(HERE / "MK_probes_v4.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
