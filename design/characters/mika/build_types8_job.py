# Mika, types v8 (04.12): v7 has the character (seasoned, sly), now with a magnetic face of a thriller heroine. 12 types x (nano-banana-2 8 + seedream 6.5).
# Run: python -I build_types8_job.py -> MK_types8.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
A = ("Film still from a gritty newspaper thriller, close portrait of the heroine: a Japanese-American investigative reporter, a woman of 31 played by a "
     "magnetic, strikingly attractive film actress. Seasoned, fearless, cunning: she charms, bluffs and never drops a question. ")
Z = (" Thin round metal glasses. Clean worn dark grey hoodie. Eyes into the lens. Cinematic soft side light, dim newsroom blurred behind, 85 mm, 2009, real "
     "skin texture, faint shadows under the eyes after a sleepless night. No make-up look, no jewellery, no text, nothing in her hands.")
T = {
    1: "Short tousled black hair, sharp cheekbones, long narrowed cat eyes, one corner of the mouth raised: she knows you are lying.",
    2: "Choppy black bob with a side parting, full lips, heavy-lidded calculating eyes, a lazy dangerous smile.",
    3: "Black hair in a rough short crop, long neck, sculpted jaw, level unblinking gaze, a trace of a smirk.",
    4: "Wavy dark bob falling on one eye, beautiful tired face, sceptical raised eyebrow.",
    5: "Short hair swept back with loose strands at the temples, strong dark eyebrows, fox-like eyes, closed-lip sly smile.",
    6: "Short shaggy hair with a long uneven fringe, chin slightly lowered, looking up from under the eyebrows, amused and merciless.",
    7: "Half American, dark brown short layered hair, hazel eyes, straight nose, small scar-free strong face, ironic smile of a good liar.",
    8: "Chin-length black hair tucked behind one ear, elegant bony face, head slightly tilted, as if she has caught a slip of the tongue.",
    9: "Short black hair with a blunt uneven fringe, wide cheekbones, bright hard eyes, teeth just visible in a daring grin.",
    10: "Thick short black hair, deep-set eyes, sensual mouth, perfectly calm poker face that makes people talk.",
    11: "Short hair tied in a careless knot at the nape, strands around a lean face, sideways cunning glance into the lens.",
    12: "Asymmetrical short cut, pointed chin, narrowed eyes full of mischief, about to ask the most uncomfortable question.",
}
jobs = [{"label": f"MV-{n}{s}", "model": m, "prompt": A + t + Z} for s, m in (("n", "nb2"), ("s", "seedream")) for n, t in T.items()]
(HERE / "MK_types8.json").write_text(json.dumps({"outDir": "E:/Projects/bunker-media/references/characters/mika/types_v8", "aspect": "3:4", "jobs": jobs},
                                               ensure_ascii=False, indent=1), encoding="utf-8")
