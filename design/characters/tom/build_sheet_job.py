# Tom Bernard's sheet from the accepted portrait TB_anchor_v1 (seedream 4K, 6.5 cr each). The right profile is the mirrored left one.
import json, cv2
B = "E:/Projects/bunker-media/references/characters/tom/sheet_v1/"
a = cv2.imread(B + "TB_anchor_v1.png"); cv2.imwrite(B + "ref_anchor.png", cv2.resize(a[150:2100, 150:1610], (1095, 1462), interpolation=cv2.INTER_AREA))
ID = ("Image 1 shows the man; keep his identity exactly: broad face, full cheeks, small bright blue eyes, light straight eyebrows set high, short nose with a rounded tip, wide mouth, ears, the same thick tousled straw-blond hair with a fringe, short at the sides, the same light blond stubble. American man, 33, 183 cm, 81 kg, solid working build. ")
ST = (" Plain empty light grey wall, soft even light from the front, 85mm lens, f/11, everything equally sharp. Real healthy skin, even in tone, fine natural texture, no spots. The area between the eyebrows is smooth. "
      "Faded red-brown checked cotton shirt, open collar, plain buttons. Unretouched RAW studio photograph. No text, no logos, no jewellery, no watch.")
HEAD = "Head and shoulders, the head about half of the picture height, calm face at rest, lips closed and straight, eyes normally open, looking along the direction of the face. "
J = {"head_34L": ("3:4", HEAD + "Three-quarter view: the face is turned toward the LEFT edge of the frame by 45 degrees, both eyes visible."),
     "head_34R": ("3:4", HEAD + "Three-quarter view: the face is turned toward the RIGHT edge of the frame by 45 degrees, both eyes visible."),
     "head_profL": ("3:4", HEAD + "Strict side view like on a coin: the nose points to the LEFT edge of the frame, only the near eye and the near eyebrow are visible."),
     "head_34L_beard": ("3:4", "The same man about a year later, as his wife remembers him: a full short soft blond beard instead of the stubble, the rest of the face, the hair and the eyes unchanged. Head and shoulders, three-quarter view, the face turned toward the LEFT edge of the frame, looking a little aside, the corners of the closed mouth slightly raised. "),
     "body_front": ("9:16", "Full length from head to feet, standing straight, front view, arms relaxed along the body, empty hands, the whole figure in the frame with a little space above the head and below the shoes; his head is one seventh of his height. Worn blue jeans, brown leather work boots, the checked shirt tucked loosely. "),
     "body_34": ("9:16", "Full length from head to feet, standing, three-quarter view toward the LEFT edge of the frame, arms relaxed, empty hands, the whole figure in the frame with a little space above the head and below the shoes; his head is one seventh of his height. Worn blue jeans, brown leather work boots, the checked shirt tucked loosely. ")}
for k, (asp, t) in J.items():
    json.dump({"outDir": B[:-1], "aspect": asp, "jobs": [{"label": f"TB_{k}_s1", "model": "seedream-edit", "ref": B + "ref_anchor.png", "prompt": ID + t + ST}]}, open(f"design/characters/tom/TB_sheet_{k}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
