"""Техника коридоров формами (эталон — коридор AD-1; акцент — цвет зоны, CR-2, автор 06.12).

По каждому коридору кольца v3:
- тёмная нижняя панель (до 1,0 м) по обеим стенам и три полосы цвета зоны на ней;
- труба цвета зоны вверху на внутренней стене (под пятой свода) с хомутами через 1,5 м;
- кабельный лоток-лесенка вверху на внешней стене, две трубки-кабеля под ним, распаечные коробки через ~6 м;
- у каждой двери из коридора — табличка «что за дверь» (охра, без текста — текст потом), справа от проёма;
- отдельные указатели со стрелкой (охра, стрелка тёмная) через ~12 м, стрелка — к лестнице;
- решётчатые плафоны по гребню там, где их не было в v2.1 (A, G, F, тоннель);
- красные коробки пожарной тревоги — только в A, B, G, F и тоннеле: не у улик (P-1: в C, E и у шахты красного не добавлять).
Слива сбоку (как на картинке AD-1) нет: в 22-01 придуманный генератором слив был лишним — без решения автора не добавляю.
Панели и полосы прерываются на дверях и открытых стыках; труба и лоток идут над дверями.
"""
import math, bmesh
import ring_model as R

DARK_PANEL, PIPE_DARK = (0.20, 0.215, 0.22, 1), (0.16, 0.16, 0.16, 1)
TRAY, CONDUIT, JBOX = (0.55, 0.57, 0.57, 1), (0.42, 0.43, 0.44, 1), (0.48, 0.5, 0.52, 1)
OCHRE, ARROW, RED = (0.69, 0.54, 0.29, 1), (0.13, 0.12, 0.11, 1), (0.62, 0.08, 0.06, 1)
ZONE_OF = {"Верхний коридор": "work", "Поворот": "work", "Восточный служебный коридор": "work",
           "Коридор жилого блока": "live", "Нижний коридор": "serv", "Западная галерея": "serv",
           "Узел переходов": "serv", "Тоннель к порталу (BP1)": "serv"}
# куда показывает стрелка (+1 — по возрастанию s вдоль оси коридора)
ARROW_DIR = {"Верхний коридор": +1, "Восточный служебный коридор": +1, "Коридор жилого блока": +1,
             "Нижний коридор": +1, "Западная галерея": -1, "Узел переходов": -1, "Тоннель к порталу (BP1)": +1, "Поворот": +1}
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

    def lat(s, t):
        if s.kind == "arc":
            return R.nvec(s.p0 + (s.p1 - s.p0) * t / s.L)
        return s.n

    def tan(s, t):
        a, b = s.pos(max(0, t - 0.05), 0), s.pos(min(s.L, t + 0.05), 0)
        d = R.sub(b, a); L = math.hypot(*d); return (d[0] / L, d[1] / L)


def build(md, B, coll, prism, sweep, obox, ZC):
    M, D = md["M"], md["D"]
    LVL, H = B["LVL"], B["H"]
    col = "details"
    lamp_cage, cyl = B["lamp_cage"], B["cyl"]
    Vector = B["Vector"]
    stats = {}

    def inside_other(q, me, lvl):
        for s in M.values():
            if s is me or s.lvl != lvl: continue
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
            good = not inside_other(q_out, me, lvl) and (keep_doors or not at_door(q_w, lvl, door_pad))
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
            cnt = dict(panel=0, pipe=0, tray=0, signs=0, arrows=0, lamps=0, red=0)
            # нижняя панель и три полосы — обе стены
            for side, off in (("л", -hw), ("п", hw)):
                sg = -1 if off < 0 else 1
                for a, b in runs(ax, off, s, s.lvl):
                    band(f"панель {nm}{side}", ax, a, b, off, off - sg * 0.025, z0 + 0.0, z0 + 1.0, DARK_PANEL)
                    for j, zz in enumerate((0.60, 0.70, 0.80)):
                        band(f"полоса {nm}{side}{j}", ax, a, b, off - sg * 0.025, off - sg * 0.032, z0 + zz, z0 + zz + 0.045, acc)
                    cnt["panel"] += 1
            # труба — внутренняя (левая) стена, под пятой свода; над дверями идёт сплошной
            off_p = -hw + 0.11
            for a, b in runs(ax, -hw, s, s.lvl, keep_doors=True):
                tube(f"труба {nm}", ax, a, b, off_p, z0 + 2.2, 0.055, acc)
                t = a + 0.4
                while t < b - 0.2:
                    p = ax.pos(t, off_p); tg = ax.tan(t)
                    obox(f"хомут {nm}", p, math.atan2(tg[1], tg[0]), 0.05, 0.2, z0 + 2.13, z0 + 2.27, PIPE_DARK, col)
                    t += 1.5
                cnt["pipe"] += 1
            # лоток — внешняя (правая) стена: лесенка, две трубки под ней, коробки
            for a, b in runs(ax, hw, s, s.lvl, keep_doors=True):
                band(f"лоток {nm}", ax, a, b, hw - 0.04, hw - 0.34, z0 + 2.21, z0 + 2.235, TRAY)
                band(f"лоток борт {nm}", ax, a, b, hw - 0.33, hw - 0.345, z0 + 2.21, z0 + 2.29, TRAY)
                tube(f"кабель {nm}a", ax, a, b, hw - 0.12, z0 + 2.245, 0.022, CONDUIT)
                tube(f"кабель {nm}b", ax, a, b, hw - 0.22, z0 + 2.245, 0.022, CONDUIT)
                for t in [x for x in frange(a + 2.0, b - 0.5, 6.0)]:
                    p = ax.pos(t, hw - 0.09); tg = ax.tan(t)
                    if not at_door(ax.pos(t, hw), s.lvl, 0.3):
                        obox(f"коробка {nm}", p, math.atan2(tg[1], tg[0]), 0.26, 0.12, z0 + 1.85, z0 + 2.07, JBOX, col)
                cnt["tray"] += 1
            # указатели со стрелкой — на правой стене через 12 м
            dirn = ARROW_DIR.get(s.name, 1)
            for a, b in runs(ax, hw, s, s.lvl, door_pad=0.6):
                for t in frange(a + 3.0, b - 0.6, 12.0):
                    w_pt = ax.pos(t, hw - 0.004); tg = ax.tan(t); nr = ax.lat(t)
                    nin = (-nr[0], -nr[1])                # с правой стены — внутрь коридора
                    td = (tg[0] * dirn, tg[1] * dirn)
                    flat(f"указатель {nm}", [(-0.28, 0), (0.28, 0), (0.28, 0.16), (-0.28, 0.16)], w_pt, td, nin, z0 + 1.72, 0.012, OCHRE)
                    arr = [(-0.2, 0.065), (0.08, 0.065), (0.08, 0.03), (0.2, 0.08), (0.08, 0.13), (0.08, 0.095), (-0.2, 0.095)]
                    flat(f"стрелка {nm}", arr, R.add(w_pt, R.mul(nin, 0.012)), td, nin, z0 + 1.72, 0.006, ARROW)
                    cnt["arrows"] += 1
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
                        obox(f"тревога {nm}", p, math.atan2(tg[1], tg[0]), 0.14, 0.09, z0 + 1.35, z0 + 1.55, RED, col)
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
        face = (-u[0] * sg, -u[1] * sg)                 # смотрим из коридора на дверь
        right = (face[1], -face[0])
        c = R.add(surf, R.mul(right, d.w / 2 + 0.12 + 0.17))
        nin = (u[0] * sg, u[1] * sg)                    # от стены в коридор
        flat("табличка двери", [(-0.16, 0), (0.16, 0), (0.16, 0.22), (-0.16, 0.22)], c, right, nin, LVL[d.lvl] + 1.42, 0.015, OCHRE)
        nsig += 1
    stats["таблички у дверей"] = nsig
    return stats


def frange(a, b, st):
    out, t = [], a
    while t <= b + 1e-9:
        out.append(t); t += st
    return out
