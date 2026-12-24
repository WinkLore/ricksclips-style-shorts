import bpy, bmesh, math, random
from mathutils import Vector, Matrix

ORIGEN = "codigo:fx_fuego"
COLOR_LUZ = (1.0, 0.50, 0.16)

def _marca(ob):
    ob["clase"] = "fx"; ob["origen"] = ORIGEN; ob.visible_shadow = False; return ob

class _G:
    def __init__(s, nombre):
        s.mat = bpy.data.materials.new(nombre); s.mat.use_nodes = True; s.nt = s.mat.node_tree; s.nt.nodes.clear(); s.N = s.nt.nodes.new; s.L = s.nt.links.new
    def pon(s, zoc, x):
        if x is None: return
        if isinstance(x, bpy.types.NodeSocket): s.L(x, zoc)
        elif isinstance(x, (tuple, list, Vector)): zoc.default_value = tuple(x)
        else: zoc.default_value = x
    def m(s, op, a, b=None, c=None, clamp=False):
        n = s.N("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, x in enumerate((a, b, c)): s.pon(n.inputs[i], x)
        return n.outputs[0]
    def v(s, op, a, b=None, esc=None):
        n = s.N("ShaderNodeVectorMath"); n.operation = op; s.pon(n.inputs[0], a); s.pon(n.inputs[1], b)
        if esc is not None: s.pon(n.inputs["Scale"], esc)
        return n.outputs[0]
    def xyz(s, x=0.0, y=0.0, z=0.0):
        n = s.N("ShaderNodeCombineXYZ")
        for i, c in enumerate((x, y, z)): s.pon(n.inputs[i], c)
        return n.outputs[0]
    def sep(s, vec):
        n = s.N("ShaderNodeSeparateXYZ"); s.L(vec, n.inputs[0]); return n.outputs[0], n.outputs[1], n.outputs[2]
    def rango(s, x, a, b, c, d, suave=True):
        n = s.N("ShaderNodeMapRange"); n.interpolation_type = 'SMOOTHSTEP' if suave else 'LINEAR'; n.clamp = True; s.pon(n.inputs[0], x)
        for i, k in enumerate((a, b, c, d)): n.inputs[i + 1].default_value = k
        return n.outputs[0]
    def ruido(s, vec, w, escala, detalle, rug):
        n = s.N("ShaderNodeTexNoise"); n.noise_dimensions = '4D'; s.pon(n.inputs["Vector"], vec); s.pon(n.inputs["W"], w)
        n.inputs["Scale"].default_value = escala; n.inputs["Detail"].default_value = detalle; n.inputs["Roughness"].default_value = rug; return n
    def rampa(s, fac, paradas, interp='LINEAR'):
        n = s.N("ShaderNodeValToRGB"); cr = n.color_ramp; cr.interpolation = interp
        for p, _c in paradas[1:-1]: cr.elements.new(p)
        for e, (p, c) in zip(cr.elements, paradas): e.position = p; e.color = (*c, 1.0)
        s.L(fac, n.inputs[0]); return n.outputs[0]
    def fase(s, bucle):
        n = s.N("ShaderNodeValue"); n.label = n.name = "fase_bucle"; d = n.outputs[0].driver_add("default_value").driver; d.type = 'SCRIPTED'; d.expression = "frame/%.1f" % float(bucle); return n.outputs[0]
    def solo_camara(s, glossy=0.0):
        lp = s.N("ShaderNodeLightPath")
        if not glossy: return lp.outputs["Is Camera Ray"]
        return s.m('MAXIMUM', lp.outputs["Is Camera Ray"], s.m('MULTIPLY', lp.outputs["Is Glossy Ray"], glossy))

def _flujo(g, vec, fase, escala, detalle, rug, sube, sem, evol=0.0, estira=1.0, vector=False):

    sal = None; w0 = None
    for k in (0, 1):
        ph = g.m('FRACT', g.m('ADD', fase, 0.5 * k)); w = g.m('SUBTRACT', 1.0, g.m('ABSOLUTE', g.m('MULTIPLY_ADD', ph, 2.0, -1.0)))
        if k == 0: w0 = w
        p = g.v('ADD', vec, g.xyz(sem * 1.37 + 11.1 * k, sem * 0.71 - 5.3 * k, g.m('MULTIPLY', ph, -sube)))
        if estira != 1.0: p = g.v('MULTIPLY', p, (1.0, 1.0, estira))
        nz = g.ruido(p, g.m('MULTIPLY_ADD', ph, evol, sem * 3.1 + 17.7 * k), escala, detalle, rug)
        if vector: t = g.v('SCALE', g.v('SUBTRACT', nz.outputs[1], (0.5, 0.5, 0.5)), esc=g.m('MULTIPLY', w, 2.0)); sal = t if sal is None else g.v('ADD', sal, t)
        else: t = g.m('MULTIPLY', g.m('SUBTRACT', nz.outputs[0], 0.5), w); sal = t if sal is None else g.m('ADD', sal, t)
    if vector: return sal
    norma = g.m('SQRT', g.m('ADD', g.m('MULTIPLY', w0, w0), g.m('POWER', g.m('SUBTRACT', 1.0, w0), 2.0)))
    return g.m('ADD', g.m('DIVIDE', sal, norma), 0.5)

def _fcurvas(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        if cb: return list(cb.fcurves)
    except Exception: pass
    fc = []
    try:
        for capa in act.layers:
            for tira in capa.strips:
                for cb in tira.channelbags: fc += list(cb.fcurves)
    except Exception:
        fc = list(getattr(act, "fcurves", []))
    return fc

def _ciclar(idb):
    fc = _fcurvas(idb)
    for c in fc:
        for kp in c.keyframe_points: kp.interpolation = 'LINEAR'
        if not any(m_.type == 'CYCLES' for m_ in c.modifiers): c.modifiers.new('CYCLES')
    return bool(fc)

def expr_temblor(vatios, bucle, semilla=1, temblor=0.16):
    r = random.Random(semilla * 7 + 3); a = (0.50 * temblor, 0.32 * temblor, 0.18 * temblor)
    return "%.4f*(1+%.4f*sin(6.28319*(2*frame/%d+%.3f))+%.4f*sin(6.28319*(5*frame/%d+%.3f))+%.4f*sin(6.28319*(11*frame/%d+%.3f)))" % (vatios, a[0], bucle, r.random(), a[1], bucle, r.random(), a[2], bucle, r.random())

def luz_en_bucle(luz_ob, bucle=48, semilla=1, temblor=0.16, vatios=None):
    ld = luz_ob.data; w = ld.energy if vatios is None else vatios
    if ld.animation_data: ld.animation_data_clear()
    d = ld.driver_add("energy").driver; d.type = 'SCRIPTED'; d.expression = expr_temblor(w, bucle, semilla, temblor); return luz_ob

def luz_viva(col, nombre, pos, vatios, bucle=48, semilla=1, radio=0.12, color=COLOR_LUZ, sombra=True, temblor=0.16):
    ld = bpy.data.lights.new(nombre, 'POINT'); ld.color = color; ld.shadow_soft_size = radio; ld.use_shadow = sombra; ld.energy = vatios
    lo = bpy.data.objects.new(nombre, ld); col.objects.link(lo); lo.location = pos; lo.visible_camera = False; lo.visible_glossy = False; _marca(lo)
    d = ld.driver_add("energy").driver; d.type = 'SCRIPTED'; d.expression = expr_temblor(vatios, bucle, semilla, temblor); return lo

def atenua_emisor(ob, factor, tinte=None):

    for ranura in ob.material_slots:
        m = ranura.material
        if not m or not m.node_tree: continue
        nt = m.node_tree
        for k, n in enumerate([n_ for n_ in nt.nodes if n_.type == 'EMISSION']):
            zf = n.inputs[1]
            if zf.is_linked:
                ml = nt.nodes.get("atenua_fx_%d" % k)
                if ml is None: ml = nt.nodes.new("ShaderNodeMath"); ml.operation = 'MULTIPLY'; ml.name = "atenua_fx_%d" % k; nt.links.new(zf.links[0].from_socket, ml.inputs[0]); nt.links.new(ml.outputs[0], zf)
                ml.inputs[1].default_value = factor
            else:
                if "fuerza_fx0_%d" % k not in m: m["fuerza_fx0_%d" % k] = zf.default_value
                zf.default_value = m["fuerza_fx0_%d" % k] * factor
            if tinte is not None:
                mx = nt.nodes.get("tinte_fx_%d" % k)
                if mx is None:
                    mx = nt.nodes.new("ShaderNodeMix"); mx.name = "tinte_fx_%d" % k; mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
                    if n.inputs[0].is_linked: nt.links.new(n.inputs[0].links[0].from_socket, mx.inputs[6])
                    else: mx.inputs[6].default_value = n.inputs[0].default_value
                    nt.links.new(mx.outputs[2], n.inputs[0])
                mx.inputs[7].default_value = (*tinte[:3], 1.0)
    return ob

RAMPA_LLAMA = ((0.00, (0.30, 0.012, 0.0)), (0.22, (0.80, 0.06, 0.004)), (0.48, (1.0, 0.24, 0.015)), (0.74, (1.0, 0.47, 0.05)), (1.00, (1.0, 0.74, 0.20)))

def _mat_llama(nombre, ancho, fondo, alto, intensidad, bucle, semilla, fps, modo, vel, lenguas, nucleo, capas, reflejo, opacidad):
    g = _G(nombre); out = g.N("ShaderNodeOutputMaterial"); tc = g.N("ShaderNodeTexCoord"); P = tc.outputs["Object"]; fase = g.fase(bucle)
    x, y, z = g.sep(P); h = g.m('DIVIDE', z, alto, clamp=True); sube = vel * bucle / float(fps); a2, f2 = ancho / 2.0, fondo / 2.0
    bal = _flujo(g, P, fase, 1.7 / ancho, 1.0, 0.5, sube * 0.55, semilla, evol=0.5, vector=True); amp = g.m('MULTIPLY', g.m('POWER', h, 1.2), ancho * 0.20)
    Pb = g.v('ADD', P, g.v('MULTIPLY', bal, g.xyz(amp, amp, 0.0)))
    n = _flujo(g, Pb, fase, 5.0 * lenguas / ancho, 2.0, 0.5, sube, semilla + 5, evol=0.6, estira=0.55)
    hl = _flujo(g, g.v('MULTIPLY', Pb, (1.0, 0.35, 0.12)), fase, 2.7 * lenguas / ancho, 0.0, 0.5, sube * 0.45 * 0.12, semilla + 9, evol=0.9)
    cresta = g.m('SUBTRACT', 1.0, g.m('MULTIPLY', g.m('ABSOLUTE', g.m('SUBTRACT', hl, 0.5)), 4.6), clamp=True)
    _bx, _by, bz = g.sep(bal); tope = g.m('MINIMUM', g.m('MULTIPLY_ADD', bz, 0.40, 0.74), 0.88)
    hloc = g.m('ADD', 0.30, g.m('MULTIPLY', cresta, g.m('SUBTRACT', g.m('MAXIMUM', tope, 0.62), 0.30)))
    xb, yb, _z = g.sep(Pb)
    r2 = g.m('ADD', g.m('POWER', g.m('DIVIDE', xb, a2), 2.0), g.m('POWER', g.m('DIVIDE', yb, f2), 2.0)); wd = g.m('MULTIPLY_ADD', h, -0.50, 1.0)
    masa = g.m('SUBTRACT', 1.0, g.m('DIVIDE', r2, g.m('MULTIPLY', wd, wd)), clamp=True)
    hh = g.m('DIVIDE', h, hloc); cuerpo = g.m('MULTIPLY', g.m('SQRT', masa), g.m('SUBTRACT', 1.0, g.m('POWER', hh, 2.0)))
    e = g.m('ADD', cuerpo, g.m('MULTIPLY_ADD', g.m('MULTIPLY', g.m('SUBTRACT', n, 0.5), g.m('MULTIPLY_ADD', hh, 0.65, 0.35)), 1.9, -0.15))
    e = g.m('MULTIPLY', e, g.rango(masa, 0.0, 0.12, 0.0, 1.0)); i = g.rango(e, 0.0, 0.28, 0.0, 1.0)
    i = g.m('MULTIPLY', i, g.m('MULTIPLY', g.rango(h, 0.84, 1.0, 1.0, 0.0), g.m('MULTIPLY', g.rango(g.m('ABSOLUTE', g.m('DIVIDE', x, a2)), 0.82, 1.0, 1.0, 0.0), g.rango(g.m('ABSOLUTE', g.m('DIVIDE', y, f2)), 0.82, 1.0, 1.0, 0.0))))
    t = g.m('MULTIPLY', g.m('MULTIPLY', g.rango(e, 0.0, 0.66, 0.0, 1.0), g.m('MULTIPLY_ADD', h, -0.20, 1.0)), nucleo, clamp=True)
    color = g.rampa(t, RAMPA_LLAMA); puerta = g.solo_camara(reflejo); em = g.N("ShaderNodeEmission"); g.L(color, em.inputs[0])
    if modo == "volumen":
        g.L(g.m('MULTIPLY', g.m('MULTIPLY', i, puerta), intensidad * 1.8 / fondo), em.inputs[1]); g.L(em.outputs[0], out.inputs["Volume"])
    else:
        g.L(g.m('MULTIPLY', puerta, intensidad * 1.12), em.inputs[1]); tr = g.N("ShaderNodeBsdfTransparent"); mx = g.N("ShaderNodeMixShader")
        geo = g.N("ShaderNodeNewGeometry"); dn = g.N("ShaderNodeVectorMath"); dn.operation = 'DOT_PRODUCT'; g.L(geo.outputs["Normal"], dn.inputs[0]); g.L(geo.outputs["Incoming"], dn.inputs[1])
        cara = g.rango(g.m('ABSOLUTE', dn.outputs["Value"]), 0.10, 0.45, 0.0, 1.0)
        g.L(g.m('MULTIPLY', g.m('MULTIPLY', i, cara), opacidad, clamp=True), mx.inputs[0]); g.L(tr.outputs[0], mx.inputs[1]); g.L(em.outputs[0], mx.inputs[2]); g.L(mx.outputs[0], out.inputs["Surface"])
    try: g.mat.cycles.emission_sampling = 'NONE'
    except Exception: pass
    g.mat["sin_bruma"] = 1; return g.mat

def llama_real(col, pos, ancho, alto, intensidad=1.0, bucle=48, semilla=1, nombre="fx_fuego_real", fondo=None, capas=4, modo="capas", rz=0.0,
               vel=0.9, lenguas=1.0, nucleo=1.0, luz=6.0, luz_sombra=True, cruz=False, reflejo=0.0, opacidad=0.5, fps=30):

    fondo = fondo or ancho * 0.55; a2, f2 = ancho / 2.0, fondo / 2.0
    mat = _mat_llama(nombre + "_mat", ancho, fondo, alto, intensidad, bucle, semilla, fps, modo, vel, lenguas, nucleo, capas, reflejo, opacidad)
    bm = bmesh.new()
    def cara(ps): bm.faces.new([bm.verts.new(p) for p in ps])
    if modo == "volumen":
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, alto / 2.0)) @ Matrix.Diagonal((ancho, fondo, alto, 1.0)))
    else:
        for j in range(capas):
            yj = f2 * 0.80 * ((2.0 * j / (capas - 1) - 1.0) if capas > 1 else 0.0); cara(((-a2, yj, 0), (a2, yj, 0), (a2, yj, alto), (-a2, yj, alto)))
        if cruz:
            for j in range(capas):
                xj = a2 * 0.80 * ((2.0 * j / (capas - 1) - 1.0) if capas > 1 else 0.0); cara(((xj, -f2, 0), (xj, f2, 0), (xj, f2, alto), (xj, -f2, alto)))
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(nombre, me); col.objects.link(ob); ob.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(rz, 4, 'Z'); _marca(ob)
    ob["bucle"] = bucle; ob.visible_diffuse = False; ob.visible_transmission = False; ob.visible_volume_scatter = False
    lo = None
    if luz:
        lo = luz_viva(col, nombre + "_luz", Vector(pos) + Vector((0, 0, alto * 0.42)), luz * intensidad, bucle, semilla, radio=min(a2, f2) * 0.7, sombra=luz_sombra)
    return {"llama": ob, "luz": lo}

RAMPA_BRASA = ((0.00, (0.0, 0.0, 0.0)), (0.25, (0.42, 0.02, 0.0)), (0.55, (1.0, 0.20, 0.015)), (0.82, (1.0, 0.44, 0.06)), (1.00, (1.0, 0.70, 0.24)))

def mat_brasa_viva(nombre="fx_brasa_viva", intensidad=1.0, bucle=48, semilla=1, grano=22.0, reflejo=0.0):
    g = _G(nombre); out = g.N("ShaderNodeOutputMaterial"); tc = g.N("ShaderNodeTexCoord"); geo = g.N("ShaderNodeNewGeometry"); P = tc.outputs["Object"]; fase = g.fase(bucle)
    calor = g.rango(_flujo(g, P, fase, 5.5, 1.5, 0.5, 0.0, semilla, evol=1.1), 0.28, 0.72, 0.0, 1.0)
    chisp = g.rango(_flujo(g, P, fase, 16.0, 0.0, 0.5, 0.0, semilla + 4, evol=2.6), 0.30, 0.70, 0.80, 1.12)
    vo = g.N("ShaderNodeTexVoronoi"); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value = grano; g.L(P, vo.inputs["Vector"])
    grieta = g.m('SUBTRACT', 1.0, g.m('DIVIDE', vo.outputs["Distance"], g.m('MULTIPLY_ADD', calor, 0.045, 0.012)), clamp=True)
    _nx, _ny, nz = g.sep(geo.outputs["Normal"]); arriba = g.rango(nz, 0.15, 0.85, 0.0, 1.0)
    panza = g.m('MULTIPLY', g.rango(calor, 0.66, 1.0, 0.0, 0.62), g.m('MULTIPLY_ADD', arriba, -0.55, 1.0))
    temp = g.m('MULTIPLY', g.m('MAXIMUM', g.m('MULTIPLY', grieta, g.m('MULTIPLY_ADD', calor, 0.60, 0.45)), panza), chisp, clamp=True)
    em = g.N("ShaderNodeEmission"); g.L(g.rampa(temp, RAMPA_BRASA), em.inputs[0]); g.L(g.m('MULTIPLY', g.solo_camara(reflejo), 1.15 * intensidad), em.inputs[1])
    bs = g.N("ShaderNodeBsdfPrincipled"); cen = g.N("ShaderNodeMix"); cen.data_type = 'RGBA'; cen.inputs[6].default_value = (0.022, 0.018, 0.016, 1); cen.inputs[7].default_value = (0.30, 0.28, 0.26, 1)
    g.L(g.m('MULTIPLY', arriba, g.rango(g.ruido(P, 3.3, 30.0, 2.0, 0.6).outputs[0], 0.40, 0.65, 0.0, 0.75)), cen.inputs[0]); g.L(cen.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.9
    ad = g.N("ShaderNodeAddShader"); g.L(bs.outputs[0], ad.inputs[0]); g.L(em.outputs[0], ad.inputs[1]); g.L(ad.outputs[0], out.inputs["Surface"])
    try: g.mat.cycles.emission_sampling = 'NONE'
    except Exception: pass
    g.mat["sin_bruma"] = 1; return g.mat

def brasas_vivas(ob=None, intensidad=1.0, bucle=48, semilla=1, col=None, pos=None, radio=0.20, n=26, tam=0.045, alto=0.05, rz=0.0, nombre="fx_brasas_vivas"):

    mat = mat_brasa_viva(nombre + "_mat", intensidad, bucle, semilla)
    if ob is None:
        rnd = random.Random(semilla); rx, ry = (radio if isinstance(radio, (tuple, list)) else (radio, radio)); bm = bmesh.new()
        for k in range(n):
            r = math.sqrt(rnd.random()); a = rnd.uniform(0, math.tau); t_ = tam * rnd.uniform(0.7, 1.25)
            M = Matrix.Translation(Vector(pos) + Matrix.Rotation(rz, 3, 'Z') @ Vector((rx * r * math.cos(a), ry * r * math.sin(a), t_ * 0.35 + alto * (1 - r * r) + rnd.uniform(0, 0.012)))) @ Matrix.Rotation(rnd.uniform(0, 3), 4, Vector((rnd.random(), rnd.random(), 1)).normalized()) @ Matrix.Diagonal((rnd.uniform(0.8, 1.4), rnd.uniform(0.7, 1.1), rnd.uniform(0.55, 0.9), 1))
            vs = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=t_, matrix=M)["verts"]
            for v_ in vs: v_.co += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * t_ * 0.16
        me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(nombre, me); col.objects.link(ob); _marca(ob)
    ob.data.materials.clear(); ob.data.materials.append(mat); ob["bucle"] = bucle; return ob

def _mat_chispa(nombre, intensidad):
    g = _G(nombre); out = g.N("ShaderNodeOutputMaterial"); oi = g.N("ShaderNodeObjectInfo"); em = g.N("ShaderNodeEmission"); g.L(oi.outputs["Color"], em.inputs[0])
    g.L(g.m('MULTIPLY', g.m('MULTIPLY', oi.outputs["Alpha"], g.solo_camara(0.0)), 2.6 * intensidad), em.inputs[1]); g.L(em.outputs[0], out.inputs["Surface"])
    try: g.mat.cycles.emission_sampling = 'NONE'
    except Exception: pass
    g.mat["sin_bruma"] = 1; return g.mat

def _v0_para_cima(cima, k, gr):
    a, b = 0.0, 30.0
    for _ in range(40):
        v = (a + b) / 2.0
        if v / k - gr / (k * k) * math.log(1.0 + k * v / gr) < cima: a = v
        else: b = v
    return (a + b) / 2.0

def chispas_reales(col, origen, n=8, intensidad=1.0, bucle=48, semilla=1, nombre="fx_chispa_real", radio=0.14, altura=0.65, grosor=0.012,
                   luz=3.0, desde=1, fps=30, hasta=None):

    rnd = random.Random(semilla); mat = _mat_chispa(nombre + "_mat", intensidad); dt = 1.0 / fps; K, GR, SUB = 2.4, 5.5, 6; obs = []; brillo = [0.0] * bucle; rx, ry = (radio if isinstance(radio, (tuple, list)) else (radio, radio))
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=5, radius1=0.5, radius2=0.0, depth=0.5, matrix=Matrix.Translation((0, 0, 0.25)))
    bmesh.ops.create_cone(bm, cap_ends=False, segments=5, radius1=0.0, radius2=0.5, depth=0.5, matrix=Matrix.Translation((0, 0, -0.25))); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    fin = bucle if hasta is None else max(bucle, hasta - desde + 1)
    for i in range(n):
        nace = int((i + rnd.random()) * bucle / n) % bucle; vida = max(6, min(bucle - 3, int(rnd.uniform(0.50, 1.0) * fps)))
        cima = altura * rnd.uniform(0.40, 1.0); p = Vector(origen) + Vector((rnd.uniform(-1, 1) * rx, rnd.uniform(-1, 1) * ry, 0.0))
        v = Vector((rnd.uniform(-0.40, 0.40) * cima / 0.65, rnd.uniform(-0.40, 0.40) * cima / 0.65, _v0_para_cima(cima, K, GR))); f1, f2, a1 = rnd.uniform(0, 6.3), rnd.uniform(0, 6.3), rnd.uniform(0.6, 1.5)
        est = []
        for j in range(vida + 1):
            est.append((p.copy(), v.copy()))
            for s_ in range(SUB):
                tt = (j + s_ / SUB) * dt; acc = Vector((a1 * math.sin(9.0 * tt + f1), a1 * math.cos(7.0 * tt + f2), -GR)) - K * v; v += acc * dt / SUB; p += v * dt / SUB
        ob = bpy.data.objects.new("%s_%02d" % (nombre, i), me); col.objects.link(ob); _marca(ob); ob["bucle"] = bucle; ob.rotation_mode = 'XYZ'; obs.append(ob)
        tg = grosor * rnd.uniform(0.75, 1.25)
        def pose(f):
            edad = (f - nace) % bucle
            if edad > vida: ob.scale = (0.0, 0.0, 0.0); ob.color = (0.0, 0.0, 0.0, 0.0); return 0.0
            u = edad / float(vida); pp, vv = est[edad]; vel = vv.length; kf = max(0.0, 1.0 - u ** 3)
            ob.location = pp; ob.rotation_euler = vv.to_track_quat('Z', 'Y').to_euler() if vel > 1e-4 else (0, 0, 0)
            ob.scale = (tg * kf, tg * kf, max(tg * 4.0, min(0.06, vel * dt * 0.60)) * (0.35 + 0.65 * kf))
            c = (1.0, 0.66 - 0.50 * min(1.0, u * 1.25), 0.20 - 0.19 * min(1.0, u * 1.6)); b = (1.0 - u ** 2.2) * (0.85 + 0.15 * math.sin(edad * 2.4 + i)); ob.color = (*c, b); return b
        for f in range(fin + 1):
            b = pose(f % bucle)
            for canal in ("location", "rotation_euler", "scale", "color"): ob.keyframe_insert(canal, frame=desde + f)
            if f < bucle: brillo[f] += b
        if not _ciclar(ob) and hasta is None:
            for f in range(bucle + 1, max(bpy.context.scene.frame_end - desde + 1, bucle) + 1):
                pose(f % bucle)
                for canal in ("location", "rotation_euler", "scale", "color"): ob.keyframe_insert(canal, frame=desde + f)
    lo = None
    if luz:
        ld = bpy.data.lights.new(nombre + "_luz", 'POINT'); ld.color = (1.0, 0.55, 0.20); ld.shadow_soft_size = max(rx, 0.08); ld.use_shadow = False
        lo = bpy.data.objects.new(nombre + "_luz", ld); col.objects.link(lo); lo.location = Vector(origen) + Vector((0, 0, altura * 0.35)); lo.visible_camera = False; lo.visible_glossy = False; _marca(lo)
        for f in range(fin + 1):
            ld.energy = luz * intensidad * brillo[f % bucle] / max(1.0, n * 0.35); ld.keyframe_insert("energy", frame=desde + f)
        if not _ciclar(ld) and hasta is None:
            for f in range(bucle + 1, max(bpy.context.scene.frame_end - desde + 1, bucle) + 1):
                ld.energy = luz * intensidad * brillo[f % bucle] / max(1.0, n * 0.35); ld.keyframe_insert("energy", frame=desde + f)
    return {"chispas": obs, "luz": lo}
