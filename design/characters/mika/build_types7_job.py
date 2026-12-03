# Mika, types v7 (04.12): the author - not a girl: a true investigative reporter, seasoned, asks for trouble, uncomfortable questions, can lie, sly eyes.
# 16 types x (z-image 0.8 + seedream 6.5 cr). Run: python -I build_types7_job.py -> MK_types7.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
A = ("Documentary portrait of a Japanese-American investigative journalist, a woman of 32 with a seasoned, street-smart, attractive face. She has talked her "
     "way past guards and lied to get the truth; she is reading you. ")
Z = (" Small round glasses, eyes clearly visible. Worn dark grey-brown hooded sweatshirt. Looks straight into the lens. Directional window light, deep soft "
     "shadows, plain grey wall, 85 mm photo, 2009, real skin with pores and first fine lines, no make-up, no jewellery, no text.")
T = {
    1: "Short rough black hair pushed to one side, narrow sharp eyes, one eyebrow raised, crooked knowing smirk.",
    2: "Choppy black bob to the cheekbones, sunken cheeks, heavy eyelids, a calm predatory half-smile.",
    3: "Very short cropped hair, strong jaw, tanned weathered skin, unblinking stare, lips pressed in a hint of a smile.",
    4: "Messy short hair with strands over one eye, chin lowered, looking over the rims of her glasses, sly and amused.",
    5: "Short hair tucked behind the ears, high cheekbones, tired shadows under clever fox eyes, sceptical mouth.",
    6: "Short wavy dark hair, head tilted back a little, looking down her nose, cool ironic challenge.",
    7: "Uneven self-cut short hair, thin hard face, bright burning eyes, leaning forward as if asking an uncomfortable question.",
    8: "Slicked back short hair, open forehead, straight thick eyebrows, poker face, only the eyes smile.",
    9: "Short shaggy hair, broad cheekbones, squinting like a card player, a smile on one side of the mouth.",
    10: "Short black hair with a few early grey strands, elegant worn beauty, sceptical look, one eyebrow up.",
    11: "Half American, short dark brown hair, long straight nose, hooded hazel eyes, wry smile, she does not believe you.",
    12: "Short asymmetrical haircut, sharp chin, feline eyes narrowed, lips slightly parted before a trick question.",
    13: "Short hair damp from rain, pale tired face after a night of work, stubborn burning look, no smile.",
    14: "Short ponytail at the nape with loose strands, lean face, sideways glance, conspiratorial smile.",
    15: "Short thick hair, full lips, deep-set dark eyes, charming dangerous smile of a good liar.",
    16: "Short bob with a side parting, oval face, polite smile that does not reach her cold attentive eyes.",
}
jobs = [{"label": f"MR-{n}{s}", "model": m, "prompt": A + t + Z} for s, m in (("z", "z-image"), ("s", "seedream")) for n, t in T.items()]
assert max(len(j["prompt"]) for j in jobs) < 1000
(HERE / "MK_types7.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/mika/types_v7", "aspect": "3:4", "jobs": jobs},
                                               ensure_ascii=False, indent=1), encoding="utf-8")
