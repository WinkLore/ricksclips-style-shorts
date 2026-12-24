import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise

def _mat_hierro(nombre="hierro_forjado", base=(0.040, 0.036, 0.034), rug=0.52):
    m = bpy.data.materials.get(nombre)
    if m: return m
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 26; n1.inputs["Detail"].default_value = 3; L(tc.outputs["Object"], n1.inputs["Vector"])
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 5; n2.inputs["Detail"].default_value = 4; L(tc.outputs["Object"], n2.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.38; cr.color_ramp.elements[0].color = (*base, 1); cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (0.105, 0.062, 0.040, 1)
    L(n2.outputs[0], cr.inputs[0]); L(cr.outputs[0], bs.inputs["Base Color"]); bs.inputs["Metallic"].default_value = 0.85; bs.inputs["Roughness"].default_value = rug
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.004; L(n1.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], bs.inputs["Normal"])
    m["sin_bruma"] = 1
    return m

def _mat_brasa():
    m = bpy.data.materials.get("brasa")
    if m: return m
    m = bpy.data.materials.new("brasa"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; N = nt.nodes.new
    out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); em = N("ShaderNodeEmission"); ad = N("ShaderNodeAddShader"); tc = N("ShaderNodeTexCoord"); ge = N("ShaderNodeNewGeometry")
    vo = N("ShaderNodeTexVoronoi"); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value = 22.0; L(tc.outputs["Object"], vo.inputs["Vector"])
    gr = N("ShaderNodeMapRange"); gr.inputs[1].default_value = 0.0; gr.inputs[2].default_value = 0.035; gr.inputs[3].default_value = 1.0; gr.inputs[4].default_value = 0.0; L(vo.outputs["Distance"], gr.inputs[0])
    no = N("ShaderNodeTexNoise"); no.noise_dimensions = '4D'; no.inputs["Scale"].default_value = 4.5; no.inputs["Detail"].default_value = 2; L(tc.outputs["Object"], no.inputs["Vector"]); no.name = "respira"
    no.inputs["W"].default_value = 0.0; no.inputs["W"].keyframe_insert("default_value", frame=1); no.inputs["W"].default_value = 3.0; no.inputs["W"].keyframe_insert("default_value", frame=301)
    zn = N("ShaderNodeMapRange"); zn.inputs[1].default_value = 0.34; zn.inputs[2].default_value = 0.62; zn.inputs[3].default_value = 0.08; zn.inputs[4].default_value = 1.0; L(no.outputs[0], zn.inputs[0])
    sz = N("ShaderNodeSeparateXYZ"); L(ge.outputs["Normal"], sz.inputs[0]); ab = N("ShaderNodeMapRange"); ab.inputs[1].default_value = -0.2; ab.inputs[2].default_value = 0.7; ab.inputs[3].default_value = 1.0; ab.inputs[4].default_value = 0.45; L(sz.outputs["Z"], ab.inputs[0])
    m1 = N("ShaderNodeMath"); m1.operation = 'MULTIPLY'; L(gr.outputs[0], m1.inputs[0]); L(zn.outputs[0], m1.inputs[1]); m2 = N("ShaderNodeMath"); m2.operation = 'MULTIPLY'; L(m1.outputs[0], m2.inputs[0]); L(ab.outputs[0], m2.inputs[1])
    gl = N("ShaderNodeMath"); gl.operation = 'MULTIPLY'; gl.inputs[1].default_value = 0.05; L(zn.outputs[0], gl.inputs[0]); a2 = N("ShaderNodeMath"); a2.operation = 'ADD'; a2.use_clamp = True; L(m2.outputs[0], a2.inputs[0]); L(gl.outputs[0], a2.inputs[1])
    cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = 0.03; e[0].color = (0.0, 0.0, 0.0, 1); e[1].position = 0.92; e[1].color = (1.0, 0.50, 0.08, 1)
    q = e.new(0.20); q.color = (0.42, 0.02, 0.0, 1); q = e.new(0.55); q.color = (1.0, 0.16, 0.01, 1)
    L(a2.outputs[0], cr.inputs[0]); L(cr.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 2.2; em.name = "fuego"
    n2 = N("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 16; L(tc.outputs["Object"], n2.inputs["Vector"]); cn = N("ShaderNodeMapRange"); cn.inputs[1].default_value = 0.52; cn.inputs[2].default_value = 0.66; L(n2.outputs[0], cn.inputs[0])
    up = N("ShaderNodeMapRange"); up.inputs[1].default_value = 0.55; up.inputs[2].default_value = 0.95; L(sz.outputs["Z"], up.inputs[0]); m3 = N("ShaderNodeMath"); m3.operation = 'MULTIPLY'; L(cn.outputs[0], m3.inputs[0]); L(up.outputs[0], m3.inputs[1])
    cz = N("ShaderNodeMix"); cz.data_type = 'RGBA'; cz.inputs[6].default_value = (0.012, 0.010, 0.010, 1); cz.inputs[7].default_value = (0.36, 0.34, 0.32, 1); L(m3.outputs[0], cz.inputs[0]); L(cz.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.9
    L(bs.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], out.inputs[0]); m["sin_bruma"] = 1
    return m

def _mat_emisor(nombre, color, fuerza):
    m = bpy.data.materials.get(nombre)
    if m: return m
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1); e.inputs["Strength"].default_value = fuerza; nt.links.new(e.outputs[0], o.inputs[0]); m["sin_bruma"] = 1
    return m

def _obj(col, nombre, bm, mats, liso=True, padre=None):
    me = bpy.data.meshes.new(nombre); bm.normal_update(); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = liso
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(nombre, me); col.objects.link(ob)
    if padre is not None: ob.parent = padre
    return ob

def _torno(bm, perfil, n=32, M=None):
    M = M or Matrix.Identity(4); an = []
    for (r, z) in perfil: an.append([bm.verts.new(M @ Vector((r * math.cos(6.2832 * i / n), r * math.sin(6.2832 * i / n), z))) for i in range(n)] if r > 1e-5 else [bm.verts.new(M @ Vector((0, 0, z)))])
    for a, b in zip(an[:-1], an[1:]):
        for i in range(n):
            j = (i + 1) % n
            try:
                if len(a) == 1 and len(b) > 1: bm.faces.new([a[0], b[i], b[j]])
                elif len(b) == 1 and len(a) > 1: bm.faces.new([a[i], b[0], a[j]])
                elif len(a) > 1: bm.faces.new([a[i], b[i], b[j], a[j]])
            except ValueError: pass

def _caja(bm, M, sx, sy, sz):
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Diagonal((sx, sy, sz, 1))); return r["verts"]

def _tubo(bm, pts, w, n=4, giro=0.0):
    an = []
    for i, p in enumerate(pts):
        p = Vector(p); d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized(); up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
        a = d.cross(up).normalized(); b = d.cross(a); ww = w[i] if isinstance(w, (list, tuple)) else w
        an.append([bm.verts.new(p + (a * math.cos(giro * i + 0.785 + 6.2832 * k / n) + b * math.sin(giro * i + 0.785 + 6.2832 * k / n)) * ww * 0.7071) for k in range(n)])
    for a, b in zip(an[:-1], an[1:]):
        for k in range(n): bm.faces.new([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]])
    bm.faces.new(an[0][::-1]); bm.faces.new(an[-1])

def _bola(bm, c, r, sub=1, esc=(1, 1, 1), ruido=0.0, sem=0.0):
    res = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in res["verts"]:
        k = 1 + ruido * noise.noise(v.co * 1.7 + Vector((sem, sem * 1.3, 0)))
        v.co = Vector(c) + Vector((v.co.x * r * esc[0] * k, v.co.y * r * esc[1] * k, v.co.z * r * esc[2] * k))

def brasero(col, pos=(0, 0, 0), radio=0.48, alto=0.84, f_ini=1, f_fin=301, semilla=5, potencia=70.0, chispas=5, nombre="brasero", calima=False, llamas=6):
    rnd = random.Random(semilla); raiz = bpy.data.objects.new(nombre, None); col.objects.link(raiz); raiz.location = pos; H = _mat_hierro(); R_, Z = radio, alto
    bm = bmesh.new()
    _torno(bm, [(0.0, Z - 0.275), (R_ * 0.30, Z - 0.27), (R_ * 0.62, Z - 0.225), (R_ * 0.86, Z - 0.13), (R_ * 0.97, Z - 0.03), (R_ * 1.04, Z - 0.008), (R_ * 1.06, Z + 0.004), (R_ * 1.04, Z + 0.016), (R_ * 0.985, Z + 0.012),
                (R_ * 0.93, Z - 0.03), (R_ * 0.82, Z - 0.125), (R_ * 0.58, Z - 0.21), (R_ * 0.28, Z - 0.25), (0.0, Z - 0.255)], n=40)
    _obj(col, nombre + "_cuenco", bm, [H], padre=raiz)
    bm = bmesh.new()
    for (rr, zz, hh) in ((R_ * 0.985, Z - 0.035, 0.032), (R_ * 0.80, Z - 0.165, 0.026)):
        _torno(bm, [(rr, zz - hh / 2), (rr + 0.011, zz - hh / 2), (rr + 0.011, zz + hh / 2), (rr, zz + hh / 2)], n=40)
        for k in range(20): a = 6.2832 * (k + 0.5) / 20; _bola(bm, ((rr + 0.012) * math.cos(a), (rr + 0.012) * math.sin(a), zz), 0.0085, sub=1)
    for k in range(10):
        a = 6.2832 * k / 10; c, s_ = math.cos(a), math.sin(a)
        _tubo(bm, [((R_ * 0.99 + 0.006) * c, (R_ * 0.99 + 0.006) * s_, Z - 0.02), ((R_ * 0.90 + 0.006) * c, (R_ * 0.90 + 0.006) * s_, Z - 0.10), ((R_ * 0.76 + 0.006) * c, (R_ * 0.76 + 0.006) * s_, Z - 0.175), ((R_ * 0.5 + 0.004) * c, (R_ * 0.5 + 0.004) * s_, Z - 0.237)], [0.026, 0.024, 0.022, 0.016])
    for sg in (-1, 1):
        _caja(bm, Matrix.Translation((sg * (R_ + 0.035), 0, Z - 0.045)), 0.05, 0.05, 0.03)
        _tubo(bm, [(sg * (R_ + 0.05) + 0.0 * k, 0.062 * math.cos(6.2832 * k / 14), Z - 0.105 + 0.062 * math.sin(6.2832 * k / 14)) for k in range(15)], 0.014, n=6)
    _obj(col, nombre + "_herrajes", bm, [H], padre=raiz)
    bm = bmesh.new()
    for k in range(3):
        a = 6.2832 * k / 3 + 0.5; c, s_ = math.cos(a), math.sin(a)
        prf = [(R_ * 0.55, Z - 0.235), (R_ * 0.62, Z - 0.34), (R_ * 0.50, Z * 0.45), (R_ * 0.56, Z * 0.26), (R_ * 0.82, 0.075), (R_ * 0.98, 0.020), (R_ * 1.10, 0.016), (R_ * 1.16, 0.045), (R_ * 1.12, 0.080), (R_ * 1.05, 0.070)]
        _tubo(bm, [(r * c, r * s_, z) for r, z in prf], [0.036, 0.034, 0.032, 0.032, 0.032, 0.030, 0.026, 0.022, 0.018, 0.014])
        a2 = 6.2832 * (k + 1) / 3 + 0.5; p0 = Vector((R_ * 0.52 * c, R_ * 0.52 * s_, Z * 0.40)); p1 = Vector((R_ * 0.52 * math.cos(a2), R_ * 0.52 * math.sin(a2), Z * 0.40))
        _tubo(bm, [p0.lerp(p1, t / 10) + Vector((0, 0, -0.03 * math.sin(math.pi * t / 10))) for t in range(11)], 0.018, giro=0.6)
    _torno(bm, [(R_ * 0.50, Z * 0.40 - 0.012), (R_ * 0.50 + 0.02, Z * 0.40 - 0.012), (R_ * 0.50 + 0.02, Z * 0.40 + 0.012), (R_ * 0.50, Z * 0.40 + 0.012), (R_ * 0.50, Z * 0.40 - 0.012)], n=28)
    _obj(col, nombre + "_patas", bm, [H], liso=False, padre=raiz)
    bm = bmesh.new(); zc = Z - 0.105
    for i in range(150):
        r = R_ * 0.80 * math.sqrt(rnd.random()); a = rnd.uniform(0, 6.2832); zz = zc + 0.115 * (1 - (r / (R_ * 0.8)) ** 2) + rnd.uniform(-0.012, 0.03) + 0.10 * (r / (R_ * 0.8)) ** 2.2
        _bola(bm, (r * math.cos(a), r * math.sin(a), zz), rnd.uniform(0.032, 0.060), sub=2, esc=(rnd.uniform(0.8, 1.4), rnd.uniform(0.7, 1.1), rnd.uniform(0.6, 0.95)), ruido=0.45, sem=i * 3.7)
    brasas = _obj(col, nombre + "_brasas", bm, [_mat_brasa()], liso=False, padre=raiz); brasas.visible_shadow = False
    boca = Vector(pos) + Vector((0, 0, Z - 0.06))
    ld = bpy.data.lights.new(nombre + "_luz", 'POINT'); ld.color = (1.0, 0.42, 0.13); ld.shadow_soft_size = R_ * 0.7; ld.energy = potencia
    lo = bpy.data.objects.new(nombre + "_luz", ld); col.objects.link(lo); lo.parent = raiz; lo.location = (0, 0, Z + 0.16); lo.visible_camera = False; lo.visible_glossy = False
    f = f_ini
    while f <= f_fin: ld.energy = potencia * rnd.uniform(0.86, 1.12); ld.keyframe_insert("energy", frame=f); f += rnd.choice((3, 4, 5, 7))
    obs_ll = []
    if llamas:
        ml = bpy.data.materials.get("llama") or bpy.data.materials.new("llama")
        if not ml.get("hecho"):
            ml.use_nodes = True; nt = ml.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputMaterial"); em = N("ShaderNodeEmission"); tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ")
            L(tc.outputs["Generated"], sx.inputs[0]); cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (1.0, 0.62, 0.14, 1); cr.color_ramp.elements[1].color = (1.0, 0.16, 0.02, 1); L(sx.outputs["Z"], cr.inputs[0]); L(cr.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 3.0
            al = N("ShaderNodeMapRange"); al.inputs[1].default_value = 0.15; al.inputs[2].default_value = 1.0; al.inputs[3].default_value = 0.75; al.inputs[4].default_value = 0.0; L(sx.outputs["Z"], al.inputs[0]); lw = N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
            iv = N("ShaderNodeMath"); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0; L(lw.outputs["Facing"], iv.inputs[1]); mm = N("ShaderNodeMath"); mm.operation = 'MULTIPLY'; L(al.outputs[0], mm.inputs[0]); L(iv.outputs[0], mm.inputs[1])
            L(mm.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); ml["hecho"] = 1; ml["sin_bruma"] = 1
        for i in range(llamas):
            bm = bmesh.new(); _torno(bm, [(0.0, 0.0), (0.030, 0.012), (0.040, 0.05), (0.030, 0.11), (0.012, 0.17), (0.0, 0.21)], n=10)
            ob = _obj(col, "%s_llama_%d" % (nombre, i), bm, [ml], padre=raiz); ob.visible_shadow = False; obs_ll.append(ob); a = rnd.uniform(0, 6.2832); r = R_ * rnd.uniform(0.1, 0.6)
            ob.location = (r * math.cos(a), r * math.sin(a), Z - 0.01 - 0.05 * (r / R_)); f = f_ini - rnd.randint(0, 4); e0 = rnd.uniform(0.7, 1.15)
            while f <= f_fin + 3:
                ob.scale = (e0 * rnd.uniform(0.75, 1.1), e0 * rnd.uniform(0.75, 1.1), e0 * rnd.uniform(0.45, 1.25)); ob.rotation_euler = (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), rnd.uniform(0, 6.28))
                ob.keyframe_insert("scale", frame=f); ob.keyframe_insert("rotation_euler", frame=f); f += rnd.choice((2, 3, 3, 4))
    obs_ch = []; M_CH = _mat_emisor("chispa", (1.0, 0.50, 0.10), 14.0)
    for i in range(chispas):
        bm = bmesh.new(); _bola(bm, (0, 0, 0), 0.005, sub=1, esc=(1, 1, 1.8)); ob = _obj(col, "%s_chispa_%02d" % (nombre, i), bm, [M_CH], padre=raiz); ob.visible_shadow = False; obs_ch.append(ob)
        f = f_ini + rnd.randint(-30, 25)
        while f < f_fin:
            dur = rnd.randint(22, 40); x0, y0 = rnd.uniform(-R_ * 0.5, R_ * 0.5), rnd.uniform(-R_ * 0.5, R_ * 0.5); alto_ = rnd.uniform(0.45, 1.25); fa = rnd.uniform(0, 6.28); dx, dy = rnd.uniform(-0.25, 0.35), rnd.uniform(-0.2, 0.2)
            for k in range(0, dur + 1, 2):
                u = k / dur; ob.location = (x0 + dx * u + 0.05 * math.sin(fa + u * 9), y0 + dy * u + 0.05 * math.cos(fa + u * 7), Z - 0.05 + alto_ * (1 - (1 - u) ** 1.8)); e = (1 - u) ** 0.6 if k else 0.0
                ob.scale = (e, e, e)
                if f + k >= f_ini - 1: ob.keyframe_insert("location", frame=f + k); ob.keyframe_insert("scale", frame=f + k)
            ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=f + dur + 1); f += dur + rnd.randint(14, 70)
            ob.location = (0, 0, Z - 0.05); ob.keyframe_insert("location", frame=f - 1); ob.keyframe_insert("scale", frame=f - 1)
    cal = None
    if calima:
        m = bpy.data.materials.new(nombre + "_calima"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputMaterial"); rf = N("ShaderNodeBsdfRefraction")
        rf.inputs["IOR"].default_value = 1.035; rf.inputs["Roughness"].default_value = 0.0; tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); L(tc.outputs["Object"], mp.inputs[0])
        mp.inputs["Location"].default_value = (0, 0, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=f_ini); mp.inputs["Location"].default_value = (0, 0, -(f_fin - f_ini) * 0.035); mp.inputs["Location"].keyframe_insert("default_value", frame=f_fin)
        no = N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 5.0; no.inputs["Detail"].default_value = 1; L(mp.outputs[0], no.inputs["Vector"]); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.05
        L(no.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], rf.inputs["Normal"]); lw = N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25; L(lw.outputs["Facing"], mx.inputs[0]); L(rf.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); m["sin_bruma"] = 1
        bm = bmesh.new(); _bola(bm, (0, 0, Z + 0.50), 1.0, sub=3, esc=(R_ * 0.8, R_ * 0.8, 0.58)); cal = _obj(col, nombre + "_calima", bm, [m], padre=raiz); cal.visible_shadow = False; cal.visible_diffuse = False; cal.visible_glossy = False
    return {"raiz": raiz, "brasas": brasas, "luz": lo, "chispas": obs_ch, "boca": boca, "radio": R_, "alto": Z, "calima": cal, "llamas": obs_ll}

def _mat_barra():
    m = bpy.data.materials.get("barra_hierro")
    if m: return m
    m = bpy.data.materials.new("barra_hierro"); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; N = nt.nodes.new; bs = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]
    bs.inputs["Base Color"].default_value = (0.11, 0.105, 0.10, 1); bs.inputs["Metallic"].default_value = 0.8; bs.inputs["Roughness"].default_value = 0.5
    at = N("ShaderNodeAttribute"); at.attribute_type = 'OBJECT'; at.attribute_name = "temp"; tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sx.inputs[0])
    gr = N("ShaderNodeMapRange"); gr.inputs[1].default_value = 0.0; gr.inputs[2].default_value = 0.55; gr.inputs[3].default_value = 0.30; gr.inputs[4].default_value = 1.0; L(sx.outputs["X"], gr.inputs[0])
    tl = N("ShaderNodeMath"); tl.operation = 'MULTIPLY'; L(at.outputs["Fac"], tl.inputs[0]); L(gr.outputs[0], tl.inputs[1])
    no = N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 30; L(tc.outputs["Object"], no.inputs["Vector"]); nm = N("ShaderNodeMapRange"); nm.inputs[3].default_value = 0.92; nm.inputs[4].default_value = 1.06; L(no.outputs[0], nm.inputs[0])
    t2 = N("ShaderNodeMath"); t2.operation = 'MULTIPLY'; L(tl.outputs[0], t2.inputs[0]); L(nm.outputs[0], t2.inputs[1])
    fz = N("ShaderNodeMapRange"); fz.inputs[1].default_value = 470; fz.inputs[2].default_value = 980; L(t2.outputs[0], fz.inputs[0])
    cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.25, 0.0, 0.0, 1); e[1].position = 1.0; e[1].color = (1.0, 0.50, 0.07, 1); q = e.new(0.40); q.color = (0.80, 0.04, 0.0, 1); q = e.new(0.75); q.color = (1.0, 0.26, 0.01, 1)
    L(fz.outputs[0], cr.inputs[0]); pw = N("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; L(fz.outputs[0], pw.inputs[0])
    st = N("ShaderNodeMath"); st.operation = 'MULTIPLY'; st.inputs[1].default_value = 5.0; L(pw.outputs[0], st.inputs[0]); em = N("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"]); L(st.outputs[0], em.inputs["Strength"])
    ad = N("ShaderNodeAddShader"); L(bs.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], out.inputs["Surface"]); m["sin_bruma"] = 1
    return m

def barra(col, largo=0.74, lado=0.046, nombre="barra_hierro"):
    bm = bmesh.new(); n = 12
    _tubo(bm, [(largo * i / n, 0, 0) for i in range(n + 1)], [lado * (1.0 if i < n - 2 else (0.9, 0.7, 0.5)[i - (n - 2)]) * (1 + 0.03 * math.sin(i * 2.1)) for i in range(n + 1)])
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=lado * 0.12, segments=1, affect='EDGES')
    ob = _obj(col, nombre, bm, [_mat_barra()], liso=False); ob["temp"] = 20.0
    ld = bpy.data.lights.new(nombre + "_luz", 'POINT'); ld.shadow_soft_size = 0.06; ld.energy = 0.0; ld.color = (1.0, 0.4, 0.1)
    lo = bpy.data.objects.new(nombre + "_luz", ld); col.objects.link(lo); lo.parent = ob; lo.location = (largo * 0.72, 0, 0.07); ob["luz"] = lo.name; lo.visible_camera = False; lo.visible_glossy = False
    return ob

def color_temperatura(grados):
    t = max(0.0, min(1.0, (grados - 470) / 510.0)); return ((1.0, 0.16 + 0.42 * t, 0.02 + 0.14 * t * t), t ** 2.3)

def temperatura(ob, grados, frame=None, potencia=16.0):
    ob["temp"] = float(grados); lo = bpy.data.objects.get(ob.get("luz", "")); c, b = color_temperatura(grados)
    if lo: lo.data.energy = potencia * b; lo.data.color = c
    if frame is not None:
        ob.keyframe_insert('["temp"]', frame=frame)
        if lo: lo.data.keyframe_insert("energy", frame=frame); lo.data.keyframe_insert("color", frame=frame)

def yunque(col, pos=(0, 0, 0), rz=0.0, nombre="yunque", mat_madera=None):
    raiz = bpy.data.objects.new(nombre, None); col.objects.link(raiz); raiz.location = pos; raiz.rotation_euler = (0, 0, rz); H = _mat_hierro("hierro_yunque", (0.075, 0.075, 0.08), 0.38)
    bm = bmesh.new(); z0 = 0.56
    _caja(bm, Matrix.Translation((0, 0, z0 + 0.03)), 0.34, 0.24, 0.06); _caja(bm, Matrix.Translation((0, 0, z0 + 0.13)), 0.17, 0.15, 0.16); _caja(bm, Matrix.Translation((0, 0, z0 + 0.245)), 0.44, 0.17, 0.09)
    _tubo(bm, [(0.22, 0, z0 + 0.255), (0.32, 0, z0 + 0.262), (0.42, 0, z0 + 0.272), (0.49, 0, z0 + 0.282)], [0.20, 0.15, 0.09, 0.03], n=10)
    _caja(bm, Matrix.Translation((-0.26, 0, z0 + 0.262)), 0.10, 0.15, 0.055)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=0.008, segments=1, affect='EDGES'); _obj(col, nombre + "_hierro", bm, [H], liso=False, padre=raiz)
    bm = bmesh.new(); _torno(bm, [(0.0, 0.0), (0.27, 0.0), (0.25, 0.05), (0.235, 0.50), (0.225, 0.56), (0.0, 0.56)], n=18)
    for k in range(2): _torno(bm, [(0.238, 0.12 + k * 0.3), (0.252, 0.12 + k * 0.3), (0.252, 0.16 + k * 0.3), (0.238, 0.16 + k * 0.3)], n=18)
    _obj(col, nombre + "_tocon", bm, [mat_madera or H, H], liso=False, padre=raiz)
    bm = bmesh.new(); _tubo(bm, [(-0.16, -0.02, z0 + 0.305), (0.16, 0.10, z0 + 0.305)], 0.026, n=8); _caja(bm, Matrix.Translation((0.17, 0.105, z0 + 0.315)) @ Matrix.Rotation(0.36, 4, 'Z'), 0.06, 0.13, 0.06)
    _obj(col, nombre + "_martillo", bm, [mat_madera or H], liso=False, padre=raiz)
    return raiz
