import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, noise

ORIGEN = "codigo:fx_hierro"
GR = 9.81
COLOR_FUEGO = (1.0, 0.50, 0.16)
DMAX = 60.0

def _marca(ob, sombra=False):
    ob["clase"] = "fx"; ob["origen"] = ORIGEN; ob.visible_shadow = sombra; return ob

class _lineal:
    def __enter__(self):
        self.ed = bpy.context.preferences.edit; self.ant = self.ed.keyframe_new_interpolation_type; self.ed.keyframe_new_interpolation_type = 'LINEAR'
    def __exit__(self, *a):
        self.ed.keyframe_new_interpolation_type = self.ant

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
    except Exception: fc = list(getattr(act, "fcurves", []))
    return fc

def _ciclar(idb):
    for c in _fcurvas(idb):
        if not any(m.type == 'CYCLES' for m in c.modifiers): c.modifiers.new('CYCLES')

def _k(ob, f, **kw):
    for k, v in kw.items():
        setattr(ob, k, v); ob.keyframe_insert(k, frame=f)

_CACHE_POS = {}
def seguir(ob, desfase=(0, 0, 0)):
    d = Vector(desfase)
    def fn(f):
        k = (ob.name, int(f), tuple(d))
        if k not in _CACHE_POS:
            sc = bpy.context.scene; sc.frame_set(int(f)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
            _CACHE_POS[k] = (ob.evaluated_get(dg).matrix_world @ d).copy()
        return _CACHE_POS[k].copy()
    return fn

def _fn_pos(x):
    if callable(x): return lambda f: Vector(x(f))
    if isinstance(x, bpy.types.Object): return seguir(x)
    v = Vector(x); return lambda f: v.copy()

def _cono(D, apertura, rnd):
    return (D + Vector((rnd.gauss(0, apertura), rnd.gauss(0, apertura), rnd.gauss(0, apertura)))).normalized()

def _ob(col, nombre, me, sombra=False):
    ob = bpy.data.objects.new(nombre, me); col.objects.link(ob); return _marca(ob, sombra)

def _malla(nombre, hacer, liso=True):
    me = bpy.data.meshes.get(nombre)
    if me: return me
    bm = bmesh.new(); hacer(bm); me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = liso
    return me

def _malla_bola(sub=2):
    return _malla("fx_h_bola%d" % sub, lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0))

def _malla_con(nombre, base, mat):
    me = bpy.data.meshes.get(nombre)
    if not me: me = base.copy(); me.name = nombre; me.materials.append(mat)
    return me

def _destello(col, nombre, pos, f0, vatios, dur=4, color=COLOR_FUEGO, radio=0.10):
    ld = bpy.data.lights.new(nombre, 'POINT'); ld.color = color; ld.shadow_soft_size = radio; ld.energy = 0.0
    lo = bpy.data.objects.new(nombre, ld); col.objects.link(lo); lo.location = pos; lo.visible_camera = False; lo.visible_glossy = False; _marca(lo)
    with _lineal():
        for f, e in ((f0 - 1, 0.0), (f0, 1.0), (f0 + 1, 0.70), (f0 + max(2, dur - 1), 0.18), (f0 + dur, 0.0)):
            ld.energy = vatios * e; ld.keyframe_insert("energy", frame=f)
    return lo

class _G:
    def __init__(self, nombre=None, mat=None):
        self.mat = mat or bpy.data.materials.new(nombre); self.mat.use_nodes = True; self.nt = self.mat.node_tree
        if mat is None: self.nt.nodes.clear()
        self.mat["sin_bruma"] = 1
    def N(self, tipo, **kw):
        n = self.nt.nodes.new(tipo)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def L(self, a, b): self.nt.links.new(a, b)
    def pon(self, entrada, v):
        if isinstance(v, bpy.types.NodeSocket): self.L(v, entrada)
        else: entrada.default_value = v
    def m(self, op, a, b=None, c=None, clamp=False):
        n = self.N("ShaderNodeMath", operation=op); n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is not None: self.pon(n.inputs[i], v)
        return n.outputs[0]
    def rango(self, v, a, b, c=0.0, d=1.0, suave=True):
        n = self.N("ShaderNodeMapRange"); n.interpolation_type = 'SMOOTHSTEP' if suave else 'LINEAR'; n.clamp = True
        self.pon(n.inputs[0], v)
        for i, x in zip((1, 2, 3, 4), (a, b, c, d)): self.pon(n.inputs[i], x)
        return n.outputs[0]
    def rampa(self, v, puntos):
        n = self.N("ShaderNodeValToRGB"); e = n.color_ramp.elements
        while len(e) < len(puntos): e.new(0.5)
        for el, (p, c) in zip(e, puntos): el.position = p; el.color = (*c, 1.0)
        self.pon(n.inputs[0], v); return n.outputs[0]
    def tiempo(self, div=30.0, nombre="fx_t"):
        n = self.N("ShaderNodeValue"); n.name = nombre
        d = self.nt.driver_add('nodes["%s"].outputs[0].default_value' % n.name).driver; d.type = 'SCRIPTED'; d.expression = "frame/%.4f" % div
        return n.outputs[0]
    def ruido(self, vec, escala, detalle=2.0, rug=0.5, w=None):
        n = self.N("ShaderNodeTexNoise"); n.noise_dimensions = '4D' if w is not None else '3D'
        self.pon(n.inputs["Vector"], vec); n.inputs["Scale"].default_value = escala; n.inputs["Detail"].default_value = detalle; n.inputs["Roughness"].default_value = rug
        if w is not None: self.pon(n.inputs["W"], w)
        return n.outputs[0]
    def mezcla(self, fac, a, b):
        n = self.N("ShaderNodeMixShader"); self.pon(n.inputs[0], fac); self.L(a, n.inputs[1]); self.L(b, n.inputs[2]); return n.outputs[0]
    def suma(self, a, b):
        n = self.N("ShaderNodeAddShader"); self.L(a, n.inputs[0]); self.L(b, n.inputs[1]); return n.outputs[0]
    def emision(self, color, fuerza):
        n = self.N("ShaderNodeEmission"); self.pon(n.inputs[0], color if isinstance(color, bpy.types.NodeSocket) else (*color, 1.0)); self.pon(n.inputs[1], fuerza); return n.outputs[0]
    def transparente(self, color=(1, 1, 1)):
        n = self.N("ShaderNodeBsdfTransparent"); n.inputs[0].default_value = (*color, 1.0); return n.outputs[0]
    def salida(self, sup=None, vol=None):
        o = self.N("ShaderNodeOutputMaterial")
        if sup is not None: self.L(sup, o.inputs["Surface"])
        if vol is not None: self.L(vol, o.inputs["Volume"])
        return o
    def sin_muestreo(self):
        try: self.mat.cycles.emission_sampling = 'NONE'
        except Exception: pass

def _solo_camara(ob, reflejo=True):
    ob.visible_diffuse = False; ob.visible_transmission = False; ob.visible_volume_scatter = False; ob.visible_shadow = False; ob.visible_glossy = reflejo

def ajustes_render(sc=None, paso=4.0, pasos_max=64):

    cy = (sc or bpy.context.scene).cycles
    for k, v in (("volume_biased", True), ("volume_step_rate", paso), ("volume_max_steps", pasos_max), ("volume_bounces", 0)):
        if hasattr(cy, k): setattr(cy, k, v)

def _fr():
    import fire
    return fire

def llama_horno(col, pos, ancho=0.34, alto=0.36, **kw):
    return _fr().llama_real(col, pos, ancho, alto, **kw)

def brasas(ob=None, **kw):
    return _fr().brasas_vivas(ob, **kw)

def chispas_sueltas(col, origen, **kw):
    return _fr().chispas_reales(col, origen, **kw)

def soplo(llama, f0, dur=6, sube=0.30, luz=18.0, col=None):
    ob = llama["llama"] if isinstance(llama, dict) else llama; s = ob.scale.copy()
    with _lineal():
        for f, k in ((f0 - 1, 0.0), (f0 + 1, 1.0), (f0 + max(2, dur // 2), 0.75), (f0 + dur, 0.0)):
            ob.scale = (s.x * (1 + 0.25 * sube * k), s.y, s.z * (1 + sube * k)); ob.keyframe_insert("scale", frame=f)
    ob.scale = s
    c = col or ob.users_collection[0]
    return _destello(c, ob.name + "_soplo_%d" % f0, ob.matrix_world.translation + Vector((0, 0, ob.dimensions.z * 0.5)), f0 + 1, luz, dur, radio=0.12) if luz else None

_RAMPA_CHISPA = ((0.0, (0.90, 0.10, 0.0)), (0.30, (1.0, 0.22, 0.01)), (0.60, (1.0, 0.48, 0.05)), (1.0, (1.0, 0.80, 0.30)))

def _color_calor(h, rampa=_RAMPA_CHISPA):
    h = max(0.0, min(1.0, h))
    for (p0, c0), (p1, c1) in zip(rampa, rampa[1:]):
        if h <= p1:
            t = (h - p0) / (p1 - p0); return tuple(c0[i] + (c1[i] - c0[i]) * t for i in range(3))
    return rampa[-1][1]

def _mat_chispa(intensidad):
    nombre = "fx_h_chispa_%03d" % int(intensidad * 100); m = bpy.data.materials.get(nombre)
    if m: return m
    g = _G(nombre); oi = g.N("ShaderNodeObjectInfo")
    g.salida(g.emision(oi.outputs["Color"], g.m('MULTIPLY', g.m('MULTIPLY_ADD', oi.outputs["Alpha"], 0.75, 0.55), intensidad))); g.sin_muestreo(); return g.mat

def _malla_chispa():
    def hacer(bm):
        a = [bm.verts.new(p) for p in ((1, 0, -0.22), (0, 1, -0.22), (-1, 0, -0.22), (0, -1, -0.22))]; c = bm.verts.new((0, 0, 0.0)); t = bm.verts.new((0, 0, -1.0))
        for i in range(4): bm.faces.new((a[i], a[(i + 1) % 4], c)); bm.faces.new((a[(i + 1) % 4], a[i], t))
    return _malla("fx_h_chispa_base", hacer, liso=False)

def chispas(col, origen, f0, n=30, direccion=(0, 0, 1), apertura=0.75, velocidad=(1.2, 4.2), vida=(5, 14), rafaga=1, largas=0.22,
            suelo_z=0.0, rebote=0.38, roce=1.4, tam=0.006, estela=1.0, intensidad=1.0, luz=30.0, luz_dur=4, semilla=1, nombre="fx_chispas", fps=30):

    rnd = random.Random(semilla); fo = _fn_pos(origen); D = Vector(direccion).normalized(); mat = _mat_chispa(intensidad)
    me = _malla_con("fx_h_chispa_%03d" % int(intensidad * 100), _malla_chispa(), mat); obs = []; f_fin = f0; dt = 1.0 / fps; sub = 4; h_ = dt / sub
    with _lineal():
        for i in range(n):
            nac = f0 + (rnd.randrange(rafaga) if rafaga > 1 else 0); p = fo(nac) + Vector((rnd.gauss(0, 0.012), rnd.gauss(0, 0.012), abs(rnd.gauss(0, 0.012))))
            v = _cono(D, apertura, rnd) * rnd.uniform(*velocidad); vid = rnd.randint(*vida)
            if rnd.random() < largas: vid = int(vid * rnd.uniform(1.8, 2.4))
            gro = tam * rnd.uniform(0.7, 1.25); ob = _ob(col, "%s_%02d" % (nombre, i), me)
            ob.rotation_mode = 'QUATERNION'; _solo_camara(ob); ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=nac - 1); calor = 1.0; qa = None
            for k in range(vid + 1):
                u = k / float(vid); h = calor * (1.0 - u ** 1.6); sp = v.length; largo = max(gro * 2.5, min(0.20, sp * estela / 24.0)); fino = gro * (0.30 + 0.70 * max(0.0, h))
                q = v.to_track_quat('Z', 'Y') if sp > 1e-4 else (qa or Vector((0, 0, 1)).to_track_quat('Z', 'Y'))
                if qa is not None and q.dot(qa) < 0: q.negate()
                qa = q.copy()
                _k(ob, nac + k, location=p.copy(), rotation_quaternion=q, scale=(fino, fino, largo), color=(*_color_calor(h), max(0.0, h)))
                for _s in range(sub):
                    v += (Vector((0, 0, -GR)) - v * roce) * h_; p += v * h_
                    if suelo_z is not None and p.z < suelo_z + gro and v.z < 0:
                        p.z = suelo_z + gro; v.z = -v.z * rebote * rnd.uniform(0.55, 1.0); v.x *= 0.72; v.y *= 0.72; calor *= 0.70
            ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=nac + vid + 1); f_fin = max(f_fin, nac + vid); obs.append(ob)
    lo = _destello(col, nombre + "_luz", fo(f0) + D * 0.10 + Vector((0, 0, 0.05)), f0, luz * intensidad, luz_dur) if luz else None
    return {"chispas": obs, "luz": lo, "f_fin": f_fin}

_RAMPA_HIERRO = ((0.0, (0.0, 0.0, 0.0)), (0.30, (0.22, 0.0, 0.0)), (0.48, (0.80, 0.05, 0.0)), (0.68, (1.0, 0.23, 0.012)), (0.86, (1.0, 0.47, 0.045)), (1.0, (1.0, 0.76, 0.20)))

def _inyecta_calor(mat, ax, lo, hi, punta, zona, intensidad):
    g = _G(mat=mat); nt = g.nt; out = None
    for n in nt.nodes:
        if n.type == 'OUTPUT_MATERIAL' and (out is None or n.is_active_output): out = n
    if out is None: out = g.N("ShaderNodeOutputMaterial")
    if out.inputs["Surface"].links: base = out.inputs["Surface"].links[0].from_socket
    else:
        b = g.N("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (0.16, 0.14, 0.135, 1); b.inputs["Roughness"].default_value = 0.45; base = b.outputs[0]
    at = g.N("ShaderNodeAttribute"); at.attribute_type = 'OBJECT'; at.attribute_name = "calor"; tc = g.N("ShaderNodeTexCoord"); sx = g.N("ShaderNodeSeparateXYZ"); g.L(tc.outputs["Object"], sx.inputs[0])
    u = g.rango(sx.outputs[ax], lo, hi, 0.0 if punta > 0 else 1.0, 1.0 if punta > 0 else 0.0, suave=False)
    p = g.rango(u, 1.0 - zona, 1.0, 0.0, 1.0)
    casc = g.rango(g.ruido(tc.outputs["Object"], 30.0, 3.0), 0.30, 0.70, 0.92, 1.05)
    T = g.m('MULTIPLY', g.m('MULTIPLY', at.outputs["Fac"], g.m('MULTIPLY_ADD', p, 0.78, 0.22)), casc, clamp=True)
    em = g.emision(g.rampa(T, _RAMPA_HIERRO), g.m('MULTIPLY', g.m('POWER', g.rango(T, 0.26, 1.0, 0.0, 1.0, suave=False), 1.3), 1.25 * intensidad))
    g.L(g.mezcla(g.rango(T, 0.26, 0.42), base, em), out.inputs["Surface"]); return mat

def _mat_halo(nombre, color, fuerza, exp=2.6, attr="calor", pot=2.0):
    m = bpy.data.materials.get(nombre)
    if m: return m
    g = _G(nombre); lw = g.N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5; at = g.N("ShaderNodeAttribute"); at.attribute_type = 'OBJECT'; at.attribute_name = attr
    f = g.m('MULTIPLY', g.m('MULTIPLY', g.m('POWER', g.m('SUBTRACT', 1.0, lw.outputs["Facing"], clamp=True), exp), g.m('POWER', at.outputs["Fac"], pot)), fuerza)
    g.salida(g.suma(g.transparente(), g.emision(color, f))); g.sin_muestreo(); return g.mat

def _copia_prop(hijo, padre, prop):
    hijo[prop] = float(padre.get(prop, 0.0)); d = hijo.driver_add('["%s"]' % prop).driver; d.type = 'AVERAGE'
    v = d.variables.new(); v.name = "c"; v.type = 'SINGLE_PROP'; v.targets[0].id = padre; v.targets[0].data_path = '["%s"]' % prop

def _luz_prop(col, nombre, padre, pos_local, vatios, prop, color=(1.0, 0.42, 0.10), radio=0.05, pot=2.2, tiembla=0.0, sin_sombra_de=None):
    ld = bpy.data.lights.new(nombre, 'POINT'); ld.color = color; ld.shadow_soft_size = radio; ld.energy = vatios
    lo = bpy.data.objects.new(nombre, ld); col.objects.link(lo); lo.parent = padre; lo.location = pos_local; lo.visible_camera = False; lo.visible_glossy = False; _marca(lo)
    d = ld.driver_add("energy").driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = "c"; v.type = 'SINGLE_PROP'; v.targets[0].id = padre; v.targets[0].data_path = '["%s"]' % prop
    t = ("*(1+%.3f*sin(frame*1.31)+%.3f*sin(frame*0.47+1.0))" % (tiembla * 0.6, tiembla * 0.4)) if tiembla else ""
    d.expression = "%.4f*pow(max(c,0),%.2f)%s" % (vatios, pot, t)
    if sin_sombra_de is not None:
        try:
            bc = bpy.data.collections.new(nombre + "_sin_sombra"); bc.objects.link(sin_sombra_de); lo.light_linking.blocker_collection = bc
            bc.collection_objects[0].light_linking.link_state = 'EXCLUDE'; lo["sombra"] = "enlace"
        except Exception as e:
            ld.use_shadow = False; lo["sombra"] = "sin sombra (%s)" % type(e).__name__
    return lo

def hierro_al_rojo(ob, calor=1.0, eje='X', punta=1, zona=0.60, intensidad=1.0, halo=0.24, halo_radio=0.060, luz=14.0, col=None):

    ob["calor"] = float(calor); ax = 'XYZ'.index(eje); caja = [Vector(c) for c in ob.bound_box]; cs = [c[ax] for c in caja]; lo_, hi_ = min(cs), max(cs); L = hi_ - lo_
    cen = sum(caja, Vector()) / 8.0; col = col or ob.users_collection[0]
    if not ob.material_slots: ob.data.materials.append(bpy.data.materials.new("hierro_base"))
    for i, sl in enumerate(ob.material_slots):
        m = sl.material.copy() if sl.material else bpy.data.materials.new("hierro_base"); m.name = "fx_hierro_rojo_%s_%d" % (ob.name, i); sl.material = _inyecta_calor(m, ax, lo_, hi_, punta, zona, intensidad)
    def loc(u):
        q = cen.copy(); q[ax] = (lo_ + u * L) if punta > 0 else (hi_ - u * L); return q
    r = {"halo": None, "luz": None}
    if halo:
        me = _malla_con("fx_h_halo_hierro_%03d" % int(halo * 100), _malla_bola(3), _mat_halo("fx_h_halo_hierro_%03d" % int(halo * 100), (1.0, 0.36, 0.06), halo))
        h = _ob(col, ob.name + "_halo", me); h.parent = ob; h.location = loc(1.0 - zona * 0.40); esc = [halo_radio] * 3; esc[ax] = zona * L * 0.40 + halo_radio * 0.5
        s = ob.matrix_world.to_scale(); h.scale = [esc[i] / max(1e-6, abs(s[i])) for i in range(3)]; _solo_camara(h, reflejo=False); _copia_prop(h, ob, "calor"); r["halo"] = h
    if luz:
        r["luz"] = _luz_prop(col, ob.name + "_luz_calor", ob, loc(1.0 - zona * 0.30), luz * intensidad, "calor", sin_sombra_de=ob)
    return r

def enfriar(ob, f0, f1, de=1.0, a=0.0, curva=1.0):
    with _lineal():
        n = max(2, min(12, (f1 - f0) // 4 + 1))
        for i in range(n + 1):
            t = i / float(n); ob["calor"] = de + (a - de) * (1 - (1 - t) ** curva); ob.keyframe_insert('["calor"]', frame=round(f0 + (f1 - f0) * t))
    return ob

def _mat_bocanada(modo, color, luz_propia, evol=1.0):
    nombre = "fx_h_boc_%s_%02x%02x%02x_%02d" % (modo[:3], int(color[0] * 255), int(color[1] * 255), int(color[2] * 255), int(luz_propia * 20)); m = bpy.data.materials.get(nombre)
    if m: return m
    g = _G(nombre); tc = g.N("ShaderNodeTexCoord"); oi = g.N("ShaderNodeObjectInfo"); P = tc.outputs["Object"]; t = g.tiempo(30.0 / evol)
    des = g.N("ShaderNodeVectorMath", operation='SCALE'); g.L(oi.outputs["Random"], des.inputs[0]); des.inputs[3].default_value = 37.0
    vm = g.N("ShaderNodeVectorMath", operation='ADD'); g.L(P, vm.inputs[0]); g.L(des.outputs[0], vm.inputs[1])
    ero = g.N("ShaderNodeSeparateColor"); g.L(oi.outputs["Color"], ero.inputs[0]); ero = ero.outputs[0]
    nz = g.rango(g.ruido(vm.outputs[0], 1.45, 3.5, 0.60, w=g.m('MULTIPLY_ADD', oi.outputs["Random"], 9.0, t)), g.m('MULTIPLY_ADD', ero, 0.34, 0.34), g.m('MULTIPLY_ADD', ero, 0.22, 0.68))
    if modo == "volumen":
        ln = g.N("ShaderNodeVectorMath", operation='LENGTH'); g.L(P, ln.inputs[0]); cae = g.m('POWER', g.rango(ln.outputs["Value"], 0.0, 0.97, 1.0, 0.0), 1.7)
        dens = g.m('MULTIPLY', g.m('MULTIPLY', g.m('MULTIPLY', cae, g.m('MULTIPLY_ADD', nz, 2.10, 0.03)), oi.outputs["Alpha"]), DMAX)
        pv = g.N("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (*color, 1); pv.inputs["Anisotropy"].default_value = 0.25; g.L(dens, pv.inputs["Density"])
        pv.inputs["Emission Color"].default_value = (*color, 1); g.L(g.m('MULTIPLY', dens, luz_propia), pv.inputs["Emission Strength"]); g.salida(vol=pv.outputs[0])
    else:
        lw = g.N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.30
        a = g.m('MULTIPLY', g.m('MULTIPLY', g.m('POWER', g.m('SUBTRACT', 1.0, lw.outputs["Facing"], clamp=True), 2.0), g.m('MULTIPLY_ADD', nz, 0.65, 0.35)), oi.outputs["Alpha"], clamp=True)
        df = g.N("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (*color, 1); g.salida(g.mezcla(a, g.transparente(), g.suma(df.outputs[0], g.emision(color, luz_propia * 1.6))))
    g.sin_muestreo(); return g.mat

def bocanadas(col, origen, f0, n=10, emision=6, vida=(40, 70), direccion=(0, 0, 1), apertura=0.6, velocidad=(0.5, 1.5), sube=0.5, freno=3.0,
              viento=(0, 0, 0), r0=0.04, r1=(0.16, 0.28), opacidad=0.70, color=(1.0, 1.0, 1.0), modo="volumen", luz_propia=0.25, turbulencia=0.04,
              bucle=None, radial=False, aplastado=1.0, sombra=True, paso=2, semilla=1, nombre="fx_bocanada", fps=30):

    rnd = random.Random(semilla); fo = _fn_pos(origen); D = Vector(direccion).normalized(); W = Vector(viento); mat = _mat_bocanada(modo, color, luz_propia)
    me = _malla_con("fx_h_m_" + mat.name[7:], _malla_bola(2 if modo == "volumen" else 3), mat)
    tau = -math.log(max(1e-3, 1.0 - min(0.97, opacidad))); obs = []; dt = 1.0 / fps
    with _lineal():
        for i in range(n):
            if bucle: nac = f0 + int(round(i * bucle / float(n))); vid = min(bucle, int(rnd.uniform(*vida)))
            else: nac = (f0 + int(i * emision / float(n) + rnd.random() * 0.99)) if emision > 1 else f0; vid = int(rnd.uniform(*vida))
            p = fo(f0 if bucle else nac) + Vector((rnd.gauss(0, r0 * 0.4), rnd.gauss(0, r0 * 0.4), 0.0))
            if radial: a_ = 6.2832 * (i + rnd.random() * 0.6) / n; d = Vector((math.cos(a_), math.sin(a_), rnd.uniform(0.02, 0.18))).normalized()
            else: d = _cono(D, apertura, rnd)
            v = d * rnd.uniform(*velocidad); rf = rnd.uniform(*r1) if isinstance(r1, (tuple, list)) else r1; fase = Vector((rnd.uniform(0, 50), rnd.uniform(0, 50), rnd.uniform(0, 50))); giro = rnd.uniform(0, 6.28); vg = rnd.uniform(-0.6, 0.6)
            tray = []
            for k in range(vid + 1):
                u = k / float(vid); r = r0 + (rf - r0) * (1.0 - (1.0 - u) ** 2.2); env = min(1.0, u / 0.10) * (1.0 - u) ** 2.0
                alfa = min(1.0, tau * env / (2.0 * r * 0.45) / DMAX) if modo == "volumen" else opacidad * env
                tray.append((p + noise.noise_vector(p * 1.6 + fase) * turbulencia * min(1.0, u * 3.0), (r, r, r * aplastado), alfa, giro + vg * k * dt, u ** 1.5))
                v += (-(v - W) * freno + Vector((0, 0, sube * freno))) * dt; p = p + v * dt
            ob = _ob(col, "%s_%02d" % (nombre, i), me, sombra=sombra and modo == "volumen")
            def pose(f, k, ob=ob, tray=tray):
                q, s, a, g_, er = tray[k]; ob.location = q; ob.scale = s; ob.color = (er, 1, 1, a); ob.rotation_euler = (0, 0, g_)
                for dp in ("location", "scale", "color", "rotation_euler"): ob.keyframe_insert(dp, frame=f)
            def oculta(f, ob=ob, tray=tray):
                ob.location = tray[0][0]; ob.scale = (0, 0, 0); ob.color = (1, 1, 1, 0)
                for dp in ("location", "scale", "color"): ob.keyframe_insert(dp, frame=f)
            if bucle:
                for f in range(f0, f0 + bucle + 1):
                    k = (f - nac) % bucle
                    if k <= vid: pose(f, k)
                    else: oculta(f)
                _ciclar(ob)
            else:
                oculta(nac - 1)
                for k in sorted(set(list(range(0, vid + 1, paso)) + [vid])): pose(nac + k, k)
                oculta(nac + vid + 1)
            obs.append(ob)
    return obs

def vapor(col, punto, f0, fuerza=1.0, n=None, vida=(45, 85), viento=(-0.25, 0.0, 0.0), opacidad=0.60, modo="volumen", semilla=4, nombre="fx_vapor", jirones=True, cam=None, **kw):

    a = dict(n=n or max(6, int(20 * fuerza ** 0.6)), emision=9, vida=vida, direccion=(0, 0, 1), apertura=0.50, velocidad=(0.7 * fuerza, 2.2 * fuerza), sube=0.42 + 0.20 * fuerza, freno=4.2,
             viento=viento, r0=0.045 * fuerza, r1=(0.17 * fuerza, 0.29 * fuerza), opacidad=opacidad, color=(0.97, 0.97, 1.0), modo=modo, luz_propia=0.18, turbulencia=0.06 * fuerza, aplastado=1.25, semilla=semilla, nombre=nombre)
    a.update(kw); obs = bocanadas(col, punto, f0, **a); q = fuerza ** 0.7
    if jirones: obs += cinta_vapor(col, punto, (0, 0, 1), f0, dur=16, vida=36, velocidad=2.1 * q, freno=4.2, sube=0.45 + 0.20 * fuerza, viento=viento, r0=0.03 * q, r1=0.20 * q, ondea=0.13 * q, hebras=6, abre=0.26, opacidad=0.42, luz_propia=0.20, cam=cam, semilla=semilla + 40, nombre=nombre + "_jiron")
    return obs

def _mat_cinta(luz_propia=0.30, color=(0.90, 0.90, 0.93)):
    nombre = "fx_h_cinta_%02d_%02x%02x%02x" % (int(luz_propia * 20), *(int(c * 255) for c in color)); m = bpy.data.materials.get(nombre)
    if m: return m
    g = _G(nombre); at = {}
    for k in ("edad", "nace", "ancho", "hebra", "dens"): n = g.N("ShaderNodeAttribute"); n.attribute_type = 'GEOMETRY'; n.attribute_name = k; at[k] = n.outputs["Fac"]
    cb = g.N("ShaderNodeCombineXYZ"); g.L(g.m('MULTIPLY', at["nace"], 0.16), cb.inputs[0]); g.L(g.m('MULTIPLY', at["ancho"], 0.75), cb.inputs[1]); g.L(at["hebra"], cb.inputs[2])
    nz = g.ruido(cb.outputs[0], 1.6, 3.5, 0.58, w=g.m('MULTIPLY', at["edad"], 0.9)); ab = g.m('ABSOLUTE', at["ancho"])
    perfil = g.rango(g.m('ADD', ab, g.m('MULTIPLY', g.m('SUBTRACT', nz, 0.5), 0.9)), -0.15, 0.85, 1.0, 0.0); borde = g.rango(ab, 0.70, 1.0, 1.0, 0.0)
    jir = g.rango(nz, g.m('MULTIPLY_ADD', at["edad"], 0.26, 0.30), g.m('MULTIPLY_ADD', at["edad"], 0.12, 0.66))
    a = g.m('MULTIPLY', g.m('MULTIPLY', perfil, borde), g.m('MULTIPLY', jir, at["dens"]), clamp=True)
    df = g.N("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (*color, 1); tl = g.N("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (*color, 1)
    g.salida(g.mezcla(a, g.transparente(), g.suma(g.mezcla(0.5, df.outputs[0], tl.outputs[0]), g.emision(color, luz_propia)))); g.sin_muestreo(); return g.mat

def cinta_vapor(col, origen, direccion, f0, dur=40, vida=34, velocidad=0.3, freno=3.0, sube=0.42, viento=(0, 0, 0), r0=0.012, r1=0.07, ondea=0.05, hebras=4, abre=0.0, opacidad=0.8,
                luz_propia=0.30, cam=None, semilla=5, nombre="fx_cinta", fps=30):

    fo = _fn_pos(origen); cam = cam or bpy.context.scene.camera; fcam = seguir(cam) if cam else None; D = Vector(direccion).normalized(); W = Vector(viento) + Vector((0, 0, sube)); rnd = random.Random(semilla); mat = _mat_cinta(luz_propia); obs = []
    cy = bpy.context.scene.cycles; cy.transparent_max_bounces = max(48, cy.transparent_max_bounces)
    O = {e: fo(e) for e in range(f0, f0 + dur + 1)}; hb = [dict(d=_cono(D, abre, rnd) if abre else D, z=rnd.uniform(0, 40), k=rnd.uniform(0.75, 1.2), w=rnd.uniform(0.7, 1.15), q=rnd.uniform(0.55, 1.0)) for _h in range(hebras)]; AN = 7
    for f in range(f0, f0 + dur + vida):
        vs = []; fs = []; dat = {k: [] for k in ("edad", "nace", "ancho", "hebra", "dens")}; C = fcam(f) if fcam else Vector((0, -10, 1))
        for h in hb:
            es = [e / 2.0 for e in range(2 * max(f0, f - vida), 2 * min(f, f0 + dur) + 1)]
            if len(es) < 2: continue
            P = []
            for e in es:
                t = (f - e) / fps; u = (f - e) / vida; e_ = int(e); o = O[e_].lerp(O[min(f0 + dur, e_ + 1)], e - e_); sal = (1 - math.exp(-freno * t)) / freno
                p = o + h["d"] * velocidad * h["k"] * sal + W * (t - sal); on = noise.noise_vector(Vector((e * 0.085, h["z"], u * 0.8))); fi = noise.noise_vector(Vector((e * 0.26, h["z"] + 9.0, u * 1.4)))
                P.append((p + (on + fi * 0.35) * ondea * (0.10 * min(1.0, u * 8) + u ** 1.25) * 2.2, u, e))
            ant = None; base = len(vs)
            for i, (p, u, e) in enumerate(P):
                tg = P[min(len(P) - 1, i + 2)][0] - P[max(0, i - 2)][0]; la = tg.cross(C - p); la = la.normalized() if la.length > 1e-7 else (ant or Vector((1, 0, 0)))
                if ant is not None: la = -la if la.dot(ant) < 0 else la; la = (la + ant * 1.5).normalized()
                ant = la; r = (r0 + (r1 - r0) * (1 - (1 - u) ** 1.7)) * h["w"]; vent = min(1.0, (e - f0 + 0.6) / 3.0) * min(1.0, (f0 + dur - e + 0.6) / 5.0); den = opacidad * h["q"] * min(1.0, u * vida / 1.5 + 0.35) * (1 - u) ** 1.3 * vent
                for j in range(AN):
                    x = j / (AN - 1.0) * 2 - 1; vs.append(p + la * r * x)
                    for k, v in zip(dat, (u, e, x, h["z"], den)): dat[k].append(v)
            for i in range(len(P) - 1):
                for j in range(AN - 1): b = base + i * AN + j; fs.append((b, b + 1, b + AN + 1, b + AN))
        if not fs: continue
        me = bpy.data.meshes.new("%s_f%03d" % (nombre, f)); me.from_pydata(vs, [], fs); me.shade_smooth(); me.materials.append(mat)
        for k, v in dat.items(): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set("value", v)
        ob = _hornea(col, nombre, f, me); ob.visible_diffuse = False; obs.append(ob)
    return obs

def hilo_vapor(col, origen, f0, dur=40, grosor=0.05, opacidad=0.62, viento=(-0.10, 0.0, 0.0), semilla=5, nombre="fx_hilo_vapor", **kw):
    kw.pop("modo", None); a = dict(direccion=(0, 0, 1), vida=40, velocidad=0.30, freno=3.0, sube=0.42, r0=grosor * 0.16, r1=grosor * 1.05, ondea=grosor * 2.6, hebras=5, opacidad=opacidad, viento=viento)
    a.update(kw); return cinta_vapor(col, origen, f0=f0, dur=dur, semilla=semilla, nombre=nombre, **a)

def chorros_vapor(col, pos, direccion, f0, dur=40, alcance=0.30, opacidad=0.62, semilla=6, nombre="fx_chorro_vapor", **kw):
    kw.pop("modo", None); a = dict(vida=20, velocidad=alcance * 8.5, freno=8.0, sube=0.30, r0=0.016, r1=alcance * 0.30, ondea=alcance * 0.26, hebras=7, abre=0.13, opacidad=opacidad)
    a.update(kw); return cinta_vapor(col, pos, direccion, f0, dur=dur, semilla=semilla, nombre=nombre, **a)

def humo_fino(col, pos, bucle=96, alto=1.1, grosor=0.09, opacidad=0.30, viento=(-0.06, 0.0, 0.0), color=(0.46, 0.43, 0.40), modo="volumen", f0=1, semilla=7, nombre="fx_humo_fino", **kw):
    vid = int(bucle * 0.92); sube = alto / (vid / 30.0)
    a = dict(n=max(8, bucle // 7), vida=(vid, vid), direccion=(0, 0, 1), apertura=0.15, velocidad=(0.05, 0.15), sube=sube, freno=2.5, viento=viento, r0=grosor * 0.35, r1=(grosor * 1.0, grosor * 1.7),
             opacidad=opacidad, color=color, modo=modo, luz_propia=0.0, turbulencia=0.05, bucle=bucle, sombra=False, semilla=semilla, nombre=nombre)
    a.update(kw); return bocanadas(col, pos, f0, **a)

def polvo_suelo(col, punto, f0, radio=0.7, opacidad=0.80, color=(1.0, 0.84, 0.70), modo="volumen", semilla=8, nombre="fx_polvo", **kw):
    e = radio / 0.7; a = dict(n=22, emision=2, vida=(17, 23), radial=True, velocidad=(radio * 1.2, radio * 4.4), sube=0.55, freno=5.0, r0=0.08 * e, r1=(0.17 * e, 0.30 * e), opacidad=opacidad, color=color, modo=modo,
             luz_propia=0.16, turbulencia=0.06, aplastado=0.80, sombra=False, paso=1, semilla=semilla, nombre=nombre)
    a.update(kw); return bocanadas(col, Vector(_fn_pos(punto)(f0)) + Vector((0, 0, 0.06 * e)), f0, **a)

def _mat_gota(nombre="fx_h_gota"):
    m = bpy.data.materials.get(nombre)
    if m: return m
    g = _G(nombre); tc = g.N("ShaderNodeTexCoord"); bp = g.N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.22; bp.inputs["Distance"].default_value = 0.012
    g.L(g.ruido(tc.outputs["Object"], 15.0, 1.5, 0.5), bp.inputs["Height"])
    vi = g.N("ShaderNodeBsdfGlass"); vi.inputs["IOR"].default_value = 1.33; vi.inputs["Roughness"].default_value = 0.02; vi.inputs["Color"].default_value = (0.93, 0.98, 1.0, 1); g.L(bp.outputs[0], vi.inputs["Normal"])
    lw = g.N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5; g.L(bp.outputs[0], lw.inputs["Normal"])
    at = g.N("ShaderNodeAttribute"); at.attribute_type = 'GEOMETRY'; at.attribute_name = "espuma"
    canto = g.m('MULTIPLY', g.m('POWER', lw.outputs["Facing"], 3.0), 0.75); bl = g.m('ADD', canto, g.m('MULTIPLY_ADD', at.outputs["Fac"], 0.45, 0.05), clamp=True)
    df = g.N("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0.90, 0.96, 1.0, 1); cla = g.suma(df.outputs[0], g.emision((0.80, 0.91, 1.0), 0.42))
    lp = g.N("ShaderNodeLightPath"); g.salida(g.mezcla(lp.outputs["Is Shadow Ray"], g.mezcla(bl, vi.outputs[0], cla), g.transparente((0.80, 0.86, 0.92)))); g.sin_muestreo(); return g.mat

def _mat_charco():
    m = bpy.data.materials.get("fx_h_charco")
    if m: return m
    g = _G("fx_h_charco"); uv = g.N("ShaderNodeUVMap"); sx = g.N("ShaderNodeSeparateXYZ"); g.L(uv.outputs[0], sx.inputs[0]); tc = g.N("ShaderNodeTexCoord")
    at = g.N("ShaderNodeAttribute"); at.attribute_type = 'OBJECT'; at.attribute_name = "crece"
    nz = g.m('SUBTRACT', g.ruido(tc.outputs["Object"], 5.5, 3.0, 0.55), 0.5)
    dist = g.m('SUBTRACT', g.m('MULTIPLY_ADD', at.outputs["Fac"], 0.98, -0.02), g.m('MULTIPLY_ADD', nz, 0.55, sx.outputs[1]))
    vis = g.m('MULTIPLY', g.rango(dist, 0.0, 0.035), g.rango(sx.outputs[0], 0.80, 1.0, 1.0, 0.0))
    bp = g.N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.006
    g.L(g.m('ADD', g.rango(dist, 0.0, 0.10), g.m('MULTIPLY', g.ruido(tc.outputs["Object"], 9.0, 1.0), 0.10)), bp.inputs["Height"])
    gl = g.N("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02; gl.inputs["Color"].default_value = (0.96, 0.98, 1.0, 1); g.L(bp.outputs[0], gl.inputs["Normal"])
    lw = g.N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    tr = g.N("ShaderNodeBsdfTransparent"); mxc = g.N("ShaderNodeMix"); mxc.data_type = 'RGBA'; g.L(g.rango(dist, 0.0, 0.16), mxc.inputs[0])
    mxc.inputs[6].default_value = (0.62, 0.63, 0.68, 1); mxc.inputs[7].default_value = (0.34, 0.35, 0.41, 1); g.L(mxc.outputs[2], tr.inputs[0])
    agua = g.mezcla(g.rango(lw.outputs["Facing"], 0.45, 0.95, 0.28, 0.80, suave=False), tr.outputs[0], gl.outputs[0])
    lp = g.N("ShaderNodeLightPath"); g.salida(g.mezcla(g.m('MULTIPLY', vis, g.m('SUBTRACT', 1.0, lp.outputs["Is Shadow Ray"])), g.transparente(), agua)); return g.mat

def _mat_charco_claro():
    m = bpy.data.materials.get("fx_h_charco_claro")
    if m: return m
    g = _G("fx_h_charco_claro"); uv = g.N("ShaderNodeUVMap"); sx = g.N("ShaderNodeSeparateXYZ"); g.L(uv.outputs[0], sx.inputs[0]); tc = g.N("ShaderNodeTexCoord")
    at = g.N("ShaderNodeAttribute"); at.attribute_type = 'OBJECT'; at.attribute_name = "crece"
    nz = g.m('SUBTRACT', g.ruido(tc.outputs["Object"], 3.2, 2.0, 0.45), 0.5)
    dist = g.m('SUBTRACT', g.m('MULTIPLY_ADD', at.outputs["Fac"], 0.98, -0.02), g.m('MULTIPLY_ADD', nz, 0.42, sx.outputs[1]))
    vis = g.m('MULTIPLY', g.rango(dist, 0.0, 0.11), g.rango(sx.outputs[0], 0.72, 1.0, 1.0, 0.0))
    bp = g.N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.004; g.L(g.ruido(tc.outputs["Object"], 11.0, 2.0), bp.inputs["Height"])
    gl = g.N("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.17; gl.inputs["Color"].default_value = (0.96, 0.98, 1.0, 1); g.L(bp.outputs[0], gl.inputs["Normal"])
    roto = g.rango(g.ruido(tc.outputs["Object"], 4.5, 2.0), 0.38, 0.62, 0.10, 0.34)
    tr = g.N("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (0.50, 0.49, 0.55, 1)
    lp = g.N("ShaderNodeLightPath"); g.salida(g.mezcla(g.m('MULTIPLY', vis, g.m('SUBTRACT', 1.0, lp.outputs["Is Shadow Ray"])), g.transparente(), g.mezcla(roto, tr.outputs[0], gl.outputs[0]))); return g.mat

def _hornea(col, nombre, f, me, sombra=False):
    ob = _ob(col, "%s_f%03d" % (nombre, f), me, sombra=sombra)
    for ff, oc in ((f - 1, True), (f, False), (f + 1, True)):
        ob.hide_render = oc; ob.hide_viewport = oc; ob.keyframe_insert("hide_render", frame=ff); ob.keyframe_insert("hide_viewport", frame=ff)
    return ob

class _Fundidor:
    def __init__(self, voxel):
        self.sc = bpy.data.scenes.new("fx_h_tmp"); self.me = bpy.data.meshes.new("fx_h_tmp"); self.ob = bpy.data.objects.new("fx_h_tmp", self.me); self.sc.collection.objects.link(self.ob)
        g = self.g = bpy.data.node_groups.new("fx_h_tmp", "GeometryNodeTree"); g.interface.new_socket("G", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("G", in_out='OUTPUT', socket_type='NodeSocketGeometry')
        N, L = g.nodes.new, g.links.new; i = N("NodeGroupInput"); o = N("NodeGroupOutput"); mp = N("GeometryNodeMeshToPoints"); na = N("GeometryNodeInputNamedAttribute"); na.data_type = 'FLOAT'; na.inputs[0].default_value = "radio"
        sd = N("GeometryNodePointsToSDFGrid"); sd.inputs["Voxel Size"].default_value = voxel; mn = N("GeometryNodeSDFGridMean"); mn.inputs["Width"].default_value = 1; mn.inputs["Iterations"].default_value = 4; gm = N("GeometryNodeGridToMesh")
        L(i.outputs[0], mp.inputs[0]); L(mp.outputs[0], sd.inputs[0]); L(na.outputs[0], sd.inputs["Radius"]); L(sd.outputs[0], mn.inputs[0]); L(mn.outputs[0], gm.inputs[0]); L(gm.outputs[0], o.inputs[0])
        self.ob.modifiers.new("g", 'NODES').node_group = g
    def malla(self, P, R):
        me = self.me; me.clear_geometry(); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.astype(np.float32).ravel()); at = me.attributes.get("radio") or me.attributes.new("radio", 'FLOAT', 'POINT')
        at.data.foreach_set("value", R.astype(np.float32)); me.update(); self.ob.update_tag(); vl = self.sc.view_layers[0]; vl.update(); e = self.ob.evaluated_get(vl.depsgraph); m = e.to_mesh()
        co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", co); lv = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", lv); ls = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get("loop_total", ls); e.to_mesh_clear()
        return co.reshape(-1, 3), lv, ls
    def fin(self):
        bpy.data.objects.remove(self.ob); bpy.data.meshes.remove(self.me); bpy.data.node_groups.remove(self.g); bpy.data.scenes.remove(self.sc)

def _elipsoides(P, V, R):
    base = _malla_bola(2 if len(P) < 250 else 1); nb = len(base.vertices); b = np.empty(nb * 3, np.float32); base.vertices.foreach_get("co", b); b = b.reshape(-1, 3); li = np.empty(len(base.loops), np.int32); base.loops.foreach_get("vertex_index", li)
    sp = np.linalg.norm(V, axis=1); D = V / np.maximum(sp, 1e-6)[:, None]; D[sp < 1e-4] = (0, 0, 1); A = np.cross(D, np.where(np.abs(D[:, 2:3]) < 0.9, (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(D, A)
    est = 1.0 + np.minimum(2.6, sp * 0.45); fino = 1.0 / np.sqrt(est) ** 0.6; tal = np.where(b[:, 2] < 0, 1.0 + 0.55 * b[:, 2], 1.0)
    v = P[:, None, :] + (R * fino)[:, None, None] * ((b[:, 0] * tal)[None, :, None] * A[:, None, :] + (b[:, 1] * tal)[None, :, None] * B[:, None, :]) + (R * est)[:, None, None] * b[None, :, 2:3] * D[:, None, :]
    return v.reshape(-1, 3), (li[None, :] + (np.arange(len(P)) * nb)[:, None]).ravel(), np.full(len(P) * len(base.polygons), 3, np.int32)

def _suave(x): x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)

class _Nube:
    def __init__(self, O, t0, V, gr, Og, t0g, Vg, g0, g1, r0, r1, junta_l=0.40, junta_t=0.16, espuma=0.0, fps=30):
        self.__dict__.update(locals()); self.n = len(t0); self.muere = np.full(self.n, 1e9); self.g0 = np.broadcast_to(np.asarray(g0, float), self.n); self.g1 = np.broadcast_to(np.asarray(g1, float), self.n); self.r0 = np.broadcast_to(np.asarray(r0, float), self.n); self.r1 = np.broadcast_to(np.asarray(r1, float), self.n)
    def en(self, f):
        t = np.maximum(0.0, (f - self.t0) / self.fps); tg = np.maximum(0.0, (f - self.t0g[self.gr]) / self.fps); G = np.array((0, 0, -GR))
        p = self.O + self.V * t[:, None] + 0.5 * G * (t * t)[:, None]; v = self.V + G * t[:, None]; pg = self.Og[self.gr] + self.Vg[self.gr] * tg[:, None] + 0.5 * G * (tg * tg)[:, None]; vg = self.Vg[self.gr] + G * tg[:, None]
        d = vg / np.maximum(1e-6, np.linalg.norm(vg, axis=1))[:, None]; k = _suave((t * self.fps - self.g0) / (self.g1 - self.g0)); of = p - pg; ol = (of * d).sum(1)[:, None] * d; ot = of - ol
        q = pg + ol * (1 - k * (1 - self.junta_l))[:, None] + ot * (1 - k * (1 - self.junta_t))[:, None]
        return q, v + (vg - v) * k[:, None], self.r0 + (self.r1 - self.r0) * k, (f >= self.t0) & (f < self.muere)

def _nube_corona(c, f0, radio, alto, dedos, n, arrastre, rnd, r=0.0075, espuma=0.08):
    R = np.random.default_rng(rnd.randrange(1 << 30)); ang = (np.arange(dedos) + R.uniform(-0.32, 0.32, dedos)) * 2 * np.pi / dedos; fza = R.uniform(0.55, 1.15, dedos); vz = math.sqrt(2 * GR * alto); vr = radio * 5.0
    u = R.random(n) ** 0.8; d = R.integers(0, dedos, n); th = ang[d] + R.normal(0, 1, n) * (2 * np.pi / dedos) * np.where(u < 0.5, 0.42, 0.42 * (1.05 - u) + 0.03)
    def vel(th, u, k): return np.stack((np.cos(th) * vr * (0.45 + 0.55 * u) * k + arrastre[0], np.sin(th) * vr * (0.45 + 0.55 * u) * k + arrastre[1], vz * (0.18 + 0.82 * u) * k), 1)
    def sale(th): return np.array(c)[None, :] + radio * 0.55 * np.stack((np.cos(th), np.sin(th), 0 * th), 1)
    NC = 7; thg = np.repeat(ang, NC) + R.normal(0, 0.10, NC * dedos); ug = np.sort(R.random((dedos, NC)) ** 0.8, axis=1).ravel(); kg = np.repeat(fza, NC); gr = d * NC + np.argmin(np.abs(u[:, None] - ug.reshape(dedos, NC)[d]), axis=1)
    return _Nube(sale(th), f0 + R.uniform(0, 1.2, n) - 0.6, vel(th, u, fza[d]), gr, sale(thg), np.full(len(thg), float(f0)), vel(thg, ug, kg), 1.5, 7.5, r * 1.05, r, junta_l=0.26, junta_t=0.06, espuma=espuma)

def _vuela_sueltas(lista, suelo_z, rnd, F, fps=30, rebote=0.30):
    imp = []; dt = 1.0 / fps
    for nac, p, v, r in lista:
        p = Vector(p); v = Vector(v); f = int(math.ceil(nac)); bot = 0; vivo = 0
        while vivo < 70:
            F.setdefault(f, []).append((tuple(p), tuple(v), r)); pn = p + v * dt + Vector((0, 0, -0.5 * GR * dt * dt)); vn = v + Vector((0, 0, -GR * dt)); f += 1; vivo += 1
            if suelo_z is not None and pn.z <= suelo_z + r * 0.6 and vn.z < 0:
                t = max(0.0, min(1.0, (p.z - suelo_z) / max(1e-6, p.z - pn.z))); q = p.lerp(pn, t); q.z = suelo_z + r * 0.6; imp.append((f, q.copy(), vn.copy())) if not bot else None
                if bot or abs(vn.z) < 0.9:
                    for k in range(3): F.setdefault(f + k, []).append((tuple(q), (0, 0, 0.0), r * (0.7 - 0.22 * k)))
                    break
                bot = 1; r *= 0.72; pn = q; vn = Vector((vn.x * 0.45 + rnd.gauss(0, 0.12), vn.y * 0.45 + rnd.gauss(0, 0.12), -vn.z * rebote * rnd.uniform(0.7, 1.3)))
            p, v = pn, vn
    return imp

def _malla_agua(nubes, F, f, fund, r_min):
    PV = []; IV = []; TV = []; EV = []; base = 0
    def pon(v, i, t, e):
        nonlocal base
        if len(v): PV.append(v); IV.append(i + base); TV.append(t); EV.append(np.full(len(v), e, np.float32) if np.isscalar(e) else e); base += len(v)
    for esp in sorted({nb.espuma for nb in nubes}):
        PP = []; RR = []
        for nb in nubes:
            if nb.espuma != esp: continue
            p, _v, r, viv = nb.en(f)
            if viv.any(): PP.append(p[viv]); RR.append(np.maximum(r[viv], r_min))
        if PP: pon(*fund.malla(np.concatenate(PP), np.concatenate(RR)), esp)
    if F.get(f): a = np.array([(*p, *v, r) for p, v, r in F[f]]); pon(*_elipsoides(a[:, :3], a[:, 3:6], a[:, 6]), 0.15)
    if not base: return None
    P = np.concatenate(PV).astype(np.float32); I = np.concatenate(IV).astype(np.int32); T = np.concatenate(TV).astype(np.int32); me = bpy.data.meshes.new("fx_h_agua_f%03d" % f); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel())
    me.loops.add(len(I)); me.loops.foreach_set("vertex_index", I); me.polygons.add(len(T)); me.polygons.foreach_set("loop_start", np.concatenate(((0,), np.cumsum(T)[:-1])).astype(np.int32)); me.update(calc_edges=True)
    me.attributes.new("espuma", 'FLOAT', 'POINT').data.foreach_set("value", np.concatenate(EV)); me.shade_smooth(); me.materials.append(_mat_gota()); return me

def _hornea_agua(col, nombre, nubes, F, fa, fz, voxel):
    fund = _Fundidor(voxel); obs = []
    for f in range(fa, fz + 1):
        me = _malla_agua(nubes, F, f, fund, voxel * 1.6)
        if me: ob = _hornea(col, nombre, f, me, sombra=True); ob.visible_diffuse = False; obs.append(ob)
    fund.fin(); return obs

def salpicadura(col, punto, f0, n=14, direccion=(0, 0, 1), apertura=0.55, velocidad=(0.9, 2.4), tam=(0.005, 0.012), suelo_z=0.0, entrante=None, semilla=3, nombre="fx_salpica"):

    rnd = random.Random(semilla); F = {}; _vuela_sueltas(_gotas_de(Vector(_fn_pos(punto)(f0)), f0, n, direccion, apertura, velocidad, tam, entrante, rnd), suelo_z, rnd, F)
    return _hornea_agua(col, nombre, [], F, f0, max(F), 0.005)

def _gotas_de(P0, f0, n, direccion, apertura, velocidad, tam, entrante, rnd):
    D = Vector(direccion).normalized(); ve = Vector(entrante) * 0.25 if entrante is not None else Vector(); ve.z = 0.0; L = []
    for _i in range(n):
        v = _cono(D, apertura, rnd) * rnd.uniform(*velocidad) + ve; v.z = abs(v.z); L.append((f0 + rnd.randint(0, 1), P0 + Vector((rnd.gauss(0, 0.015), rnd.gauss(0, 0.015), 0.012)), v, tam[0] + (tam[1] - tam[0]) * rnd.random() ** 2))
    return L

def corona(col, punto, f_contacto, radio=0.16, alto=0.28, dedos=15, gotas=26, suelo_z=0.0, entrante=None, voxel=0.0048, semilla=3, nombre="fx_corona"):
    rnd = random.Random(semilla); c = Vector(_fn_pos(punto)(f_contacto)); ar = Vector(entrante) * 0.22 if entrante is not None else Vector(); nb = _nube_corona(c, f_contacto, radio, alto, dedos, 70 * dedos, ar, rnd); F = {}
    _choca(nb, f_contacto, f_contacto + 40, (), suelo_z); v = math.sqrt(2 * GR * alto); _vuela_sueltas(_gotas_de(c, f_contacto, gotas, (0, 0, 1), 0.5, (0.5 * v, 1.25 * v), (0.004, 0.010), entrante, rnd), suelo_z, rnd, F)
    return _hornea_agua(col, nombre, [nb], F, f_contacto, max(max(F), int(min(nb.muere.max(), f_contacto + 40))), voxel)

def _choca(nb, fa, fz, blancos, suelo_z, R=None, prof=0.5):
    enb = [dict() for _b in blancos]; sue = {}; sub = 4; hondo = np.ones(nb.n) if R is None else 1.0 - prof * R.random(nb.n); fuera = nb.gr * 0 == 1; ent = [None] * len(blancos)
    for i in range((fz - fa) * sub + 1):
        f = fa + i / sub; p, v, r, viv = nb.en(f)
        if i > sub * 3 and not viv.any() and f > nb.t0.max(): break
        for j, (c, rad) in enumerate(blancos):
            d = np.linalg.norm(p - np.array(c), axis=1); toca = viv & (d < rad)
            if toca.any() and ent[j] is None: ent[j] = f
            mu = viv & (d < rad * hondo)
            for k in np.nonzero(mu)[0]: enb[j].setdefault(int(nb.gr[k]), (f, p[k].copy(), v[k].copy()))
            nb.muere[mu] = f; viv = viv & ~mu
        if suelo_z is not None:
            mu = viv & (p[:, 2] < suelo_z + 0.003) & (v[:, 2] < 0)
            for k in np.nonzero(mu)[0]: sue.setdefault(int(nb.gr[k]), (f, p[k].copy(), v[k].copy()))
            nb.muere[mu] = f
    return enb, sue, ent

_RAYO = {"fallos": 0}
def _altura_suelo(suelo, x, y, z, alto):
    for ob in ((suelo,) if isinstance(suelo, bpy.types.Object) else (suelo or ())):
        mi = ob.matrix_world.inverted(); ok, pt, _n, _i = ob.ray_cast(mi @ Vector((x, y, z + 0.30)), (mi.to_3x3() @ Vector((0, 0, -1))).normalized(), distance=0.6)
        if ok: return (ob.matrix_world @ pt).z + alto
    if suelo is not None: _RAYO["fallos"] += 1
    return z + alto

def charco(col, puntos, f0, f1=None, z=0.0, suelo=None, alto=0.003, margen=0.09, celda=0.035, satelites=8, semilla=5, nombre="fx_charco", claro=False):

    if suelo is not None: bpy.context.view_layer.update()
    rnd = random.Random(semilla); pts = [Vector((p[0], p[1])) for p in puntos] or [Vector((0, 0))]; c = sum(pts, Vector((0, 0))) / len(pts); N = 44; rs = []
    for i in range(N):
        a = 6.2832 * i / N; d = Vector((math.cos(a), math.sin(a))); ds = sorted((q - c).length for q in pts if (q - c).length < 1e-6 or (q - c).normalized().dot(d) > 0.80)
        rs.append((ds[int(len(ds) * 0.8)] if ds else 0.0) + margen)
    med = sum(rs) / N; rs = [max(r, med * 0.55) for r in rs]
    for _p in range(3): rs = [(rs[i - 1] + 2 * rs[i] + rs[(i + 1) % N]) / 4.0 for i in range(N)]
    rs = [r * (1.0 + 0.34 * noise.noise(Vector((math.cos(6.2832 * i / N) * 1.7 + semilla, math.sin(6.2832 * i / N) * 1.7, 0.3)))) for i, r in enumerate(rs)]
    def rel(x, y):
        d = math.hypot(x, y); t = (math.atan2(y, x) % 6.2832) / 6.2832 * N; i = int(t) % N; k = t - int(t); return d / max(1e-6, rs[i] * (1 - k) + rs[(i + 1) % N] * k)
    R = max(rs); n = int(R / celda) + 1; bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); vs = {}
    def vert(i, j):
        if (i, j) not in vs:
            x, y = i * celda, j * celda; vs[(i, j)] = (bm.verts.new((x, y, _altura_suelo(suelo, c.x + x, c.y + y, z, alto) - z)), rel(x, y))
        return vs[(i, j)]
    for i in range(-n, n):
        for j in range(-n, n):
            if rel((i + 0.5) * celda, (j + 0.5) * celda) > 1.0: continue
            q = [vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)]; f = bm.faces.new([v for v, _r in q])
            for l, (_v, r_) in zip(f.loops, q): l[uv].uv = (max(0.0, min(1.0, (r_ - 0.62) / 0.38)), min(1.0, r_))
    def fuera_(q):
        d = q - c
        return d.length > 1e-6 and rel(d.x, d.y) > 1.08
    for q in [q for q in pts if fuera_(q)][:satelites]:
        r = rnd.uniform(0.022, 0.05); g0 = rnd.uniform(0, 6.28); zz = _altura_suelo(suelo, q.x, q.y, z, alto) - z; cen = bm.verts.new((q.x - c.x, q.y - c.y, zz))
        b_ = [bm.verts.new((q.x - c.x + r * rnd.uniform(0.8, 1.2) * math.cos(g0 + 6.2832 * k / 9), q.y - c.y + r * rnd.uniform(0.8, 1.2) * math.sin(g0 + 6.2832 * k / 9), zz)) for k in range(9)]
        for k in range(9):
            f = bm.faces.new((cen, b_[k], b_[(k + 1) % 9]))
            for l, u in zip(f.loops, (0.0, 1.0, 1.0)): l[uv].uv = (u, 0.5)
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); me.materials.append(_mat_charco_claro() if claro else _mat_charco())
    for p_ in me.polygons: p_.use_smooth = True
    ob = _ob(col, nombre, me); ob.location = (c.x, c.y, z); ob.visible_diffuse = False; f1 = f1 if f1 is not None else f0 + 10
    with _lineal():
        ob["crece"] = 0.0; ob.keyframe_insert('["crece"]', frame=f0 - 1)
        for t in (0.0, 0.25, 0.5, 0.75, 1.0): ob["crece"] = 0.10 + 0.90 * (1 - (1 - t) ** 1.8); ob.keyframe_insert('["crece"]', frame=round(f0 + (f1 - f0) * t))
    ob["radio"] = R; return ob

def agua_lanzada(col, origen, destino, f0=None, n=110, vuelo=17, abanico=0.30, inclina=0.55, caudal=5, tam=(0.003, 0.010), lamina=True, suelo_z=0.0, blanco=None,
                 escurre=0.55, rebota=26, salpica=0.8, con_charco=True, suelo=None, charco_alto=0.003, semilla=2, nombre="fx_agua", fps=30,
                 f_contacto=None, puntos=4600, grupos=175, grosor=0.0085, corona_alto=0.36, dedos=15, charco_dur=10, voxel=0.0048, charco_claro=False):

    blancos = [] if blanco is None else ([blanco] if not isinstance(blanco[0][0], (tuple, list, Vector)) else list(blanco)); blancos = [(tuple(c), float(r)) for c, r in blancos]
    fo = _fn_pos(origen); Dst = Vector(destino); T = vuelo / float(fps)
    def arma(f0):
        rnd = random.Random(semilla); R = np.random.default_rng(semilla); O = fo(f0); v0 = (Dst - O - Vector((0, 0, -0.5 * GR * T * T))) / T; mod = v0.length
        def vel(a, s):
            out = np.empty((len(a), 3))
            for k in range(len(a)):
                w = noise.noise_vector(Vector((a[k] * 1.9 + semilla, s[k] * 2.6, 3.7))); yaw = a[k] * abanico + 0.10 * w.x; cs, sn = math.cos(yaw), math.sin(yaw); kv = 1.10 - 0.34 * s[k] - 0.05 * a[k] ** 2 + 0.07 * w.y
                out[k] = ((v0.x * cs - v0.y * sn) * kv, (v0.x * sn + v0.y * cs) * kv, v0.z * kv + a[k] * inclina * abanico * mod + 0.30 * w.z)
            return out
        def boca(t):
            q = {int(x): np.array(fo(f0 + int(x))) for x in set(t.astype(int))}; return np.array([q[int(x)] for x in t])
        lado = np.array((-v0.y, v0.x, 0.0)); lado /= max(1e-6, np.linalg.norm(lado))
        a = np.clip(R.normal(0, 0.50, puntos), -1.05, 1.05); s = R.random(puntos) ** 1.15; ag = np.clip(R.normal(0, 0.55, grupos), -1.0, 1.0); sg = R.random(grupos) ** 1.1
        gr = np.argmin(((a[:, None] - ag[None]) * 1.25) ** 2 + (s[:, None] - sg[None]) ** 2 - R.uniform(0.0, 0.012, grupos)[None], axis=1); t0 = f0 + s * caudal; tg = f0 + sg * caudal
        ini = 0.45 + 0.30 * R.random(grupos)
        nubes = []
        if lamina: nubes.append(_Nube(boca(t0 - f0) + lado * a[:, None] * 0.09 + R.normal(0, 0.0025, (puntos, 3)), t0, vel(a, s), gr, boca(tg - f0) + lado * ag[:, None] * 0.09, tg, vel(ag, sg), (vuelo * (ini - 0.22 * np.abs(ag)))[gr], (vuelo * (ini + 0.55))[gr], grosor * 1.35, grosor, junta_l=0.48, junta_t=0.10, fps=fps))
        an = np.clip(R.normal(0, 0.62, n), -1.3, 1.3); sn_ = R.random(n); vn = vel(an, sn_) * R.uniform(0.93, 1.09, n)[:, None] + R.normal(0, 0.16, (n, 3)); nac = f0 + 1 + sn_ * caudal; Ob = boca(nac - f0)
        finas = [(nac[k], Ob[k] + lado * an[k] * 0.09, vn[k], tam[0] + (tam[1] - tam[0]) * rnd.random() ** 2.2) for k in range(n)]
        return rnd, v0, nubes, finas
    if f_contacto is not None:
        f0 = f_contacto - vuelo
        for _p in range(4):
            _r, _v, nb_, _f = arma(f0); _e, su_, en_ = _choca(nb_[0], f0, f0 + vuelo * 3 + 30, blancos, suelo_z); fc = min([e for e in en_ if e is not None] or [min(x[0] for x in su_.values())]); d = f_contacto - int(math.ceil(fc))
            if d == 0: break
            f0 += d
    rnd, v0, nubes, finas = arma(f0); fz = f0 + vuelo * 3 + 30; F = {}; suelo_l = []; enb = []; f_bl = [None] * len(blancos); Rn = np.random.default_rng(semilla + 5); extra = []
    if lamina:
        en_, su_, ent = _choca(nubes[0], f0, fz, blancos, suelo_z, Rn)
        for j, (dic, e) in enumerate(zip(en_, ent)):
            if e is None: continue
            f_bl[j] = int(math.ceil(e)); hits = list(dic.values()); enb += hits; vm = Vector(np.mean([h[2] for h in hits], axis=0)) if hits else v0; c = Vector(blancos[j][0]); rad = blancos[j][1]
            pc = Vector(np.mean([h[1] for h in hits], axis=0)) if hits else c; pc = c.lerp(pc, 0.6); fza = min(1.0, 0.45 + len(hits) / (0.55 * grupos)); ar = Vector((vm.x, vm.y, 0)) * 0.20
            nb = _nube_corona(pc, f_bl[j] + 1, min(0.20, rad * 0.62), corona_alto * fza, dedos, 70 * dedos, ar, rnd); _choca(nb, f_bl[j], fz, (), suelo_z); extra.append(nb); vs = math.sqrt(2 * GR * corona_alto)
            finas += _gotas_de(pc, f_bl[j] + 1, int(rebota * fza), (0, 0, 1), 0.55, (0.5 * vs, 1.25 * vs), (0.004, 0.010), vm, rnd)
            for f_, p_, v_ in hits:
                if rnd.random() < escurre:
                    d = Vector((p_[0] - c.x, p_[1] - c.y, 0.0)); d = d.normalized() if d.length > 1e-4 else Vector((1, 0, 0))
                    for _k in range(2): finas.append((f_ + rnd.uniform(1, 6), Vector(p_), Vector((v_[0] * 0.14 + d.x * 0.5 + rnd.gauss(0, 0.30), v_[1] * 0.14 + d.y * 0.5 + rnd.gauss(0, 0.30), rnd.uniform(-0.3, 0.7))), rnd.uniform(0.005, 0.012)))
        hs = sorted(su_.values(), key=lambda h: h[0]); suelo_l += hs
        if len(hs) > 0.45 * grupos:
            pc = Vector(np.mean([h[1] for h in hs], axis=0)); pc.z = suelo_z + 0.005; fm = hs[len(hs) // 4][0]; vm = Vector(np.mean([h[2] for h in hs], axis=0))
            nb = _nube_corona(pc, math.ceil(fm), 0.17, corona_alto * 0.8, dedos, 70 * dedos, Vector((vm.x, vm.y, 0)) * 0.22, rnd); _choca(nb, int(fm), fz, (), suelo_z); extra.append(nb)
        for f_, p_, v_ in hs:
            if rnd.random() < salpica: finas += _gotas_de(Vector(p_), int(math.ceil(f_)), rnd.randint(2, 5), (0, 0, 1), 0.55, (0.7, 2.0), (0.003, 0.008), v_, rnd)
    libres = []
    for nac, p, v, r in finas:
        p = Vector(p); v = Vector(v); m = None
        if nac < f0 + caudal + 2 and (p - fo(f0)).length < 0.4:
            for k in range(1, vuelo * 3):
                t = k / float(fps); q = p + v * t + Vector((0, 0, -0.5 * GR * t * t))
                if q.z < suelo_z: break
                if any((q - Vector(c)).length < rr for c, rr in blancos): m = k; break
        if m is None: libres.append((nac, p, v, r)); continue
        for k in range(m):
            t = k / float(fps); F.setdefault(int(math.ceil(nac)) + k, []).append((tuple(p + v * t + Vector((0, 0, -0.5 * GR * t * t))), tuple(v + Vector((0, 0, -GR * t))), r))
        enb.append((nac + m, np.array(q), np.array(v)))
    imp = _vuela_sueltas(libres, suelo_z, rnd, F, fps); suelo_l += [(f, np.array(p), np.array(v)) for f, p, v in imp if (p - Vector((*Dst.xy, 0))).length < 1.6]
    nubes += extra; ult = max([max(F, default=f0)] + [int(math.ceil(nb.muere[nb.muere < 1e8].max())) for nb in nubes if (nb.muere < 1e8).any()])
    obs = _hornea_agua(col, nombre, nubes, F, int(f0), min(ult, fz), voxel); ch = None; cen = None
    if suelo_l:
        suelo_l.sort(key=lambda h: h[0]); cen = Vector(np.mean([h[1] for h in suelo_l], axis=0)); fs = int(math.ceil(suelo_l[max(0, len(suelo_l) // 12)][0]))
        if con_charco: ch = charco(col, [(h[1][0], h[1][1]) for h in suelo_l], fs, fs + charco_dur, z=suelo_z, suelo=suelo, alto=charco_alto, semilla=semilla, nombre=nombre + "_charco", claro=charco_claro); obs.append(ch)
    return {"objs": obs, "lamina": None, "charco": ch, "f_salida": f0, "f_blancos": f_bl, "f_blanco": min((f for f in f_bl if f is not None), default=None), "f_suelo": int(math.ceil(suelo_l[0][0])) if suelo_l else None,
            "f_fin": ult, "suelo": [(int(math.ceil(f)), tuple(p)) for f, p, _v in suelo_l], "en_blanco": [(int(math.ceil(h[0])), tuple(h[1])) for h in enb], "centro": cen}

def goteo(col, origen, f0, dur=50, cada=(5, 11), tam=(0.005, 0.009), suelo_z=0.0, semilla=9, nombre="fx_goteo"):
    rnd = random.Random(semilla); fo = _fn_pos(origen); f = f0; L = []; F = {}
    while f < f0 + dur: L.append((f, fo(f) + Vector((rnd.gauss(0, 0.05), rnd.gauss(0, 0.02), 0)), Vector((0, 0, -0.2)), rnd.uniform(*tam))); f += rnd.randint(*cada)
    _vuela_sueltas(L, suelo_z, rnd, F); return _hornea_agua(col, nombre, [], F, f0, max(F), 0.005)

def chapuzon(col, punto, f0, radio=0.20, fuerza=1.0, caliente=True, suelo_z=None, modo="volumen", semilla=6, nombre="fx_chapuzon"):

    P0 = Vector(_fn_pos(punto)(f0)); sz = P0.z - 0.01 if suelo_z is None else suelo_z
    obs = corona(col, P0, f0, radio=radio * 0.8, alto=0.26 * fuerza, suelo_z=sz, semilla=semilla, nombre=nombre + "_gota")
    obs += salpicadura(col, P0, f0 + 2, n=7, apertura=0.10, velocidad=(2.2 * fuerza, 3.4 * fuerza), tam=(0.010, 0.020), suelo_z=sz, semilla=semilla + 1, nombre=nombre + "_columna")
    def aro(bm):
        n = 40; va = [bm.verts.new((math.cos(6.2832 * k / n), math.sin(6.2832 * k / n), 0)) for k in range(n)]; vb = [bm.verts.new((1.12 * math.cos(6.2832 * k / n), 1.12 * math.sin(6.2832 * k / n), 0)) for k in range(n)]
        vc = [bm.verts.new((1.06 * math.cos(6.2832 * k / n), 1.06 * math.sin(6.2832 * k / n), 0.05)) for k in range(n)]
        for k in range(n): j = (k + 1) % n; bm.faces.new((va[k], vc[k], vc[j], va[j])); bm.faces.new((vc[k], vb[k], vb[j], vc[j]))
    me = _malla_con("fx_h_onda", _malla("fx_h_onda_base", aro), _mat_gota())
    with _lineal():
        for i in range(2):
            ob = _ob(col, "%s_onda_%d" % (nombre, i), me); ob.location = P0 + Vector((0, 0, 0.003)); ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=f0 + i * 5 - 1)
            for k in range(0, 23, 2):
                u = k / 22.0; e = radio * (0.5 + 1.9 * u ** 0.7); ob.scale = (e, e, radio * 1.1 * (1 - u) ** 1.5); ob.keyframe_insert("scale", frame=f0 + i * 5 + k)
            ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=f0 + i * 5 + 24); obs.append(ob)
    if caliente: obs += vapor(col, P0 + Vector((0, 0, 0.03)), f0 + 1, fuerza=1.3 * fuerza, modo=modo, semilla=semilla + 2, nombre=nombre + "_vapor")
    return obs

def _mat_ascua(bucle):
    nombre = "fx_h_ascua_%d" % bucle; m = bpy.data.materials.get(nombre)
    if m: return m
    g = _G(nombre); tc = g.N("ShaderNodeTexCoord"); at = g.N("ShaderNodeAttribute"); at.attribute_type = 'OBJECT'; at.attribute_name = "ascua"; t = g.tiempo(float(bucle))
    fr = g.m('FRACT', t); fr2 = g.m('FRACT', g.m('ADD', t, 0.5)); peso = g.m('ABSOLUTE', g.m('MULTIPLY_ADD', fr, 2.0, -1.0))
    n1 = g.ruido(tc.outputs["Object"], 2.6, 3.0, 0.6, w=g.m('MULTIPLY', fr, 1.6)); n2 = g.ruido(tc.outputs["Object"], 2.6, 3.0, 0.6, w=g.m('MULTIPLY_ADD', fr2, 1.6, 7.3))
    nz = g.rango(g.m('ADD', g.m('MULTIPLY', n1, g.m('SUBTRACT', 1.0, peso)), g.m('MULTIPLY', n2, peso)), 0.30, 0.72)
    lw = g.N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35; T = g.m('MULTIPLY', g.m('MULTIPLY_ADD', nz, 0.50, 0.50), g.m('MULTIPLY_ADD', lw.outputs["Facing"], -0.25, 1.0), clamp=True)
    em = g.emision(g.rampa(T, ((0.0, (0.45, 0.02, 0.0)), (0.45, (0.95, 0.14, 0.008)), (0.72, (1.0, 0.36, 0.03)), (1.0, (1.0, 0.66, 0.14)))), g.m('MULTIPLY_ADD', T, 0.8, 0.5))
    g.salida(g.mezcla(g.rango(at.outputs["Fac"], 0.0, 1.0), g.transparente(), em)); g.sin_muestreo(); return g.mat

def mano_ascua(col, padre=None, pos=(0, 0, 0), radio=0.07, f0=1, sube=12, f_fin=None, baja=6, luz=9.0, halo=0.45, humo=True, humo_dur=90, bucle=48, semilla=11, nombre="fx_mano_ascua", modo="volumen"):

    def bola(nm, r, mat):
        ob = _ob(col, nm, _malla_con("fx_h_m_" + mat.name, _malla_bola(3), mat))
        if padre is not None: ob.parent = padre
        ob.location = pos; ob.scale = (r, r, r); return ob
    a = bola(nombre, radio * 1.03, _mat_ascua(bucle)); a.visible_diffuse = False; a["ascua"] = 0.0
    with _lineal():
        for f, v in ((f0, 0.0), (f0 + sube, 1.0)) + (((f_fin, 1.0), (f_fin + baja, 0.0)) if f_fin else ()): a["ascua"] = v; a.keyframe_insert('["ascua"]', frame=f)
    r = {"ascua": a, "halo": None, "luz": None, "humo": []}
    if halo:
        h = bola(nombre + "_halo", radio * 2.3, _mat_halo("fx_h_halo_ascua_%03d" % int(halo * 100), (1.0, 0.36, 0.06), halo, exp=2.2, attr="ascua", pot=1.5)); _solo_camara(h, reflejo=False); _copia_prop(h, a, "ascua"); r["halo"] = h
    if luz:
        lo = _luz_prop(col, nombre + "_luz", a, (0, 0, 0), luz, "ascua", radio=radio * 0.9, pot=1.5, tiembla=0.12); lo.data.use_shadow = False; r["luz"] = lo
    if humo:
        dur = min(humo_dur, (f_fin - f0) if f_fin else humo_dur)
        r["humo"] = bocanadas(col, seguir(a), f0 + sube // 2, n=max(6, dur // 3), emision=dur, vida=(24, 36), direccion=(0, 0, 1), apertura=0.2, velocidad=(0.1, 0.3), sube=0.45, freno=3.0, r0=radio * 0.30,
                              r1=(radio * 0.9, radio * 1.5), opacidad=0.85, color=(0.80, 0.78, 0.76), modo=modo, luz_propia=0.10, turbulencia=0.02, sombra=False, semilla=semilla, nombre=nombre + "_humo")
    return r
