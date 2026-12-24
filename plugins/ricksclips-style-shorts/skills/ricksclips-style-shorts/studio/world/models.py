"""models.py - adapts a downloaded 3D model (.glb / .gltf) so it can live in the painted world, and stores it in a kit .blend.

No downloaded model goes in as it comes: real size in metres, origin on its base (or on the grip, for hand tools), one mesh per object,
textures capped at 2048 px, and the parts you do not want filtered out. The world then repaints it (painted.repintar), so of the
original texture only a soft trace of light and dark survives.

    import models as mk
    mk.empezar()                                              # empty scene + the KIT collection
    mk.item("yunque", path, "sketchfab:<id>", "author", "CC BY 4.0", fam="metal", medida=0.62, eje="largo",
            filtro=lambda n, lo, hi: n > 1000 and lo.z > 0.7)   # keep only the loose parts that pass the filter
    mk.guardar(blend_path, json_path)                         # kit .blend + a json with sizes, pieces and credits

item() parameters: nombre (name of the group), ruta (file), origen / autor / lic (credit, stored on every object), fam (material family:
madera, metal, piedra, ladrillo, tela), modo "uno" (join everything) or "piezas" (keep the pieces), medida + eje (target size in metres
along "x" / "y" / "z" or along the longest side, "largo"), mano=True (hand tool: long axis to X, origin on the grip), posar (rest on the
floor), bisel (bevel, metres), redondo (turn straight-sided rings into round ones), filtro(n_vertices, min, max) (which loose parts stay),
subsurf, cabeza (make a hammer head bigger).
"""
import bpy, bmesh, os, sys, json, math
import numpy as np
from mathutils import Vector, Matrix
KIT = None; GRUPOS = {}; INFO = {}
def empezar():
    global KIT
    bpy.ops.wm.read_factory_settings(use_empty=True); KIT = bpy.data.collections.new("KIT"); bpy.context.scene.collection.children.link(KIT); GRUPOS.clear(); INFO.clear()
def guardar(blend, info_json):
    bpy.context.scene["kit_grupos"] = json.dumps(GRUPOS); json.dump(INFO, open(info_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True); print("KIT OK objects=%d -> %s" % (len(KIT.objects), blend))
def srgb(r, g, b): return tuple(((c / 255 + 0.055) / 1.055) ** 2.4 for c in (r, g, b))
FAM = {"madera": dict(sat=1.0, pal=srgb(166, 118, 78), tinte=0.55, rug=0.58), "metal": dict(sat=1.0, pal=srgb(104, 114, 134), tinte=0.75, rug=0.42), "piedra": dict(sat=1.0, pal=srgb(206, 180, 144), tinte=0.62, rug=0.74),
       "ladrillo": dict(sat=1.1, pal=srgb(198, 100, 62), tinte=0.6, rug=0.72), "tela": dict(sat=1.0, pal=srgb(222, 206, 182), tinte=0.35, rug=0.85)}
CLAVES = (("metal", ("metal", "iron", "rust", "steel", "anvil", "tong", "chain", "tools", "hammer")), ("ladrillo", ("brick",)), ("piedra", ("stone", "rock", "forge", "grind", "well", "wall")), ("tela", ("cloth", "fabric", "band", "rope")), ("madera", ("wood", "plank", "barrel", "stump", "bench")))
def familia(nombre, defecto):
    n = nombre.lower()
    for f, ks in CLAVES:
        if any(k in n for k in ks): return f
    return defecto

def grupo_estilo():
    g = bpy.data.node_groups.get("ESTILO_PINTADO")
    if g: return g
    g = bpy.data.node_groups.new("ESTILO_PINTADO", "ShaderNodeTree"); I = g.interface
    for n, t_, d in (("Color", "NodeSocketColor", (0.5, 0.5, 0.5, 1)), ("Lo", "NodeSocketColor", (0.5, 0.5, 0.5, 1)), ("Liso", "NodeSocketFloat", 0.8), ("Paleta", "NodeSocketColor", (0.5, 0.5, 0.5, 1)), ("Paleta2", "NodeSocketColor", (0.5, 0.5, 0.5, 1)), ("Dual", "NodeSocketFloat", 0.0), ("Tinte", "NodeSocketFloat", 0.5), ("LumMedia", "NodeSocketFloat", 0.2),
                     ("Saturacion", "NodeSocketFloat", 1.0), ("Rugosidad", "NodeSocketFloat", 0.6), ("RugOffset", "NodeSocketFloat", 0.0), ("Metal", "NodeSocketFloat", 0.0), ("Canto", "NodeSocketFloat", 0.7)):
        s = I.new_socket(n, in_out='INPUT', socket_type=t_); s.default_value = d
    for n, t_ in (("Color", "NodeSocketColor"), ("Rugosidad", "NodeSocketFloat"), ("Metal", "NodeSocketFloat")): I.new_socket(n, in_out='OUTPUT', socket_type=t_)
    N = g.nodes.new; L = g.links.new; gi = N("NodeGroupInput"); go = N("NodeGroupOutput")
    def op(o, a, b=None, clamp=False):
        n = N("ShaderNodeMath"); n.operation = o; n.use_clamp = clamp
        for k, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: L(x, n.inputs[k])
        return n.outputs[0]
    def mezcla(f, a, b):
        m = N("ShaderNodeMix"); m.data_type = 'RGBA'; L(f, m.inputs[0]) if not isinstance(f, float) else setattr(m.inputs[0], "default_value", f); L(a, m.inputs[6]); L(b, m.inputs[7]); return m.outputs[2]
    base = mezcla(gi.outputs["Liso"], gi.outputs["Color"], gi.outputs["Lo"])
    bw = N("ShaderNodeRGBToBW"); L(base, bw.inputs[0]); v = op('DIVIDE', bw.outputs[0], op('MAXIMUM', gi.outputs["LumMedia"], 0.003))
    sp = N("ShaderNodeSeparateColor"); sp.mode = 'HSV'; L(gi.outputs["Lo"], sp.inputs[0]); w = op('MULTIPLY', op('MULTIPLY', op('SUBTRACT', sp.outputs[1], 0.22), 4.0, clamp=True), gi.outputs["Dual"])
    pal = mezcla(w, gi.outputs["Paleta"], gi.outputs["Paleta2"]); vm = N("ShaderNodeVectorMath"); vm.operation = 'SCALE'; L(pal, vm.inputs[0]); L(v, vm.inputs[3])
    col = mezcla(gi.outputs["Tinte"], base, vm.outputs[0]); hs = N("ShaderNodeHueSaturation"); L(col, hs.inputs["Color"]); L(gi.outputs["Saturacion"], hs.inputs["Saturation"])
    bv = N("ShaderNodeBevel"); bv.samples = 4; bv.inputs["Radius"].default_value = 0.012; ge = N("ShaderNodeNewGeometry"); dt = N("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'; L(bv.outputs[0], dt.inputs[0]); L(ge.outputs["Normal"], dt.inputs[1])
    canto = op('MULTIPLY', op('MULTIPLY', op('SUBTRACT', 1.0, dt.outputs["Value"]), 9.0, clamp=True), gi.outputs["Canto"])
    cl = N("ShaderNodeVectorMath"); cl.operation = 'MULTIPLY_ADD'; cl.inputs[1].default_value = (1.55, 1.55, 1.55); cl.inputs[2].default_value = (0.07, 0.07, 0.07); L(hs.outputs[0], cl.inputs[0]); col2 = mezcla(canto, hs.outputs[0], cl.outputs[0])
    v1 = N("ShaderNodeVectorMath"); v1.operation = 'MAXIMUM'; v1.inputs[1].default_value = (0.08, 0.08, 0.08); v2 = N("ShaderNodeVectorMath"); v2.operation = 'MINIMUM'; v2.inputs[1].default_value = (0.85, 0.85, 0.85)
    L(col2, v1.inputs[0]); L(v1.outputs[0], v2.inputs[0]); L(v2.outputs[0], go.inputs["Color"])
    r = op('SUBTRACT', op('ADD', gi.outputs["Rugosidad"], gi.outputs["RugOffset"]), op('MULTIPLY', canto, 0.28)); c = N("ShaderNodeClamp"); c.inputs["Min"].default_value = 0.15; c.inputs["Max"].default_value = 0.95; L(r, c.inputs["Value"]); L(c.outputs[0], go.inputs["Rugosidad"])
    m = N("ShaderNodeMath"); m.operation = 'GREATER_THAN'; m.inputs[1].default_value = 0.5; L(gi.outputs["Metal"], m.inputs[0]); L(m.outputs[0], go.inputs["Metal"]); return g
def pix(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(-1, 4)
def tope(img, lado=2048):
    if img and max(img.size) > lado:
        k = lado / max(img.size); img.scale(max(1, int(img.size[0] * k)), max(1, int(img.size[1] * k))); img.pack(); return True
    return False
def imagen_arriba(nodo):
    cola = [nodo]; vistos = set()
    while cola:
        n = cola.pop(0)
        if n.name in vistos: continue
        vistos.add(n.name)
        if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB': return n
        for i in n.inputs:
            for l in i.links: cola.append(l.from_node)
    return None
def estilo(m, fam_def, fija=False, pal=None, liso=None, canto=None, dual=None):
    if not m or not m.use_nodes or m.get("estilo"): return None
    nt = m.node_tree; bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bs: return None
    fam = fam_def if fija else familia(m.name, fam_def); F = FAM[fam]; g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = grupo_estilo(); g.name = "ESTILO_PINTADO"; r = {"familia": fam}
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE' and n.image: tope(n.image)
        if n.type == 'NORMAL_MAP': n.inputs["Strength"].default_value = 0.25
    bc = bs.inputs["Base Color"]; lum = None
    if bc.links:
        src = bc.links[0].from_socket; nd = imagen_arriba(bc.links[0].from_node); nt.links.new(src, g.inputs["Color"]); nt.links.new(src, g.inputs["Lo"])
        if nd is not None:
            img = nd.image; lo = img.copy(); lo.name = img.name + "_lo"; lo.scale(max(16, img.size[0] // 32), max(16, img.size[1] // 32)); lo.pack()
            tl = nt.nodes.new("ShaderNodeTexImage"); tl.image = lo; tl.interpolation = 'Cubic'
            if nd.inputs["Vector"].links: nt.links.new(nd.inputs["Vector"].links[0].from_socket, tl.inputs["Vector"])
            nt.links.new(tl.outputs["Color"], g.inputs["Lo"]); p = pix(lo); lin = np.power(np.clip(p[:, :3], 0, 1), 2.2); peso = p[:, 3:4] if p[:, 3].mean() > 0.05 else 1.0
            lum = float((lin * (0.2126, 0.7152, 0.0722)).sum(1).mean())
    else:
        c = tuple(bc.default_value); g.inputs["Color"].default_value = c; g.inputs["Lo"].default_value = c; lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    g.inputs["Saturacion"].default_value = F["sat"]; g.inputs["Paleta"].default_value = (*F["pal"], 1); g.inputs["Tinte"].default_value = F["tinte"]; g.inputs["Paleta2"].default_value = (*FAM["madera"]["pal"], 1); g.inputs["Dual"].default_value = 1.0 if fam == "metal" else 0.0; g.inputs["LumMedia"].default_value = max(lum or 0.2, 0.004); gan = 1.0
    em = bs.inputs.get("Emission Color")
    if em is not None and em.links: g.inputs["Tinte"].default_value = F["tinte"] * 0.6
    nt.links.new(g.outputs["Color"], bc)
    ru = bs.inputs["Roughness"]; rm = None
    if ru.links:
        src = ru.links[0].from_socket; nd = ru.links[0].from_node; nt.links.new(src, g.inputs["Rugosidad"]); up = nd
        if nd.type != 'TEX_IMAGE' and nd.inputs and nd.inputs[0].links: up = nd.inputs[0].links[0].from_node
        if up.type == 'TEX_IMAGE' and up.image:
            cp = up.image.copy(); cp.scale(64, 64); rm = float(pix(cp)[:, 1].mean()); bpy.data.images.remove(cp)
    else: rm = ru.default_value; g.inputs["Rugosidad"].default_value = rm
    off = 0.0
    if rm is not None and abs(F["rug"] - rm) > 0.1: off = (F["rug"] - rm) - math.copysign(0.1, F["rug"] - rm)
    g.inputs["RugOffset"].default_value = off; nt.links.new(g.outputs["Rugosidad"], ru)
    me = bs.inputs["Metallic"]
    if me.links: nt.links.new(me.links[0].from_socket, g.inputs["Metal"]); nt.links.new(g.outputs["Metal"], me)
    else: me.default_value = 1.0 if me.default_value > 0.5 else 0.0
    if pal: g.inputs["Paleta"].default_value = (*pal, 1)
    if dual is not None: g.inputs["Dual"].default_value = dual
    if liso is not None: g.inputs["Liso"].default_value = liso
    if canto is not None: g.inputs["Canto"].default_value = canto
    m["estilo"] = 1; r.update(lum=round(lum or 0, 3), ganancia=round(gan, 2), rug_media=None if rm is None else round(rm, 2), rug_offset=round(off, 2)); return r

def islas(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); vis = set(); out = []
    for v in bm.verts:
        if v.index in vis: continue
        pila = [v]; vis.add(v.index); isla = []
        while pila:
            a_ = pila.pop(); isla.append(a_.index)
            for e in a_.link_edges:
                b_ = e.other_vert(a_)
                if b_.index not in vis: vis.add(b_.index); pila.append(b_)
        P = [bm.verts[i].co for i in isla]; out.append((isla, Vector([min(p[k] for p in P) for k in range(3)]), Vector([max(p[k] for p in P) for k in range(3)])))
    bm.free(); return out
def solo_islas(o, filtro):
    quita = [i for isla, lo, hi in islas(o) if not filtro(len(isla), lo, hi) for i in isla]; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in quita], context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
def redondear(o, lados=0, cortes=4):

    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); ang = lambda v: math.atan2(v.co.y, v.co.x); rad = lambda v: math.hypot(v.co.x, v.co.y)
    LP = bm.verts.layers.float.new("r_paso"); LF = bm.verts.layers.float.new("r_fase"); vis = set(); hechas = []
    for v0 in bm.verts:
        if v0.index in vis: continue
        pila = [v0]; vis.add(v0.index); isla = []
        while pila:
            a_ = pila.pop(); isla.append(a_)
            for e in a_.link_edges:
                b_ = e.other_vert(a_)
                if b_.index not in vis: vis.add(b_.index); pila.append(b_)
        rmax = max(rad(v) for v in isla); cx = sum(v.co.x for v in isla) / len(isla); cy = sum(v.co.y for v in isla) / len(isla)
        if rmax < 0.05 or math.hypot(cx, cy) > 0.12 * rmax or len({int((ang(v) + math.pi) / (math.pi / 4)) for v in isla}) < 8: continue
        aa = sorted(ang(v) for v in isla if rad(v) > rmax * 0.985); grupos = [[aa[0]]]
        for a_ in aa[1:]:
            if a_ - grupos[-1][-1] > math.radians(5): grupos.append([a_])
            else: grupos[-1].append(a_)
        if len(grupos) > 1 and (aa[0] + 2 * math.pi) - aa[-1] <= math.radians(5): grupos[0] = [x + 2 * math.pi for x in grupos[0]] + grupos.pop()
        n = len(grupos)
        if n < 5 or n > 40: continue
        paso = 2 * math.pi / n; fase = (sum(grupos[0]) / len(grupos[0])) % paso
        for v in isla: v[LP] = paso; v[LF] = fase
        hechas.append(n)
    def dif(a, b): return abs((a - b + math.pi) % (2 * math.pi) - math.pi)
    largos = [e for e in bm.edges if e.verts[0][LP] > 0 and dif(ang(e.verts[0]), ang(e.verts[1])) > e.verts[0][LP] * 0.45 and min(rad(v) for v in e.verts) > 0.03]
    bmesh.ops.subdivide_edges(bm, edges=largos, cuts=cortes, use_grid_fill=True)
    for v in bm.verts:
        paso = v[LP]
        if paso <= 0: continue
        phi = ((ang(v) - v[LF]) % paso) - paso / 2; k = math.cos(phi) / math.cos(paso / 2); v.co.x *= k; v.co.y *= k
    bm.verts.layers.float.remove(LP); bm.verts.layers.float.remove(bm.verts.layers.float["r_fase"]); bm.to_mesh(me); bm.free(); me.update(); sel([o]); bpy.ops.mesh.customdata_custom_splitnormals_clear()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(38)); print("KIT redondeo: partes redondeadas con lados", hechas, "; aristas cortadas", len(largos))
def sel(obs, activo=None):
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = activo or obs[0]
def caja(obs):
    P = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]; return Vector((min(p.x for p in P), min(p.y for p in P), min(p.z for p in P))), Vector((max(p.x for p in P), max(p.y for p in P), max(p.z for p in P)))
def origen_en(o, p):
    o.data.transform(Matrix.Translation(-(o.matrix_world.inverted() @ Vector(p)))); o.matrix_world = Matrix.Translation(p) @ o.matrix_world.to_3x3().to_4x4(); bpy.context.view_layer.update()
def tumbar_y_agarre(o):
    lo, hi = caja([o]); d = hi - lo; ejes = sorted(range(3), key=lambda i: -d[i]); R = Matrix(((0, 0, 0), (0, 0, 0), (0, 0, 0)))
    R[0][ejes[0]] = 1; R[1][ejes[1]] = 1; R[2][ejes[2]] = 1
    if R.determinant() < 0: R[1][ejes[1]] = -1
    o.data.transform(R.to_4x4()); o.data.update(); lo, hi = caja([o]); xs = np.array([v.co.x for v in o.data.vertices]); med = (lo.x + hi.x) / 2
    if (xs > med).sum() < (xs < med).sum(): o.data.transform(Matrix.Rotation(math.pi, 4, 'Z')); lo, hi = caja([o])
    g = Vector((hi.x - (hi.x - lo.x) * 0.24, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2)); origen_en(o, g); o["apoyo_z"] = round(g.z - lo.z, 4); o["largo"] = round(hi.x - lo.x, 4)
def item(nombre, ruta, origen, autor, lic, clase="atrezo", fam="madera", modo="uno", medida=None, eje="z", mano=False, posar=True, bisel=0.0, oro=False, filtro=None, redondo=0, fija=False, pal=None, liso=None, canto=None, subsurf=0, cabeza=0.0, dual=None):
    antes = set(bpy.data.objects); mats0 = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=ruta, merge_vertices=True); nuevos = [o for o in bpy.data.objects if o not in antes]; ms = [o for o in nuevos if o.type == 'MESH']
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    for o in nuevos: o.animation_data_clear()
    bpy.context.view_layer.update(); sel(ms); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in nuevos:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    if filtro:
        if len(ms) > 1: sel(ms); bpy.ops.object.join(); ms = [ms[0]]
        solo_islas(ms[0], filtro)
    lo, hi = caja(ms); d = hi - lo; s = 1.0 if medida is None else medida / (max(d) if eje == "largo" else d["xyz".index(eje)])
    base = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z if posar else 0.0))
    for o in ms: o.data.transform(Matrix.Diagonal((s, s, s, 1)) @ Matrix.Translation(-base)); o.data.update()
    if modo == "uno" and len(ms) > 1: sel(ms); bpy.ops.object.join(); ms = [ms[0]]
    if redondo: redondear(ms[0])
    est = {}
    for m in set(bpy.data.materials) - mats0:
        if oro:
            b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (1.0, 0.70, 0.28, 1); b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.28; m["estilo"] = 1; est[m.name] = {"familia": "oro (material propio: el modelo viene sin texturas)"}
        else:
            r = estilo(m, fam, fija, pal, liso, canto, dual)
            if r: est[m.name] = r
    nombres = []
    for i, o in enumerate(ms):
        for c in list(o.users_collection): c.objects.unlink(o)
        KIT.objects.link(o); o.name = nombre if len(ms) == 1 else "%s_%02d" % (nombre, i + 1); o.data.name = o.name; bpy.context.view_layer.update()
        if modo == "piezas" and not mano: l2, h2 = caja([o]); origen_en(o, ((l2.x + h2.x) / 2, (l2.y + h2.y) / 2, l2.z)); o["puesto"] = [round(v, 4) for v in o.location]
        if mano:
            p0 = caja([o]); o["puesto"] = [round(v, 4) for v in (p0[0] + p0[1]) / 2]; tumbar_y_agarre(o); o.location = (0, 0, 0)
            if cabeza:
                xs = [v.co.x for v in o.data.vertices]; x0 = min(xs); L_ = max(xs) - x0; cv = [v for v in o.data.vertices if v.co.x > x0 + 0.80 * L_]; cc = sum((v.co for v in cv), Vector()) / len(cv)
                for v in cv: v.co = cc + Vector(((v.co.x - cc.x) * (1 + (cabeza - 1) * 0.6), (v.co.y - cc.y) * cabeza, (v.co.z - cc.z) * cabeza))
                o.data.update(); o["apoyo_z"] = round(-min(v.co.z for v in o.data.vertices), 4)
        if subsurf: sb = o.modifiers.new("redondo", 'SUBSURF'); sb.levels = subsurf; sb.render_levels = subsurf
        o["origen"] = origen; o["autor"] = autor; o["licencia"] = lic; o["clase"] = "mano" if mano else clase; o["adaptado"] = 1
        if bisel: b = o.modifiers.new("bisel", 'BEVEL'); b.width = bisel; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40); b.harden_normals = True
        nombres.append(o.name)
    GRUPOS[nombre] = nombres; l3, h3 = caja(ms) if not mano else (lo * s, hi * s); INFO[nombre] = {"origen": origen, "autor": autor, "escala": round(s, 5), "piezas": len(ms), "caras": sum(len(o.data.polygons) for o in ms), "materiales": est,
                    "dim_pieza": {o.name: [round(v, 3) for v in o.dimensions] for o in ms}}
    print("KIT %-14s escala %.4f piezas %2d caras %6d  %s" % (nombre, s, len(ms), INFO[nombre]["caras"], "; ".join("%s %s lum %s rug %s%+.2f" % (k[:16], v.get("familia", "")[:6], v.get("lum"), v.get("rug_media"), v.get("rug_offset", 0)) for k, v in list(est.items())[:4])))
