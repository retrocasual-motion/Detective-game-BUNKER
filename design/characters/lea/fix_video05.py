# Lea, roll 05: LE_IS_M_1 with the skin of the anchor and without the white ring (the generator drew a ring instead of a faint mark).
# python fix_video05.py job   -> crops + LE_video05_crops.json (3 x 18 cr.)
# python fix_video05.py paste a|b -> LE_IS_M_v1<a|b>.png (+ _1080): fragments back in place, wall colour of the plate, skin not pink
import json, pathlib, sys
import cv2
import numpy as np

HERE = pathlib.Path(__file__).parent
C = "E:/Projects/bunker-media/references/"
D, S = C + "characters/lea/interview_m_v1/", C + "characters/lea/sheet_v1/"
FACE, HANDS = (2260, 130, 1040), (2330, 2160, 912)          # x, y, side in the 4K frame
im = cv2.imread(D + "LE_IS_M_1.png")


def cut(r):
    x, y, s = r
    return im[y:y + s, x:x + s]


if sys.argv[1] == "job":
    for n, r in (("_face_crop", FACE), ("_hands_crop", HANDS)):
        cv2.imwrite(D + n + ".png", cv2.resize(cut(r), (2048, 2048), interpolation=cv2.INTER_CUBIC))
    pf = ("Image 1 is a slightly soft crop from a video still. Edit it into a tack sharp photograph of the same moment: the position and size of "
          "the head, the hair outline, the gaze, the scarf, the light and the plain background stay exactly where they are in Image 1. Image 2 "
          "is the same woman photographed in close-up: give her face in Image 1 the same real skin as in Image 2 - visible pores, uneven "
          "tone, tiny moles and faint freckles, first fine lines by the eyes - and the same crisp blue-grey eyes with a deep hidden "
          "sadness, single eyelashes and eyebrow hairs, natural lips, fine black hair strands. Calm closed mouth. The skin between the eyebrows "
          "smooth, no crease. No make-up, no smoothing, natural skin colour, not pink. No earrings. ")
    ph = ("Edit Image 1, a close-up of a woman's hands folded in her lap. Remove the white ring from the ring finger of the upper hand "
          "completely: there is bare skin. Where the ring was, the skin is only a shade paler in a narrow soft band, hardly noticeable, no "
          "edge, no shine, no metal. Both hands have fine real skin with light knuckle creases, short natural nails, no dirt or brown marks. "
          "Keep the pose, fingers, sleeves, light, colours and framing exactly as they are. ")
    jobs = [{"label": f"LE_face05_{i}", "aspect": "1:1", "refs": ["FACE", "ANCHOR"], "prompt": f"LE_face05_{i} (label for the list only, do not draw it). " + pf}
            for i in (1, 2)]
    jobs.append({"label": "LE_hands05", "aspect": "1:1", "refs": ["HANDS"], "prompt": "LE_hands05 (label for the list only, do not draw it). " + ph})
    spec = {"outDir": D[:-1], "resolution": "2K", "aspect": "1:1",
            "refs": {"FACE": D + "_face_crop.png", "HANDS": D + "_hands_crop.png", "ANCHOR": S + "LE_anchor_v1_2k.png"}, "jobs": jobs}
    (HERE / "LE_video05_crops.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit()


def paste(name, r, ell, soft, pts=None, k=1., low=60):
    """pts: the same points (eyes, mouth) in the frame fragment and in the new picture, as shares of the side."""
    x, y, s = r
    old = cut(r).astype(np.float32)
    new = cv2.resize(cv2.imread(D + name + ".png"), (s, s), interpolation=cv2.INTER_AREA)
    g = lambda a: cv2.GaussianBlur(cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2GRAY), (0, 0), 3).astype(np.float32)
    m = np.zeros((s, s), np.float32)
    cx, cy, rx, ry = (int(v * s) for v in ell)
    cv2.ellipse(m, (cx, cy), (rx, ry), 0, 0, 360, 1, -1)
    M = np.eye(2, 3, dtype=np.float32)
    if pts:
        M = cv2.estimateAffinePartial2D(np.float32(pts[0]) * s, np.float32(pts[1]) * s)[0].astype(np.float32)
    cc, M = cv2.findTransformECC(g(old), g(new), M, cv2.MOTION_AFFINE, (3, 400, 1e-6), (m * 255).astype(np.uint8) if pts else None, 5)
    new = cv2.warpAffine(new, M, (s, s), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), soft)[..., None] * k
    lo = lambda a: cv2.GaussianBlur(a, (0, 0), low)             # broad light and colour stay those of the frame
    new = new + .8 * (lo(old) - lo(new))
    im[y:y + s, x:x + s] = np.clip(old * (1 - m) + new * m, 0, 255)
    print(name, "ecc", round(cc, 4), M.round(3).tolist())


def spot(r, cx, cy, rx, ry, ang, sig, k):                        # smooths a small mark, the pores stay
    x, y, s = r
    a = cut(r).astype(np.float32)
    m = np.zeros((s, s), np.float32)
    cv2.ellipse(m, (int(cx * s), int(cy * s)), (int(rx * s), int(ry * s)), ang, 0, 360, 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 4)[..., None] * k
    im[y:y + s, x:x + s] = np.clip(a - m * (cv2.GaussianBlur(a, (0, 0), 2) - cv2.GaussianBlur(a, (0, 0), sig)), 0, 255)


if __name__ == "__main__":
    q = 1.035 / 995
    if sys.argv[2] == "a":       # the features of the approved portrait
        paste("LE_face05_1", FACE, (.475, .555, .185, .26), 16,
              [[(370 * q, 478 * q), (578 * q, 478 * q), (473 * q, 705 * q)], [(388 * q, 415 * q), (580 * q, 413 * q), (489 * q, 620 * q)]], low=45)
    else:                        # the same frame, half of the added skin detail
        paste("LE_face05_2", FACE, (.475, .53, .24, .33), 18, k=.5)
    paste("LE_hands05", HANDS, (.5, .52, .46, .30), 14)
    spot(HANDS, .389, .493, .03, .03, 0, 14, .45)
    spot(FACE, .352, .280, .045, .03, -50, 25, .7)
    spot(HANDS, .548, .568, .05, .03, -20, 30, .75)
    plate = cv2.imread(C + "locations/interview_set/v1/IS_M_window_empty.png").astype(np.float32)
    f = im.astype(np.float32)
    H, W = f.shape[:2]
    P = [(.03, .05, .13, .25), (.87, .05, .97, .25), (.03, .35, .13, .55), (.87, .35, .97, .55)]   # as wall_align.py
    mean = lambda a: np.array([a[int(b * a.shape[0]):int(d * a.shape[0]), int(x * a.shape[1]):int(c * a.shape[1])].reshape(-1, 3).mean(0)
                               for x, b, c, d in P])
    gain = (mean(plate) / mean(f)).mean(0)
    lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    wall = ((lab[..., 0] > 50) & (np.hypot(lab[..., 1], lab[..., 2]) < 6)).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(wall)
    big = np.isin(lb, [i for i in range(1, n) if st[i, 4] > .0006 * H * W]).astype(np.uint8)
    w = cv2.GaussianBlur(big.astype(np.float32), (0, 0), 7)[..., None]
    soft = gain.mean() * (gain / gain.mean()) ** .35            # the person: same brightness, a third of the colour shift
    out = f * (w * gain + (1 - w) * soft)
    out = np.clip(out, 0, 255).astype(np.uint8)
    cv2.imwrite(D + f"LE_IS_M_v1{sys.argv[2]}.png", out)
    cv2.imwrite(D + f"LE_IS_M_v1{sys.argv[2]}_1080.png", cv2.resize(out, (1920, 1080), interpolation=cv2.INTER_AREA)[:1080])
    print("gain", gain.round(3), "person", soft.round(3))
