import bpy, bmesh, json, math, os, sys, time
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import studio_paths as sp
import render_recipe
P = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
def _enfria(spec):
    if not spec: return
    import subprocess, time as _t
    def _lee():
        try: return int(float(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout.split()[0]))
        except Exception: return None
    alto, bajo = [int(x) for x in spec.split(":")]; t = _lee()
    if t is None or t < alto: return
    for _ in range(80):
        _t.sleep(3); t = _lee()
        if t is None or t <= bajo: return
def par(k, d): return float(P.get(k, d))
sc = bpy.context.scene; NF = 132; FPS = 30.0
def sm(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def fcurvas(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    try: return [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    except Exception: return list(getattr(ad.action, "fcurves", []))
def interp(idb, modo, solo=None):
    for fc in fcurvas(idb):
        if solo and solo not in fc.data_path: continue
        for kp in fc.keyframe_points: kp.interpolation = modo

def montar():
    ACCION = P.get("ACCION", P.get("accion", "forge_acting")); t00 = time.time()
    cj = json.load(open(sp.WORK + "/shot_boxes_%s.json" % ACCION, encoding="utf8")); AD = cj["dir"]; acc = json.load(open(AD + "accion.json", encoding="utf8"))
    pos = json.load(open(sp.WORK + "/forge_world_pos.json", encoding="utf8")); N = acc["fotogramas"]; assert N >= NF, "la secuencia trae %d fotogramas y el plano pide %d" % (N, NF)
    W, H, CXP, SYP = acc["ancho_px"], acc["alto_px"], acc["centro_x_px"], acc["suelo_y_px"]; MPP = pos["mpp"] * 4.404301075268817 / acc["px_por_unidad"]
    sc.frame_start, sc.frame_end, sc.render.fps = 1, NF, 30; sc.frame_set(1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    C_FX = bpy.data.collections["SL_fx"]; C_LUZ = bpy.data.collections["SL_luz"]; C_MUN = bpy.data.collections["MUNECOS"]; sol = bpy.data.objects["sol"]
    FIG = {c["n"]: (c["x"], c["y"]) for c in pos["cartas"]}; FIG["rico"] = (FIG["rico"][0] + par("rico_dx", 0.25), FIG["rico"][1]); HX, HY = FIG["herrero"]; NCAM = Vector((0, -1, 0)); XC = Vector((1, 0, 0)); ZC = Vector((0, 0, 1))
    print("P01 ACCION %s (%s): %d fotogramas, tarjeta %dx%d px, %.5f m/px; remapeado %s" % (ACCION, AD, N, W, H, MPP, cj.get("remapeado")))

    BR = (-0.69, -4.575); YF = BR[1] + 0.08
    def loma(f, f0, fp, f1):
        if f <= f0 or f >= f1: return 0.0
        return 0.5 * (1 + math.cos(math.pi * (fp - f) / (fp - f0))) if f < fp else 0.5 * (1 + math.cos(math.pi * (f - fp) / (f1 - fp)))
    FB0, FBP, FB1 = 60.0, 67.0, 74.0; L1 = lambda f: loma(f, -10.0, 8.0, 21.0); L2 = lambda f: loma(f, FB0, FBP, FB1); PASO = 0.05
    def integ(fn, a, b):
        n = max(1, int(round((b - a) / PASO))); h = (b - a) / n; return sum(fn(a + (i + 0.5) * h) for i in range(n)) * h
    S0, S20, S74, S132 = math.log(112 / (13.6 + 0.08)), math.log(112 / (11.7 + 0.08)), math.log(120 / (10.4 + 0.08)), math.log(120 / (9.45 + 0.08))
    b_ = (S132 - S74) / ((132 - 74) / FPS); B1 = (S20 - S0 - b_ * 20 / FPS) / (integ(L1, 0, 20) / FPS); B2 = (S74 - S20 - b_ * 54 / FPS - B1 * integ(L1, 20, 21) / FPS) / (integ(L2, FB0, FB1) / FPS)
    I1 = [0.0]; I2 = [0.0]
    for f in range(1, NF + 2): I1.append(I1[-1] + integ(L1, f - 1, f)); I2.append(I2[-1] + integ(L2, f - 1, f))
    T1, T2 = integ(L1, 0, 21), integ(L2, FB0, FB1)
    def ease(f, a, b): return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, (f - a) / float(b - a))))
    def q_(u): u = max(0.0, min(1.0, u)); return 1.5 * u * u - 0.5 * u ** 3
    V_PIES = par("pies_v", 0.605); TILT = math.radians(par("tilt", 1.0))
    ZEX = [0.0] * (NF + 2)
    def camf(f, x, S, zex=None):
        p2 = I2[f] / T2; sube = ease(f, 38, 48); lente = 112 + 8 * p2; dist = lente / math.exp(S); z = 1.30 + 0.10 * sube - 0.05 * p2 + (ZEX[f] if zex is None else zex)
        baja = math.atan(z / dist) - math.atan((V_PIES - 0.5) * 64.0 / lente) - TILT * sube * (1 - p2); return Vector((x, YF - dist, z)), baja, lente
    SPLAN = [S0 + (b_ * f + B1 * I1[f] + B2 * I2[f]) / FPS for f in range(NF + 1)]; XPLAN = [BR[0] + 1.35 + 0.05 * I1[f] / T1 + 0.80 * I2[f] / T2 + 0.10 * q_((f - 72) / 60.0) for f in range(NF + 1)]
    CAMS = [camf(f, XPLAN[f], SPLAN[f]) for f in range(NF + 1)]
    def proy(Pm, f):
        C, t, le = CAMS[f]; r = Vector(Pm) - C; F = Vector((0, math.cos(t), -math.sin(t))); U = Vector((0, math.sin(t), math.cos(t))); d = r.dot(F); return 0.5 + r.x / d * le / 36.0, 0.5 - r.dot(U) / d * le / 64.0

    from card_material import mat_tarjeta; from double_shadow import sombra_doble, contacto_pies; EM, TL, KD, REF = par("em", 0.3), par("tl", 0.27), par("kd", 0.85), par("reflejo", 2.4)
    BAJO = max(q["bajo_px"] for n in cj["personajes"] for q in cj["personajes"][n][:NF]) * MPP; OFF0 = 0.10; cartas = {}; ZP = {}
    for n in ("cura", "herrero", "rico"):
        x, y = FIG[n]; zs = [sc.ray_cast(dg, Vector((x + dx_, y, 0.5)), Vector((0, 0, -1))) for dx_ in (-0.3, -0.15, 0, 0.15, 0.3)]; zp = max([h[1].z for h in zs if h[0]] or [0.0]) + 0.002 + BAJO; ZP[n] = zp
        for capa in ("cuerpo", "manos"):
            img = bpy.data.images.load(AD + "%s_%s_000.png" % (n, capa)); img.source = 'SEQUENCE'; img.alpha_mode = "STRAIGHT"; nom = "p2d_" + n + ("" if capa == "cuerpo" else "_manos")
            me = bpy.data.meshes.new(nom); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); x0, x1, z0, z1 = -CXP * MPP, (W - CXP) * MPP, -(H - SYP) * MPP, SYP * MPP
            fc = bm.faces.new([bm.verts.new(v) for v in ((x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1))])
            for l, u in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
            bm.to_mesh(me); bm.free(); m = mat_tarjeta(nom, img, EM, TL, KD); nt = m.node_tree; tx = [q for q in nt.nodes if q.type == 'TEX_IMAGE'][0]; iu = tx.image_user; iu.frame_duration = N; iu.frame_start = 1; iu.frame_offset = -1; iu.use_auto_refresh = True; iu.use_cyclic = False
            lp = nt.nodes.new("ShaderNodeLightPath"); k1 = nt.nodes.new("ShaderNodeMath"); k1.operation = "MULTIPLY_ADD"; k1.inputs[1].default_value = 0.6; k1.inputs[2].default_value = EM
            mz = [q for q in nt.nodes if q.type == "MIX_SHADER" and any(l.from_node.type == "EMISSION" for l in q.inputs[2].links)][0]; nt.links.new(lp.outputs["Is Glossy Ray"], k1.inputs[0]); nt.links.new(k1.outputs[0], mz.inputs[0])
            k2 = nt.nodes.new("ShaderNodeMath"); k2.operation = "MULTIPLY_ADD"; k2.inputs[1].default_value = REF; k2.inputs[2].default_value = 1.0; nt.links.new(lp.outputs["Is Glossy Ray"], k2.inputs[0]); nt.links.new(k2.outputs[0], [q for q in nt.nodes if q.type == "EMISSION"][0].inputs["Strength"])
            me.materials.append(m); ob = bpy.data.objects.new(nom, me); C_MUN.objects.link(ob); ob.location = (x, y - (OFF0 if capa == "manos" else 0.0), zp); ob["p2d"] = 1; ob["origen"] = "codigo:personaje_dibujado"; ob["clase"] = "personaje"; ob["personaje"] = n if capa == "cuerpo" else n + "_manos"; cartas[(n, capa)] = ob
    print("P01 TARJETAS 3 muñecos x 2 capas; suelo bajo cada uno z", {n: round(ZP[n] - BAJO - 0.002, 3) for n in ZP}, "tinta bajo la línea de suelo %.3f m" % BAJO)
    def plano(n, px, py):
        return Vector((FIG[n][0] + (px - CXP) * MPP, FIG[n][1], ZP[n] + (SYP - py) * MPP))

    HJ = acc["personajes"]["herrero"]; MI = [plano("herrero", *HJ[f]["mano_i"]["px"]) for f in range(NF + 1)]; MD = [plano("herrero", *HJ[f]["mano_d"]["px"]) for f in range(NF + 1)]
    cor = sum(math.sin(math.radians(HJ[f]["mano_i"].get("giro_grados", 0.0))) * (MI[f].z - (ZP["herrero"] + 0.95)) for f in range(NF)); SIG = 1.0 if cor >= 0 else -1.0
    def angulos(clave, campo):
        a = []; ant = None
        for f in range(NF + 1):
            v = SIG * HJ[f][clave].get(campo, HJ[f][clave].get("giro_grados", 0.0))
            if ant is not None:
                while v - ant > 180: v -= 360
                while v - ant < -180: v += 360
            ant = v; a.append(v)
        return [math.radians(sum(a[min(NF, max(0, f + k))] * w for k, w in zip((-2, -1, 0, 1, 2), (1, 2, 3, 2, 1))) / 9.0) for f in range(NF + 1)]
    AI = angulos("mano_i", "giro_barra_grados"); ADm = angulos("mano_d", "giro_grados")
    CONB = all(isinstance(q.get("barra"), dict) and "giro_grados" in q["barra"] for q in HJ[:NF + 1])
    ABI = angulos("barra", "giro_grados") if CONB else AI; ABD = ABI if CONB else ADm
    def manda(f):
        q = HJ[f]; mb = q.get("mano_barra")
        if not q.get("agarra"): return None
        return mb if mb in ("mano_i", "ambas", "mano_d") else "mano_i"
    DUE = [manda(f) for f in range(NF + 1)]; FC_DECL = [f for f in range(NF) if DUE[f]][0]; amb = [f for f in range(NF) if DUE[f] == "ambas"]; der = [f for f in range(NF) if DUE[f] == "mano_d"]
    if der and not amb: amb = [der[0] - 1]
    C0 = amb[0] if amb else None; C1 = der[0] if der else None
    FC = FC_DECL; assert acc.get("contacto_f", FC) == FC, "accion.json dice contacto_f %s y el primer fotograma con agarra es f%d" % (acc.get("contacto_f"), FC)
    if C1 is not None and acc.get("cambio_de_mano_f"): assert list(acc["cambio_de_mano_f"]) == [C0, C1], "cambio_de_mano_f %s frente a lo leído por fotograma %s" % (acc["cambio_de_mano_f"], [C0, C1])
    print("P01 MANOS convenio del giro %+d; contacto declarado f%d; cambio de mano %s" % (SIG, FC_DECL, "f%s -> f%s" % (C0, C1) if C1 is not None else "no hay (versión anterior)"))

    ba = bpy.data.objects["barra_hierro"]; LB = 0.74; GRO = max(abs(c[1]) for c in ba.bound_box); M0 = ba.matrix_world.copy(); A0 = M0.translation.copy(); X0 = (M0.to_3x3() @ Vector((1, 0, 0))).normalized(); T0 = A0 + X0 * LB
    bra = bpy.data.objects["brasero"]
    def caja(o):
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; return Vector([min(v[i] for v in bb) for i in range(3)]), Vector([max(v[i] for v in bb) for i in range(3)])
    b0, b1 = caja(bra); c0 = (b0 + b1) / 2; PB = [bra.matrix_world @ v.co for v in bra.data.vertices]; ARO = [p for p in PB if 0.78 * b1.z <= p.z <= 0.86 * b1.z]; RR = sorted(math.hypot(p.x - c0.x, p.y - c0.y) for p in ARO)[len(ARO) // 2]
    def arbol(o, M): return BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    tbra = arbol(bra, bra.matrix_world)
    def al_plano(Pm, f):
        C = CAMS[f][0]; return C + (Pm - C) * ((HY - C.y) / (Pm.y - C.y))
    def desde_plano(Pp, prof, f):
        C = CAMS[f][0]; return C + (Pp - C) * (1.0 - prof / (HY - C.y))
    def en_plano(a): return (XC * math.cos(a) + ZC * math.sin(a)).normalized()
    def az_el(d): return math.atan2(-d.y, -d.x), math.asin(max(-1.0, min(1.0, d.z)))
    def de_az_el(az, el): return Vector((-math.cos(az) * math.cos(el), -math.sin(az) * math.cos(el), math.sin(el)))
    def mezcla(d1, d2, w): return (Quaternion().slerp(d1.rotation_difference(d2), w) @ d1).normalized()
    def dist_mango(f):
        a, b = al_plano(A0, f), al_plano(T0, f); ab = b - a; u = max(0.0, min(1.0, (MI[f] - a).dot(ab) / ab.length_squared)); return (MI[f] - (a + ab * u)).length, u * LB
    UMIN = par("culata", 0.075)
    def calc_barra():
        B = {}; d_c, u_c = dist_mango(FC); PROF_I = max(0.045, min(0.070, HY - (A0 + X0 * u_c).y)); Gc = desde_plano(MI[FC], PROF_I, FC); X0b = (T0 - Gc).normalized(); UI = LB - (T0 - Gc).length
        if UI < UMIN or UI > 0.12: UI = UMIN if UI < UMIN else 0.12
        A0b = Gc - X0b * UI; T0b = A0b + X0b * LB; R0 = (X0.rotation_difference(X0b) @ M0.to_quaternion())
        DIR = [None] * (NF + 1); GRIP = [None] * (NF + 1); PROFD = [0.0] * (NF + 1); FE = None; SEP = 0.0; UD = UI; PSI = [0.0] * (NF + 1); FA = None; suelta = False
        AC = sum(ABI[FC + 2:FC + 7]) / 5.0; AREST = math.atan2(X0b.z, X0b.x)
        while AREST - AC > math.pi: AREST -= 2 * math.pi
        while AREST - AC < -math.pi: AREST += 2 * math.pi
        if amb:
            SEP = max((MD[f] - MI[f]).length for f in amb) * 1.02 + 0.002; UD = UI + SEP; FA = C0 - int(par("barrido", 7))
            vD = [(MD[f + 1] - MD[f]).length for f in range(C1, min(NF, C1 + 14))]; FL = C1 + 2
            while FL < C1 + len(vD) - 1 and vD[FL - C1] >= 0.25 * max(vD): FL += 1
            B["FL"] = FL
        def dir_ambas(f):
            v = MD[f] - MI[f]; c = min(1.0, v.length / SEP); return (v.normalized() * c + NCAM * math.sqrt(max(0.0, 1 - c * c))).normalized()
        for f in range(NF + 1):
            if f <= FC: DIR[f] = X0b.copy(); GRIP[f] = Gc.copy(); continue
            if C1 is None or f < C1:
                Gi = desde_plano(MI[f], PROF_I, f)
                if FE is None and (Gi - Gc).length > par("sale", 0.02): FE = f
                w = 1.0
                if not suelta: w = sm((abs(ABI[f] - AC) - abs(AREST - AC)) / math.radians(12.0)); suelta = w >= 1.0
                d = mezcla(X0b, en_plano(ABI[f]), w)
                if amb and f >= C0: d = dir_ambas(f); PSI[f] = math.asin(max(0.0, min(1.0, d.dot(NCAM))))
                elif amb and f > FA:
                    dB = dir_ambas(C0); (az0, el0), (az1, el1) = az_el(d), az_el(dB)
                    if az0 < -math.pi / 2: az0 += 2 * math.pi
                    if az1 < 0: az1 += 2 * math.pi
                    w = sm((f - FA) / float(C0 - FA)); d = de_az_el(az0 + (az1 - az0) * w, el0 + (el1 - el0) * w); PSI[f] = math.asin(max(0.0, min(1.0, d.dot(NCAM))))
                DIR[f] = d; GRIP[f] = Gi
            else:
                w = sm((f - C1 + 1) / float(FL - C1 + 1)) if f <= FL else 1.0; pd0 = PROF_I + SEP * math.sin(PSI[C1 - 1]); PROFD[f] = pd0 + (0.062 - pd0) * w
                DIR[f] = mezcla(dir_ambas(C1 - 1), en_plano(ABD[max(f, FL)]), w); GRIP[f] = desde_plano(MD[f], PROFD[f], f)
        FE = FE or FC + 1; WB = []; q = R0.copy(); dprev = X0b.copy()
        for f in range(NF + 1):
            d = DIR[f]; q = dprev.rotation_difference(d) @ q; dprev = d.copy()
            A = A0b.copy() if f < FC else (GRIP[f] - d * (UI if (C1 is None or f < C1) else UD)); M = q.to_matrix().to_4x4(); M.translation = A; WB.append(M)
        OFF = []
        for f in range(NF + 1):
            nec = OFF0
            if amb and f > FA: nec = max(nec, (PROF_I + SEP * math.sin(PSI[f]) if (C1 is None or f < C1) else PROFD[f]) + GRO + 0.012)
            OFF.append(nec)
        OFF = [max(OFF[max(0, f - 3):f + 4]) for f in range(NF + 1)]
        B.update(d_c=d_c, PROF_I=PROF_I, UI=UI, UD=UD, SEP=SEP, A0b=A0b, T0b=T0b, DIR=DIR, PSI=PSI, FE=FE, FA=FA, WB=WB, OFF=OFF, PUNTA=[WB[f] @ Vector((LB, 0, 0)) for f in range(NF + 1)]); return B
    B = calc_barra()

    MARG = par("margen", 0.06); DER = par("deriva", 0.035); HOLG = 0.004
    def extremos(f):
        C = CAMS[f][0]; ap = lambda Pm: C.x + (Pm.x - C.x) * (YF - C.y) / (Pm.y - C.y); xs = [ap(B["WB"][f].translation), ap(B["PUNTA"][f])]
        for n in ("herrero", "cura", "rico"):
            x0, y0, x1, y1 = cj["personajes"][n][f]["caja"]; xs += [ap(plano(n, x0, y1)), ap(plano(n, x1, y1))]
        return min(xs), max(xs)
    import numpy as np
    HSUE = par("suelo_holgura", 0.015); CONT = None; ol = bpy.data.objects.get("patio_losas")
    if ol is not None:
        CEL = 0.02; GX0, GX1, GY0, GY1 = -10.4, 12.4, -16.4, -8.0; NXg, NYg = int(round((GX1 - GX0) / CEL)), int(round((GY1 - GY0) / CEL)); G = np.zeros((NYg, NXg), bool)
        mev = ol.evaluated_get(dg).to_mesh(); Mw = ol.matrix_world; Vw = [Mw @ v.co for v in mev.vertices]; R3 = Mw.to_3x3()
        for po in mev.polygons:
            if (R3 @ po.normal).z < 0.2: continue
            pts = [Vw[i] for i in po.vertices]
            if min(q.y for q in pts) > GY1 or len(pts) < 3: continue
            xs = np.array([q.x for q in pts]); ys = np.array([q.y for q in pts]); i0, i1 = max(0, int((xs.min() - GX0) / CEL) - 1), min(NXg, int((xs.max() - GX0) / CEL) + 2); j0, j1 = max(0, int((ys.min() - GY0) / CEL) - 1), min(NYg, int((ys.max() - GY0) / CEL) + 2)
            if i1 <= i0 or j1 <= j0: continue
            cx = GX0 + (np.arange(i0, i1) + 0.5) * CEL; cy = GY0 + (np.arange(j0, j1) + 0.5) * CEL; X_, Y_ = np.meshgrid(cx, cy); pos_ = np.ones(X_.shape, bool); neg_ = np.ones(X_.shape, bool)
            for k in range(len(pts)):
                ax_, ay_, bx_, by_ = xs[k], ys[k], xs[(k + 1) % len(pts)], ys[(k + 1) % len(pts)]; cr = (bx_ - ax_) * (Y_ - ay_) - (by_ - ay_) * (X_ - ax_); pos_ &= cr >= -1e-4; neg_ &= cr <= 1e-4
            G[j0:j1, i0:i1] |= pos_ | neg_
        ol.evaluated_get(dg).to_mesh_clear()
        def dil(A_, r):
            O = A_.copy()
            for dj in range(-r, r + 1):
                for di in range(-r, r + 1):
                    if di * di + dj * dj > r * r or (di == 0 and dj == 0): continue
                    Sx = np.zeros_like(A_); Sx[max(0, dj):NYg + min(0, dj), max(0, di):NXg + min(0, di)] = A_[max(0, -dj):NYg + min(0, -dj), max(0, -di):NXg + min(0, -di)]; O |= Sx
            return O
        Gc = ~dil(~dil(G, 3), 3); Gc[-1, :] = True
        fuera = np.zeros_like(Gc); pila = [(0, i) for i in range(NXg) if not Gc[0, i]] + [(j, i) for j in range(NYg) for i in (0, NXg - 1) if not Gc[j, i]]
        for j, i in pila: fuera[j, i] = True
        while pila:
            j, i = pila.pop()
            for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                jj, ii = j + dj, i + di
                if 0 <= jj < NYg and 0 <= ii < NXg and not Gc[jj, ii] and not fuera[jj, ii]: fuera[jj, ii] = True; pila.append((jj, ii))
        bor = fuera & dil(Gc, 1); jb, ib = np.nonzero(bor); CONT = np.stack([GX0 + (ib + 0.5) * CEL, GY0 + (jb + 0.5) * CEL, np.full(len(ib), -0.02)], axis=1)
        print("P01 SUELO contorno del enlosado: %d puntos de borde (celdas de 2 cm, juntas cerradas a 6 cm); el borde va de y %.2f a y %.2f entre x %.1f y x %.1f; losas: %.0f %% de la rejilla" % (len(CONT), CONT[:, 1].min(), CONT[(CONT[:, 0] > -3) & (CONT[:, 0] < 6), 1].max(), -3, 6, 100 * G.mean()))
    def margen_suelo(cam_):
        if CONT is None: return 9.0
        C_, b_c, le_ = cam_; d = CONT - np.array(C_); dep = d[:, 1] * math.cos(b_c) - d[:, 2] * math.sin(b_c); ok_ = dep > 0.2
        u_ = 0.5 + d[:, 0] / np.where(ok_, dep, 1.0) * le_ / 36.0; v_ = 0.5 - (d[:, 1] * math.sin(b_c) + d[:, 2] * math.cos(b_c)) / np.where(ok_, dep, 1.0) * le_ / 64.0; m_ = ok_ & (u_ > -0.03) & (u_ < 1.03)
        return float(v_[m_].min() - 1.0) if m_.any() else 9.0
    def disena():
        EX = [extremos(min(f, NF - 1)) for f in range(NF + 1)]; Lx = [e[0] for e in EX]; Rx = [e[1] for e in EX]; mid = [(a + b) / 2 for a, b in EX]
        Ca = sorted(mid[0:56])[28]; fin = sorted(mid[78:NF]); Cb = fin[len(fin) // 2]; mejor = None
        for fa in (36, 40, 44, 48, 52, 56):
            for fb in (70, 74, 78, 84, 90, 96):
                for da in (-0.06, 0.0, 0.06):
                    for db in (-0.06, 0.0, 0.06):
                        Cx = [Ca + da + (Cb + db - Ca - da) * ease(f, fa, fb) for f in range(NF + 1)]; hn = [max(Cx[f] - Lx[f], Rx[f] - Cx[f]) / (1 - 2 * MARG) for f in range(NF + 1)]; coste = sum(hn) / len(hn) + max(hn)
                        if mejor is None or coste < mejor[0]: mejor = (coste, fa, fb, Cx, hn)
        coste, fa, fb, Cx, hn = mejor; SMAX = [math.log(18.0 / h) for h in hn]
        def Sde(s0, b1, b2): return [s0 + (DER * f + b1 * I1[f] + b2 * I2[f]) / FPS for f in range(NF + 1)]
        def cabe(Sv, hasta): return all(Sv[f] <= SMAX[f] - HOLG for f in range(0, hasta + 1))
        def mayor(fn, lo, hi, hasta):
            if cabe(fn(hi), hasta): return hi
            if not cabe(fn(lo), hasta): return lo
            for _ in range(40):
                m = (lo + hi) / 2
                if cabe(fn(m), hasta): lo = m
                else: hi = m
            return lo
        nfb = int(FB0); A = min(S0 + B1 * T1 / FPS, min(SMAX[f] - HOLG - DER * f / FPS for f in range(21, nfb + 1)))
        s0 = min(S0, A - par("entrada", 0.09)); s0 = mayor(lambda v: Sde(v, (A - v) * FPS / T1, 0.0), s0 - 0.30, s0, 21); b1 = (A - s0) * FPS / T1
        b2 = mayor(lambda v: Sde(s0, b1, v), 0.0, B2, NF); AV = {"s0_antes": s0, "A": A}
        AV["s0"] = s0; return fa, fb, Cx, Sde(s0, b1, b2), (s0, b1, b2), Lx, Rx, AV
    for vuelta in range(3):
        FAX, FBX, XS, SS, (s0n, b1n, b2n), Lx, Rx, AVS = disena()
        for f in range(NF + 1): CAMS[f] = camf(f, XS[f], SS[f])
        B = calc_barra()
    ZMAX = par("z_arranque_max", 1.60); AVS["z"] = None
    def Snueva(e): s0_ = AVS["A"] - e; b1_ = e * FPS / T1; return [s0_ + (DER * f + b1_ * I1[f] + b2n * I2[f]) / FPS for f in range(NF + 1)]
    def z_nec(f, S_):
        if margen_suelo(camf(f, XS[f], S_, 0.0)) >= HSUE: return 0.0
        if margen_suelo(camf(f, XS[f], S_, ZMAX - 1.30)) < HSUE: return None
        lo, hi = 0.0, ZMAX - 1.30
        for _ in range(30):
            m = (lo + hi) / 2
            if margen_suelo(camf(f, XS[f], S_, m)) >= HSUE: hi = m
            else: lo = m
        return hi
    def perfil(Sv):
        nec = [z_nec(f, Sv[f]) for f in range(NF)]
        if any(v is None for v in nec): return None
        ult = max([f for f in range(NF) if nec[f] > 0] or [-1]); mejor = None
        if ult < 0: return (0.0, 0, 1, [0.0] * (NF + 2))
        for fa_ in (-12, -6, 0):
            for fb_ in range(ult + 2, 38):
                w = [1 - ease(f, fa_, fb_) for f in range(NF + 2)]; dz = max(nec[f] / w[f] for f in range(ult + 1)) + 0.005
                if 1.30 + dz * w[0] > ZMAX + 0.012: continue
                c = dz * w[0] + 0.004 * fb_ + (0.02 if fa_ == 0 else 0.0)
                if mejor is None or c < mejor[0]: mejor = (c, fa_, fb_, [dz * v for v in w])
        return None if mejor is None else (mejor[3][0], mejor[1], mejor[2], mejor[3])
    e0 = AVS["A"] - s0n; pf = perfil(Snueva(e0)); en = e0
    if pf is None:
        lo, hi = 0.0, e0
        if perfil(Snueva(0.0)) is None: print("P01 SUELO AVISO: ni sin entrada y con la cámara a %.2f m queda el borde del enlosado fuera de cuadro" % ZMAX)
        else:
            for _ in range(24):
                m = (lo + hi) / 2
                if perfil(Snueva(m)) is None: hi = m
                else: lo = m
        en = lo; pf = perfil(Snueva(en))
    if pf is not None:
        SS = Snueva(en) if en != e0 else SS; AVS["z"] = pf[:3]
        for f in range(NF + 2): ZEX[f] = pf[3][f]
        b1n = en * FPS / T1; s0n = AVS["A"] - en
        for f in range(NF + 1): CAMS[f] = camf(f, XS[f], SS[f])
        B = calc_barra()
    MODO = P.get("camara", "voz")
    if MODO == "voz":
        FIG["cura"] = (BR[0] + 2.30, BR[1] + 1.30)
        def claves(nom, defecto): return [tuple(float(v) for v in q.split(":")) for q in P[nom].split(",")] if nom in P else defecto
        def pchip(keys):
            xs = [k[0] for k in keys]; ys = [k[1] for k in keys]; n = len(xs); h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]; m = [0.0] * n; m[0] = d[0]; m[-1] = d[-1]
            for i in range(1, n - 1):
                if d[i - 1] * d[i] > 0: w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
            def ev(x):
                i = 0
                while i < n - 2 and x >= xs[i + 1]: i += 1
                t = (x - xs[i]) / h[i]; return (2 * t ** 3 - 3 * t * t + 1) * ys[i] + (t ** 3 - 2 * t * t + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t * t) * ys[i + 1] + (t ** 3 - t * t) * h[i] * m[i + 1]
            return ev
        def canal(keys, suav=2):
            ev = pchip(sorted(keys)); a = [ev(f) for f in range(-24, NF + 27)]
            for _ in range(suav): a = a[:2] + [(a[i - 2] + 4 * a[i - 1] + 6 * a[i] + 4 * a[i + 1] + a[i + 2]) / 16.0 for i in range(2, len(a) - 2)] + a[-2:]
            return a[24:24 + NF + 2]
        Sp = lambda pct: math.log(pct / 100.0 * 64.0 / 1.75); pS = lambda S_: 100 * 1.75 * math.exp(S_) / 64.0
        GC = par("voz_cerca", 1.0); kS = [(f, Sp(v * GC)) for f, v in claves("kS", [(-24, 19.9), (0, 21.7), (18, 34.8), (20, 35.12), (28, 35.3), (46, 40.0), (54, 39.5)])]
        kX0 = claves("kX0", [(-24, 1.28), (0, 1.08)]); kR = claves("kR", [(22, 1.72), (28, 1.72), (32, 1.75), (36, 1.765), (44, 1.775), (50, 1.805), (55, 1.83)]); kX1 = claves("kX1", [(59, 0.585), (62, 0.66), (64, 0.76), (66, 0.89), (70, 1.22), (74, 1.50), (78, 1.68)])
        kV = claves("kV", [(-24, 0.64), (0, 0.635), (22, 0.61), (30, 0.61), (44, 0.635), (52, 0.635), (66, 0.62), (78, 0.63), (158, 0.63)])
        kZ = claves("kZ", [(-24, 1.40), (0, 1.36), (12, 1.31), (18, 1.30), (32, 1.30), (46, 1.40), (62, 1.32), (76, 1.30), (158, 1.30)])
        FT = int(par("voz_trio", 77)); FTX = FT + 6; MT = par("voz_margen", 0.025); RT = par("voz_final", 0.022); cola = [(FT, Sp(29.0)), (NF - 1, Sp(30.0)), (158, Sp(30.5))]; colax = [(FT, 1.78), (NF - 1, 1.82), (158, 1.84)]
        def camv(cx, S_, vp, z): dist = 112.0 / math.exp(S_); return Vector((cx, YF - dist, z)), math.atan(z / dist) - math.atan((vp - 0.5) * 64.0 / 112.0), 112.0
        evR = pchip(kR)
        for vuelta in range(4):
            abre = [(f, Sp(39.5 * GC) + (cola[0][1] - Sp(39.5 * GC)) * ease(f, 54, FT)) for f in range(56, FT, 2)]
            SV = canal(kS + abre + cola); kX = kX0 + [(f, evR(f) - 18.0 / math.exp(SV[f])) for f in range(int(kR[0][0]), int(kR[-1][0]) + 1, 2)] + kX1 + colax
            XV, VV, ZV = canal(kX), canal(kV), canal(kZ)
            for f in range(NF + 1): CAMS[f] = camv(XV[f], SV[f], VV[f], ZV[f])
            B = calc_barra(); EXv = [extremos(min(f, NF - 1)) for f in range(NF + 1)]
            mid = [(EXv[f][0] + EXv[f][1]) / 2.0 for f in range(NF)]; cmed = sum(mid[FTX:NF]) / float(NF - FTX) + par("voz_dx", 0.0); DRT = par("voz_deriva", 0.06); ms_ = {f: cmed + DRT * ((f - FTX) / float(NF - 1 - FTX) - 0.5) for f in range(FT, 160)}
            SMv = {f: math.log(18.0 / (max(XV[f] - EXv[f][0], EXv[f][1] - XV[f], ms_[f] - EXv[f][0], EXv[f][1] - ms_[f]) / (1 - 2 * (MT + par("voz_extra", 0.001))))) for f in range(FT, NF)}; Sfin = min(SMv[f] + RT * (NF - 1 - f) / FPS for f in SMv)
            cola = [(f, Sfin - RT * (NF - 1 - f) / FPS) for f in list(range(FT, NF - 1, 4)) + [NF - 1, 158]]; colax = [(f, ms_[f]) for f in list(range(FTX, NF - 1, 8)) + [NF - 1, 158]]
        XS = list(XV); SS = list(SV)
        def uv(Pm, f): return proy(Pm, f)
        def urango(n, f): x0, y0, x1, y1 = cj["personajes"][n][f]["caja"]; a, b_, c_ = uv(plano(n, x0, y1), f), uv(plano(n, x1, y1), f), uv(plano(n, (x0 + x1) / 2, y0), f); return a[0], b_[0], c_[1], a[1]
        bbb = [bra.matrix_world @ Vector(c) for c in bra.bound_box]; REPOSOS = list(range(22, 29)) + list(range(42, 51)) + list(range(95, NF)); cortes = {}
        for f in range(NF):
            for n in ("herrero", "cura", "rico"):
                u0, u1, vt, vb = urango(n, f); dentro = (min(1.0, u1) - max(0.0, u0)) / max(1e-6, u1 - u0)
                if f in REPOSOS and 0.03 < dentro < 0.97: cortes.setdefault(n, []).append(f)
        for f in (0, 6, 12, 18, 22, 25, 28, 32, 36, 40, 42, 46, 50, 55, 58, 59, 60, 61, 62, 64, 66, 70, 74, 77, 80, 84, 90, 94, 100, 115, 131):
            ub = [uv(q, f)[0] for q in bbb]; pt = uv(B["PUNTA"][f], f); cu = uv(B["WB"][f].translation, f); rr = {n: urango(n, f) for n in ("herrero", "cura", "rico")}
            print("P01 VOZ f%-3d %4.1f %% cx %+.2f z %.2f suelo %.1f | herrero u %3.0f..%3.0f (arriba %2.0f) cura %3.0f..%3.0f (arriba %2.0f) rico %3.0f..%3.0f (arriba %2.0f) | brasero %3.0f..%3.0f | punta (%3.0f; %3.0f) culata (%3.0f; %3.0f) | borde del enlosado %+.1f" % ((f, pS(SV[f]), XV[f], ZV[f], 100 * VV[f]) + tuple(100 * v for n in ("herrero", "cura", "rico") for v in rr[n][:3]) + (100 * min(ub), 100 * max(ub), 100 * pt[0], 100 * pt[1], 100 * cu[0], 100 * cu[1], 100 * margen_suelo(CAMS[f]))))
        vS = [100 * FPS * (SV[f + 1] - SV[f]) for f in range(NF)]; vX = [FPS * (XV[f + 1] - XV[f]) for f in range(NF)]; lentos = [f for f in range(NF) if not 22 <= f <= 28 and abs(vS[f]) < (3.0 if f < FT else 2.0) and abs(vX[f]) < 0.12]
        ptv = min((uv(B["PUNTA"][f], f)[1], f) for f in range(28, 56)); mtr = min(min(uv(Vector((EXv[f][0], YF, 1.0)), f)[0], 1 - uv(Vector((EXv[f][1], YF, 1.0)), f)[0]) for f in range(FT, NF)); mtr74 = [(f, round(100 * (1 - urango("rico", f)[1]), 1)) for f in (72, 74, 76, 78, 80)]
        print("P01 VOZ tamaños: f0 %.1f · f22 %.1f · f28 %.1f · máx %.1f (f%d) · f55 %.1f · f66 %.1f · f74 %.1f · f80 %.1f · f131 %.1f %% | acercamiento en el aguante f22-28: %.1f-%.1f %%/s; f80-131: mín %.1f %%/s | fotogramas ni acercando ni viajando: %s | punta más alta en f28-55: a %.1f %% del borde de arriba (f%d) [>= 4] | trío f%d-131: margen mínimo %.1f %% [>= 2,5] | rico, margen a la derecha en f72..80: %s | cortados a medias en reposos: %s" % (pS(SV[0]), pS(SV[22]), pS(SV[28]), pS(max(SV[:NF])), SV.index(max(SV[:NF])), pS(SV[55]), pS(SV[66]), pS(SV[74]), pS(SV[80]), pS(SV[131]), min(vS[22:28]), max(vS[22:28]), min(vS[80:]), [(f, round(vS[f], 1), round(vX[f], 2)) for f in lentos][:12], 100 * ptv[0], ptv[1], FT, 100 * mtr, mtr74, {n: (v[0], v[-1], len(v)) for n, v in cortes.items()} or "ninguno"))
    EX = [extremos(min(f, NF - 1)) for f in range(NF + 1)]; hwf = [(YF - CAMS[f][0].y) * 18.0 / CAMS[f][2] for f in range(NF + 1)]
    mi = [(EX[f][0] - (XS[f] - hwf[f])) / (2 * hwf[f]) for f in range(NF)]; md = [((XS[f] + hwf[f]) - EX[f][1]) / (2 * hwf[f]) for f in range(NF)]; des = [((EX[f][0] + EX[f][1]) / 2 - XS[f]) / (2 * hwf[f]) for f in range(NF)]
    print("P01 CAMARA v2 lateral: UNA curva de x rel %+.2f (f%d) a %+.2f (f%d); margen izquierdo mínimo %.1f %% (f%d), derecho mínimo %.1f %% (f%d) [regla >= %.0f %%]; grupo descentrado como mucho %.1f %% del ancho (f%d)" % (XS[0] - BR[0], FAX, XS[NF] - BR[0], FBX, 100 * min(mi), mi.index(min(mi)), 100 * min(md), md.index(min(md)), 100 * MARG, 100 * max(abs(v) for v in des), max(range(NF), key=lambda f: abs(des[f]))))
    ms = [margen_suelo(CAMS[f]) for f in range(NF)]; pct = lambda S_: 100 * 1.75 * math.exp(S_) / 64.0; zz = [CAMS[f][0].z for f in range(NF)]
    print("P01 SUELO borde del enlosado frente al cuadro en los %d f: holgura mínima %.1f %% del alto (f%d) [regla >= %.1f %%]; f0 %.1f, f6 %.1f, f13 %.1f, f20 %.1f, f30 %.1f, f40 %.1f %% | arranque: antes %.1f %%, ahora %.1f %% (tras la entrada %.1f %%) | altura de cámara f0 %.2f m, f10 %.2f, f20 %.2f, f30 %.2f, f37 %.2f (perfil %s; máx %.0f mm/f) | margen lateral mínimo en f0-f20: izq %.1f %%, dcha %.1f %% [>= 4,5 %%]; velocidad de acercamiento en f0: %.1f %%/s" % (NF, 100 * min(ms), ms.index(min(ms)), 100 * HSUE, 100 * ms[0], 100 * ms[6], 100 * ms[13], 100 * ms[20], 100 * ms[30], 100 * ms[40], pct(AVS["s0_antes"]), pct(SS[0]), pct(AVS["A"]), zz[0], zz[10], zz[20], zz[30], zz[37], AVS["z"], 1000 * max(abs(zz[f + 1] - zz[f]) for f in range(NF - 1)), 100 * min(mi[:21]), 100 * min(md[:21]), 100 * (SS[1] - SS[0]) * FPS))
    print("P01 CAMARA v2 tamaño (figura de 1,75 m, %% del alto; entre paréntesis el plan): f0 %.1f (22,4) · f20 %.1f (26,0) · f56 %.1f (27,6) · f74 %.1f (31,3) · f131 %.1f (34,4); deriva %.1f %%/s, entrada +%.1f %%, viaje +%.1f %% (plan +%.1f y +%.1f)" % tuple([100 * 1.75 * math.exp(SS[f]) / 64.0 for f in (0, 20, 56, 74, 131)] + [100 * DER, 100 * b1n * T1 / FPS, 100 * b2n * T2 / FPS, 100 * B1 * T1 / FPS, 100 * B2 * T2 / FPS]))

    cab = json.load(open(sp.WORK + "/shot_heads_%s.json" % ACCION, encoding="utf8"))["personajes"]; NOVE = ("bruma_velo", "fx_", "hoja_", "p2d_", "brasero_brasas_res", "mano_", "cielo", "sd_")
    def suelo_en(x, y):
        zs = [sc.ray_cast(dg, Vector((x + dx_, y, 0.5)), Vector((0, 0, -1))) for dx_ in (-0.3, -0.15, 0, 0.15, 0.3)]; return max([h[1].z for h in zs if h[0]] or [0.0])
    def rect(caja, fig, zp, f):
        C = CAMS[f][0]; x0, y0, x1, y1 = caja; k = (YF - C.y) / (fig[1] - C.y); ax, az, bx, bz = fig[0] + (x0 - CXP) * MPP, zp + (SYP - y1) * MPP, fig[0] + (x1 - CXP) * MPP, zp + (SYP - y0) * MPP
        return (C.x + (ax - C.x) * k, C.z + (az - C.z) * k, C.x + (bx - C.x) * k, C.z + (bz - C.z) * k)
    def aire(a, b): return math.hypot(max(0.0, a[0] - b[2], b[0] - a[2]), max(0.0, a[1] - b[3], b[1] - a[3]))
    def corta(p, q, r):
        t0, t1 = 0.0, 1.0; dx, dz = q[0] - p[0], q[1] - p[1]
        for pp, qq in ((-dx, p[0] - r[0]), (dx, r[2] - p[0]), (-dz, p[1] - r[1]), (dz, r[3] - p[1])):
            if abs(pp) < 1e-12:
                if qq < 0: return False
            else:
                t = qq / pp
                if pp < 0: t0 = max(t0, t)
                else: t1 = min(t1, t)
        return t0 <= t1
    def a_plano(Pm, f):
        C = CAMS[f][0]; k = (YF - C.y) / (Pm.y - C.y); return (C.x + (Pm.x - C.x) * k, C.z + (Pm.z - C.z) * k)
    NXC = 19; AIREC = par("cura_aire", 0.20)
    def toca_decorado(n, fig, zp):
        x0c = min(q["caja"][0] for q in cj["personajes"][n][:NF]); x1c = max(q["caja"][2] for q in cj["personajes"][n][:NF]); toca = set()
        for yy in (fig[1], fig[1] - OFF0):
            for zz in (0.10, 0.35, 0.60, 0.90, 1.20, 1.50):
                o_ = Vector((fig[0] + (x0c - CXP) * MPP - 0.03, yy, zp + zz)); rest = (x1c - x0c) * MPP + 0.06
                for _ in range(40):
                    ok, pt, n_, i_, ob, m_ = sc.ray_cast(dg, o_, XC, distance=max(0.001, rest))
                    if not ok: break
                    if ob.name.startswith(NOVE): rest -= (pt - o_).length + 0.002; o_ = pt + XC * 0.002; continue
                    toca.add(ob.name); break
        return toca
    def prueba_cura(xr, yr):
        fig = (BR[0] + xr, BR[1] + yr); zp = suelo_en(*fig) + 0.002 + BAJO; r = {"fig": fig, "zp": zp, "aire": (9.0, 0, ""), "tapa": {}, "toca": set(), "barra": [], "pecho": [], "cruce": {}}
        for f in range(NF):
            C = CAMS[f][0]; hc = rect(cab["cura"][f]["cabeza"], fig, zp, f); jc = rect(cab["cura"][f]["judia"], fig, zp, f)
            for o in ("herrero", "rico"):
                d = aire(hc, rect(cab[o][f]["cabeza"], FIG[o], ZP[o], f))
                if d < r["aire"][0]: r["aire"] = (d, f, o)
            for px in cj["personajes"]["cura"][f]["pies"]:
                pie = Vector((fig[0] + (px - CXP) * MPP, fig[1], zp - BAJO + 0.03)); dv = pie - C; L_ = dv.length; dv.normalize(); o_ = C.copy(); rest = L_ - 0.04
                for _ in range(40):
                    ok, pt, n_, i_, ob, m_ = sc.ray_cast(dg, o_, dv, distance=max(0.001, rest))
                    if not ok: break
                    if ob.name.startswith(NOVE) or not ob.visible_camera: rest -= (pt - o_).length + 0.002; o_ = pt + dv * 0.002; continue
                    r["tapa"][ob.name] = r["tapa"].get(ob.name, 0) + 1; break
                pp = a_plano(pie, f)
                for o in ("herrero", "rico"):
                    for parte in ("judia", "cabeza"):
                        ro = rect(cab[o][f][parte], FIG[o], ZP[o], f)
                        if ro[0] < pp[0] < ro[2] and ro[1] < pp[1] < ro[3]: r["tapa"][parte + " de " + o] = r["tapa"].get(parte + " de " + o, 0) + 1
            if f >= FC:
                a2, b2 = a_plano(B["WB"][f].translation, f), a_plano(B["PUNTA"][f], f); cuello = (hc[0] - 0.03, jc[3] - 0.06, hc[2] + 0.03, hc[3] + 0.03)
                if corta(a2, b2, cuello): r["barra"].append(f)
                xm = (jc[0] + jc[2]) / 2
                if min(a2[0], b2[0]) < xm < max(a2[0], b2[0]):
                    zb = a2[1] + (b2[1] - a2[1]) * (xm - a2[0]) / (b2[0] - a2[0]); r["cruce"][f] = (jc[3] - zb) / max(1e-6, jc[3] - jc[1])
                    if f >= B.get("FL", NF): r["pecho"].append(r["cruce"][f])
        x0c = min(q["caja"][0] for q in cj["personajes"]["cura"][:NF]); x1c = max(q["caja"][2] for q in cj["personajes"]["cura"][:NF])
        for yy in (fig[1], fig[1] - OFF0):
            for zz in (0.10, 0.35, 0.60, 0.90, 1.20, 1.50):
                o_ = Vector((fig[0] + (x0c - CXP) * MPP - 0.03, yy, zp + zz)); rest = (x1c - x0c) * MPP + 0.06
                for _ in range(40):
                    ok, pt, n_, i_, ob, m_ = sc.ray_cast(dg, o_, XC, distance=max(0.001, rest))
                    if not ok: break
                    if ob.name.startswith(NOVE): rest -= (pt - o_).length + 0.002; o_ = pt + XC * 0.002; continue
                    r["toca"].add(ob.name); break
        r["vale"] = r["aire"][0] >= AIREC and not r["tapa"] and not r["toca"] and not r["barra"] and (not r["pecho"] or (min(r["pecho"]) >= 0.08 and max(r["pecho"]) <= 0.75)); return r
    PC = P.get("cura") or ("2.3,1.3" if MODO == "voz" else None); cand = [tuple(float(v) for v in PC.split(","))] if PC else [(2.05 + 0.025 * i, 1.0 + 0.05 * j) for j in range(9) for i in range(NXC)]; RES = {c: prueba_cura(*c) for c in cand}
    if not PC:
        for j in range(9):
            print("P01 CURA y %+.2f | x +2,05…+2,50: " % (1.0 + 0.05 * j) + " ".join("%3.0f%s" % (100 * RES[(2.05 + 0.025 * i, 1.0 + 0.05 * j)]["aire"][0], "".join(l for l, k in (("p", "tapa"), ("t", "toca"), ("b", "barra")) if RES[(2.05 + 0.025 * i, 1.0 + 0.05 * j)][k]) or ".") for i in range(NXC)) + "   (cm de aire mínimo entre cabezas; p = pies tapados, t = toca algo, b = la barra le pasa por cabeza o cuello)")
    buenos = [c for c in cand if RES[c]["vale"]]; sinfallo = [c for c in cand if not RES[c]["tapa"] and not RES[c]["toca"] and not RES[c]["barra"]]
    CC = max(buenos or sinfallo or cand, key=lambda c: (round(RES[c]["aire"][0], 2), -abs(c[0] - 2.275) - abs(c[1] - 1.2))); rc = RES[CC]
    print("P01 CURA %s: x rel %+.3f, y rel %+.2f (antes +1,97; +0,88) | aire mínimo entre cabezas %.2f m (f%d, con %s) | pies tapados: %s | toca: %s | barra por cabeza o cuello: %s | la barra le cruza la judía entre el %.0f %% y el %.0f %% de su alto (0 = hombros) | puntos de la rejilla que cumplen todo: %d de %d" % ("COLOCADO" if rc["vale"] else "NO EXISTE punto que cumpla todo; se usa el mejor", CC[0], CC[1], rc["aire"][0], rc["aire"][1], rc["aire"][2], rc["tapa"] or "no", sorted(rc["toca"]) or "nada", rc["barra"][:12] or "nunca", 100 * min(rc["pecho"] or [0]), 100 * max(rc["pecho"] or [0]), len(buenos), len(cand)))
    print("P01 CURA por dónde le cruza la barra, fotograma a fotograma (%% del alto de la judía; 0 = hombros, 100 = bajo; negativo = cuello o cara):", [(f, round(100 * v)) for f, v in sorted(rc["cruce"].items()) if f <= B.get("FL", 0) + 6 or f % 12 == 0])
    ah = min((aire(rect(cab["cura"][f]["cabeza"], rc["fig"], rc["zp"], f), rect(cab["herrero"][f]["cabeza"], FIG["herrero"], ZP["herrero"], f)), f) for f in range(NF)); ar = min((aire(rect(cab["cura"][f]["cabeza"], rc["fig"], rc["zp"], f), rect(cab["rico"][f]["cabeza"], FIG["rico"], ZP["rico"], f)), f) for f in range(NF))
    print("P01 CURA aire mínimo con cada cabeza: herrero %.2f m (f%d), rico %.2f m (f%d) [objetivo >= %.2f]" % (ah[0], ah[1], ar[0], ar[1], AIREC))
    pr = min((aire(tuple(a_plano(B["PUNTA"][f], f)) * 2, rect(cab["rico"][f]["cabeza"], FIG["rico"], ZP["rico"], f)), f) for f in range(B.get("FL", NF - 1), NF)); tr_ = toca_decorado("rico", FIG["rico"], ZP["rico"])
    print("P01 RICO en x rel %+.2f: toca del decorado en todo el plano (incluido el paso atrás): %s | punta de la barra ofrecida a %.2f m de su cabeza como mínimo (f%d)" % (FIG["rico"][0] - BR[0], sorted(tr_) or "nada", pr[0], pr[1]))
    hue = []
    for f in range(NF):
        hh, hr, hcu = rect(cab["herrero"][f]["cabeza"], FIG["herrero"], ZP["herrero"], f), rect(cab["rico"][f]["cabeza"], FIG["rico"], ZP["rico"], f), rect(cab["cura"][f]["cabeza"], rc["fig"], rc["zp"], f); hue.append((hr[0] - hh[2], f, hcu[2] - hcu[0]))
    print("P01 CURA números del hueco: entre la cabeza del herrero y el sombrero del rico quedan %.2f m en f0, %.2f m en f45 y %.2f m en el peor (f%d); la cabeza del cura mide %.2f m vista ahí: para 0,25 m de aire a cada lado harían falta %.2f m" % (hue[0][0], hue[45][0], min(hue)[0], min(hue)[1], min(hue)[2], min(hue)[2] + 0.50))
    if not PC and not rc["vale"]:
        fuera = {(x_, y_): prueba_cura(x_, y_) for y_ in (1.6, 1.9, 2.2, 2.6, 3.0) for x_ in (2.10, 2.175, 2.25)}
        print("P01 CURA fuera del rango pedido (x; y: cm de aire, fallos):", "  ".join("(%+.2f; %+.1f: %.0f%s)" % (c[0], c[1], 100 * r_["aire"][0], "".join(l for l, k in (("p", "tapa"), ("t", "toca"), ("b", "barra")) if r_[k]) or ".") for c, r_ in sorted(fuera.items(), key=lambda q: (q[0][1], q[0][0]))))
    FIG["cura"] = rc["fig"]; ZP["cura"] = rc["zp"]; cartas[("cura", "cuerpo")].location = (rc["fig"][0], rc["fig"][1], rc["zp"]); cartas[("cura", "manos")].location = (rc["fig"][0], rc["fig"][1] - OFF0, rc["zp"]); bpy.context.view_layer.update()
    cd = bpy.data.cameras.new("cam_p01"); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.clip_start = 0.1; cd.clip_end = 500; cd.dof.use_dof = False
    cam = bpy.data.objects.new("cam_p01", cd); sc.collection.objects.link(cam); cam.rotation_mode = 'XYZ'; sc.camera = cam; cam["p01"] = 1
    for f in range(NF + 1):
        C, t, le = CAMS[f]; cam.location = C; cam.rotation_euler = (math.pi / 2 - t, 0, 0); cd.lens = le; cam.keyframe_insert("location", frame=f + 1); cam.keyframe_insert("rotation_euler", frame=f + 1); cd.keyframe_insert("lens", frame=f + 1)
    interp(cam, 'LINEAR'); interp(cd, 'LINEAR')
    tam = [1.75 * CAMS[f][2] / (64.0 * (YF - CAMS[f][0].y)) for f in range(NF + 1)]; vel = [100 * FPS * math.log(tam[f + 1] / tam[f]) for f in range(NF)]
    ace = [abs(vel[f + 1] - vel[f]) for f in range(NF - 1)]; vx = [1000 * (CAMS[f + 1][0].x - CAMS[f][0].x) for f in range(NF)]; ax = [abs(vx[f + 1] - vx[f]) for f in range(NF - 1)]
    for f in (0, 8, 20, 22, 36, 46, 56, 62, 66, 74, 100, 131):
        C, t, le = CAMS[f]; a = (YF - C.y) * 18.0 / le; print("P01 CAMARA f%-3d rel (%.2f; %.2f; %.2f) %3.0f mm baja %.1f grados | cuadro [%+.2f; %+.2f] figura %.1f %% | %.1f %%/s | lateral %+.0f mm/f" % (f, C.x - BR[0], C.y - BR[1], C.z, le, math.degrees(t), C.x - a - BR[0], C.x + a - BR[0], 100 * tam[f], vel[min(f, NF - 1)], vx[min(f, NF - 1)]))
    print("P01 CAMARA acercamiento: min %.1f %%/s (f%d), max %.1f %%/s (f%d); mayor cambio de velocidad entre fotogramas %.1f %%/s (f%d); nunca quieta: %s | lateral: máx %.0f mm/f (f%d), mayor cambio entre fotogramas %.1f mm/f (f%d); viaje lateral f57-62: %.0f mm; inclinación máx %.1f grados; cambios de signo de la velocidad lateral: %d" % (min(vel), vel.index(min(vel)), max(vel), vel.index(max(vel)), max(ace), ace.index(max(ace)), min(vel) > 1.5, max(abs(v) for v in vx), max(range(NF), key=lambda f: abs(vx[f])), max(ax), ax.index(max(ax)), 1000 * (CAMS[62][0].x - CAMS[57][0].x), max(math.degrees(c[1]) for c in CAMS), sum(1 for f in range(NF - 1) if vx[f] * vx[f + 1] < -1e-6)))

    SALTA = ("bruma_velo", "fx_", "hoja_", "p2d_", "brasero_brasas_res", "mano_"); fugas = []; fuego = 0; cielo_max = (0, 0); cielo_bajo = (0, 0); NX, NY = 22, 40
    for f in range(0, NF, 3):
        C, t, le = CAMS[f]; Fv = Vector((0, math.cos(t), -math.sin(t))); Uv = Vector((0, math.sin(t), math.cos(t))); nc = 0
        for iy in range(NY):
            for ix in range(NX):
                u, v = (ix + 0.5) / NX, (iy + 0.5) / NY; d = (Fv + XC * ((u - 0.5) * 36.0 / le) + Uv * ((0.5 - v) * 64.0 / le)).normalized(); o = C.copy(); quien = None; llama = False
                for _ in range(40):
                    ok, p, n_, i_, ob, m_ = sc.ray_cast(dg, o, d)
                    if not ok: break
                    if ob.name.startswith(SALTA) or not ob.visible_camera: llama = llama or ob.name.startswith(("fx_fuego", "fx_brasas")); o = p + d * 0.002; continue
                    quien = ob.name; break
                if quien is None and llama: fuego += 1
                elif quien is None: fugas.append((f, round(u, 2), round(v, 2)))
                elif quien == "cielo_pintado":
                    nc += 1
                    if v > cielo_bajo[0]: cielo_bajo = (v, f)
        if nc / float(NX * NY) > cielo_max[0]: cielo_max = (nc / float(NX * NY), f)
    print("P01 DECORADO %d rayos por fotograma (cada 3 f): rayos al vacío (borde del decorado a la vista) = %d %s; rayos que acaban en la llama del horno %d; cielo máx %.1f %% del cuadro (f%d; tope 12 %%); el cielo baja como mucho al %.0f %% del alto (f%d)" % (NX * NY, len(fugas), fugas[:6], fuego, 100 * cielo_max[0], cielo_max[1], 100 * cielo_bajo[0], cielo_bajo[1]))

    WB, PUNTA, DIR, PSI, OFF, FE, FA, UI, UD, SEP, PROF_I, T0b = B["WB"], B["PUNTA"], B["DIR"], B["PSI"], B["OFF"], B["FE"], B["FA"], B["UI"], B["UD"], B["SEP"], B["PROF_I"], B["T0b"]
    geo = [f for f in range(0, min(NF, FC_DECL + 4)) if dist_mango(f)[0] < 0.020 and dist_mango(f)[1] < 0.22]
    print("P01 CONTACTO geométrico (bola a < 2 cm del eje del mango en reposo): f%s; declarado por la animación f%d; plan f22 -> f_contacto = f%d %s | distancia bola-mango f%d..f%d: %s cm" % (geo[0] if geo else "ninguno", FC_DECL, FC, "" if geo and geo[0] == FC_DECL else "(AVISO: no coinciden; manda el declarado)", FC - 3, FC + 1, [round(100 * dist_mango(f)[0], 1) for f in range(FC - 3, FC + 2)]))
    print("P01 BARRA reposo afinado: la bola quedaba a %.1f cm del eje; culata movida %.1f cm, punta %.1f cm; la mano coge a %.1f cm de la culata (el mango asoma %.1f cm por detrás de la bola y %.1f cm por delante); eje %.1f cm por delante del cuerpo y %.1f cm por detrás de las manos" % (100 * B["d_c"], 100 * (B["A0b"] - A0).length, 100 * (T0b - T0).length, 100 * UI, 100 * (UI - 0.034), 100 * (LB - UI - 0.034), 100 * PROF_I, 100 * (OFF0 - PROF_I)))
    cu = cartas[("herrero", "cuerpo")]; bpy.context.view_layer.update(); CI = cu.matrix_world.inverted(); em = {}
    for clave, PTS, ANG in (("mano_i", MI, AI), ("mano_d", MD, ADm)):
        e = bpy.data.objects.new(clave + "_herrero", None); e.empty_display_size = 0.05; C_MUN.objects.link(e); e.parent = cu; e.rotation_mode = 'XYZ'; e["p2d"] = 1; em[clave] = e
        for f in range(NF + 1):
            e.location = CI @ PTS[f] + Vector((0, -OFF0, 0)); e.rotation_euler = (0, -ANG[f], 0); e.keyframe_insert("location", frame=f + 1); e.keyframe_insert("rotation_euler", frame=f + 1)
        interp(e, 'LINEAR')
    def mat_vacio(clave, f):
        PTS, ANG = (MI, AI) if clave == "mano_i" else (MD, ADm); L_ = Matrix.Translation(CI @ PTS[f] + Vector((0, -OFF0, 0))) @ Matrix.Rotation(-ANG[f], 4, 'Y'); return cu.matrix_world @ L_
    ba.parent = None; ba.rotation_mode = 'QUATERNION'; cons = {}
    for clave in ("mano_i", "mano_d"):
        co = ba.constraints.new('CHILD_OF'); co.name = "coge_" + clave; co.target = em[clave]; co.inverse_matrix = Matrix.Identity(4); cons[clave] = co
    def padre(f): return None if f < FC else ("mano_i" if (C1 is None or f < C1) else "mano_d")
    qa = None
    for f in range(NF + 1):
        pd = padre(f); Cm = mat_vacio(pd, f) if pd else Matrix.Identity(4); Bm = Cm.inverted() @ WB[f]; lo, qq, s_ = Bm.decompose()
        if qa is not None and qq.dot(qa) < 0: qq.negate()
        qa = qq.copy(); ba.location = lo; ba.rotation_quaternion = qq; ba.scale = (1, 1, 1); ba.keyframe_insert("location", frame=f + 1); ba.keyframe_insert("rotation_quaternion", frame=f + 1)
        for clave, co in cons.items():
            v = 1.0 if pd == clave else 0.0
            if f == 0 or v != (1.0 if padre(f - 1) == clave else 0.0): co.influence = v; co.keyframe_insert("influence", frame=f + 1)
    interp(ba, 'LINEAR'); interp(ba, 'CONSTANT', "influence")
    for fc in fcurvas(ba):
        for kp in fc.keyframe_points:
            if int(round(kp.co[0])) - 1 in [v - 1 for v in (FC, C1) if v is not None]: kp.interpolation = 'CONSTANT'
    for n in ("cura", "herrero", "rico"):
        mo = cartas[(n, "manos")]; o_b = Vector((FIG[n][0], FIG[n][1], ZP[n])); offn = OFF0
        if n != "herrero":
            cerca = []; yb = min(min(WB[f].translation.y, PUNTA[f].y) for f in range(FC, NF))
            for f in range(FC, NF):
                a2, b2 = al_plano(WB[f].translation, f), al_plano(PUNTA[f], f); ab = b2 - a2
                for bx, by, br_ in cj["personajes"][n][f]["bolas"]:
                    h2 = al_plano(plano(n, bx, by), f); u = max(0.0, min(1.0, (h2 - a2).dot(ab) / max(1e-9, ab.length_squared))); cerca.append(((h2 - (a2 + ab * u)).length, f))
            dm, fm = min(cerca) if cerca else (9.0, 0); choca = dm < 0.034 + GRO + 0.02 and abs((FIG[n][1] - OFF0) - yb) < 0.08
            if choca: offn = FIG[n][1] - yb + GRO + 0.015
            print("P01 BARRA frente a las manos de %s: distancia mínima en imagen %.1f cm (f%d); capa de manos a %.1f cm por delante de su cuerpo%s" % (n, 100 * dm, fm, 100 * offn, " (adelantada: la barra pasaba por su plano)" if choca else ""))
        for f in range(NF + 1):
            C = CAMS[f][0]; off = OFF[f] if n == "herrero" else offn; k = 1.0 - off / (FIG[n][1] - C.y); mo.location = C + (o_b - C) * k; mo.scale = (k, k, k); mo.keyframe_insert("location", frame=f + 1); mo.keyframe_insert("scale", frame=f + 1)
        interp(mo, 'LINEAR')
    roza = []; base = len(arbol(ba, WB[0]).overlap(tbra)) > 0
    for f in range(FC + 1, NF):
        if (WB[f].translation - WB[FC].translation).length < 1e-4: continue
        if (PUNTA[f] - c0).length < 1.6 and len(arbol(ba, WB[f]).overlap(tbra)): roza.append(f)
    paso = [(PUNTA[f + 1] - PUNTA[f]).length for f in range(NF)]; giro = [math.degrees(DIR[f].angle(DIR[f + 1])) for f in range(NF)]; err = []
    for f in range(FC, NF):
        a2, b2 = proy(WB[f].translation, f), proy(PUNTA[f], f)
        for clave, PTS in (("mano_i", MI), ("mano_d", MD)):
            if not ((clave == "mano_i" and (C1 is None or f < C1)) or (clave == "mano_d" and C0 is not None and f >= C0)): continue
            h2 = proy(PTS[f], f); ab = (b2[0] - a2[0]) * 1080, (b2[1] - a2[1]) * 1920; ah = (h2[0] - a2[0]) * 1080, (h2[1] - a2[1]) * 1920; l2 = ab[0] ** 2 + ab[1] ** 2
            u = max(0.0, min(1.0, (ah[0] * ab[0] + ah[1] * ab[1]) / l2)) if l2 > 1e-6 else 0.0; err.append((math.hypot(ah[0] - ab[0] * u, ah[1] - ab[1] * u), f, clave))
    print("P01 BARRA la punta sale de la cesta en f%d (plan f31); en reposo corta el metal del brasero: %s; fotogramas en los que la barra en movimiento corta el metal: %s" % (FE, base, roza))
    print("P01 BARRA en imagen, bola que manda frente al eje de la barra: máx %.2f px de 1080 (f%d, %s); mayor paso de la punta %.2f m (f%d); mayor giro por fotograma %.0f grados (f%d)" % (max(err)[0], max(err)[1], max(err)[2], max(paso), paso.index(max(paso)), max(giro), giro.index(max(giro))))
    if amb: print("P01 BARRA cambio de mano: bolas a %.1f cm sobre el mango (mano D a %.1f cm de la culata); fuera del plano en f%d-%d: %s grados; barrido f%d-f%d; ofrecida (llega la mano D) en f%d; la capa de manos se adelanta hasta %.1f cm" % (100 * SEP, 100 * UD, C0, C1 - 1, [round(math.degrees(PSI[f])) for f in range(C0, C1)], FA, C0, B["FL"], 100 * max(OFF)))
    if amb: print("P01 BARRA ángulo en pantalla f%d-f%d:" % (FA, B["FL"] + 4), [(f, round(math.degrees(math.atan2(DIR[f].z, DIR[f].x)))) for f in range(FA, B["FL"] + 5)], "| altura de la punta (m):", [round(PUNTA[f].z, 2) for f in range(C1, B["FL"] + 5)])
    print("P01 BARRA ángulo en pantalla (grados, 0 = derecha, 90 = arriba) cada 4 f:", [(f, round(math.degrees(math.atan2(DIR[f].z, DIR[f].x)))) for f in range(FC, NF, 4)])

    estelas = []
    if amb:
        VIDA = par("estela_vida", 3.5); mt = bpy.data.materials.new("p01_estela"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear()
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "edad"; ra = nt.nodes.new("ShaderNodeValToRGB"); ra.color_ramp.elements[0].color = (1.0, 0.10, 0.01, 1); ra.color_ramp.elements[1].color = (1.0, 0.50, 0.12, 1)
        emn = nt.nodes.new("ShaderNodeEmission"); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = par("estela", 4.5); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY"; ma.inputs[1].default_value = par("estela_opacidad", 0.80); out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(at.outputs["Fac"], ra.inputs["Fac"]); nt.links.new(ra.outputs["Color"], emn.inputs["Color"]); nt.links.new(at.outputs["Fac"], mu.inputs[0]); nt.links.new(mu.outputs[0], emn.inputs["Strength"]); nt.links.new(at.outputs["Fac"], ma.inputs[0])
        nt.links.new(ma.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(emn.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
        def barra_t(t):
            f0 = min(NF - 1, int(math.floor(t))); u = t - f0; return WB[f0].translation.lerp(WB[f0 + 1].translation, u), (mezcla(DIR[f0], DIR[f0 + 1], u) if u > 1e-6 else DIR[f0])
        for f in range(FA + 1, int(C0 + VIDA) + 2):
            t0, t1 = max(float(FA), f - VIDA), min(float(f), float(C0))
            if t1 - t0 < 0.3: continue
            ns = max(3, int((t1 - t0) / 0.125) + 1); bm = bmesh.new(); ed = bm.verts.layers.float.new("edad"); NR = 6
            fr = (0.52, 0.68, 0.84, 1.0); pes = (0.10, 0.20, 0.32, 0.46); ant = None
            for i in range(ns):
                t = t0 + (t1 - t0) * i / (ns - 1); A, d = barra_t(t); k = max(0.0, 1.0 - (f - t) / VIDA); fila = []
                for q, w in zip(fr, pes):
                    v = bm.verts.new(A + d * (LB * q)); v[ed] = k * k * w; fila.append(v)
                if ant:
                    for j in range(len(fr) - 1): bm.faces.new((ant[j], ant[j + 1], fila[j + 1], fila[j]))
                ant = fila
            for frac, r0 in ((1.0, 0.016),):
                pts = []
                for i in range(ns):
                    t = t0 + (t1 - t0) * i / (ns - 1); A, d = barra_t(t); pts.append((A + d * (LB * frac), max(0.0, 1.0 - (f - t) / VIDA)))
                prev = None; nrm = None
                for i, (Pt, k) in enumerate(pts):
                    tg = pts[min(ns - 1, i + 1)][0] - pts[max(0, i - 1)][0]; tg = tg.normalized() if tg.length > 1e-9 else Vector((1, 0, 0)); nrm = tg.orthogonal().normalized() if nrm is None else (nrm - tg * nrm.dot(tg)).normalized(); bi = tg.cross(nrm); rad = r0 * (0.25 + 0.75 * k ** 0.7); anillo = []
                    for j in range(NR):
                        a = 2 * math.pi * j / NR; v = bm.verts.new(Pt + (nrm * math.cos(a) + bi * math.sin(a)) * rad); v[ed] = k * k; anillo.append(v)
                    if prev:
                        for j in range(NR): bm.faces.new((prev[j], prev[(j + 1) % NR], anillo[(j + 1) % NR], anillo[j]))
                    prev = anillo
            me = bpy.data.meshes.new("p01_estela_%03d" % f); bm.to_mesh(me); bm.free(); me.materials.append(mt); eo = bpy.data.objects.new("p01_estela_%03d" % f, me); C_FX.objects.link(eo); eo.visible_shadow = False; eo.visible_diffuse = False; eo["origen"] = "codigo:fx_estela"; eo["clase"] = "fx"
            for ff, h in ((f - 1, True), (f, False), (f + 1, True)): eo.hide_render = h; eo.keyframe_insert("hide_render", frame=ff + 1)
            interp(eo, 'CONSTANT'); estelas.append(eo)
        print("P01 FX estela del barrido: %d fotogramas (f%d-f%d), vida %.1f f, cinta del tramo caliente con un hilo vivo en la punta, con su luz en gente y suelo" % (len(estelas), FA + 1, int(C0 + VIDA) + 1, VIDA))
    def luz_estela(f): return 1.0 + (par("estela_luz", 0.8) * loma(f, FA, (FA + C0) / 2.0 + 1, C0 + 3.0) if amb else 0.0)

    import fx_forge as fx
    fx.ajustes_render(sc)
    halo = bpy.data.objects.get("fx_halo_hierro")
    if halo:
        for f in range(NF + 1): halo.location = WB[f] @ Vector((LB - 0.20, 0, 0)) + Vector((0, -0.05, 0)); halo.keyframe_insert("location", frame=f + 1)
        interp(halo, 'LINEAR')
    def luz(nombre, color, sin_sombra=True, tarjetas=False):
        ld = bpy.data.lights.new(nombre, 'POINT'); ld.color = color; ld.shadow_soft_size = 0.20; ld.use_shadow = not sin_sombra; ld.energy = 0.0; lo = bpy.data.objects.new(nombre, ld); C_LUZ.objects.link(lo); lo.visible_camera = False; lo.visible_glossy = False; lo["origen"] = "codigo:fx_hierro"; lo["clase"] = "fx"
        if tarjetas: lo["solo_tarjetas"] = 1
        return lo
    def pulso(lo, f0, w, dur=3):
        for f, e in ((f0 - 1, 0.0), (f0, 1.0), (f0 + 1, 0.60), (f0 + dur, 0.0)): lo.data.energy = w * e; lo.data.keyframe_insert("energy", frame=f + 1)
        interp(lo.data, 'LINEAR')
    lg = luz("p01_hierro_luz_gente", (1.0, 0.44, 0.12), tarjetas=True); WG = par("barra_gente", 14.0)
    for f in range(NF + 1):
        lg.location = WB[f] @ Vector((LB - 0.22, 0, 0)) + NCAM * 0.38; lg.keyframe_insert("location", frame=f + 1); lg.data.energy = WG * sm((f - FE + 1) / 6.0) * luz_estela(f); lg.data.keyframe_insert("energy", frame=f + 1)
    interp(lg, 'LINEAR'); interp(lg.data, 'LINEAR')
    ls = luz("p01_hierro_luz_suelo", (1.0, 0.42, 0.10)); cr = bpy.data.collections.new("rc_p01_hierro_suelo"); ls.light_linking.receiver_collection = cr
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(("patio_losas", "patio_juntas")): cr.objects.link(o)
    for f in range(NF + 1):
        ls.location = WB[f] @ Vector((LB - 0.15, 0, 0)); ls.keyframe_insert("location", frame=f + 1); ls.data.energy = par("barra_suelo", 6.0) * sm((f - FE + 1) / 6.0) * luz_estela(f); ls.data.keyframe_insert("energy", frame=f + 1)
    interp(ls, 'LINEAR'); interp(ls.data, 'LINEAR')
    r1 = fx.chispas(C_FX, T0b + Vector((0.04, -0.02, 0.03)), FC + 1, n=int(par("chispas1", 30)), direccion=(0.30, -0.25, 1.0), apertura=0.70, velocidad=(1.2, 3.8), vida=(3, 6), largas=0.0, suelo_z=0.0, tam=par("chispa_tam", 0.007), luz=par("chispas1_luz", 30.0), luz_dur=3, semilla=3, nombre="p01_chispas1")
    l1 = luz("p01_chispas1_luz_gente", (1.0, 0.62, 0.26), tarjetas=True); l1.location = T0b + Vector((0.55, -0.45, 0.45)); pulso(l1, FC, par("chispas1_gente", 110.0))
    r2 = fx.chispas(C_FX, lambda fb: PUNTA[max(0, min(NF, int(fb) - 1))], FE + 1, n=int(par("chispas2", 14)), direccion=(0.25, -0.20, 1.0), apertura=0.55, velocidad=(0.8, 2.6), vida=(4, 8), rafaga=5, largas=0.0, suelo_z=0.0, tam=par("chispa_tam", 0.007), luz=par("chispas2_luz", 18.0), luz_dur=3, semilla=7, nombre="p01_chispas2")
    l2 = luz("p01_chispas2_luz_suelo", (1.0, 0.55, 0.20)); cr2 = bpy.data.collections.new("rc_p01_chispas2"); l2.light_linking.receiver_collection = cr2; l2.location = PUNTA[FE] + Vector((0.10, -0.15, 0.25)); pulso(l2, FE, par("chispas2_suelo", 70.0))
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(("patio_losas", "patio_juntas", "cubo")): cr2.objects.link(o)
    fmax = {"chispas 1": r1["f_fin"] - 1, "chispas 2": r2["f_fin"] - 1}
    print("P01 FX chispas 1 en f%d (= f_contacto), encendidas hasta f%d; chispas 2 en f%d (la punta sale), hasta f%d; se pisan %d f; resplandor del hierro sobre la gente desde f%d (%.0f W a 0,38 m)" % (FC, fmax["chispas 1"], FE, fmax["chispas 2"], max(0, fmax["chispas 1"] - FE + 1), FE, WG))

    peor = {"izq": (9, 0, ""), "dcha": (-9, 0, ""), "arriba": (9, 0, ""), "pies": (-9, 0, "")}; cortes = []
    for f in range(NF):
        for n in ("herrero", "cura", "rico"):
            x0, y0, x1, y1 = cj["personajes"][n][f]["caja"]; (ua, va), (ub, vb) = proy(plano(n, x0, y0), f), proy(plano(n, x1, y1), f)
            if ua < 0.004 or ub > 0.996: cortes.append((f, n, round(100 * min(ua, 1 - ub), 1)))
            if ua < peor["izq"][0]: peor["izq"] = (ua, f, n)
            if ub > peor["dcha"][0]: peor["dcha"] = (ub, f, n)
            if va < peor["arriba"][0]: peor["arriba"] = (va, f, n)
            if vb > peor["pies"][0]: peor["pies"] = (vb, f, n)
        for Pm in (WB[f].translation, PUNTA[f]):
            u, v = proy(Pm, f)
            if u < 0.0 or u > 1.0: cortes.append((f, "barra", round(100 * min(u, 1 - u), 1)))
            if u < peor["izq"][0]: peor["izq"] = (u, f, "barra")
            if u > peor["dcha"][0]: peor["dcha"] = (u, f, "barra")
            if v < peor["arriba"][0]: peor["arriba"] = (v, f, "barra")
    print("P01 CUADRO lo más a la izquierda %.1f %% (f%d, %s); a la derecha %.1f %% (f%d, %s); lo más alto %.1f %% (f%d, %s); pies más bajos %.1f %% del alto (f%d, %s; franja de subtítulos 66,7-74 %%)" % (100 * peor["izq"][0], peor["izq"][1], peor["izq"][2], 100 * peor["dcha"][0], peor["dcha"][1], peor["dcha"][2], 100 * peor["arriba"][0], peor["arriba"][1], peor["arriba"][2], 100 * peor["pies"][0], peor["pies"][1], peor["pies"][2]))
    banda = (0.0, 0, "")
    for f in range(NF):
        pts = [("barra", WB[f].translation), ("barra", PUNTA[f])]
        for n in ("herrero", "cura", "rico"):
            c = cab[n][f]["cabeza"]; pts.append(("cara de " + n, plano(n, (c[0] + c[2]) / 2.0, c[3])))
            for bx, by, br_ in cj["personajes"][n][f]["bolas"]: pts.append(("mano de " + n, plano(n, bx, by + br_)))
        for q, Pm in pts:
            v = proy(Pm, f)[1]
            if v > banda[0]: banda = (v, f, q)
    print("P01 CUADRO regla del encuadre: margen izquierdo %.1f %% y derecho %.1f %% [>= 6 %%]; pies más bajos %.1f %% [<= 64 %%]; lo más bajo de manos, caras y barra %.1f %% (f%d, %s) [franja de subtítulos desde 66,7 %%]" % (100 * peor["izq"][0], 100 * (1 - peor["dcha"][0]), 100 * peor["pies"][0], 100 * banda[0], banda[1], banda[2]))
    print("P01 CUADRO fotogramas con alguien o algo cortado por el borde (f, quién, %% que se sale): %d %s" % (len(cortes), cortes[:14]))
    for f in (0, 22, 42, 64, 73, 100, 131):
        fila = []
        for n in ("herrero", "cura", "rico"):
            x0, y0, x1, y1 = cj["personajes"][n][f]["caja"]; (ua, va), (ub, vb) = proy(plano(n, x0, y0), f), proy(plano(n, x1, y1), f); fila.append("%s x %.0f-%.0f%% y %.0f-%.0f%%" % (n, 100 * ua, 100 * ub, 100 * va, 100 * vb))
        um, vm = proy(MI[f], f); up, vp = proy(PUNTA[f], f); print("P01 CUADRO f%-3d %s | mano I (%.0f%%, %.0f%%) punta (%.0f%%, %.0f%%)" % (f, "; ".join(fila), 100 * um, 100 * vm, 100 * up, 100 * vp))

    sc.frame_set(1); bpy.context.view_layer.update(); tarj = [cartas[k] for k in cartas]
    for o in sombra_doble(sc, sol, tarj): o["origen"] = "codigo:personaje_sombra"; o["clase"] = "fx"
    import painted as pg
    for n in ("cura", "herrero", "rico"):
        ob = cartas[(n, "cuerpo")]; L = cj["personajes"][n]; ini = sorted(L[0]["pies"])[:2] or [CXP]; pts = contacto_pies(sc, ob, [(p - CXP) * MPP for p in ini], par("contacto", 1.0)); ult = list(ini)
        for o in pts: o["origen"] = "codigo:personaje_sombra_contacto"; o["clase"] = "fx"
        for f in range(NF + 1):
            pies = sorted(L[min(f, len(L) - 1)]["pies"]); usados = [None] * len(pts)
            for p in pies:
                libres = [i for i in range(len(pts)) if usados[i] is None]
                if not libres: break
                i = min(libres, key=lambda i: abs(ult[i] - p)); usados[i] = p
            for i, o in enumerate(pts):
                if usados[i] is not None: ult[i] = usados[i]
                o.location.x = FIG[n][0] + (ult[i] - CXP) * MPP; k = 1.0 if usados[i] is not None else 0.001; o.scale = (k, k, 1.0); o.keyframe_insert("location", frame=f + 1); o.keyframe_insert("scale", frame=f + 1)
        for o in pts: interp(o, 'LINEAR')
    sc.frame_set(1); bpy.context.view_layer.update()
    ct = bpy.data.collections.get("sd_tarjetas"); nl = 0
    for o in sc.objects:
        if o.type == 'LIGHT' and o.get("solo_tarjetas") and ct: o.light_linking.receiver_collection = ct; nl += 1
    st = bpy.data.objects.get("sol_tarjetas")
    if st: st.data.angle = math.radians(0.5)
    pg.pies(sc, fuerza=par("pie", 1.2), reflejo=par("pie_reflejo", 0.40))
    for o in [o for o in bpy.data.objects if o.get("contacto")]:
        r = bpy.data.objects.get("p2d_r_" + o.name)
        if r: r.parent = o; r.matrix_parent_inverse = o.matrix_world.inverted()
    print("P01 SOMBRAS %d tarjetas con doble; luces solo a tarjetas %d; contactos de pie %d" % (len(tarj), nl, len([o for o in bpy.data.objects if o.get("contacto")])))

    emax = 0.0; salto = []
    for f in sorted(set([FC - 1, FC, FC + 1, FE, 42, 60] + ([C0 - 2, C0, C1 - 1, C1, C1 + 1] if C1 is not None else []) + list(range(0, NF, 9)))):
        sc.frame_set(f + 1); bpy.context.view_layer.update(); Mv = ba.matrix_world.copy(); emax = max(emax, (Mv.translation - WB[f].translation).length, ((Mv @ Vector((LB, 0, 0))) - PUNTA[f]).length)
        if f in (FC - 1, FC, FC + 1) or (C1 is not None and f in (C1 - 1, C1)): salto.append((f, padre(f), [round(v, 4) for v in Mv.translation]))
    print("P01 VERIFICA barra evaluada frente a la pedida: error máx %.5f m; alrededor de los cambios de padre:" % emax, salto)
    datos = {"accion": ACCION, "dir": AD, "cura_rel": list(CC), "cura_abs": list(rc["fig"]), "cura_cumple": bool(rc["vale"]), "cura_aire_m": round(rc["aire"][0], 3), "f_contacto": FC, "f_contacto_declarado": FC_DECL, "f_punta_sale": FE, "cambio_de_mano": [C0, C1], "chispas": {"1": [FC, fmax["chispas 1"]], "2": [FE, fmax["chispas 2"]]},
             "sfx": {"contacto_hierro_brasas": FC, "barra_sale": FE, "segunda_mano": C0}, "camara": [{"f": f, "pos": [round(v, 4) for v in CAMS[f][0]], "x_plan": round(XPLAN[f], 4), "baja_grados": round(math.degrees(CAMS[f][1]), 3), "focal": round(CAMS[f][2], 2), "figura_pct": round(100 * tam[f], 2)} for f in range(NF)],
             "mano_i_px1080": [[round(proy(MI[f], f)[0] * 1080), round(proy(MI[f], f)[1] * 1920)] for f in range(NF)], "mano_d_px1080": [[round(proy(MD[f], f)[0] * 1080), round(proy(MD[f], f)[1] * 1920)] for f in range(NF)], "punta_px1080": [[round(proy(PUNTA[f], f)[0] * 1080), round(proy(PUNTA[f], f)[1] * 1920)] for f in range(NF)]}
    json.dump(datos, open(sp.work("forge_shot_data.json"), "w", encoding="utf8"))
    for o in r1["chispas"] + r2["chispas"]: o.cycles.use_motion_blur = False
    sc["p01"] = 1; sc["p01_accion"] = ACCION; sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=sp.work("forge_shot.blend"), compress=True); print("P01 MONTADO en %.0f s -> forge_shot.blend" % (time.time() - t00))

def render():
    LISTA = []
    for tr in P["render"].split(","):
        a, b = [int(v) for v in tr.split("-")] if "-" in tr else (int(tr), int(tr)); LISTA += list(range(a, b + 1))
    Wr, Hr = [int(v) for v in P.get("res", "540x960").split("x")]; D = os.path.abspath(P.get("dir", sp.WORK + "/out")).replace(os.sep, "/"); os.makedirs(D, exist_ok=True)
    cy = sc.cycles; DEV = render_recipe.ajustar(sc, muestras=int(P.get("spp", 48)), dispositivo=P.get("device", "auto"), umbral=par("umbral", 0.01), minimo=int(P.get("min", 16)), filtro=par("filtro", 1.1), prefiltro=P.get("prefiltro", "ACCURATE"))
    import fx_forge as fx; fx.ajustes_render(sc)
    MB = P.get("mb", "1") == "1"; sc.render.use_persistent_data = True; sc.render.use_motion_blur = MB; sc.render.motion_blur_shutter = par("obturador", 0.2)
    if MB:
        for o in bpy.data.objects: o.cycles.use_motion_blur = o.name == "barra_hierro"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = Wr, Hr, 100; sc.render.use_border = False; sc.render.film_transparent = False
    im = sc.render.image_settings
    if hasattr(im, "media_type"): im.media_type = "IMAGE"
    im.file_format = "PNG"; im.color_mode = "RGB"; t0 = time.time(); tmax = par("tmax", 1e9); hechos = []
    for f in LISTA:
        sal = "%s/f_%04d.png" % (D, f)
        if os.path.exists(sal) and P.get("rehacer") != "1": continue
        if hechos and time.time() - t0 > tmax: break
        t1 = time.time(); sc.frame_set(f + 1); sc.render.filepath = sal; bpy.ops.render.render(write_still=True); hechos.append((f, time.time() - t1))
        _enfria(P.get("enfria"))
    faltan = [f for f in LISTA if not os.path.exists("%s/f_%04d.png" % (D, f))]
    if hechos: print("P01 RENDER %s %dx%d spp %d mb %s: %d fotogramas (f%d-f%d) en %.0f s; primero %.1f s, los demás %.2f s/f; faltan %d" % (DEV, Wr, Hr, cy.samples, MB, len(hechos), hechos[0][0], hechos[-1][0], time.time() - t0, hechos[0][1], sum(h[1] for h in hechos[1:]) / max(1, len(hechos) - 1), len(faltan)))
    else: print("P01 RENDER nada que hacer; faltan %d" % len(faltan))

if not sc.get("p01"): montar()
if P.get("render"): render()
