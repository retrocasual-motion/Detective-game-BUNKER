# Mika, types v6 (04.12): the author likes none so far - "other hair, another face, more diverse"; cheap models are enough while choosing.
# 16 types x (z-image 0.8 + seedream 4.5 6.5 cr). Prompts under 1000 characters. Run: python -I build_types_job.py -> MK_types.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
A = "Film still, close portrait of a beautiful charming Japanese-American woman, 28, a smart curious young reporter. "
Z = (" Round glasses, the eyes clearly seen. Baggy faded sand hoodie, white T-shirt, 2009. Looks into the camera. Soft daylight, plain light wall, "
     "85 mm photo, natural skin with pores, almost no make-up, feminine, no jewellery, no text.")
T = {
    1: "Short wavy chestnut-brown bob to the jaw, parted on the side, big warm eyes, dimples, light open smile, thin gold frame.",
    2: "Sleek black bob with full straight bangs, cat-like eyes, full lips, cool mysterious half-smile, small black frame.",
    3: "Curly fluffy short dark hair like a cloud, soft round face, freckle-free golden skin, joyful look, tortoiseshell frame.",
    4: "Very short pixie cut, delicate elfin face, huge eyes, long neck, gentle surprise, thin silver frame.",
    5: "Half American: light brown short shaggy hair, hazel eyes, straight nose, wide mouth, bold look, thin black frame.",
    6: "Short hair gathered in a tiny messy ponytail, loose strands around the face, oval face, lively eyebrows, wire frame.",
    7: "Asymmetrical black bob, longer on one side, sharp cheekbones, narrow eyes, confident ironic smile, thick black frame.",
    8: "Grown-out short hair dyed dark honey with black roots, sun-kissed skin, wide smile, carefree, brown frame.",
    9: "Chin-length black hair tucked behind the ears, middle parting, calm classical Japanese beauty, oval face, thin gold frame.",
    10: "1960s style short soft cap of dark hair with a side-swept fringe, doe eyes, small mouth, playful, round tortoiseshell frame.",
    11: "Layered wolf cut to the nape, wispy curtain fringe, strong dark eyebrows, smoky deep eyes, slight smile, thin dark metal frame.",
    12: "Short hair with tiny baby bangs, heart-shaped face, small gap between the front teeth, mischievous grin, clear plastic frame.",
    13: "Short black hair slicked back by the hand, high forehead, noble features, slightly tired clever eyes, thin steel frame.",
    14: "Fluffy short bob blown by wind, rosy cheeks, petite baby face, sparkling eyes, about to laugh, large thin frame.",
    15: "Half American: short dark curls, green-brown eyes, defined jaw, full lips, attentive look, head tilted, bronze frame.",
    16: "Short soft bob with light air bangs, long almond eyes, thin graceful face, warm quiet curiosity, thin rose-brown frame.",
}
jobs = [{"label": f"MT-{n}{s}", "model": m, "prompt": A + t + Z} for s, m in (("z", "z-image"), ("s", "seedream")) for n, t in T.items()]
assert max(len(j["prompt"]) for j in jobs) < 1000
(HERE / "MK_types.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/mika/types_v6", "aspect": "3:4", "jobs": jobs},
                                               ensure_ascii=False, indent=1), encoding="utf-8")
