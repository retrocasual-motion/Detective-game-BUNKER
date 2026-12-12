"""Гибрид износа (автор 09.12, акт 11, вариант 6): бумага и общий износ листа — из правки NB3, текст и рука — наши
(вёрстка умножением, буква в букву), заломы и следы — из библиотеки с ослаблением, рельеф для лампы — свой.

Два шага, у обоих одни аргументы:
  1) python -P -E -X utf8 nb3_hybrid.py <рецепт> <префикс рендера> <library> <выход.png> --clean
       пишет <выход>_clean.png — чистый лист без следов; его отдают в NB3 (Google AI Studio, промпт DOC-W2 из
       design/documents/nb3/DOC_W_PROMPTS.md) и скачанный кадр кладут рядом.
  2) python -P -E -X utf8 nb3_hybrid.py <рецепт> <префикс рендера> <library> <выход.png> --nb3 <кадр NB3.jpg>
       пишет <выход>.png (цвет), _lit.png (просмотр под лампой, не ассет), _height.png (16 бит, 0.5 = ровно),
       _normal.png и <выход>.json (параметры, проверка текста).

Рецепт — обычный рецепт assemble.py плюс блок "nb3" (всё необязательно, значения по умолчанию — принятые на акте 11):
  "nb3": {"wear": 0.6,          # сила следов библиотеки (рецепт "traces"): 1 — как в assemble, 0.6 — на 40 % слабее
          "wave": 3.0,          # волна листа из NB3 в рельеф (полоса σ 12–150 px)
          "groove": {"cole": 0.08, "miller": 0.05},   # бороздка ручки внутри линии; вместо "indent" у руки
          "relief": 6.0,        # сила нормалей (как relief_strength у assemble)
          "grain": 1.0}         # зерно бумаги (NB3 + следы, σ < 6 px, до ±6 %): 0.6 — на 40 % слабее (акт 11, 10.12)
Почему так (пробы 09.12, DOC_W_PROMPTS.md):
  - из NB3 берётся только бумага: его текст вынимается (наш и его — маской у нашего текста) и закрашивается по
    соседям; у края листа маска не работает, чтобы не съесть тень края и линию загиба угла;
  - износ библиотеки = (сборка со следами) / (та же без следов), под текстом заполнен по соседям, в степени "wear";
  - волокно рельефа — из нашей сборки (оно есть и под текстом); бороздка ручки — внутри линии чернил и по
    глубине как волокно: широкая и глубокая (прежний "indent") под лампой даёт белый ободок у букв.
Если текст вёрстки сменился после кадра NB3 (акт 11, новый текст A-307), --src <префикс прежнего рендера>:
  кадр выравнивается по прежней вёрстке, а маска текста NB3 берёт и прежние строки — старые буквы не остаются.
Документ не генерируется (ART §8): NB3 правит только бумагу, текст всегда наш — проверка в конце считает лишние
штрихи (больше 100 px — ошибка).
"""
import argparse, copy, json, os, subprocess, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from assemble import normal_map  # noqa: E402

DEF = {'wear': 0.6, 'wave': 3.0, 'groove': {'cole': 0.08, 'miller': 0.05}, 'relief': 6.0}
LIGHT = np.array([-0.55, -0.55, 0.63], np.float32); LIGHT /= np.linalg.norm(LIGHT)


def rd(p, flag=cv2.IMREAD_UNCHANGED):
    im = cv2.imread(p, flag)
    if im is None: raise SystemExit(f'нет файла: {p}')
    return im


def fill_tex(x, m, step=24):
    """как fill, но с зерном: гладкая заливка + мелкая фактура бумаги из соседнего участка (сдвиг по вертикали за
    пределы дыры). Без этого место вынутой линии NB3 — гладкая полоса, при контрасте ×5 видна линией (Z-014, 10.12)"""
    base = fill(x, m); hole = m > 0
    hp = x - cv2.GaussianBlur(base, (0, 0), 3)
    out = base.copy(); done = ~hole
    for sh in (step, -step, 2 * step, -2 * step, 3 * step, -3 * step):
        src_ok = np.roll(~hole, sh, axis=0); src_hp = np.roll(hp, sh, axis=0)
        new = src_ok & ~done
        out[new] = base[new] + src_hp[new]; done |= new
    return out


def fill(x, m):
    """закрасить дыры (m>0) по соседям, сначала мелким окном, потом крупнее — без зерна 8 бит"""
    hole = m > 0; k = (~hole).astype(np.float32); out = x.copy(); done = ~hole
    for sg in (3, 8, 20, 60):
        den = cv2.GaussianBlur(k, (0, 0), sg)
        num = cv2.GaussianBlur(x * (k[..., None] if x.ndim == 3 else k), (0, 0), sg)
        f = num / np.maximum(den, 1e-4)[..., None] if x.ndim == 3 else num / np.maximum(den, 1e-4)
        new = (den > 0.05) & ~done; out[new] = f[new]; done |= new
    return out


def run_assemble(recipe, prefix, lib, out, seed, log):
    rp = out.rsplit('.', 1)[0] + '_recipe.json'
    json.dump(recipe, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    r = subprocess.run([sys.executable, '-P', '-E', '-X', 'utf8', os.path.join(HERE, 'assemble.py'), rp, prefix, lib, out,
                        '--seed', str(seed), '--log', log], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: raise SystemExit(r.stderr)
    os.remove(rp)
    return json.loads(r.stdout) if r.stdout.strip().startswith('{') else {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('recipe'); ap.add_argument('prefix'); ap.add_argument('library'); ap.add_argument('out')
    ap.add_argument('--seed', type=int, default=7); ap.add_argument('--src', default=None); ap.add_argument('--log', default=None)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--clean', action='store_true'); g.add_argument('--nb3')
    a = ap.parse_args()
    R = json.load(open(a.recipe, encoding='utf-8'))
    P = {**DEF, **R.get('nb3', {})}; P['groove'] = {**DEF['groove'], **R.get('nb3', {}).get('groove', {})}
    a.src = a.src or P.get('src')   # рецепт может сам назвать прежний рендер
    base = a.out.rsplit('.', 1)[0]
    tmp = base + '_tmp'; os.makedirs(tmp, exist_ok=True)
    log = a.log or os.path.join(tmp, 'usage.json')   # пробные сборки не пишут в общий журнал библиотеки
    if not a.log and os.path.exists(os.path.join(a.library, '_usage.json')):
        json.dump(json.load(open(os.path.join(a.library, '_usage.json'), encoding='utf-8')), open(log, 'w', encoding='utf-8'))
    # сборки assemble: без следов и со следами; бороздки у рук выключены — своя бороздка ниже
    rn = copy.deepcopy(R); rn['traces'] = []
    for h in rn.get('hands', {}).values(): h['indent'] = 0
    rw = copy.deepcopy(rn); rw['traces'] = R.get('traces', [])
    pn_, pw_ = os.path.join(tmp, 'none.png'), os.path.join(tmp, 'with.png')
    run_assemble(rn, a.prefix, a.library, pn_, a.seed, log)
    if a.clean:
        cv2.imwrite(base + '_clean.png', rd(pn_)); print(json.dumps({'clean': base + '_clean.png'}, ensure_ascii=False)); return
    run_assemble(rw, a.prefix, a.library, pw_, a.seed, log)

    c1 = rd(pn_).astype(np.float32) / 255; H, W = c1.shape[:2]
    nb = cv2.resize(rd(a.nb3, cv2.IMREAD_COLOR), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    # NB3 сдвигает лист на доли пикселя — выравниваем по нашему
    g1 = cv2.cvtColor(c1, cv2.COLOR_BGR2GRAY); gn = cv2.cvtColor(nb, cv2.COLOR_BGR2GRAY)
    # прежняя вёрстка (кадр NB3 сделан по ней): по ней выравнивание и её строки — в маску
    gs = g1
    if a.src:
        gs = cv2.resize(cv2.cvtColor(rd(a.src + '_all.png', cv2.IMREAD_COLOR), cv2.COLOR_BGR2GRAY), (W, H),
                        interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        ink_map = lambda g: cv2.GaussianBlur(np.clip((0.8 - g) / 0.5, 0, 1), (0, 0), 1.5)   # по чернилам, не по фактуре
        _, warp = cv2.findTransformECC(ink_map(gs), ink_map(gn), warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
        nb = cv2.warpAffine(nb, warp, (W, H), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        gn = cv2.cvtColor(nb, cv2.COLOR_BGR2GRAY)
    except cv2.error:
        pass
    # 1. бумага NB3 без его текста, наш текст умножением
    near = cv2.dilate(((g1 < 0.85) | (gs < 0.85)).astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
    # у рукописи — шире: подпись в вёрстке могла смениться после кадра NB3, его старые штрихи не должны остаться
    for hand in R.get('hands', {}):
        lp = f'{a.prefix}_{hand}.png'
        if os.path.exists(lp):
            hz = (cv2.cvtColor(rd(lp, cv2.IMREAD_COLOR), cv2.COLOR_BGR2GRAY) < 200).astype(np.uint8)
            near |= cv2.dilate(hz, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))) > 0
    if a.src:   # прежняя рукопись — тоже шире (подписи и строки сместились)
        for f in os.listdir(os.path.dirname(a.src)):
            fp = os.path.join(os.path.dirname(a.src), f)
            if f.startswith(os.path.basename(a.src) + '_') and f.endswith('.png') and not f.endswith(('_all.png', '_print.png')):
                hz = (cv2.resize(cv2.cvtColor(rd(fp, cv2.IMREAD_COLOR), cv2.COLOR_BGR2GRAY), (W, H)) < 200).astype(np.uint8)
                near |= cv2.dilate(hz, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))) > 0
    m = cv2.dilate(((g1 < 0.85) | (gs < 0.85) | ((gn < 0.75) & near)).astype(np.uint8), np.ones((7, 7), np.uint8))
    if a.src:   # строки прежней вёрстки, которых нет в новой: шире (сглаженный край линии у NB3 шире нашего)
        m |= cv2.dilate(((gs < 0.85) & (g1 > 0.95)).astype(np.uint8), np.ones((13, 13), np.uint8))
    # наши чернила — по маске только нашего текста: в дыре без текста отношение «лист / гладкая заливка» с обрезкой
    # сверху даёт затемнение на пол-зерна — полоса на месте вынутой линии NB3 (Z-014, 10.12)
    paper_ours = fill(c1, cv2.dilate((g1 < 0.85).astype(np.uint8), np.ones((7, 7), np.uint8))); paper_nb = fill_tex(nb, m)
    ink = np.clip(c1 / np.maximum(paper_ours, 1e-3), 0, 1)
    img = np.clip(paper_nb * ink, 0, 1)
    # 2. износ библиотеки, ослабленный
    Wl = rd(pw_).astype(np.float32) / 255; Nl = c1
    tm = cv2.dilate(((cv2.cvtColor(Wl, cv2.COLOR_BGR2GRAY) < 215 / 255) | (g1 < 215 / 255)).astype(np.uint8),
                    np.ones((9, 9), np.uint8))
    wear = fill(np.clip(Wl / np.maximum(Nl, 1e-3), 0.3, 1.3), tm)
    img = np.clip(img * wear ** P['wear'], 0, 1)
    if P.get('grain', 1.0) != 1.0:
        # зерно бумаги слабее (автор 10.12: «как плотная бумага для рисования»): по бумаге без текста (кадр NB3 и
        # следы библиотеки вместе), полоса σ < 6 px, перепады до ±6 % — крупные (загиб уголка, край листа) как были
        paper = np.clip(paper_nb * wear ** P['wear'], 1e-3, 1)
        lo = cv2.GaussianBlur(paper, (0, 0), 6); rel = paper / np.maximum(lo, 1e-3) - 1
        small = np.clip(rel, -0.06, 0.06)
        img = np.clip(lo * (1 + small * P['grain'] + (rel - small)) * ink, 0, 1)
    # 3. рельеф: волокно и заломы — из сборок, волна — из NB3, бороздка ручки — своя
    hgt = lambda p: rd(p).astype(np.float32) / 65535 * 2 - 1
    Hn, Hw = hgt(pn_.replace('.png', '_height.png')), hgt(pw_.replace('.png', '_height.png'))
    dh = cv2.GaussianBlur(fill(Hw - Hn, tm), (0, 0), 2.0)
    Ln = cv2.cvtColor(paper_nb, cv2.COLOR_BGR2GRAY); Ln /= np.median(Ln)
    wave = (cv2.GaussianBlur(Ln, (0, 0), 12) - cv2.GaussianBlur(Ln, (0, 0), 150)) * P['wave']
    groove = np.zeros_like(Hn)
    for hand, depth in P['groove'].items():
        lp = f'{a.prefix}_{hand}.png'
        if not os.path.exists(lp) or not depth: continue
        zone = cv2.dilate((cv2.cvtColor(rd(lp, cv2.IMREAD_COLOR), cv2.COLOR_BGR2GRAY) < 200).astype(np.uint8),
                          np.ones((15, 15), np.uint8)) > 0
        dens = np.clip(1 - g1 / np.maximum(fill(g1, cv2.dilate(zone.astype(np.uint8), np.ones((9, 9), np.uint8))), 1e-3), 0, 1) * zone
        groove += cv2.GaussianBlur(cv2.erode(dens, np.ones((3, 3), np.uint8)), (0, 0), 0.9) * depth
    h = Hn + wave + dh * P['wear'] - groove
    n = normal_map(h, P['relief'])
    shade = np.clip(n @ LIGHT, 0, 1) / LIGHT[2]
    cv2.imwrite(base + '.png', (img * 255 + .5).astype(np.uint8))
    cv2.imwrite(base + '_lit.png', (np.clip(img * shade[..., None], 0, 1) * 255 + .5).astype(np.uint8))
    cv2.imwrite(base + '_height.png', (np.clip(0.5 + h * 0.5, 0, 1) * 65535).astype(np.uint16))
    cv2.imwrite(base + '_normal.png', cv2.cvtColor(((n * 0.5 + 0.5) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR))
    # 4. проверка: текст наш, лишних штрихов нет
    t1 = g1 < 120 / 255; t2 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) < 120 / 255
    extra = int((t2 & ~(cv2.dilate(t1.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)).sum())
    meta = {'nb3': os.path.basename(a.nb3), 'src': a.src, 'params': P, 'seed': a.seed, 'warp': warp.round(4).tolist(),
            'groove_max': round(float(groove.max()), 4), 'extra_ink_px': extra, 'text_ok': extra <= 100}
    json.dump(meta, open(base + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print(json.dumps(meta, ensure_ascii=False))
    if extra > 100: sys.exit('лишние штрихи: NB3 добавил или сдвинул текст — смотреть крупно')


if __name__ == '__main__':
    main()
