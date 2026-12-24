import bpy, bmesh, math, random, os, sys, json
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import studio_paths as sp
import forge_kit as kit_hierro, leaves as hojas, painted as pg
from painted import srgb, PAL, T, R
PAL["acero"] = srgb(126, 116, 110)
pg.LUZ_P = Vector((0.35, -0.45, 0.82)).normalized()
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.frame_start, sc.frame_end = 1, 150; sc.render.fps = 30
def coleccion(n):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
C_SUELO, C_OBJ, C_MUNDO, C_FX, C_MUN, C_LUZ = [coleccion(n) for n in ("SL_suelo", "SL_objetos", "SL_mundo", "SL_fx", "MUNECOS", "SL_luz")]
def marca(ob, origen, clase=None):
    ob["origen"] = origen
    if clase: ob["clase"] = clase
P = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else {}
def par(k, d): return float(P.get(k, d))

SOL, AL_SOL = pg.luz_suave(sc, C_LUZ, az=par("az", 14.0), el=par("el", 38.0), sol=par("sol", 4.6), cielo_f=par("cielo", 0.48), expo=par("expo", 0.0), color_sol=(1.0, 0.87, 0.68), color_cielo=(0.56, 0.60, 1.0), angulo=par("angulo", 1.6))
sc.cycles.blur_glossy = 1.0; sc.cycles.sample_clamp_indirect = 10.0; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
CAM = (0.68, -16.18, 1.30); MIRA = (0.68, -4.5, 1.27)
pg.cielo_png = pg.cielo_png5; pg.cielo(sc, CAM[0], sp.work("tex", "sky_painted.png"))

pg.suelo_losas(C_SUELO, -9.0, -15.0, 11.0, 3.15, mat=pg.mat_losa(rug=par("rug", 0.075), reflejo=(par("ref0", 0.25), par("ref1", 0.12)), onda=par("onda", 0.12), mota=par("mota", 0.10)), tintes=((1, 1, 1), (1.09, 1.0, 0.90), (0.93, 0.96, 1.09), (0.94, 0.95, 0.96), (1.05, 0.97, 0.99)), val=(par("losa_v0", 0.86), par("losa_v1", 1.10)))

KIT = sp.WORK + "/kit_models.blend"; KINFO = json.load(open(sp.WORK + "/kit_models.json", encoding="utf-8"))
MAD = {"mango": srgb(158, 110, 70), "clara": srgb(196, 148, 96), "media": srgb(152, 100, 64), "oscura": srgb(118, 78, 54), "tocon": srgb(134, 84, 58), "tapa": srgb(226, 186, 134)}
def kit(grupo, loc=(0, 0, 0), rz=0.0, nombre=None, solo=None, col=None, pinta=None):
    nombres = [n for n in KINFO[grupo]["dim_pieza"] if solo is None or n in solo]
    with bpy.data.libraries.load(KIT, link=False) as (src, dst): dst.objects = [n for n in nombres if n in src.objects]
    Rz = Matrix.Rotation(rz, 4, 'Z'); obs = []
    for o in dst.objects:
        (col or C_OBJ).objects.link(o); p = Vector(o.get("puesto", (0, 0, 0))) if len(nombres) > 1 and o.get("clase") != "mano" else Vector((0, 0, 0))
        o.matrix_world = Matrix.Translation(Vector(loc) + Rz @ p + Vector((0, 0, o.get("apoyo_z", 0.0)))) @ Rz
        if nombre and len(dst.objects) == 1: o.name = nombre
        obs.append(o)
    bpy.context.view_layer.update()
    for o in obs: pg.repintar(o, **(pinta or {"hierro": PAL["acero"]}))
    return obs
def caja_bb(mallas):
    pts = [o.matrix_world @ v.co for o in mallas for v in o.data.vertices]; return Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
P_BRAS = (-0.69, -4.575); P_YUN = (par("yx", P_BRAS[0] + 2.71), par("yy", P_BRAS[1] + 3.30)); RZ_YUN = par("yrz", 0.8)
BRAS = kit("brasero", (*P_BRAS, 0), 0.841, pinta={"hierro": srgb(80, 74, 72), "rug": 0.6, "espec": 0.3, "canto": 0.7})[0]; BRAS.scale = (0.9, 0.9, 0.9); bpy.context.view_layer.update(); lob, hib = caja_bb([BRAS])
TOC = kit("tocon_ancho", (*P_YUN, 0), 0.2, "tocon_yunque", pinta={"madera": MAD["tocon"], "tapa": MAD["tapa"], "rug": 0.8, "espec": 0.15, "deg": 0.20})[0]; KT = par("toc", 1.0); TOC.scale.x *= KT; TOC.scale.y *= KT; bpy.context.view_layer.update(); ht = caja_bb([TOC])[1].z
ma_ = pg.Malla(); ma_.torno(T((*P_YUN, ht * 0.60)), [(0.336 * KT, 0.0), (0.353 * KT, 0.008), (0.353 * KT, 0.047), (0.336 * KT, 0.055)], srgb(70, 66, 66), n=36, luz=0.30, tapas=(False, False)); ARO = ma_.objeto("aro_tocon", C_OBJ, pg.M_("metal"), "codigo:kit_aro", "objeto")
YUN = kit("yunque", (*P_YUN, ht), RZ_YUN, "yunque", pinta={"hierro": srgb(96, 98, 108), "rug": 0.42, "espec": 0.55, "luz": 0.50, "deg": 0.10, "canto": 0.85, "rastro": 0.06})[0]; YUN.scale = (1.2, 1.2, 1.2); YUN.location.x += par("yun_dx", 0.0); bpy.context.view_layer.update(); YUN.location.z += ht - caja_bb([YUN])[0].z; bpy.context.view_layer.update(); hiy = caja_bb([YUN])[1]
rt_ = max(math.hypot((TOC.matrix_world @ v.co).x - P_YUN[0], (TOC.matrix_world @ v.co).y - P_YUN[1]) for v in TOC.data.vertices if (TOC.matrix_world @ v.co).z > ht - 0.02); man = pg.Malla()
for k_, fr in enumerate((0.30, 0.46, 0.60, 0.73, 0.85, 0.94)): man.torno(T((P_YUN[0] + 0.012 * math.sin(k_ * 2.1), P_YUN[1] + 0.012 * math.cos(k_ * 1.7), ht + 0.0015 + 0.0002 * k_)), [(rt_ * fr, 0.0), (rt_ * fr + 0.007, 0.0)], srgb(168, 120, 78), n=40, luz=0.0, tapas=(False, False))
man.objeto("tocon_anillos", C_OBJ, pg.M_("liso"), "codigo:kit_anillos", "objeto", wn=False)
print("RINCON tocón %.2f m de alto; cara del yunque a %.2f m; brasero %.2f x %.2f x %.2f" % (ht, hiy.z, hib.x - lob.x, hib.y - lob.y, hib.z))
def cara_yunque():
    dg = bpy.context.evaluated_depsgraph_get(); mejor = None; mejor_i = 99
    for i in range(-6, 7):
        for j in (-1, 0, 1):
            x = P_YUN[0] + math.cos(RZ_YUN) * i * 0.03 - math.sin(RZ_YUN) * j * 0.03; y = P_YUN[1] + math.sin(RZ_YUN) * i * 0.03 + math.cos(RZ_YUN) * j * 0.03; ok, p, n, *_ = sc.ray_cast(dg, Vector((x, y, 3.0)), Vector((0, 0, -1)))
            if ok and p.z > hiy.z - 0.03 and n.z > 0.95 and abs(i) < mejor_i: mejor = p.copy(); mejor_i = abs(i)
    return mejor or Vector((P_YUN[0], P_YUN[1], hiy.z))
DOS = {"madera": MAD["mango"], "hierro": PAL["acero"], "rug": 0.5, "espec": 0.4}
pm = cara_yunque(); MART = kit("martillo", (pm.x, pm.y, pm.z + 0.001), RZ_YUN - math.pi / 2, "martillo", pinta={"hierro": srgb(126, 128, 136), "rug": 0.45, "espec": 0.5})[0]
kit("tenazas", (-0.42, -5.40, 0), 0.5, "tenazas", solo=["tenazas_01"], pinta={"hierro": srgb(92, 90, 92), "rug": 0.45, "espec": 0.5})
CUBO = kit("cubo", (-0.15, -3.55, 0), 0.4, "cubo", pinta={"madera": MAD["clara"], "hierro": srgb(82, 78, 78), "rug": 0.7, "espec": 0.25, "var": 0.07})[0]
BARR = kit("barril", (1.12, 2.62, 0), 0.3, "barril_a", pinta={"madera": MAD["media"], "hierro": srgb(82, 78, 78), "rug": 0.7, "espec": 0.25, "var": 0.07})
kit("abrevadero", (2.78, 2.45, 0), 0.2, "abrevadero", pinta={"madera": MAD["oscura"], "hierro": srgb(82, 78, 78), "rug": 0.75, "espec": 0.2, "var": 0.07})
kit("herramientas", (1.93, 3.12, 2.52), 0.0, pinta=DOS)

def emisor(nombre, color, fuerza):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = fuerza; nt.links.new(e.outputs[0], o.inputs[0]); return m
M_ASCUA = emisor("ascua", (1.0, 0.42, 0.07), 1.6); rnd = random.Random(4)
def brasas(nombre, c, radio, z, n, alto=0.09):
    bm = bmesh.new()
    for i in range(n):
        r = radio * math.sqrt(rnd.random()); a = rnd.uniform(0, 6.283); kit_hierro._bola(bm, (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z + alto * (1 - (r / radio) ** 2) + rnd.uniform(0, 0.03)), rnd.uniform(0.03, 0.055), sub=2, esc=(rnd.uniform(0.8, 1.4), rnd.uniform(0.7, 1.1), rnd.uniform(0.6, 0.95)), ruido=0.45, sem=i * 3.7)
    ob = kit_hierro._obj(C_FX, nombre, bm, [kit_hierro._mat_brasa()], liso=False); ob.visible_shadow = False; marca(ob, "codigo:fx_fuego", "fx")
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=radio * 0.95, matrix=Matrix.Translation((c[0], c[1], z + alto * 0.35))); ob = kit_hierro._obj(C_FX, nombre + "_resplandor", bm, [M_ASCUA]); ob.visible_shadow = False; marca(ob, "codigo:fx_fuego", "fx")
def luz_fuego(nombre, loc, w, radio=0.2):
    ld = bpy.data.lights.new(nombre, 'POINT'); ld.energy = w; ld.color = (1.0, 0.52, 0.18); ld.shadow_soft_size = radio; lo_ = bpy.data.objects.new(nombre, ld); C_LUZ.objects.link(lo_); lo_.location = loc; lo_.visible_camera = False; lo_.visible_glossy = False; f = 1
    while f <= 150: ld.energy = w * rnd.uniform(0.88, 1.10); ld.keyframe_insert("energy", frame=f); f += rnd.choice((3, 4, 5, 7))
ch = Vector(((lob.x + hib.x) / 2, (lob.y + hib.y) / 2, 0)); rh = (hib.x - lob.x) * 0.27; zb = hib.z * 0.60
brasas("brasero_brasas", ch, rh, zb, 90); luz_fuego("luz_brasero", (ch.x + 0.15, ch.y - 0.25, zb + 0.55), par("fuego", 26), 0.3); luz_fuego("luz_brasero_baja", (ch.x, ch.y - 0.15, 0.20), par("fuego", 26) * 0.3, 0.3)
luz_fuego("luz_brasero_dentro", (ch.x, ch.y, zb + 0.13), par("fuego_in", 7.0), 0.10)
lg_ = bpy.data.lights.new("luz_fuego_gente", 'POINT'); lg_.energy = par("fuego_gente", 70.0); lg_.color = (1.0, 0.50, 0.18); lg_.shadow_soft_size = 0.25; lg_.use_shadow = False; lgo_ = bpy.data.objects.new("luz_fuego_gente", lg_); C_LUZ.objects.link(lgo_)
lgo_.location = (ch.x + 0.50, ch.y - 0.50, 0.42); lgo_.visible_camera = False; lgo_.visible_glossy = False; lgo_["solo_tarjetas"] = 1
M_CHISPA = emisor("fx_chispa", (1.0, 0.80, 0.34), 2.2); rc_ = random.Random(9)
for i_ in range(6):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.012, 0.012, rc_.uniform(0.036, 0.050)), verts=bm.verts); oc_ = kit_hierro._obj(C_FX, "fx_chispa_%02d" % i_, bm, [M_CHISPA], liso=False); oc_.visible_shadow = False; marca(oc_, "codigo:fx_fuego", "fx")
    x0_, y0_ = ch.x + rc_.uniform(-0.20, 0.14), ch.y + rc_.uniform(-0.12, 0.08); per = rc_.randint(22, 34); des = rc_.randint(0, 33); dx_ = rc_.uniform(-0.16, 0.05); alt = rc_.uniform(0.55, 0.95); oc_.rotation_euler = (rc_.uniform(-0.3, 0.3), rc_.uniform(-0.45, 0.45), 0)
    for f in range(1, 151):
        u = ((f + des) % per) / per; oc_.location = (x0_ + dx_ * u + 0.03 * math.sin(u * 9 + i_), y0_, zb + 0.16 + alt * u ** 0.8); k_ = max(0.0, 1.0 - u ** 3); oc_.scale = (k_, k_, k_); oc_.keyframe_insert("location", frame=f); oc_.keyframe_insert("scale", frame=f)
def luz_suelo(nombre, loc, w, quien, **k): return pg.resplandor(C_LUZ, nombre, loc, w, quien, **k)
luz_suelo("luz_brasero_suelo", (ch.x + 0.05, ch.y - 0.35, zb + 0.85), par("fuego_suelo", 100.0), ("patio_losas", "patio_juntas", "cubo", "tenazas"))
def halo(nombre, pos, tam, color, fuerza): return pg.halo(C_FX, nombre, pos, tam, color, fuerza)
def mat_barra():
    m = bpy.data.materials.new("barra_al_rojo"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; bs = nt.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = (*srgb(112, 104, 102), 1); bs.inputs["Metallic"].default_value = 0.0; bs.inputs["Roughness"].default_value = 0.42; bs.inputs["Specular IOR Level"].default_value = 0.5
    tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sx.inputs[0]); t = N("ShaderNodeMath"); t.operation = 'DIVIDE'; t.inputs[1].default_value = 0.74; L(sx.outputs[0], t.inputs[0])
    cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = 0.10; e[0].color = (0, 0, 0, 1); e[1].position = 1.0; e[1].color = (1.0, 0.50, 0.07, 1)
    for pos, c in ((0.20, (0.26, 0.015, 0.0, 1)), (0.32, (0.72, 0.07, 0.005, 1)), (0.48, (0.95, 0.17, 0.012, 1)), (0.70, (1.0, 0.32, 0.03, 1))): x = e.new(pos); x.color = c
    L(t.outputs[0], cr.inputs[0]); L(cr.outputs[0], bs.inputs["Emission Color"]); mxb = N("ShaderNodeMix"); mxb.data_type = 'RGBA'; L(pg._rango(nt, t.outputs[0], 0.10, 0.28, 0.0, 1.0), mxb.inputs[0]); mxb.inputs[6].default_value = (*srgb(112, 104, 102), 1); mxb.inputs[7].default_value = (0.02, 0.004, 0.0, 1); L(mxb.outputs[2], bs.inputs["Base Color"])
    em = N("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = par("barra_em", 1.0); mxs = N("ShaderNodeMixShader"); L(pg._rango(nt, t.outputs[0], 0.10, 0.26, 0.0, 1.0), mxs.inputs[0]); L(bs.outputs[0], mxs.inputs[1]); L(em.outputs[0], mxs.inputs[2])
    L(mxs.outputs[0], [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0].inputs[0]); return m
HD = sp.WORK + "/cards/"
def _escala():
    d = json.load(open(HD + "hd_herrero.json", encoding="utf8")); img = bpy.data.images.load(HD + "hd_herrero.png"); W, H = img.size; a = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(a); f = np.where(a.reshape(H, W, 4)[:, :, 3].max(1) > 0.5)[0]; f2 = np.where(a.reshape(H, W, 4)[:, :, 3].max(1) > 0.3)[0]
    mpp = 1.75 / float(f.max() - (H - d["suelo_y"])); bajo = max(0.0, ((H - d["suelo_y"]) - float(f2.min())) * mpp); bpy.data.images.remove(img); return mpp, bajo
MPP, BAJO = _escala(); dh_ = json.load(open(HD + "hook/hd_herrero_b_alcance.json", encoding="utf8")); mi_ = [q for q in dh_["piezas"] if q["n"] == "mano_i"][0]["centro_px"]
MANO_DX, MANO_Z = (mi_[0] - dh_["centro_x"]) * MPP, (dh_["suelo_y"] - mi_[1]) * MPP; PUNTA_ = Vector((ch.x - 0.12, ch.y, zb + 0.07))
HERR_Y = ch.y + 0.075; HERR_X = PUNTA_.x + math.sqrt(max(0.05, 0.72 ** 2 - (MANO_Z + 0.02 - PUNTA_.z) ** 2)) - MANO_DX; MANO = Vector((HERR_X + MANO_DX, HERR_Y - 0.10, MANO_Z + 0.02))
FIG = {"herrero": (HERR_X, HERR_Y), "cura": (HERR_X + 0.75, HERR_Y + 0.80), "rico": (HERR_X + 1.83, HERR_Y + 0.05)}; print("RINCON mano del hierro en", [round(v, 2) for v in MANO], "herrero en", [round(v, 2) for v in FIG["herrero"]], "m/px %.5f" % MPP)
BARRA = kit_hierro.barra(C_OBJ, largo=0.74, lado=par("barra_lado", 0.042)); BARRA.data.materials.clear(); BARRA.data.materials.append(mat_barra()); punta = Vector((ch.x - 0.12 + par("barra_dx", 0.0), ch.y, zb + 0.07 + par("barra_sube", 0.16))); dirb = (Vector((MANO.x, MANO.y + 0.05, MANO.z)) - punta).normalized()
BARRA.location = punta + dirb * 0.74; BARRA.rotation_euler = (-dirb).to_track_quat('X', 'Z').to_euler(); kit_hierro.temperatura(BARRA, 930, potencia=par("barra", 3.0)); halo("fx_halo_hierro", tuple(punta + dirb * par("halo_u", 0.20) + Vector((0, -0.05, 0))), par("halo_tam", 0.36), (1.0, 0.42, 0.08), par("halo", 0.40)); print("RINCON barra: punta", [round(v, 2) for v in punta], "zb %.2f borde del brasero %.2f" % (zb, hib.z))
for o in [BARRA] + list(BARRA.children_recursive): marca(o, "codigo:kit_hierro, sin modelo libre", "mano")

XI, XD, YP = -0.70, 9.2, 3.34; POSTES = [XI + 0.10, 1.10, 2.75, 4.40, 6.05, 7.70, XD - 0.10]
pg.pared_entramado(C_MUNDO, XI, XD, YP, POSTES, "herreria", puerta=3, diagonales=(0, 2))
pg.tejado_paja(C_MUNDO, XI - 0.45, XD + 0.4, YP - 0.75, 3.42, YP + 2.45, 5.95, "herreria_tejado", r_rollo=par("rollo", 0.36), r_palo=0.12, trazo=int(par("mechones", 3000)), trazo_hasta=0.5, luz_rollo=par("luz_rollo", 0.85), canto_rollo=par("canto_rollo", 0.85))
X0T, X1T, YA, ZA, YC, ZC = XI - 0.45, XD + 0.4, YP - 0.75, 3.42, YP + 2.45, 5.95; LT = math.hypot(YC - YA, ZC - ZA); ANG = math.atan2(ZC - ZA, YC - YA); DT = Vector((0, YC - YA, ZC - ZA)) / LT; NT = Vector((0, -(ZC - ZA), YC - YA)) / LT; rt = random.Random(77); WT = X1T - X0T
mt_ = pg.Malla(); TEJ0 = Vector((X0T - 0.03, YA, ZA)) + DT * (0.50 * LT) + NT * 0.35; n_tj = pg.tejas_escalon(mt_, T(TEJ0) @ R(ANG, 'X'), WT + 0.06, 0.45 * LT, rt, onda=par("teja_onda", 0.04), dv=0.085); mt_.objeto("herreria_tejas", C_MUNDO, pg.M_("teja"), wn=False, liso=False)
mb2 = pg.Malla(); mb2.caja(T(Vector(((X0T + X1T) / 2, YA, ZA)) + DT * (0.74 * LT) + NT * 0.31) @ R(ANG, 'X'), (WT + 0.04, 0.50 * LT, 0.06), tuple(c * 0.5 for c in PAL["teja"][3]), bisel=0.0, deg=0.0, luz=0.0); mb2.objeto("herreria_tejas_base", C_MUNDO, pg.M_("liso"))
mro = pg.Malla(); mro.torno(T(Vector((X0T - 0.08, YA, ZA)) + DT * (0.487 * LT) + NT * 0.40) @ R(math.pi / 2, 'Y'), [(0.0, 0.0), (0.11, 0.02), (0.125, 0.10), (0.125, WT + 0.06), (0.11, WT + 0.14), (0.0, WT + 0.16)], pg.varia(PAL["rollo"], rt, 0.05), n=14, luz=par("luz_rollo", 0.85), canto=par("canto_rollo", 0.85))
mro.objeto("herreria_rollo_teja", C_MUNDO, pg.M_("madera"))
mal = pg.Malla(); mal.caja(T(Vector(((X0T + X1T) / 2, YA, ZA)) + DT * (-0.035) + NT * 0.13) @ R(ANG, 'X'), (WT + 0.03, 0.10, 0.44), tuple(c * 0.56 for c in PAL["paja"]), bisel=0.03, seg=2, deg=0.0, luz=0.0, eje=0, rnd=rt); mal.objeto("herreria_alero_canto", C_MUNDO, pg.M_("paja"))
rb_ = bpy.data.lights.new("rebote_tejado", 'SUN'); rb_.energy = par("rebote", 1.0); rb_.color = (1.0, 0.84, 0.62); rb_.use_shadow = False; rbo_ = bpy.data.objects.new("rebote_tejado", rb_); C_LUZ.objects.link(rbo_); rbo_.visible_glossy = False
rbo_.rotation_euler = (-Vector((-AL_SOL.x, -AL_SOL.y, 0.80)).normalized()).to_track_quat('-Z', 'Y').to_euler(); c_rb = bpy.data.collections.new("sd_rebote"); rbo_.light_linking.receiver_collection = c_rb
for o in bpy.data.objects:
    if o.name.startswith(("herreria_tejado", "herreria_tejas", "herreria_rollo_teja", "herreria_alero")): c_rb.objects.link(o)
print("RINCON tejas del tejado: %d" % n_tj)
ml = pg.Malla(); rb = random.Random(31)
for k_ in range(int((XD - XI) / 0.62) + 1): ml.caja(T((XI + 0.1 + k_ * 0.62, YP - 0.42, 3.46)) @ R(math.atan2(2.53, 3.2), 'X'), (0.11, 0.95, 0.13), pg.varia(PAL["viga"], rb), bisel=0.02, canto=0.36, rnd=rb)
ml.caja(T((XI + 0.02, YP + 2.45, 1.75)), (0.18, 4.6, 3.5), PAL["yeso"], bisel=0.02, deg=0.2); ml.caja(T(((XI + XD) / 2, YP + 4.8, 1.75)), (XD - XI, 0.18, 3.5), PAL["yeso"], bisel=0.02, deg=0.2)
n0 = len(ml.V); ml.V += [Vector((XI - 0.02, YP - 0.1, 3.4)), Vector((XI - 0.02, YP + 4.9, 3.4)), Vector((XI - 0.02, YP + 2.45, 5.9))]; ml.F.append([n0 + 2, n0 + 1, n0]); ml.C += [(*PAL["yeso"], 1.0)] * 3; ml.UV += [(0, 0)] * 3
ml.objeto("herreria_canes", C_MUNDO, pg.M_("madera"))
mr = pg.Malla(); mr.caja(T((1.93, YP - 0.19, 2.70)), (1.05, 0.05, 0.10), pg.varia(PAL["tabla"], rb), bisel=0.015, canto=0.36, rnd=rb); mr.objeto("herreria_percha", C_MUNDO, pg.M_("madera"))
FRAG = pg.fragua(C_MUNDO, (-1.30, 2.55, 0), rz=math.radians(par("frz", 10)))
luz_fuego("luz_fragua", tuple(FRAG["boca"] + Vector((0, -0.18, 0.05))), par("fuego_f", 40), 0.15)
bpy.data.objects.remove(bpy.data.objects["fragua_campana"], do_unlink=True); pg.campana_metal(C_MUNDO, FRAG["M"], 1.30 / 2, 0.95 / 2, FRAG["alto"])
luz_suelo("luz_fragua_suelo", tuple(FRAG["boca"] + Vector((0, -0.70, 0.70))), par("fragua_suelo", 90.0), ("patio_losas", "patio_juntas"))
pg.tapia(C_MUNDO, -9.0, XI - 0.05, 3.50)
FAR = kit("farol", (1.10, YP - 0.36, 1.62), 0.5, "farol_a", pinta={"madera": MAD["oscura"], "hierro": srgb(70, 66, 66), "rug": 0.6, "fuerza": 5.0})
mf = pg.Malla(); mf.caja(T((1.10, YP - 0.26, 2.22)), (0.05, 0.36, 0.05), PAL["hierro"], bisel=0.01, seg=2, canto=0.5); mf.caja(T((1.10, YP - 0.40, 2.18)), (0.025, 0.025, 0.10), PAL["hierro"], bisel=0.006, seg=2, canto=0.5); mf.objeto("herreria_brazo_farol", C_MUNDO, pg.M_("metal"))
bbf = caja_bb(FAR); luz_fuego("luz_farol_a", ((bbf[0].x + bbf[1].x) / 2, bbf[0].y - 0.10, (bbf[0].z + bbf[1].z) / 2), 3.0, 0.05)

FAR2 = kit("farol", (2.75, YP - 0.36, 2.28), -0.4, "farol_b", pinta={"madera": MAD["oscura"], "hierro": srgb(70, 66, 66), "rug": 0.6, "fuerza": 5.0})
mf2 = pg.Malla(); mf2.caja(T((2.75, YP - 0.26, 2.88)), (0.05, 0.36, 0.05), PAL["hierro"], bisel=0.01, seg=2, canto=0.5); mf2.caja(T((2.75, YP - 0.40, 2.84)), (0.025, 0.025, 0.10), PAL["hierro"], bisel=0.006, seg=2, canto=0.5); mf2.objeto("herreria_brazo_farol_b", C_MUNDO, pg.M_("metal"))
bb2 = caja_bb(FAR2); luz_fuego("luz_farol_b", ((bb2[0].x + bb2[1].x) / 2, bb2[0].y - 0.10, (bb2[0].z + bb2[1].z) / 2), 3.0, 0.05)
mri = pg.Malla(); rr_ = random.Random(21); XR, YR = 0.30, YP - 0.30
mri.torno(T((XR, YR, 2.50)), [(0.0, 0.0), (0.008, 0.005), (0.008, 0.86), (0.0, 0.865)], srgb(150, 118, 78), n=6, luz=0.2)
for k_ in range(10):
    a_ = k_ * 2.4; c_ = srgb(206, 146, 82) if k_ % 4 else srgb(150, 78, 82); mri.torno(T((XR + 0.045 * math.cos(a_), YR + 0.045 * math.sin(a_), 2.52 + k_ * 0.078)) @ R(rr_.uniform(-0.3, 0.3), 'X'), [(0.0, 0.0), (0.030, 0.006), (0.052, 0.040), (0.047, 0.072), (0.020, 0.096), (0.008, 0.125), (0.0, 0.13)], pg.varia(c_, rr_, 0.06), n=10, luz=0.30)
mri.objeto("herreria_ristra", C_MUNDO, pg.M_("liso"))
mva = pg.Malla(); rv_ = random.Random(15)
for xv in (1.95, 2.80, 3.65, 4.50): mva.caja(T((xv, 1.35, 0.46)) @ R(rv_.uniform(-0.03, 0.03), 'Y'), (0.11, 0.11, 0.92), pg.varia(PAL["tabla"], rv_), bisel=0.02, canto=0.36, rnd=rv_)
for zv in (0.34, 0.68): mva.caja(T((3.22, 1.28, zv)) @ R(rv_.uniform(-0.012, 0.012), 'Y'), (2.80, 0.05, 0.10), pg.varia(PAL["tabla"], rv_), bisel=0.018, canto=0.36, rnd=rv_)
mva.objeto("valla_baja", C_MUNDO, pg.M_("madera"))

pg.casa(C_MUNDO, (-4.6, 15.5, 0), rz=math.radians(-30), nombre="casa_lejana")
for i_, (px, py, at_, ra_, pal_, pz) in enumerate(((-4.6, 9.6, 3.6, 3.1, "arce_naranja", 0.0), (-0.4, 11.2, 4.9, 2.6, "arce_amarillo", 0.0), (5.0, 10.6, 4.4, 2.6, "arce_rojo", 0.0), (10.2, 11.5, 3.4, 3.0, "arce_amarillo", 0.0),
                                             (-9.5, 12.5, 3.8, 3.2, "arce_amarillo", 0.0), (-1.2, 19.5, 4.6, 3.6, "arce_rojo", 0.0), (3.4, 21.0, 4.4, 3.6, "arce_naranja", 0.0), (-8.0, 22.0, 5.0, 3.6, "arce_naranja", 0.0), (9.5, 22.0, 5.2, 3.6, "arce_rojo", 0.0))):
    pg.arce5(C_MUNDO, (px, py, pz), at_, ra_, pal_, semilla=40 + i_, hojas=900 if py < 14 else 500, racimos=int(par("racimos", 3500)) if py < 14 else int(par("racimos", 3500) * 0.5), luz=Vector((0.50, -0.25, 0.82)), ojo=CAM)
mp_ = pg.Malla(); mp_.caja(T((0, 43.0, -0.07)), (160.0, 78.0, 0.1), srgb(168, 164, 92), bisel=0.0, deg=0.0, luz=0.0); mp_.objeto("prado", C_MUNDO, pg.M_("liso"), "codigo:mundo_terreno", wn=False, liso=False)
mb_, nb_, Nb_, Lb_ = pg._nt("bruma_velo"); ob_ = Nb_("ShaderNodeOutputMaterial"); xb_ = Nb_("ShaderNodeMixShader"); tb_ = Nb_("ShaderNodeBsdfTransparent"); eb_ = Nb_("ShaderNodeEmission"); eb_.inputs["Color"].default_value = (0.80, 0.80, 0.98, 1); eb_.inputs["Strength"].default_value = 0.85
gb_ = Nb_("ShaderNodeNewGeometry"); sb_ = Nb_("ShaderNodeSeparateXYZ"); Lb_(gb_.outputs["Position"], sb_.inputs[0]); Lb_(pg._rango(nb_, sb_.outputs[2], 0.0, 7.0, par("bruma", 0.20), 0.0, True), xb_.inputs[0]); Lb_(tb_.outputs[0], xb_.inputs[1]); Lb_(eb_.outputs[0], xb_.inputs[2]); Lb_(xb_.outputs[0], ob_.inputs[0]); mb_["sin_bruma"] = 1
me_ = bpy.data.meshes.new("bruma_velo"); bmv = bmesh.new(); bmv.faces.new([bmv.verts.new(v) for v in ((-80, 13.6, -1), (80, 13.6, -1), (80, 13.6, 8), (-80, 13.6, 8))]); bmv.to_mesh(me_); bmv.free(); me_.materials.append(mb_); vb_ = bpy.data.objects.new("bruma_velo", me_); C_FX.objects.link(vb_); marca(vb_, "codigo:mundo_bruma", "fx")
vb_.visible_shadow = False; vb_.visible_glossy = False; vb_.visible_diffuse = False

if par("prueba_sombra", 0.0) > 0:
    mq = pg.Malla(); mq.caja(T((0.532 + AL_SOL.x / math.hypot(AL_SOL.x, AL_SOL.y) * 2.0, -4.50 + AL_SOL.y / math.hypot(AL_SOL.x, AL_SOL.y) * 2.0, 2.0)) @ R(math.atan2(AL_SOL.y, AL_SOL.x), 'Z'), (0.2, 0.7, 4.0), PAL["viga"], bisel=0.02); mq.objeto("prueba_sombra", C_MUNDO, pg.M_("madera"), "codigo:prueba")

def camara(nombre, loc, mira, lente=112.0):
    cd = bpy.data.cameras.new(nombre); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = lente; cd.clip_start = 0.1; cd.clip_end = 500
    ob = bpy.data.objects.new(nombre, cd); sc.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); ob["mira"] = mira; return ob
sc.camera = camara("cam_rincon", CAM, MIRA)
json.dump({"mpp": MPP, "bajo": BAJO, "cam": list(CAM), "mira": list(MIRA), "mano": list(MANO), "cartas": [{"n": "herrero", "postura": "herrero_b_alcance", "x": FIG["herrero"][0], "y": FIG["herrero"][1]}, {"n": "cura", "postura": "cura_reza", "x": FIG["cura"][0], "y": FIG["cura"][1]}, {"n": "rico", "postura": "rico_senala", "x": FIG["rico"][0], "y": FIG["rico"][1]}]}, open(sp.work("forge_world_pos.json"), "w", encoding="utf8"), indent=1)

ROJAS = [(0.60, 0.05, 0.02), (0.72, 0.10, 0.02), (0.85, 0.22, 0.02), (0.90, 0.36, 0.03), (0.80, 0.16, 0.03)]; rnd = random.Random(12); mh = hojas.material_hoja()
ROJO_H = (0.74, 0.08, 0.03)
for i, (hx_, hy_) in enumerate(((-0.35, -6.9), (0.75, -8.3), (1.05, -5.7), (1.75, -8.9), (0.10, -10.6), (1.25, -11.0), (-0.15, -9.3))):
    me = hojas._malla("hoja_suelo_%02d" % i, ROJO_H if i in (1, 3, 6) else rnd.choice(ROJAS[2:]), rnd.uniform(0.12, 0.14))
    for v in me.vertices: v.co.z *= 0.3
    ob = bpy.data.objects.new("hoja_suelo_%02d" % i, me); me.materials.append(mh); C_FX.objects.link(ob); ob.location = (hx_ + rnd.uniform(-0.1, 0.1), hy_ + rnd.uniform(-0.1, 0.1), 0.014); ob.rotation_euler = (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), rnd.uniform(0, 6.28)); marca(ob, "codigo:fx_hojas", "fx")
caen = hojas.sembrar(C_FX, 1, 150, camara=CAM, mira=(0.75, -4.5, 1.0), densidad=0.75, viento=(0.38, -0.12), suelo=lambda x, y: 0.0, semilla=5, paleta=ROJAS, prohibidas=[{"centro": (v[0], v[1], 1.45), "radio": 0.45, "f": (1, 150)} for v in FIG.values()])
for ob in caen:
    marca(ob, "codigo:fx_hojas", "fx"); ys = [v.co.y for v in ob.data.vertices]; t_ = max(ys) - min(ys)
    if t_ > 0.10:
        k_ = rnd.uniform(0.08, 0.10) / t_
        for v in ob.data.vertices: v.co *= k_
print("RINCON hojas: 7 posadas, %d cayendo; tamaños" % len(caen), sorted(round(max(v.co.y for v in o.data.vertices) - min(v.co.y for v in o.data.vertices), 3) for o in caen))
sc.cycles.device = 'CPU'; sc.cycles.samples = 20; sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True
PARED = ("herreria_yeso", "herreria_vigas", "herreria_zocalo", "herreria_ristra", "barril", "abrevadero", "valla_baja", "herramientas", "farol")
pg.sol_parcial(C_LUZ, "sol_pared", par("paz", 150.0), par("pel", 33.0), par("psol", 1.6), PARED, color=(1.0, 0.80, 0.56), angulo=0.5)
for nm_, bb_ in (("a", bbf), ("b", bb2)):
    xf_, zf_ = (bb_[0].x + bb_[1].x) / 2, (bb_[0].z + bb_[1].z) / 2
    pg.resplandor(C_LUZ, "charco_farol_%s_pared" % nm_, (xf_, bb_[0].y - 0.22, zf_ - 0.05), par("farol_pared", 6.0), PARED, color=(1.0, 0.62, 0.24), radio=0.10)
    pg.resplandor(C_LUZ, "charco_farol_%s_suelo" % nm_, (xf_, bb_[0].y - 0.45, 1.05), par("farol_suelo", 30.0), ("patio_losas", "patio_juntas"), color=(1.0, 0.60, 0.22), radio=0.25)
pg.pincel([o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(("herreria_yeso", "herreria_vigas", "herreria_zocalo", "barril", "abrevadero", "valla_baja"))], mancha=(par("mancha_e", 1.3), par("mancha", 0.11)), union=(0.14, par("union", 0.16)))
pg.rayos_sol(C_FX, AL_SOL, CAM, (par("rayo_x", 1.2), par("rayo_y", -2.2), 0.0), n=3, intensidad=par("rayos", 0.12), velo=par("velo", 0.015), ancho=(1.3, 2.2), largo=7.5, sep=1.9, inclina=par("rayo_inclina", 2.2))
if par("linea", 1.8) > 0:
    kl_ = par("linea", 1.8)
    pg.linea([o for o in bpy.data.objects if o.name in ("herreria_tejado_rollo", "herreria_rollo_teja", "herreria_alero_canto")], grosor=par("linea_sil", 0.011) * kl_, nombre="pg_linea_silueta")
    pg.linea([o for o in bpy.data.objects if o.name in ("herreria_vigas", "casa_lejana_vigas", "fragua_campana5", "fragua_tubo")], grosor=par("linea_den", 0.0075) * kl_, intensidad=0.85, nombre="pg_linea_dentro")
    vg_, ye_ = bpy.data.objects["herreria_vigas"], bpy.data.objects["herreria_yeso"]; bbv_ = [vg_.matrix_world @ Vector(c) for c in vg_.bound_box]; bby_ = [ye_.matrix_world @ Vector(c) for c in ye_.bound_box]; tl_ = par("linea_den", 0.0075) * kl_
    pg.linea_sobre([vg_], 1, min(v.y for v in bby_), grosor=tl_, intensidad=0.85, nombre="pg_linea_pared", col=C_MUNDO)
    yz_, zz_ = min(v.y for v in bbv_) - 0.004, min(v.z for v in bbv_) - tl_ / 2
    pg.linea_tramo(C_MUNDO, (min(v.x for v in bby_) - 0.2, yz_, zz_), (max(v.x for v in bby_) + 0.2, yz_, zz_), grosor=tl_, nombre="herreria_linea_zocalo")
if par("fuego_real", 1) > 0:
    import fire as fr
    for o in [o for o in bpy.data.objects if o.name.startswith(("fx_llama_fragua", "fx_chispa_"))]: bpy.data.objects.remove(o, do_unlink=True)
    rzf_ = math.radians(par("frz", 10)); ph_ = FRAG["M"] @ Vector((0, -0.95 / 2 + 0.19, 0.31)); kf_ = par("fuego_real", 1)
    fr.llama_real(C_FX, tuple(ph_), 0.48, 0.62, intensidad=kf_, fondo=0.24, rz=rzf_, nombre="fx_fuego_horno"); fr.brasas_vivas(None, col=C_FX, pos=tuple(ph_), radio=(0.235, 0.10), n=30, tam=0.04, alto=0.03, rz=rzf_, nombre="fx_brasas_horno")
    fr.atenua_emisor(bpy.data.objects["fragua_horno"], 0.45, (1, 0.45, 0.28)); fr.chispas_reales(C_FX, tuple(ph_), n=4, radio=(0.16, 0.05), altura=0.36, luz=0, nombre="fx_chispa_horno")
    fr.brasas_vivas(bpy.data.objects["brasero_brasas"]); pb_ = (ch.x, ch.y, zb + 0.08)
    fr.llama_real(C_FX, pb_, 0.35, 0.30, intensidad=0.9 * kf_, fondo=0.35, lenguas=1.5, nucleo=0.9, luz=4.2, luz_sombra=False, nombre="fx_fuego_brasero"); fr.chispas_reales(C_FX, pb_, n=10, radio=0.14, grosor=0.014, nombre="fx_chispa_brasero")
    print("RINCON fuego real: horno en", [round(v, 3) for v in ph_], "brasero en", [round(v, 3) for v in pb_])
fotos = [i.name for m in bpy.data.materials if m.node_tree and m.users for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and not n.image.name.startswith(("rastro_", "cielo_pintado")) for i in [n.image]]
print("RINCON imágenes de foto en materiales en uso:", sorted(set(fotos)))
bpy.ops.wm.save_as_mainfile(filepath=sp.work("forge_world.blend"), compress=True); print("RINCON OK mallas=%d" % len([o for o in bpy.data.objects if o.type == 'MESH']))
