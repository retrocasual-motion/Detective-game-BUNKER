"""Техника коридоров формами (эталон — коридор AD-1; акцент — цвет зоны, CR-2, автор 06.12).

По каждому коридору кольца v3:
Размеры сняты с картинки AD-1 по двери (полотно 2,1 м) — автор 06.12: «один в один»:
- тёмная панель до 1,55 м по обеим стенам, три полосы цвета зоны 1,00 / 1,06 / 1,12 м (шаг 6 см);
- труба цвета зоны Ø 0,16 м на 2,45 м по внутренней стене, хомуты-кольца с кронштейном через 1,8 м;
- лоток-лесенка 0,45 м под сводом у внешней стены (борта, перекладины через 0,3 м, подвесы), две трубки под ним,
  коробки через ~6 м и трубка вниз к малой коробке у верха панели;
- дренажный лоток с решёткой вдоль внешней стены у пола (есть на AD-1) — только где вода логична (автор 06.12):
  нижний уровень (E, F у кухни и технической с насосной, G к машинному залу с резервуаром) и тоннель к порталу
  (вода с улицы, шлюз); в сухих верхних коридорах A, B, C и на повороте его нет;
- табличка охрой 0,44 × 0,37 м низом на 1,63 м у каждой двери со стороны начала коридора, светлая стрелка — на дверь
  (текст потом, не генерируется); отдельных указателей нет — на эталоне их нет;
- решётчатые плафоны по гребню там, где их не было в v2.1 (A, G, F, тоннель);
- маленькие красные коробки тревоги на 1,9 м — только в A, B, G, F и тоннеле: не у улик (P-1).
Панели и полосы прерываются на дверях и открытых стыках; труба, лоток и дренаж идут мимо дверей.
"""
import math, bmesh, sys
import ring_model as R

# цвета — по отношению яркостей эталона AD-1 к стене (панель ≈ 0,43 стены), бетон стены — CONCRETE блокаута
DARK_PANEL, PIPE_DARK = (0.27, 0.25, 0.225, 1), (0.10, 0.10, 0.10, 1)
TRAY_DARK, DRAIN, CREAM = (0.16, 0.16, 0.16, 1), (0.12, 0.12, 0.12, 1), (0.93, 0.86, 0.62, 1)
# LV-A (проба 08.12): единый уровень раздела стен ≈ 1 м, как в комнатах; коробки остаются на прежней высоте
PANEL_TOP = 0.97 if "lvA" in sys.argv else 1.55
LINES_Z, BOX_Z = (1.00, 1.06, 1.12), 1.55
# LV-A: панель — краска (4 мм), линии над ней — на стене, не на выступе
PT, L0, L1 = (0.004, 0.004, 0.007) if "lvA" in sys.argv else (0.025, 0.025, 0.038)
TRAY, CONDUIT, JBOX = (0.55, 0.57, 0.57, 1), (0.42, 0.43, 0.44, 1), (0.48, 0.5, 0.52, 1)
OCHRE, ARROW, RED = (0.68, 0.47, 0.19, 1), (0.13, 0.12, 0.11, 1), (0.62, 0.08, 0.06, 1)
ZONE_OF = {"Верхний коридор": "work", "Поворот": "work", "Восточный служебный коридор": "work",
           "Коридор жилого блока": "live", "Нижний коридор": "serv", "Западная галерея": "serv",
           "Узел переходов": "serv", "Тоннель к порталу (BP1)": "serv"}
# откуда в коридор входят (табличка — до двери по ходу): у A и тоннеля ось начинается с дальнего конца
ENTER_FROM_END = ("Коридор жилого блока", "Тоннель к порталу (BP1)")
DRAIN_IN = ("Нижний коридор", "Западная галерея", "Узел переходов", "Тоннель к порталу (BP1)")
NEW_LAMPS = ("Коридор жилого блока", "Западная галерея", "Узел переходов", "Тоннель к порталу (BP1)")
RED_OK = ("Коридор жилого блока", "Верхний коридор", "Западная галерея", "Узел переходов", "Тоннель к порталу (BP1)")


class Axis:
    def __init__(s, v):
        s.kind = v[0]; s.w = v[-1]
        if s.kind == "arc":
            _, s.rc, s.p0, s.p1, _ = v; s.L = abs(s.p1 - s.p0) * s.rc
        else:
            _, s.P0, s.P1, _ = v
            d = R.sub(s.P1, s.P0); s.L = math.hypot(*d); s.u = (d[0] / s.L, d[1] / s.L); s.n = (-s.u[1], s.u[0])

    def pos(s, t, off):
        if s.kind == "arc":
            ph = s.p0 + (s.p1 - s.p0) * t / s.L
            return R.W(ph, s.rc + off)
        return R.add(R.add(s.P0, R.mul(s.u, t)), R.mul(s.n, off))

    def t_of(s, p):
        """Положение точки p вдоль оси (м от начала) и её отступ от оси."""
        if s.kind == "arc":
            ph, r = R.polar(p)
            # φ ближе всего к отрезку p0…p1 (с учётом оборота)
            cands = [ph + k * 2 * math.pi for k in (-1, 0, 1)]
            ph = min(cands, key=lambda x: abs(x - (s.p0 + s.p1) / 2))
            return (ph - s.p0) / (s.p1 - s.p0) * s.L, r - s.rc
        d = R.sub(p, s.P0)
        return R.dot(d, s.u), R.dot(d, s.n)

    def lat(s, t):
        if s.kind == "arc":
            return R.nvec(s.p0 + (s.p1 - s.p0) * t / s.L)
        return s.n

    def tan(s, t):
        a, b = s.pos(max(0, t - 0.05), 0), s.pos(min(s.L, t + 0.05), 0)
        d = R.sub(b, a); L = math.hypot(*d); return (d[0] / L, d[1] / L)


def build(md, B, coll, prism, sweep, obox, ZC):
    M, D = md["M"], md["D"]
    LVL, H, WALL_H = B["LVL"], B["H"], B["WALL_H"]
    col = "details"
    lamp_cage, cyl = B["lamp_cage"], B["cyl"]
    Vector = B["Vector"]
    stats = {}

    def inside_other(q, me, lvl, skip_niche=False):
        for s in M.values():
            if s is me or s.lvl != lvl: continue
            if skip_niche and s.name.startswith("ниша"): continue
            if any(R.pip(q, pl) for pl in s.polys): return True
        return False

    def at_door(q, lvl, pad=0.15):
        for d in D:
            if d.lvl != lvl: continue
            if R.pip(q, d.rect(depth=2.0, extra=pad)): return True
        return False

    def runs(ax, off, me, lvl, step=0.25, door_pad=0.15, keep_doors=False):
        """Отрезки стены off, где за стеной нет соседнего помещения и (если keep_doors=False) нет двери."""
        n = int(ax.L / step); ok = []
        sgn = 1 if off > 0 else -1
        for i in range(n + 1):
            t = i * step
            q_out = ax.pos(t, off + sgn * 0.12)          # стены от 0,3 м: дальше — уже соседнее помещение
            q_w = ax.pos(t, off)
            # труба, лоток и дренаж идут мимо дверей и прямо поперёк ниш (ниша — часть коридора)
            good = not inside_other(q_out, me, lvl, skip_niche=keep_doors) and (keep_doors or not at_door(q_w, lvl, door_pad))
            ok.append((t, good))
        out, cur = [], None
        for t, g in ok:
            if g and cur is None: cur = [t, t]
            elif g: cur[1] = t
            elif cur is not None:
                out.append(tuple(cur)); cur = None
        if cur: out.append(tuple(cur))
        return [(a, b) for a, b in out if b - a >= 0.3]

    def band(name, ax, t0, t1, off_a, off_b, z0, z1, color, step=0.25):
        n = max(1, int((t1 - t0) / step))
        A = [ax.pos(t0 + (t1 - t0) * i / n, off_a) for i in range(n + 1)]
        Bp = [ax.pos(t1 - (t1 - t0) * i / n, off_b) for i in range(n + 1)]
        return prism(name, A + Bp, z0, z1, color, col)

    def tube(name, ax, t0, t1, off, zc, r, color, step=0.25):
        n = max(1, int((t1 - t0) / step))
        frames = [(ax.pos(t0 + (t1 - t0) * i / n, 0.0), ax.lat(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]
        prof = [(off + r * math.cos(2 * math.pi * k / 10), r * math.sin(2 * math.pi * k / 10)) for k in range(10)]
        return sweep(name, frames, prof, zc, col, color)

    def flat(name, pts2, c, tdir, ndir, z_base, th, color):
        """Плоская фигура на стене: pts2 — (вдоль стены, высота) от точки c; толщина th по ndir."""
        bm = bmesh.new()
        f0 = [bm.verts.new((c[0] + a * tdir[0], c[1] + a * tdir[1], z_base + b)) for a, b in pts2]
        f1 = [bm.verts.new((c[0] + a * tdir[0] + th * ndir[0], c[1] + a * tdir[1] + th * ndir[1], z_base + b)) for a, b in pts2]
        bm.faces.new(f0); bm.faces.new(f1[::-1])
        for i in range(len(pts2)):
            j = (i + 1) % len(pts2)
            bm.faces.new((f0[i], f0[j], f1[j], f1[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = B["bpy"].data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = B["bpy"].data.objects.new(name, me); ob.color = color; coll(col).objects.link(ob)
        return ob

    for s in M.values():
        if s.kind != "corr": continue
        zone = ZONE_OF.get(s.name, "serv"); acc = ZC[zone]
        z0 = LVL[s.lvl]
        for k, v in enumerate(s.vaults):
            ax = Axis(v); hw = ax.w / 2
            nm = f"{s.name}{k}"
            cnt = dict(panel=0, pipe=0, tray=0, lamps=0, red=0)
            # Размеры сняты с эталона AD-1 по двери (полотно 2,1 м), автор 06.12: «один в один».
            vh = H - WALL_H

            def wx(z):                       # полуширина свода на высоте z (над полом уровня)
                if z <= WALL_H: return hw
                return hw * math.sqrt(max(0.0, 1 - ((z - WALL_H) / vh) ** 2))
            # тёмная панель до 1,55 м и три полосы цвета зоны (1,00 / 1,06 / 1,12 м) — обе стены, рвутся у дверей
            for side, off in (("л", -hw), ("п", hw)):
                sg = -1 if off < 0 else 1
                for a, b in runs(ax, off, s, s.lvl):
                    band(f"панель {nm}{side}", ax, a, b, off, off - sg * PT, z0 + 0.0, z0 + PANEL_TOP, DARK_PANEL)
                    for j, zz in enumerate(LINES_Z):
                        band(f"полоса {nm}{side}{j}", ax, a, b, off - sg * L0, off - sg * L1, z0 + zz, z0 + zz + 0.018, acc)
                    cnt["panel"] += 1
            # труба цвета зоны Ø 0,16 м на 2,45 м — внутренняя (левая) стена, хомуты-кольца с кронштейном через 1,8 м
            zp, rp = 2.45, 0.08
            off_p = -(wx(zp + rp) - rp - 0.045)
            for a, b in runs(ax, -hw, s, s.lvl, keep_doors=True):
                tube(f"труба {nm}", ax, a, b, off_p, z0 + zp, rp, acc)
                t = a + 0.5
                while t < b - 0.2:
                    tube(f"хомут {nm}", ax, t - 0.03, t + 0.03, off_p, z0 + zp, rp + 0.014, PIPE_DARK, step=0.06)
                    p_ = ax.pos(t, (off_p - hw) / 2); tg = ax.tan(t)
                    obox(f"кронштейн {nm}", p_, math.atan2(tg[1], tg[0]), 0.04, abs(-hw - off_p), z0 + zp - 0.02, z0 + zp + 0.02, PIPE_DARK, col)
                    t += 1.8
                cnt["pipe"] += 1
            # лоток-лесенка под сводом у внешней (правой) стены: два борта, перекладины через 0,3 м, подвесы к своду;
            # под ним две трубки по стене, коробки через ~6 м и трубка вниз к малой коробке у верха панели
            zt = 2.75
            u_out = wx(zt + 0.06) - 0.03; u_in = u_out - 0.45
            for a, b in runs(ax, hw, s, s.lvl, keep_doors=True):
                for uu in (u_in, u_out):
                    band(f"лоток борт {nm}", ax, a, b, uu - 0.012, uu + 0.012, z0 + zt, z0 + zt + 0.06, TRAY_DARK)
                t = a + 0.15
                while t < b:
                    p_ = ax.pos(t, (u_in + u_out) / 2); tg = ax.tan(t)
                    obox(f"перекладина {nm}", p_, math.atan2(tg[1], tg[0]), 0.025, u_out - u_in, z0 + zt + 0.005, z0 + zt + 0.025, TRAY_DARK, col)
                    t += 0.3
                t = a + 0.6
                while t < b:
                    for uu in (u_in, u_out):
                        p_ = ax.pos(t, uu); tg = ax.tan(t)
                        obox(f"подвес {nm}", p_, math.atan2(tg[1], tg[0]), 0.02, 0.02, z0 + zt + 0.06, z0 + WALL_H + vh * math.sqrt(max(0, 1 - (uu / hw) ** 2)) + 0.02, TRAY_DARK, col)
                    t += 1.5
                for j, zc in enumerate((2.50, 2.58)):
                    tube(f"кабель {nm}{j}", ax, a, b, wx(zc + 0.02) - 0.035, z0 + zc, 0.02, CONDUIT)
                for t in frange(a + 2.0, b - 0.5, 6.0):
                    if at_door(ax.pos(t, hw), s.lvl, 0.35): continue
                    tg = ax.tan(t); an = math.atan2(tg[1], tg[0])
                    obox(f"коробка {nm}", ax.pos(t, hw - 0.06), an, 0.22, 0.11, z0 + 2.22, z0 + 2.48, JBOX, col)
                    obox(f"трубка вниз {nm}", ax.pos(t, hw - 0.035), an, 0.03, 0.03, z0 + BOX_Z + 0.22, z0 + 2.22, CONDUIT, col)
                    obox(f"коробка низ {nm}", ax.pos(t, hw - 0.05), an, 0.15, 0.09, z0 + BOX_Z + 0.02, z0 + BOX_Z + 0.22, JBOX, col)
                cnt["tray"] += 1
            # дренажный лоток вдоль внешней стены у пола (решётка на эталоне AD-1); у дверей не рвётся
            for a, b in (runs(ax, hw, s, s.lvl, keep_doors=True) if s.name in DRAIN_IN else []):
                c0 = hw - 0.20
                band(f"дренаж {nm}", ax, a, b, c0 - 0.06, c0 + 0.06, z0 + 0.0, z0 + 0.026, DRAIN)
                for e in (-1, 1):
                    band(f"дренаж рамка {nm}", ax, a, b, c0 + e * 0.06, c0 + e * 0.075, z0 + 0.0, z0 + 0.028, TRAY)
                cnt["drain"] = cnt.get("drain", 0) + 1
            # ниши у дверей (C): панель и полосы по задней стене (рвутся у двери) и по двум боковинам
            for nsp in [x for x in M.values() if x.name.startswith("ниша") and x.lvl == s.lvl and s.name == "Восточный служебный коридор"]:
                tos = [ax.t_of(q) for pl in nsp.polys for q in pl]
                ta, tb = min(t for t, _ in tos), max(t for t, _ in tos)
                if tb < 0 or ta > ax.L: continue
                o_n = [o for _, o in tos]
                sg = 1 if sum(o_n) > 0 else -1
                off_b = max(o_n) if sg > 0 else min(o_n)            # задняя стена ниши
                n_st = max(2, int((tb - ta) / 0.25))
                good = [(ta + (tb - ta) * i / n_st, not at_door(ax.pos(ta + (tb - ta) * i / n_st, off_b), s.lvl, 0.15)) for i in range(n_st + 1)]
                seg, cur = [], None
                for t, g in good:
                    if g and cur is None: cur = [t, t]
                    elif g: cur[1] = t
                    elif cur is not None: seg.append(cur); cur = None
                if cur: seg.append(cur)
                for a, b in seg:
                    if b - a < 0.2: continue
                    band(f"панель ниши {nm}", ax, a, b, off_b, off_b - sg * PT, z0, z0 + PANEL_TOP, DARK_PANEL)
                    for j, zz in enumerate(LINES_Z):
                        band(f"полоса ниши {nm}{j}", ax, a, b, off_b - sg * L0, off_b - sg * L1, z0 + zz, z0 + zz + 0.018, acc)
                for t_e, inw in ((ta, 1), (tb, -1)):            # боковины: от стены коридора до задней стены ниши
                    o0, o1 = sg * hw, off_b
                    c_ = ax.pos(t_e + inw * 0.0125, (o0 + o1) / 2); nr = ax.lat(t_e); an = math.atan2(nr[1], nr[0])
                    obox(f"панель боковины {nm}", c_, an, abs(o1 - o0), 0.025, z0, z0 + PANEL_TOP, DARK_PANEL, col)
                    c2 = ax.pos(t_e + inw * 0.031, (o0 + o1) / 2)
                    for j, zz in enumerate(LINES_Z):
                        obox(f"полоса боковины {nm}{j}", c2, an, abs(o1 - o0), 0.013, z0 + zz, z0 + zz + 0.018, acc, col)
                # подвесы трубы и лотка над нишей — к потолку ниши
                for t in frange(ta + 0.4, tb - 0.2, 1.0):
                    for oo, zz in ((-(wx(2.53) - 0.125), 2.45 + 0.08), (wx(2.81) - 0.255, 2.81)):
                        if (oo > 0) == (sg > 0):
                            p_ = ax.pos(t, oo); tg = ax.tan(t)
                            obox(f"подвес над нишей {nm}", p_, math.atan2(tg[1], tg[0]), 0.02, 0.02, z0 + zz, z0 + H, TRAY_DARK, col)
            # плафоны по гребню (где не было)
            if s.name in NEW_LAMPS:
                for t in frange(1.5, ax.L - 0.5, 5.0):
                    p = ax.pos(t, 0.0)
                    lamp_cage(f"плафон {nm}", (p[0], p[1], z0 + H - 0.12), (0, 0, -1), col)
                    cnt["lamps"] += 1
            # красные коробки тревоги — не у улик
            if s.name in RED_OK:
                for a, b in runs(ax, -hw, s, s.lvl, door_pad=0.5):
                    for t in frange(a + 4.0, b - 0.5, 15.0):
                        p = ax.pos(t, -hw + 0.06); tg = ax.tan(t)
                        obox(f"тревога {nm}", p, math.atan2(tg[1], tg[0]), 0.1, 0.06, z0 + 1.86, z0 + 1.96, RED, col)
                        cnt["red"] += 1
            stats[nm] = cnt
    # таблички «что за дверь» — у каждой двери из коридора, справа от проёма, на стороне коридора
    corr = {s.name: s for s in M.values() if s.kind == "corr" or s.kind == "hall"}
    nsig = 0
    for d in D:
        cs = [n for n in d.between if n in corr]
        if not cs: continue
        cs = corr[cs[0]]
        u = (math.cos(d.ang), math.sin(d.ang))
        side = None
        for sg in (1, -1):
            for k in range(1, 30):
                q = R.add(d.p, R.mul(u, sg * 0.02 * k))
                if any(R.pip(q, pl) for pl in cs.polys): side = (sg, 0.02 * k); break
            if side: break
        if not side: continue
        sg, dist = side
        surf = R.add(d.p, R.mul(u, sg * (dist - 0.02)))
        nin = (u[0] * sg, u[1] * sg)                    # от стены в коридор
        along = (-u[1], u[0])                           # вдоль стены
        # как на AD-1: табличка у двери со стороны начала коридора (ближе к идущему), стрелка — на дверь
        if cs.kind == "corr":
            best = None
            for v in cs.vaults:
                axv = Axis(v); t_d, o_d = axv.t_of(d.p)
                if -0.5 <= t_d <= axv.L + 0.5 and (best is None or abs(o_d) < best[2]): best = (axv, t_d, abs(o_d))
            if best:
                tg = best[0].tan(min(max(best[1], 0.05), best[0].L - 0.05))
                if cs.name in ENTER_FROM_END: tg = (-tg[0], -tg[1])        # входят с конца оси
                if R.dot(along, tg) > 0: along = (-along[0], -along[1])   # к входу в коридор
        c = R.add(surf, R.mul(along, d.w / 2 + 0.10 + 0.22))
        td = (-along[0], -along[1])                     # от таблички к двери
        flat("табличка двери", [(-0.22, 0), (0.22, 0), (0.22, 0.37), (-0.22, 0.37)], c, td, nin, LVL[d.lvl] + 1.63, 0.015, OCHRE)
        arr = [(0.06, 0.172), (0.13, 0.172), (0.13, 0.15), (0.18, 0.185), (0.13, 0.22), (0.13, 0.198), (0.06, 0.198)]
        flat("стрелка таблички", arr, R.add(c, R.mul(nin, 0.015)), td, nin, LVL[d.lvl] + 1.63, 0.004, CREAM)
        nsig += 1
    stats["таблички у дверей"] = nsig
    return stats


def frange(a, b, st):
    out, t = [], a
    while t <= b + 1e-9:
        out.append(t); t += st
    return out
