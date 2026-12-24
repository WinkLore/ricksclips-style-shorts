import bpy, bmesh, math, random, colorsys, os
import numpy as np
from mathutils import Vector, Matrix, noise

def srgb(r, g, b): return tuple(((c / 255 + 0.055) / 1.055) ** 2.4 if c / 255 > 0.04045 else c / 255 / 12.92 for c in (r, g, b))
LUZ_P = Vector((-0.35, -0.45, 0.82)).normalized()
T = Matrix.Translation
def R(a, eje): return Matrix.Rotation(a, 4, eje)
def varia(c, rnd, dv=0.06, dh=0.012, ds=0.05):
    h, s, v = colorsys.rgb_to_hsv(*c); return colorsys.hsv_to_rgb((h + rnd.uniform(-dh, dh)) % 1.0, min(1.0, max(0.0, s * (1 + rnd.uniform(-ds, ds)))), max(0.0, v * (1 + rnd.uniform(-dv, dv))))

PAL = {
    "ladrillo": [srgb(186, 68, 48), srgb(206, 90, 58), srgb(158, 54, 44), srgb(222, 120, 84)], "mortero": srgb(118, 80, 72),
    "viga": srgb(104, 66, 46), "tabla": srgb(138, 90, 60), "yeso": srgb(218, 186, 140), "paja": srgb(228, 180, 112), "rollo": srgb(98, 64, 48),
    "piedra": [srgb(178, 168, 152), srgb(162, 152, 140), srgb(192, 180, 160), srgb(152, 144, 138)], "teja": [srgb(168, 161, 157), srgb(160, 153, 151), srgb(176, 169, 163), srgb(152, 146, 147)],
    "acero": srgb(112, 114, 124), "hierro": srgb(82, 78, 78), "campana": srgb(96, 78, 74), "losa": srgb(166, 138, 131), "junta": srgb(96, 80, 80),
    "arce_naranja": [srgb(158, 54, 32), srgb(208, 80, 40), srgb(238, 122, 56), srgb(248, 164, 78)], "arce_amarillo": [srgb(184, 120, 30), srgb(226, 166, 42), srgb(246, 206, 74), srgb(252, 228, 120)],
    "arce_rojo": [srgb(134, 40, 32), srgb(190, 56, 40), srgb(226, 92, 54), srgb(242, 138, 74)], "corteza": srgb(98, 64, 52),
}

class Malla:
    _cache = {}
    def __init__(s): s.V = []; s.F = []; s.C = []; s.UV = []
    @staticmethod
    def _plant(tam, b, seg):
        k = (round(tam[0], 3), round(tam[1], 3), round(tam[2], 3), round(b, 4), seg)
        if k not in Malla._cache:
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((*tam, 1)))
            if b > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(b, 0.45 * min(tam)), segments=seg, profile=0.5, affect='EDGES')
            bm.normal_update(); bm.verts.index_update()
            Malla._cache[k] = ([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], [f.normal.copy() for f in bm.faces]); bm.free()
        return Malla._cache[k]
    def caja(s, M, tam, color, bisel=0.02, seg=3, deg=0.10, eje=None, canto=0.30, luz=0.16, rnd=None):
        V, F, NN = s._plant(tam, bisel, seg); M3 = M.to_3x3(); n0 = len(s.V); W = [M @ v for v in V]; s.V += W
        if eje is None: eje = max(range(3), key=lambda i: tam[i])
        ou, ov = (rnd.uniform(0, 50), rnd.uniform(0, 50)) if rnd else (0.0, 0.0); z0 = min(w.z for w in W); dz = max(1e-4, max(w.z for w in W) - z0)
        for f, n in zip(F, NN):
            nw = (M3 @ n).normalized(); d = nw.dot(LUZ_P); bis = max(abs(n.x), abs(n.y), abs(n.z)) < 0.999
            k = (1.04 + canto * max(0.0, d) - canto * 0.7 * max(0.0, -d)) if bis else (1 + luz * max(0.0, d) - luz * 0.9 * max(0.0, -d))
            j = min((i for i in range(3) if i != eje), key=lambda i: abs(n[i])); cab = abs(n[eje]) > 0.9; s.F.append([n0 + i for i in f])
            for i in f:
                g = k * (1 - deg * (1 - (W[i].z - z0) / dz)); s.C.append((color[0] * g, color[1] * g, color[2] * g, 1.0)); s.UV.append((ou if cab else V[i][eje] + ou, V[i][j] + ov))
    def torno(s, M, perfil, color, n=28, deg=0.0, luz=0.24, tapas=(True, True), canto=0.0, canto_color=(0.62, 0.40, 0.25)):
        M3 = M.to_3x3(); n0 = len(s.V); m = len(perfil); cols = []; z0, z1 = perfil[0][1], perfil[-1][1]
        for k, (r, z) in enumerate(perfil):
            a_, b_ = perfil[max(0, k - 1)], perfil[min(m - 1, k + 1)]; dr, dzz = b_[0] - a_[0], b_[1] - a_[1]
            for i in range(n):
                a = 2 * math.pi * i / n; s.V.append(M @ Vector((r * math.cos(a), r * math.sin(a), z))); nl = Vector((dzz * math.cos(a), dzz * math.sin(a), -dr))
                nw = (M3 @ nl).normalized() if nl.length > 1e-6 else Vector((0, 0, 1)); g = max(0.62, 1 + luz * nw.dot(LUZ_P)) * (1 - deg * (1 - (z - z0) / max(1e-4, z1 - z0))); cc = (color[0] * g, color[1] * g, color[2] * g)
                if canto > 0:
                    wq = min(1.0, max(0.0, (nw.z - 0.30) / 0.55)); wq = canto * wq * wq * (3 - 2 * wq); cc = tuple(cc[i] + (canto_color[i] - cc[i]) * wq for i in range(3))
                cols.append((cc[0], cc[1], cc[2], 1.0))
        def cara(ids, cs=None):
            s.F.append([n0 + i for i in ids]); s.C += [cols[i] for i in ids] if cs is None else [cs] * len(ids); s.UV += [(0.0, 0.0)] * len(ids)
        for k in range(m - 1):
            for i in range(n): cara([k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i])
        for lado, kk in ((0, 0), (1, m - 1)):
            if not tapas[lado] or perfil[kk][0] < 1e-4: continue
            nw = (M3 @ Vector((0, 0, 1 if lado else -1))).normalized(); g = max(0.62, 1 + luz * nw.dot(LUZ_P)); ids = [kk * n + i for i in range(n)]
            cara(ids if lado else ids[::-1], (color[0] * g, color[1] * g, color[2] * g, 1.0))
    def fan(s, pts, color, centro=None):
        n0 = len(s.V); c = centro or sum(pts, Vector()) / len(pts); s.V += [c] + list(pts); n = len(pts)
        for i in range(n): s.F.append([n0, n0 + 1 + i, n0 + 1 + (i + 1) % n]); s.C += [(color[0], color[1], color[2], color[3] if len(color) > 3 else 1.0)] * 3; s.UV += [(0.0, 0.0)] * 3
    def objeto(s, nombre, col, mat, origen="codigo:mundo_edificio", clase="mundo", wn=True, liso=True):
        me = bpy.data.meshes.new(nombre); me.from_pydata([tuple(v) for v in s.V], [], s.F)
        if liso: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        at = me.color_attributes.new("col", 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set("color", np.array(s.C, np.float32).ravel())
        uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.array(s.UV, np.float32).ravel())
        for m_ in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(m_)
        me.update(); ob = bpy.data.objects.new(nombre, me); col.objects.link(ob)
        if wn and liso: w = ob.modifiers.new("wn", 'WEIGHTED_NORMAL'); w.keep_sharp = False; w.weight = 50
        ob["origen"] = origen; ob["clase"] = clase; return ob

def _nt(nombre):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt, nt.nodes.new, nt.links.new
def _op(nt, o, a, b=None, c=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = o; n.use_clamp = clamp
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
def _rango(nt, v, a, b, c, d, suave=False):
    r = nt.nodes.new("ShaderNodeMapRange"); r.interpolation_type = 'SMOOTHSTEP' if suave else 'LINEAR'; r.clamp = True
    for i, x in enumerate((a, b, c, d)): r.inputs[i + 1].default_value = x
    nt.links.new(v, r.inputs[0]); return r.outputs[0]
def _por(nt, color, f):
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0; nt.links.new(color, mx.inputs[6])
    if isinstance(f, (tuple, list)): mx.inputs[7].default_value = (*f[:3], 1)
    else: nt.links.new(f, mx.inputs[7])
    return mx.outputs[2]
def mat_pintado(nombre, rug=0.78, espec=0.22, veta=None, punteado=None, canto=0.0, luz=0.0, deg_z=0.0, rastro=None, emis=0.0, tinte=None):

    m, nt, N, L = _nt(nombre); out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); at = N("ShaderNodeAttribute"); at.attribute_name = "col"; tc = N("ShaderNodeTexCoord")
    fac = [None]
    def por(x): fac[0] = x if fac[0] is None else _op(nt, 'MULTIPLY', fac[0], x)
    if veta:
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (veta[0], veta[1], 1.0); L(tc.outputs["UV"], mp.inputs[0]); nz = N("ShaderNodeTexNoise"); nz.noise_dimensions = '2D'; nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 1.0
        L(mp.outputs[0], nz.inputs["Vector"]); por(_rango(nt, nz.outputs[0], 0.30, 0.70, 1 - veta[2] / 2, 1 + veta[2] / 2, True))
    if punteado:
        nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = punteado[0]; nz.inputs["Detail"].default_value = 0.0; L(tc.outputs["Object"], nz.inputs["Vector"]); por(_rango(nt, nz.outputs[0], 0.34, 0.66, 1 - punteado[1] / 2, 1 + punteado[1] / 2, True))
    geo = N("ShaderNodeNewGeometry")
    if luz:
        d = N("ShaderNodeVectorMath"); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = tuple(LUZ_P); L(geo.outputs["Normal"], d.inputs[0]); por(_op(nt, 'MAXIMUM', _op(nt, 'MULTIPLY_ADD', d.outputs["Value"], luz, 1.0), 0.62))
    if deg_z:
        sx = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sx.inputs[0]); por(_rango(nt, sx.outputs[2], 0.0, 1.0, 1 - deg_z, 1.0))
    if rastro:
        tx = N("ShaderNodeTexImage"); tx.image = rastro[0]; tx.interpolation = 'Cubic'; L(tc.outputs["UV"], tx.inputs[0]); rel = _op(nt, 'MULTIPLY', tx.outputs["Color"], at.outputs["Alpha"]); por(_rango(nt, rel, 0.5, 1.5, 1 - rastro[1], 1 + rastro[1]))
    col = at.outputs["Color"] if fac[0] is None else _por(nt, at.outputs["Color"], fac[0])
    if tinte: col = _por(nt, col, tinte)
    if canto:
        bv = N("ShaderNodeBevel"); bv.samples = 4; bv.inputs["Radius"].default_value = 0.012; d = N("ShaderNodeVectorMath"); d.operation = 'DOT_PRODUCT'; L(bv.outputs[0], d.inputs[0]); L(geo.outputs["Normal"], d.inputs[1])
        filo = _rango(nt, _op(nt, 'SUBTRACT', 1.0, d.outputs["Value"]), 0.015, 0.16, 0.0, canto, True); cl = N("ShaderNodeMix"); cl.data_type = 'RGBA'; cl.blend_type = 'SCREEN'; L(filo, cl.inputs[0]); L(col, cl.inputs[6]); cl.inputs[7].default_value = (0.55, 0.56, 0.60, 1)
        col = cl.outputs[2]; L(bv.outputs[0], bs.inputs["Normal"])
    L(col, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rug; bs.inputs["Specular IOR Level"].default_value = espec
    if emis: L(col, bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emis
    L(bs.outputs[0], out.inputs[0]); m["painted"] = 1; return m
def mat_emisor(nombre, fuerza=3.0, glossy=1.0):
    m, nt, N, L = _nt(nombre); out = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); at = N("ShaderNodeAttribute"); at.attribute_name = "col"; L(at.outputs["Color"], e.inputs[0]); e.inputs[1].default_value = fuerza
    if glossy != 1.0: lp = N("ShaderNodeLightPath"); L(_op(nt, 'MULTIPLY_ADD', lp.outputs["Is Glossy Ray"], fuerza * (glossy - 1.0), fuerza), e.inputs[1])
    L(e.outputs[0], out.inputs[0]); m["sin_bruma"] = 1; return m
def mat_losa(nombre="losa_pintada", rug=0.21, reflejo=(0.36, 0.17), y_cerca=-12.0, y_lejos=1.0, onda=0.07, mota=0.0):
    m, nt, N, L = _nt(nombre); out = N("ShaderNodeOutputMaterial"); at = N("ShaderNodeAttribute"); at.attribute_name = "col"; tc = N("ShaderNodeTexCoord"); geo = N("ShaderNodeNewGeometry")
    def ruido(esc, det):
        n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = esc; n.inputs["Detail"].default_value = det; L(tc.outputs["Object"], n.inputs["Vector"]); return n.outputs[0]
    base = _por(nt, _por(nt, at.outputs["Color"], _rango(nt, ruido(0.9, 1.0), 0.3, 0.7, 0.95, 1.05, True)), _rango(nt, ruido(7.0, 3.0), 0.3, 0.7, 0.965, 1.035, True))
    if mota:
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.7, 7.0, 1.0); mp.inputs["Rotation"].default_value = (0, 0, 0.5); L(tc.outputs["Object"], mp.inputs[0]); nv = N("ShaderNodeTexNoise"); nv.inputs["Scale"].default_value = 1.0; nv.inputs["Detail"].default_value = 1.0; L(mp.outputs[0], nv.inputs["Vector"])
        base = _por(nt, _por(nt, base, _rango(nt, ruido(26.0, 0.0), 0.60, 0.70, 1.0, 1 - mota, True)), _rango(nt, nv.outputs[0], 0.40, 0.60, 1 - mota * 0.4, 1 + mota * 0.4, True))
    df = N("ShaderNodeBsdfDiffuse"); L(base, df.inputs["Color"])
    gl = N("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.90, 0.90, 1.0, 1); gl.inputs["Roughness"].default_value = rug
    bp = N("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.02; bp.inputs["Strength"].default_value = onda; L(_op(nt, 'ADD', ruido(1.1, 1.0), _op(nt, 'MULTIPLY', ruido(3.6, 1.0), 0.3)), bp.inputs["Height"]); L(bp.outputs[0], gl.inputs["Normal"])
    sx = N("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], sx.inputs[0]); lw = N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    f = _op(nt, 'MULTIPLY', _op(nt, 'ADD', _rango(nt, sx.outputs[1], y_cerca, y_lejos, reflejo[0], reflejo[1]), _op(nt, 'MULTIPLY', lw.outputs["Fresnel"], 0.08)), at.outputs["Alpha"], clamp=True)
    mx = N("ShaderNodeMixShader"); L(f, mx.inputs[0]); L(df.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); m["painted"] = 1; return m
def mat_copa(nombre, paleta, emis=0.50, celda=9.0):
    m, nt, N, L = _nt(nombre); out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); at = N("ShaderNodeAttribute"); at.attribute_name = "col"; tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    nd = N("ShaderNodeTexNoise"); nd.inputs["Scale"].default_value = 0.9; nd.inputs["Detail"].default_value = 2.0; L(tc.outputs["Object"], nd.inputs["Vector"]); dv = N("ShaderNodeVectorMath"); dv.operation = "MULTIPLY_ADD"; L(nd.outputs["Color"], dv.inputs[0]); dv.inputs[1].default_value = (0.25, 0.25, 0.25); L(tc.outputs["Object"], dv.inputs[2])
    v1 = N("ShaderNodeTexVoronoi"); v1.inputs["Scale"].default_value = celda; L(dv.outputs[0], v1.inputs["Vector"]); s1 = N("ShaderNodeSeparateColor"); L(v1.outputs["Color"], s1.inputs[0]); nohoja = _op(nt, 'SUBTRACT', 1.0, sp.outputs[2])
    t = _op(nt, 'ADD', sp.outputs[0], _op(nt, 'MULTIPLY', nohoja, _op(nt, 'ADD', _op(nt, 'MULTIPLY', _op(nt, 'SUBTRACT', nd.outputs[0], 0.5), 0.90), _op(nt, 'MULTIPLY', _op(nt, 'SUBTRACT', s1.outputs[0], 0.5), 0.22))))
    cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = (*paleta[0], 1); e[1].position = 1.0; e[1].color = (*paleta[3], 1)
    for pos, c in ((0.33, paleta[0]), (0.36, paleta[1]), (0.58, paleta[1]), (0.61, paleta[2]), (0.84, paleta[2]), (0.87, paleta[3])): x = e.new(pos); x.color = (*c, 1)
    L(t, cr.inputs[0]); col = cr.outputs[0]
    L(col, bs.inputs["Base Color"]); L(col, bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emis; bs.inputs["Roughness"].default_value = 1.0; bs.inputs["Specular IOR Level"].default_value = 0.0
    L(bs.outputs[0], out.inputs[0]); m["painted"] = 1; return m

_M = {}
def M_(clave):
    if clave not in _M:
        _M[clave] = {"ladrillo": lambda: mat_pintado("pg_ladrillo", 0.82, 0.18, punteado=(3.0, 0.05)), "madera": lambda: mat_pintado("pg_madera", 0.72, 0.22, veta=(1.1, 15.0, 0.09)),
                     "yeso": lambda: mat_pintado("pg_yeso", 0.88, 0.12, punteado=(1.6, 0.06)), "piedra": lambda: mat_pintado("pg_piedra", 0.84, 0.16, punteado=(2.4, 0.06)),
                     "paja": lambda: mat_pintado("pg_paja", 0.92, 0.06, veta=(0.9, 22.0, 0.07), punteado=(46.0, 0.15)), "teja": lambda: mat_pintado("pg_teja", 0.82, 0.10), "paja_trazo": lambda: mat_pintado("pg_paja_trazo", 0.92, 0.06),
                     "metal": lambda: mat_pintado("pg_metal", 0.42, 0.50), "liso": lambda: mat_pintado("pg_liso", 0.85, 0.12),
                     "llama": lambda: mat_emisor("pg_llama", 3.2), "horno": lambda: mat_emisor("pg_horno", 0.55), "junta": lambda: mat_pintado("pg_junta", 0.92, 0.05)}[clave]()
    return _M[clave]

def _partir(poly, p, d):
    n = Vector((-d.y, d.x)); A, B = [], []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]; da, db = (a - p).dot(n), (b - p).dot(n)
        (A if da >= 0 else B).append(a)
        if (da >= 0) != (db >= 0): q = a + (b - a) * (da / (da - db)); A.append(q); B.append(q)
    return A, B
def _area(poly): return sum(poly[i].x * poly[(i + 1) % len(poly)].y - poly[(i + 1) % len(poly)].x * poly[i].y for i in range(len(poly))) / 2
def _meter(poly, g):
    n = len(poly); c = sum(poly, Vector((0, 0))) / n; lin = []
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]; d = (b - a); d.normalize(); nn = Vector((-d.y, d.x))
        if (c - a).dot(nn) < 0: nn = -nn
        lin.append((a + nn * g, d))
    res = []
    for i in range(n):
        (p1, d1), (p2, d2) = lin[i - 1], lin[i]; den = d1.x * d2.y - d1.y * d2.x
        if abs(den) < 1e-6: res.append(p2.copy()); continue
        t = ((p2.x - p1.x) * d2.y - (p2.y - p1.y) * d2.x) / den; res.append(p1 + d1 * t)
    return res
def _redondea(P, rad, m=4):
    n = len(P); out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u = a - b; v = c - b; lu, lv = u.length, v.length; u = u / lu; v = v / lv
        ang = math.acos(max(-1.0, min(1.0, u.dot(v)))); t = min(rad / max(math.tan(ang / 2), 1e-3), 0.42 * lu, 0.42 * lv); p0 = b + u * t; p2 = b + v * t
        for k in range(m + 1): q = k / m; out.append(p0 * (1 - q) ** 2 + b * (2 * q * (1 - q)) + p2 * q ** 2)
    return out
def suelo_losas(col, X0, Y0, X1, Y1, lim=(1.25, 1.85), junta=0.028, bisel=0.012, radio=0.055, base=None, semilla=23, ang=21.0, mat=None, hundido=0.020, tintes=None, val=(0.91, 1.07)):
    rnd = random.Random(semilla); base = base or PAL["losa"]; R0 = Matrix.Rotation(math.radians(ang), 2); Ri = R0.inverted(); cen = Vector(((X0 + X1) / 2, (Y0 + Y1) / 2)); S = max(X1 - X0, Y1 - Y0) * 0.75
    pila = [[cen + R0 @ Vector(c) for c in ((-S, -S), (S, -S), (S, S), (-S, S))]]; losas = []
    while pila:
        P = pila.pop(); ej = [Ri @ (p - cen) for p in P]; wx = max(p.x for p in ej) - min(p.x for p in ej); wy = max(p.y for p in ej) - min(p.y for p in ej)
        if max(wx, wy) <= rnd.uniform(*lim): losas.append(P); continue
        hecho = False
        for _ in range(8):
            lx = wx >= wy; t = rnd.uniform(0.36, 0.64); mn = min(p.x if lx else p.y for p in ej); pl = Vector((mn + wx * t, sum(p.y for p in ej) / len(ej))) if lx else Vector((sum(p.x for p in ej) / len(ej), mn + wy * t))
            d = Matrix.Rotation(rnd.choice((-1, 1)) * math.radians(rnd.uniform(5, 24)), 2) @ (Vector((0, 1)) if lx else Vector((1, 0))); A, B = _partir(P, cen + R0 @ pl, R0 @ d)
            if len(A) >= 3 and len(B) >= 3 and min(abs(_area(A)), abs(_area(B))) > 0.62 and max(len(A), len(B)) <= 6 and min(min((Q[i] - Q[i - 1]).length for i in range(len(Q))) for Q in (A, B)) > 0.44: pila += [A, B]; hecho = True; break
        if not hecho: losas.append(P)
    ml = Malla(); nl = 0; anillos = [(bisel, 0.0), (bisel * 0.5, -bisel * 0.134), (bisel * 0.134, -bisel * 0.5), (0.0, -bisel), (0.0, -0.06)]
    for P in losas:
        cx = sum(p.x for p in P) / len(P); cy = sum(p.y for p in P) / len(P)
        if not (X0 < cx < X1 and Y0 < cy < Y1): continue
        if _area(P) < 0: P = P[::-1]
        ti = rnd.choice(tintes or ((1, 1, 1), (1.04, 0.99, 0.95), (0.97, 0.98, 1.05), (1.03, 0.97, 1.0), (1.0, 1.0, 0.96))); vl = rnd.uniform(*val); c = tuple(v * k * vl for v, k in zip(varia(base, rnd, 0.05, 0.010, 0.10), ti)); z0 = rnd.uniform(-0.0015, 0.0015); ax, ay = rnd.gauss(0, 0.008), rnd.gauss(0, 0.008); n0 = len(ml.V); rs = []
        for ins, dz in anillos:
            q = _redondea(_meter(P, junta / 2 + ins), max(0.012, radio - ins)); rs.append(q); ml.V += [Vector((p.x, p.y, z0 + ax * (p.x - cx) + ay * (p.y - cy) + dz)) for p in q]
        n = len(rs[0]); ml.F.append(list(range(n0, n0 + n))); ml.C += [(c[0], c[1], c[2], 1.0)] * n; ml.UV += [(0.0, 0.0)] * n; nl += 1
        for k in range(len(anillos) - 1):
            cc = (c[0] * 1.03, c[1] * 1.03, c[2] * 1.03, 0.0) if k < 3 else (c[0] * 0.45, c[1] * 0.42, c[2] * 0.44, 0.0)
            for i in range(n): j = (i + 1) % n; ml.F.append([n0 + k * n + i, n0 + (k + 1) * n + i, n0 + (k + 1) * n + j, n0 + k * n + j]); ml.C += [cc] * 4; ml.UV += [(0.0, 0.0)] * 4
    ob = ml.objeto("patio_losas", col, mat or mat_losa(), "codigo:mundo_suelo"); mj = Malla(); mj.caja(T(((X0 + X1) / 2, (Y0 + Y1) / 2, -hundido - 0.03)), (X1 - X0 + 2, Y1 - Y0 + 2, 0.06), PAL["junta"], bisel=0.0, deg=0.0, luz=0.0)
    mj.objeto("patio_juntas", col, M_("junta"), "codigo:mundo_suelo", wn=False, liso=False); print("PINTADO losas: %d" % nl); return ob

def ladrillos(ml, Mp, ancho, alto, rnd, tam=(0.215, 0.10, 0.068), junta=0.012, hueco=None, paleta=None, z0=0.0):
    paleta = paleta or PAL["ladrillo"]; h = tam[2] + junta; L_ = tam[0] + junta; n = 0
    for r in range(int((alto - z0 + junta) / h)):
        z = z0 + r * h + tam[2] / 2; x = -(r % 2) * L_ / 2 - (rnd.uniform(0, 0.02))
        while x < ancho:
            a, b = max(0.0, x), min(ancho, x + tam[0]); x += L_
            if b - a < 0.05 or (hueco and hueco((a + b) / 2, z, (b - a) / 2)): continue
            ml.caja(Mp @ T(((a + b) / 2, rnd.uniform(-0.004, 0.004), z)), (b - a, tam[1], tam[2]), varia(rnd.choice(paleta), rnd, 0.05, 0.008), bisel=0.011, seg=3, deg=0.10, canto=0.42, eje=0, rnd=rnd); n += 1
    return n
def piedras(ml, Mp, ancho, alto, rnd, fondo=0.30, paleta=None, alto_fila=(0.20, 0.30), largo=(0.28, 0.58), junta=0.018, bisel=0.045, huecos=None, sillar=False):

    if sillar or huecos: return _sillares(ml, Mp, ancho, alto, rnd, fondo, paleta or PAL["piedra"], alto_fila if not sillar else (0.30, 0.34), largo if not sillar else (0.5, 0.9), junta if not sillar else 0.012, bisel if not sillar else 0.02, huecos or [])
    paleta = paleta or PAL["piedra"]; z = 0.0; n = 0
    while z < alto - 0.05:
        hf = min(rnd.uniform(*alto_fila), alto - z); x = -rnd.uniform(0, 0.2)
        if alto - z - hf < 0.10: hf = alto - z
        while x < ancho:
            w = rnd.uniform(*largo); a, b = max(0.0, x), min(ancho, x + w); x += w + junta
            if b - a < 0.08: continue
            ml.caja(Mp @ T(((a + b) / 2, rnd.uniform(-0.012, 0.012), z + hf / 2)) @ R(rnd.uniform(-0.02, 0.02), 'Y'), (b - a, fondo, hf - junta), varia(rnd.choice(paleta), rnd, 0.05, 0.008), bisel=min(bisel, (hf - junta) * 0.3), seg=3, deg=0.12, canto=0.30, eje=0, rnd=rnd); n += 1
        z += hf
    return n
def tejas(ml, Mp, ancho, largo, rnd, tam=(0.27, 0.40, 0.035), paso=(0.29, 0.30), paleta=None):
    paleta = paleta or PAL["teja"]; n = 0
    for r in range(int(largo / paso[1]) + 1):
        y = r * paso[1] + tam[1] / 2 - 0.06; x = -(r % 2) * paso[0] / 2
        while x < ancho + 0.01:
            ml.caja(Mp @ T((x + tam[0] / 2, y, 0.03)) @ R(math.radians(7.5), 'X'), tam, varia(rnd.choice(paleta), rnd, 0.05, 0.008), bisel=0.013, seg=3, deg=0.0, canto=0.50, luz=0.10, eje=1); x += paso[0]; n += 1
    return n

def perfil_llama(w, h, rnd, lenguas=3):
    xs = [(-0.34, 0.66), (0.0, 1.0), (0.33, 0.74)] if lenguas == 3 else [(-0.2, 0.8), (0.22, 1.0)]; pts = [(-0.50, 0.30), (-0.44, 0.10), (-0.26, 0.0), (0.26, 0.0), (0.44, 0.10), (0.50, 0.30)]; sup = []
    for i, (x, hh) in enumerate(reversed(xs)):
        x += rnd.uniform(-0.04, 0.04); hh *= rnd.uniform(0.9, 1.05); sup += [(x + 0.12, hh * 0.62), (x + 0.03, hh), (x - 0.10, hh * 0.60)]
        if i < len(xs) - 1: sup.append((x - 0.17, hh * 0.40))
    return [(x * w, z * h) for x, z in pts + [(0.47, 0.48)] + sup + [(-0.47, 0.45)]]
def llamas(col, M, ancho, alto, rnd, nombre="fx_llama", fuerza=1.0):
    ml = Malla()
    for k, (c, esc, dy) in enumerate((((1.0, 0.25, 0.02), 1.0, 0.0), ((1.0, 0.50, 0.04), 0.72, -0.012), ((1.0, 0.82, 0.24), 0.44, -0.024))):
        pts = perfil_llama(ancho * esc, alto * esc, rnd); ml.fan([M @ Vector((x, dy, z)) for x, z in pts][::-1], c, M @ Vector((0, dy, alto * esc * 0.25)))
    ob = ml.objeto(nombre, col, mat_emisor(nombre + "_mat", fuerza, glossy=0.6), "codigo:fx_fuego", "fx", wn=False, liso=False); ob.visible_shadow = False; return ob
def fragua(col, pos, rz=0.0, ancho=1.30, fondo=0.95, alto=1.06, alto_tubo=4.5, semilla=7, nombre="fragua"):
    rnd = random.Random(semilla); M0 = T(pos) @ R(rz, 'Z'); ml = Malla(); a2, f2 = ancho / 2, fondo / 2; wo, zb, zs, ra = 0.54, 0.30, 0.60, 0.27; mor = PAL["mortero"]
    for cx, cz, sx_, sz_ in ((0, zb / 2, ancho - 0.03, zb), (-(a2 + wo / 2) / 2, (zb + alto) / 2, a2 - wo / 2 - 0.015, alto - zb), ((a2 + wo / 2) / 2, (zb + alto) / 2, a2 - wo / 2 - 0.015, alto - zb), (0, (zs + ra + 0.10 + alto) / 2, wo, alto - zs - ra - 0.10)):
        ml.caja(M0 @ T((cx, 0, cz)), (sx_, fondo - 0.03, sz_), mor, bisel=0.004, seg=1, deg=0.0, canto=0.0, luz=0.05)
    def hueco(x, z, mw): xx = x - a2; return (abs(xx) < wo / 2 + mw * 0.6 and zb < z < zs) or (z >= zs and math.hypot(xx, z - zs) < ra + 0.13 + mw * 0.3)
    nb = ladrillos(ml, M0 @ T((-a2, -f2 + 0.03, 0)), ancho, alto, rnd, hueco=hueco)
    for sx_ in (-1, 1): nb += ladrillos(ml, M0 @ T((sx_ * (a2 - 0.03), -f2, 0)) @ R(math.pi / 2, 'Z'), fondo, alto, rnd)
    nd = 9
    for i in range(nd):
        th = math.pi * (i + 0.5) / nd; rr = ra + 0.065; ml.caja(M0 @ T((rr * math.cos(th), -f2 + 0.018, zs + rr * math.sin(th))) @ R(-th, 'Y'), (0.118, 0.13, math.pi * rr / nd - 0.012), varia(PAL["ladrillo"][3 if i % 2 else 1], rnd, 0.04), bisel=0.012, canto=0.45, deg=0.0, eje=0, rnd=rnd); nb += 1
    nb += ladrillos(ml, M0 @ T((-a2 - 0.03, -f2, alto)), ancho + 0.06, 0.07, rnd, tam=(0.105, 0.16, 0.068), paleta=PAL["ladrillo"][1:])
    for sx_ in (-1, 1): nb += ladrillos(ml, M0 @ T((sx_ * a2, -f2 - 0.03, alto)) @ R(math.pi / 2, 'Z'), fondo + 0.06, 0.07, rnd, tam=(0.105, 0.16, 0.068), paleta=PAL["ladrillo"][1:])
    ml.caja(M0 @ T((0, 0.02, alto + 0.034)), (ancho - 0.05, fondo - 0.05, 0.066), mor, bisel=0.004, seg=1, deg=0.0, canto=0.0)
    ob = ml.objeto(nombre, col, M_("ladrillo")); ob["ladrillos"] = nb
    mh = Malla(); zc = alto + 0.07; rb = min(a2, f2) + 0.14
    mh.torno(M0 @ T((0, 0, zc)) @ Matrix.Diagonal((a2 / rb + 0.06, f2 / rb + 0.10, 1, 1)), [(rb - 0.03, 0.0), (rb, 0.03), (rb - 0.01, 0.07), (0.185, 0.98), (0.17, 1.0)], PAL["campana"], n=32, deg=0.22, luz=0.30)
    zt = zc + 1.0; rt = 0.15; mt = Malla(); mt.torno(M0 @ T((0, 0, zt - 0.06)), [(rt + 0.035, 0.0), (rt + 0.045, 0.02), (rt + 0.045, 0.10), (rt + 0.03, 0.12)], varia(PAL["acero"], rnd, 0.02), n=24, luz=0.30)
    mt.torno(M0 @ T((0, 0, zt)), [(rt, 0.0), (rt, alto_tubo - zt - 0.02), (rt - 0.02, alto_tubo - zt)], PAL["acero"], n=24, deg=0.10, luz=0.32)
    for zz in (zt + (alto_tubo - zt) * 0.5, alto_tubo - 0.16): mt.torno(M0 @ T((0, 0, zz)), [(rt + 0.012, 0.0), (rt + 0.022, 0.015), (rt + 0.022, 0.075), (rt + 0.012, 0.09)], tuple(c * 1.12 for c in PAL["acero"]), n=24, luz=0.30)
    mh.objeto(nombre + "_campana", col, M_("liso")); mt.objeto(nombre + "_tubo", col, M_("metal"))
    mi = Malla(); yb = -f2 + 0.34
    for z_a, z_b, c_a, c_b in ((zb, zs, (1.0, 0.62, 0.14), (1.0, 0.36, 0.06)), (zs, zs + ra + 0.12, (1.0, 0.36, 0.06), (0.55, 0.10, 0.03))):
        n0 = len(mi.V); mi.V += [M0 @ Vector(p) for p in ((-wo / 2 - 0.05, yb, z_a), (wo / 2 + 0.05, yb, z_a), (wo / 2 + 0.05, yb, z_b), (-wo / 2 - 0.05, yb, z_b))]; mi.F.append([n0, n0 + 1, n0 + 2, n0 + 3]); mi.C += [(*c_a, 1), (*c_a, 1), (*c_b, 1), (*c_b, 1)]; mi.UV += [(0, 0)] * 4
    for sx_ in (-1, 1):
        n0 = len(mi.V); x_ = sx_ * (wo / 2 + 0.02); mi.V += [M0 @ Vector(p) for p in ((x_, -f2 + 0.06, zb), (x_, yb, zb), (x_, yb, zs + ra + 0.1), (x_, -f2 + 0.06, zs + ra + 0.1))]; mi.F.append([n0, n0 + 1, n0 + 2, n0 + 3][::sx_]); mi.C += [(0.80, 0.22, 0.05, 1)] * 4; mi.UV += [(0, 0)] * 4
    n0 = len(mi.V); mi.V += [M0 @ Vector(p) for p in ((-wo / 2, -f2 + 0.02, zb + 0.004), (wo / 2, -f2 + 0.02, zb + 0.004), (wo / 2, yb, zb + 0.05), (-wo / 2, yb, zb + 0.05))]; mi.F.append([n0, n0 + 1, n0 + 2, n0 + 3]); mi.C += [(0.9, 0.30, 0.05, 1)] * 2 + [(1.0, 0.55, 0.10, 1)] * 2; mi.UV += [(0, 0)] * 4
    oi = mi.objeto(nombre + "_horno", col, M_("horno"), "codigo:fx_fuego", "fx", wn=False, liso=False); oi.visible_shadow = False
    ll = llamas(col, M0 @ T((0, -f2 + 0.16, zb + 0.03)), wo * 0.92, (zs + ra - zb) * 0.92, rnd, nombre="fx_llama_" + nombre)
    print("PINTADO fragua: %d ladrillos" % nb); return {"cuerpo": ob, "boca": M0 @ Vector((0, -f2 - 0.05, zb + 0.22)), "llama": ll, "M": M0, "alto": alto}

def pared_entramado(col, x0, x1, y, postes, nombre="pared", z_zoc=0.62, z_riostra=2.30, z1=3.30, semilla=3, puerta=None, diagonales=(0, 2), fondo_zoc=0.34):
    rnd = random.Random(semilla); mv, my, mz = Malla(), Malla(), Malla(); V = PAL["viga"]; ps = sorted(postes); n_p = piedras(mz, T((x0, y - 0.02, 0)), x1 - x0, z_zoc, rnd, fondo=fondo_zoc, alto_fila=(0.27, 0.35), largo=(0.36, 0.74), bisel=0.055)
    mz.caja(T(((x0 + x1) / 2, y + 0.06, z_zoc / 2)), (x1 - x0, fondo_zoc - 0.06, z_zoc - 0.02), tuple(c * 0.55 for c in PAL["piedra"][3]), bisel=0.0, deg=0.0, luz=0.0)
    def viga(c, tam, rot=None, **k): mv.caja(T(c) @ (rot or Matrix.Identity(4)), tam, varia(V, rnd, 0.06, 0.008), bisel=0.022, seg=3, deg=0.08, canto=0.36, rnd=rnd, **k)
    viga(((x0 + x1) / 2, y - 0.05, z_zoc + 0.09), (x1 - x0 + 0.1, 0.22, 0.18)); viga(((x0 + x1) / 2, y - 0.05, z_riostra), (x1 - x0, 0.18, 0.16)); viga(((x0 + x1) / 2, y - 0.07, z1 + 0.11), (x1 - x0 + 0.3, 0.26, 0.22))
    for x in ps: viga((x, y - 0.06, (z_zoc + 0.18 + z1) / 2), (0.21, 0.20, z1 - z_zoc - 0.18))
    for i in range(len(ps) - 1):
        a, b = ps[i] + 0.105, ps[i + 1] - 0.105; cx = (a + b) / 2; w = b - a
        if puerta == i:
            nt_ = max(3, int(round(w / 0.24))); wt = w / nt_
            for k in range(nt_): mv.caja(T((a + wt * (k + 0.5), y, (z_zoc + 0.18 + z_riostra - 0.08) / 2)), (wt - 0.012, 0.07, z_riostra - z_zoc - 0.26), varia(PAL["tabla"], rnd, 0.07, 0.008), bisel=0.014, seg=3, deg=0.14, canto=0.34, rnd=rnd)
            for zz in (z_zoc + 0.45, z_riostra - 0.40): mz.caja(T((cx, y - 0.045, zz)), (w - 0.10, 0.02, 0.09), varia(PAL["hierro"], rnd, 0.03), bisel=0.008, seg=2, deg=0.0, canto=0.5)
        else:
            my.caja(T((cx, y + 0.03, (z_zoc + 0.18 + z_riostra - 0.08) / 2)), (w + 0.04, 0.08, z_riostra - z_zoc - 0.26 + 0.04), varia(PAL["yeso"], rnd, 0.025, 0.004), bisel=0.012, seg=2, deg=0.17, canto=0.10, rnd=rnd)
        my.caja(T((cx, y + 0.03, (z_riostra + 0.08 + z1) / 2)), (w + 0.04, 0.08, z1 - z_riostra - 0.08 + 0.04), varia(PAL["yeso"], rnd, 0.025, 0.004), bisel=0.012, seg=2, deg=0.12, canto=0.10, rnd=rnd)
        h = z1 - z_riostra - 0.08; zc = (z_riostra + 0.08 + z1) / 2
        if i % 4 in diagonales:
            s_ = 1 if i % 4 == diagonales[0] else -1; L_ = math.hypot(w, h); viga((cx, y - 0.04, zc), (L_ - 0.10, 0.13, 0.13), R(s_ * math.atan2(h, w), 'Y'))
        else: viga((cx, y - 0.04, zc), (0.14, 0.13, h))
    mv.objeto(nombre + "_vigas", col, M_("madera")); my.objeto(nombre + "_yeso", col, M_("yeso")); oz = mz.objeto(nombre + "_zocalo", col, [M_("piedra")]); print("PINTADO pared %s: %d piedras" % (nombre, n_p)); return oz
def tejado_paja(col, x0, x1, y_al, z_al, y_cu, z_cu, nombre="tejado", grosor=0.36, semilla=5, trasera=True, r_rollo=0.235, r_palo=0.075, trazo=0, trazo_hasta=1.0, luz_rollo=0.30, canto_rollo=0.0):
    rnd = random.Random(semilla); mp = Malla(); mr = Malla(); mz = Malla(); P = PAL["paja"]; cx = (x0 + x1) / 2; W = x1 - x0
    def faldon(ya, sig):
        run = abs(y_cu - ya); L_ = math.hypot(run, z_cu - z_al); ang = sig * math.atan2(z_cu - z_al, run); d = Vector((0, sig * run, z_cu - z_al)) / L_; nrm = Vector((0, -sig * (z_cu - z_al), run)) / L_
        for k, (t0, t1, g, dv) in enumerate(((0.0, 0.40, grosor + 0.10, 0.94), (0.30, 0.72, grosor + 0.04, 1.0), (0.62, 1.0, grosor, 1.05))):
            c = Vector((cx, ya, z_al)) + d * (L_ * (t0 + t1) / 2) + nrm * (g / 2 - 0.10); mp.caja(T(c) @ R(ang, 'X'), (W + 0.02 * k, L_ * (t1 - t0) + 0.10, g), tuple(v * dv for v in varia(P, rnd, 0.02, 0.004)), bisel=0.10, seg=4, deg=0.0, canto=0.22, luz=0.14, eje=1, rnd=rnd)
        sup_ = grosor - 0.10; cb = Vector((cx, ya, z_al)) + d * (L_ - 0.44) + nrm * (sup_ + 0.04)
        mp.caja(T(cb) @ R(ang, 'X'), (W + 0.06, 0.88, 0.10), tuple(v * 0.86 for v in varia(P, rnd, 0.02, 0.004)), bisel=0.045, seg=3, deg=0.0, canto=0.30, luz=0.14, eje=1, rnd=rnd)
        for dd in (0.22, 0.66): mr.torno(T(Vector((x0 - 0.05, ya, z_al)) + d * (L_ - dd) + nrm * (sup_ + 0.10)) @ R(math.pi / 2, 'Y'), [(0.0, 0.0), (0.03, 0.01), (0.03, W + 0.09), (0.0, W + 0.10)], varia(PAL["rollo"], rnd, 0.05), n=10, luz=0.30)
        for xx in (x0 + 0.10, x1 - 0.10):
            eje = d; lado = Vector((1, 0, 0)); otro = eje.cross(lado).normalized(); Mr = Matrix((lado, otro, eje)).transposed().to_4x4(); Mr.translation = Vector((xx, ya, z_al)) + nrm * (grosor + 0.04) + d * 0.05
            mr.torno(Mr, [(0.0, 0.0), (r_palo, 0.02), (r_palo, L_ - 0.02), (0.0, L_)], varia(PAL["rollo"], rnd, 0.05), n=12, luz=luz_rollo, canto=canto_rollo)
        if trazo and sig == 1:
            rz_ = random.Random(semilla + 500); Mz = lambda h: T(Vector((x0, ya, z_al)) + nrm * h) @ R(ang, 'X'); tot = max(0.05, min(trazo_hasta, 1.0)) * L_
            for ta, tb, h in ((0.0, 0.40, grosor), (0.40, 0.72, grosor - 0.06), (0.72, 1.0, grosor - 0.10)):
                ya_, yb_ = ta * L_ + (0.10 if ta == 0 else 0.05), min(tb * L_ - 0.05, tot)
                if yb_ - ya_ > 0.3: paja_trazo(mz, Mz(h), W, ya_, yb_, rz_, int(trazo * (yb_ - ya_) / tot), P, largo=(0.30, min(0.85, yb_ - ya_)))
            for h, ya_, yb_, f in ((grosor, -0.12, 0.05, 1.0), (grosor - 0.11, -0.08, 0.04, 0.80), (grosor - 0.22, -0.05, 0.03, 0.62)):
                paja_trazo(mz, Mz(h), W, ya_, yb_, rz_, int(W / 0.016), tuple(c * f for c in P), largo=(0.20, 0.36), grueso=(0.022, 0.045), z=0.004, tonos=((0.90, 0.97), (1.02, 1.09)), sesgo=0.08, libre=True)
    faldon(y_al, 1)
    if trasera: faldon(2 * y_cu - y_al, -1)
    zr = z_cu + grosor * 0.86 + (r_rollo - 0.235) * 0.55; nseg = int(W / 1.1) + 1; lon = (W + 0.24) / nseg
    for k in range(nseg):
        xa = x0 - 0.12 + k * lon
        mr.torno(T((xa, y_cu, zr)) @ R(math.pi / 2, 'Y'), [(0.0, 0.0), (r_rollo * 0.85, 0.03), (r_rollo, 0.10), (r_rollo, lon - 0.10), (r_rollo * 0.85, lon - 0.03), (0.0, lon)], varia(PAL["rollo"], rnd, 0.06), n=24, luz=luz_rollo, canto=canto_rollo)
        mr.torno(T((xa - 0.03, y_cu, zr)) @ R(math.pi / 2, 'Y'), [(0.0, 0.0), (r_rollo + 0.010, 0.0), (r_rollo + 0.015, 0.03), (r_rollo + 0.010, 0.06), (0.0, 0.06)], tuple(v * 1.5 for v in PAL["rollo"]), n=20, luz=luz_rollo)
    mp.objeto(nombre + "_paja", col, M_("paja")); mr.objeto(nombre + "_rollo", col, M_("madera"))
    if trazo: mz.objeto(nombre + "_trazo", col, M_("paja_trazo"), wn=False, liso=False)
def casa(col, pos, rz=0.0, ancho=5.2, fondo=4.2, alto=2.9, cumbre=2.3, nombre="casa", semilla=11):
    rnd = random.Random(semilla); M0 = T(pos) @ R(rz, 'Z'); my, mv = Malla(), Malla(); my.caja(M0 @ T((0, 0, alto / 2)), (ancho, fondo, alto), PAL["yeso"], bisel=0.02, deg=0.20, canto=0.1)
    for sx_ in (-1, 1):
        n0 = len(my.V); x_ = sx_ * ancho / 2; my.V += [M0 @ Vector(p) for p in ((x_, -fondo / 2, alto), (x_, fondo / 2, alto), (x_, 0, alto + cumbre))]; my.F.append([n0, n0 + 1, n0 + 2][::sx_]); my.C += [(*PAL["yeso"], 1.0)] * 3; my.UV += [(0, 0)] * 3
    for x in [-ancho / 2 + 0.1 + k * (ancho - 0.2) / 4 for k in range(5)]: mv.caja(M0 @ T((x, -fondo / 2 - 0.03, alto / 2)), (0.2, 0.14, alto), varia(PAL["viga"], rnd), bisel=0.02, canto=0.36, rnd=rnd)
    for z in (0.12, alto * 0.55, alto - 0.1): mv.caja(M0 @ T((0, -fondo / 2 - 0.03, z)), (ancho + 0.1, 0.15, 0.18), varia(PAL["viga"], rnd), bisel=0.02, canto=0.36, rnd=rnd)
    for sx_ in (-1, 1):
        xg = sx_ * (ancho / 2 + 0.03)
        for y_ in (-fondo / 2 + 0.10, 0.0, fondo / 2 - 0.10): mv.caja(M0 @ T((xg, y_, alto / 2)), (0.14, 0.20, alto), varia(PAL["viga"], rnd), bisel=0.02, canto=0.36, rnd=rnd)
        for z in (0.12, alto * 0.55, alto - 0.1): mv.caja(M0 @ T((xg, 0, z)), (0.15, fondo + 0.1, 0.18), varia(PAL["viga"], rnd), bisel=0.02, canto=0.36, rnd=rnd)
        mv.caja(M0 @ T((xg, 0, alto + cumbre * 0.42)), (0.14, 0.18, cumbre * 0.84), varia(PAL["viga"], rnd), bisel=0.02, canto=0.36, rnd=rnd)
        mv.caja(M0 @ T((xg + sx_ * 0.02, fondo * 0.22, alto * 0.30)), (0.06, 0.62, 0.50), tuple(c * 0.42 for c in PAL["viga"]), bisel=0.015, canto=0.2, rnd=rnd)
    mt = Malla(); mb = Malla(); run = fondo / 2 + 0.35; L_ = math.hypot(run, cumbre + 0.2); ang = math.atan2(cumbre + 0.2, run)
    n = tejas(mt, M0 @ T((-ancho / 2 - 0.3, -run, alto - 0.2)) @ R(ang, 'X'), ancho + 0.6, L_, rnd)
    for s_ in (1, -1): mb.caja(M0 @ T((0, -s_ * run / 2, alto - 0.2 + (cumbre + 0.2) / 2 - 0.08)) @ R(s_ * ang, 'X'), (ancho + 0.6, L_, 0.12), PAL["teja"][1] if s_ < 0 else tuple(c * 0.5 for c in PAL["teja"][3]), bisel=0.03, deg=0.0)
    mt.torno(M0 @ T((-ancho / 2 - 0.35, 0, alto + cumbre + 0.02)) @ R(math.pi / 2, 'Y'), [(0.0, 0.0), (0.12, 0.02), (0.12, ancho + 0.68), (0.0, ancho + 0.7)], PAL["teja"][3], n=14, luz=0.30)
    for nm, ml, mt_ in ((nombre + "_yeso", my, M_("yeso")), (nombre + "_vigas", mv, M_("madera")), (nombre + "_tejas", mt, M_("teja")), (nombre + "_tejado_base", mb, M_("liso"))): ml.objeto(nm, col, mt_)
    print("PINTADO casa %s: %d tejas" % (nombre, n))
def tapia(col, x0, x1, y, alto=0.92, nombre="tapia", semilla=13):
    rnd = random.Random(semilla); mz = Malla(); n = piedras(mz, T((x0, y - 0.17, 0)), x1 - x0, alto, rnd, fondo=0.34); mz.caja(T(((x0 + x1) / 2, y, alto / 2)), (x1 - x0, 0.28, alto - 0.03), tuple(c * 0.55 for c in PAL["piedra"][3]), bisel=0.0, deg=0.0, luz=0.0)
    x = x0 - 0.05
    while x < x1: w = rnd.uniform(0.5, 0.8); mz.caja(T((x + w / 2, y - 0.02, alto + 0.045)), (w - 0.015, 0.50, 0.10), varia(PAL["piedra"][2], rnd, 0.04), bisel=0.035, seg=3, deg=0.0, canto=0.34, rnd=rnd); x += w
    return mz.objeto(nombre, col, M_("piedra"))

_ICO = None
_HOJA = [(0.0, 0.0), (0.20, 0.10), (0.47, 0.02), (0.38, 0.25), (0.60, 0.43), (0.34, 0.45), (0.37, 0.68), (0.17, 0.60), (0.0, 1.0), (-0.17, 0.60), (-0.37, 0.68), (-0.34, 0.45), (-0.60, 0.43), (-0.38, 0.25), (-0.47, 0.02), (-0.20, 0.10)]
def arce(col, pos, alto_tronco=3.6, radio=3.0, paleta="arce_naranja", semilla=1, nombre=None, masas=13, hojas=520, luz=None, hacia=Vector((0, -1, 0.08))):
    global _ICO
    if _ICO is None:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); bm.verts.index_update(); _ICO = ([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]); bm.free()
    rnd = random.Random(semilla); nombre = nombre or "arbol_%s_%d" % (paleta, semilla); Lz = (luz or Vector((-0.55, -0.30, 0.78))).normalized(); p0 = Vector(pos); cc = p0 + Vector((0, 0, alto_tronco + radio * 0.62)); mc = Malla(); blobs = []
    for k in range(masas):
        if k == 0: c = cc.copy(); r = radio * 0.62
        else:
            u = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 0.8))).normalized(); c = cc + Vector((u.x * radio * 0.62, u.y * radio * 0.55, u.z * radio * 0.46 + (0.12 * radio if u.z > 0 else 0))); r = radio * rnd.uniform(0.34, 0.50)
        blobs.append((c, r))
    sup = []
    for c, r in blobs:
        n0 = len(mc.V); ts = []; sem = Vector((rnd.uniform(0, 99), rnd.uniform(0, 99), rnd.uniform(0, 99)))
        for v in _ICO[0]:
            d = 1 + 0.15 * noise.noise(v * 1.7 + sem) + 0.07 * noise.noise(v * 4.1 + sem); w = c + Vector((v.x * r * d * 1.08, v.y * r * d, v.z * r * d * 0.90)); mc.V.append(w)
            ng = (v * 0.55 + (w - cc).normalized() * 0.45).normalized(); t = 0.50 + 0.44 * ng.dot(Lz) + 0.10 * noise.noise(w * 0.55 + sem); t = min(0.98, max(0.02, t)); ts.append(t)
            if all((w - c2).length > r2 * 1.02 for c2, r2 in blobs if c2 is not c): sup.append((w, (w - c).normalized(), t))
        for f in _ICO[1]: mc.F.append([n0 + i for i in f]); mc.C += [(ts[i], 0.0, 0.0, 1.0) for i in f]; mc.UV += [(0, 0)] * 3
    hv = hacia.normalized()
    for _ in range(min(hojas, len(sup))):
        w, n, t = rnd.choice(sup); tam = rnd.uniform(0.12, 0.20); nz = (hv + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.5, 0.5)))).normalized(); ty = (n - nz * n.dot(nz))
        if ty.length < 0.2: ty = Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1)))
        ty.normalize(); ty = (Matrix.Rotation(rnd.uniform(-0.6, 0.6), 3, nz) @ ty); tx = ty.cross(nz); o = w + n * 0.02 - ty * tam * 0.35; th = min(0.99, max(0.02, t + rnd.uniform(-0.12, 0.30)))
        mc.fan([o + tx * (x * tam) + ty * (y * tam) for x, y in _HOJA], (th, 0.0, 1.0, 1.0), o + ty * tam * 0.45)
    oc = mc.objeto(nombre + "_copa", col, bpy.data.materials.get("pg_copa_" + paleta) or mat_copa("pg_copa_" + paleta, PAL[paleta]), "codigo:mundo_arbol", wn=False)
    mt = Malla(); B = PAL["corteza"]
    mt.torno(T(p0) @ R(rnd.uniform(-0.04, 0.04), 'Y'), [(0.34, 0.0), (0.27, 0.25), (0.22, alto_tronco * 0.5), (0.19, alto_tronco + radio * 0.3), (0.0, alto_tronco + radio * 0.32)], B, n=14, deg=0.15, luz=0.34)
    for k in range(3):
        a = rnd.uniform(0, 6.28); inc = rnd.uniform(0.5, 0.9); mt.torno(T(p0 + Vector((0, 0, alto_tronco * rnd.uniform(0.72, 0.95)))) @ R(a, 'Z') @ R(inc, 'Y'), [(0.13, 0.0), (0.08, radio * 0.5), (0.0, radio * 0.8)], varia(B, rnd, 0.05), n=10, luz=0.34)
    mt.objeto(nombre + "_tronco", col, M_("madera"), "codigo:mundo_arbol"); return oc

def cielo_png(ruta, ancho_m=80.0, alto_m=64.0, ppm=25, nubes=None, semilla=4):
    W, H = int(ancho_m * ppm), int(alto_m * ppm); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X = xx / ppm - ancho_m / 2; Z = yy / ppm; rnd = random.Random(semilla)
    paradas = [(0.0, (184, 200, 228)), (18.0, (146, 172, 216)), (36.0, (112, 142, 198)), (50.0, (90, 120, 184)), (alto_m, (76, 108, 174))]; img = np.zeros((H, W, 3), np.float32)
    for (za, ca), (zb, cb) in zip(paradas[:-1], paradas[1:]):
        m = (Z >= za) & (Z <= zb); t = ((Z - za) / (zb - za))[..., None]; img = np.where(m[..., None], np.array(ca, np.float32) * (1 - t) + np.array(cb, np.float32) * t, img)
    nubes = nubes or [(-14.0, 38.3, 18.0, 4.2), (16.0, 40.0, 12.0, 3.0), (3.0, 23.0, 30.0, 9.0), (-27.0, 14.0, 24.0, 7.0), (28.0, 30.0, 18.0, 5.5), (-30.0, 52.0, 18.0, 5.0), (30.0, 56.0, 20.0, 5.0)]
    for cx, zb, w, h in nubes:
        d = np.full((H, W), 1e9, np.float32); nb = max(5, int(w / (h * 0.55)))
        for k in range(nb):
            u = (k + 0.5) / nb; r = h * (0.30 + 0.30 * math.sin(math.pi * u) + rnd.uniform(-0.07, 0.13)); x0 = cx - w / 2 + w * u + rnd.uniform(-0.3, 0.3) * h * 0.2; z0 = zb + r * 0.62 + h * 0.20 * math.sin(math.pi * u) * rnd.uniform(0.6, 1.3)
            d = np.minimum(d, np.sqrt((X - x0) ** 2 + (Z - z0) ** 2) - r)
        for k in range(3): x0 = cx + rnd.uniform(-0.24, 0.24) * w; r = h * rnd.uniform(0.26, 0.40); d = np.minimum(d, np.sqrt((X - x0) ** 2 + (Z - (zb + h * rnd.uniform(0.62, 0.86))) ** 2) - r)
        d = np.maximum(d, (zb + 0.10 * h * np.cos((X - cx) / w * 5.0)) - Z)
        a = np.clip(0.5 - d * ppm / 2.5, 0, 1)[..., None]; t = np.clip((Z - (zb - h * 0.06)) / (h * 0.55), 0, 1); t = (t * t * (3 - 2 * t))[..., None]
        blanco = np.array((248, 234, 214), np.float32); lila = np.array((176, 158, 200), np.float32); c = lila * (1 - t) + blanco * t
        img = img * (1 - a) + c * a
    rgba = np.concatenate([np.clip(img / 255.0, 0, 1), np.ones((H, W, 1), np.float32)], 2); im = bpy.data.images.new("cielo_pintado", W, H, alpha=False); im.pixels.foreach_set(rgba.ravel()); im.filepath_raw = ruta; im.file_format = 'PNG'; im.save(); return im
def cielo(sc, cx, ruta, y=150.0, ancho_m=80.0, alto_m=64.0, fuerza=1.0, en_reflejo=0.45):
    im = cielo_png(ruta, ancho_m, alto_m); m, nt, N, L = _nt("cielo_pintado"); out = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); tx = N("ShaderNodeTexImage"); tx.image = im; tx.extension = 'EXTEND'; lp = N("ShaderNodeLightPath")
    L(tx.outputs["Color"], e.inputs["Color"]); L(_op(nt, 'MULTIPLY_ADD', lp.outputs["Is Glossy Ray"], fuerza * (en_reflejo - 1.0), fuerza), e.inputs["Strength"]); L(e.outputs[0], out.inputs[0]); m["sin_bruma"] = 1
    me = bpy.data.meshes.new("cielo_pintado"); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); f = bm.faces.new([bm.verts.new(v) for v in ((cx - ancho_m / 2, y, 0), (cx + ancho_m / 2, y, 0), (cx + ancho_m / 2, y, alto_m), (cx - ancho_m / 2, y, alto_m))])
    for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
    bm.to_mesh(me); bm.free(); me.materials.append(m); ob = bpy.data.objects.new("cielo_pintado", me); sc.collection.objects.link(ob); ob["origen"] = "codigo:mundo_cielo"; ob["clase"] = "mundo"
    ob.visible_diffuse = False; ob.visible_shadow = False; ob.visible_transmission = False; ob.visible_volume_scatter = False; return ob

def luz_suave(sc, col, az=352.0, el=36.0, sol=3.4, cielo_f=0.56, color_sol=(1.0, 0.88, 0.72), color_cielo=(0.62, 0.68, 1.0), expo=0.0, angulo=1.6):
    e_ = math.radians(el); a_ = math.radians(az); al_sol = Vector((math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_)))
    sd = bpy.data.lights.new("sol", 'SUN'); sd.energy = sol; sd.angle = math.radians(angulo); sd.color = color_sol; so = bpy.data.objects.new("sol", sd); col.objects.link(so); so.rotation_euler = (-al_sol).to_track_quat('-Z', 'Y').to_euler()
    so.visible_glossy = False
    w = bpy.data.worlds.new("mundo_suave"); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; out = N("ShaderNodeOutputWorld")
    bgL = N("ShaderNodeBackground"); bgL.name = "bg_luz"; bgL.inputs[0].default_value = (*color_cielo, 1); bgL.inputs[1].default_value = cielo_f
    bgC = N("ShaderNodeBackground"); bgC.inputs[0].default_value = (*srgb(96, 126, 188), 1); bgC.inputs[1].default_value = 1.0
    lp = N("ShaderNodeLightPath"); mx = N("ShaderNodeMixShader"); L(lp.outputs["Is Camera Ray"], mx.inputs[0]); L(bgL.outputs[0], mx.inputs[1]); L(bgC.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    sc.view_settings.exposure = expo; sc.view_settings.look = 'None'
    try: sc.view_settings.view_transform = 'Khronos PBR Neutral'
    except Exception: sc.view_settings.view_transform = 'Standard'
    return so, al_sol

def _imagen_base(mat):
    if not mat or not mat.node_tree: return None
    bs = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); cola = [l.from_node for l in bs.inputs["Base Color"].links] if bs else []; vis = set(); cand = []
    while cola:
        n = cola.pop(0)
        if n.name in vis: continue
        vis.add(n.name)
        if n.type == 'TEX_IMAGE' and n.image: cand.append(n.image); continue
        for i in n.inputs:
            for l in i.links: cola.append(l.from_node)
    if not cand: cand = [n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]
    for im in cand:
        if any(k in im.name.lower() for k in ("diff", "albedo", "base", "col")): return im
    return cand[0] if cand else None
def _pix(img, lado=256):
    W, H = img.size
    if W * H == 0: return None
    a = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(H, W, 4); s = max(1, W // lado, H // lado); return a[:H - H % s, :W - W % s].reshape(H // s, s, W // s, s, 4).mean((1, 3))
def repintar(ob, madera=None, hierro=None, tapa=None, rastro=0.10, rug=0.6, espec=0.3, var=0.05, sem=1, luz=0.22, deg=0.14, canto=0.55, fuerza=None, emis=0.0):

    me = ob.data; rnd = random.Random(sem); nP = len(me.polygons); nL = len(me.loops)
    if not nP: return
    ls = np.zeros(nP, np.int32); lt = np.zeros(nP, np.int32); mi = np.zeros(nP, np.int32); ar = np.zeros(nP, np.float32); nr = np.zeros(nP * 3, np.float32)
    for k, v in (("loop_start", ls), ("loop_total", lt), ("material_index", mi), ("area", ar), ("normal", nr)): me.polygons.foreach_get(k, v)
    nr = nr.reshape(nP, 3) @ np.array(ob.matrix_world.to_3x3().normalized()).T; uv = np.zeros(nL * 2, np.float32)
    if me.uv_layers: (next((u for u in me.uv_layers if u.active_render), None) or me.uv_layers[0]).data.foreach_get("uv", uv)
    uv = uv.reshape(nL, 2); cu = np.add.reduceat(uv, ls, axis=0) / lt[:, None]
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); isla = np.full(nP, -1, np.int32); ni = 0
    for f in bm.faces:
        if isla[f.index] >= 0: continue
        pila = [f]; isla[f.index] = ni
        while pila:
            g = pila.pop()
            for e in g.edges:
                for h in e.link_faces:
                    if isla[h.index] < 0: isla[h.index] = ni; pila.append(h)
        ni += 1
    bm.free(); clase = np.zeros(nP, np.int32); inv = np.ones(nP, np.float32); mats = []
    for si, slot in enumerate(ob.material_slots):
        sel = mi == si; img = _imagen_base(slot.material); tr = None
        if "glas" in (slot.material.name.lower() if slot.material else ""): mats.append(("cristal", None)); clase[sel] = 2; continue
        pix = _pix(img) if (img and sel.any()) else None
        if pix is not None:
            h_, w_ = pix.shape[:2]; px = pix[(np.mod(cu[sel, 1], 1.0) * h_).astype(int) % h_, (np.mod(cu[sel, 0], 1.0) * w_).astype(int) % w_, :3]; lum = px @ np.array((0.3, 0.55, 0.15), np.float32); cal = (px[:, 0] - px[:, 2]) / (px.max(1) + 0.02); a_ = ar[sel]
            if madera and hierro:
                mejor = (0, None)
                for th in np.linspace(cal.min() + 0.01, cal.max() - 0.01, 40):
                    lo = cal < th; w0, w1 = a_[lo].sum(), a_[~lo].sum()
                    if min(w0, w1) < 0.03 * a_.sum(): continue
                    m0 = (cal[lo] * a_[lo]).sum() / w0; m1 = (cal[~lo] * a_[~lo]).sum() / w1; s = w0 * w1 * (m1 - m0) ** 2
                    if s > mejor[0] and m1 - m0 > 0.13: mejor = (s, th)
                cl = (cal < mejor[1]).astype(np.int32) if mejor[1] is not None else np.full(len(cal), 0 if (cal * a_).sum() / a_.sum() > 0.20 else 1, np.int32)
            else: cl = np.full(len(cal), 0 if madera else 1, np.int32)
            clase[sel] = cl; idx = np.where(sel)[0]
            for c in (0, 1):
                q = cl == c
                if q.any(): inv[idx[q]] = 1.0 / max(0.03, float((lum[q] * a_[q]).sum() / a_[q].sum()))
            L_ = pix[:, :, :3] @ np.array((0.3, 0.55, 0.15), np.float32); L_ = (L_ + np.roll(L_, 1, 0) + np.roll(L_, -1, 0) + np.roll(L_, 1, 1) + np.roll(L_, -1, 1)) / 5
            tr = bpy.data.images.new("rastro_%s_%d" % (ob.name, si), L_.shape[1], L_.shape[0], alpha=False, is_data=True); tr.pixels.foreach_set(np.dstack([L_, L_, L_, np.ones_like(L_)]).astype(np.float32).ravel()); tr.pack()
        else: clase[sel] = 0 if (madera and not hierro) else 1
        mats.append(("pintado", tr))
    for i in range(ni):
        q = (isla == i) & (clase < 2)
        if q.sum() > 1:
            p1 = ar[q & (clase == 1)].sum() / max(1e-9, ar[q].sum())
            if p1 >= 0.65: clase[q] = 1
            elif p1 <= 0.35: clase[q] = 0
    vi = np.array([1 + rnd.uniform(-var, var) for _ in range(ni)], np.float32); pal = np.array([madera or hierro, hierro or madera, (1.0, 0.62, 0.24)], np.float32); colp = pal[clase] * np.where(clase == 0, vi[isla], 1 + (vi[isla] - 1) * 0.4)[:, None]
    if tapa is not None: q = (clase == 0) & (nr[:, 2] > 0.85); colp[q] = np.array(tapa, np.float32) * vi[isla][q][:, None]
    colL = np.repeat(np.concatenate([colp, inv[:, None]], 1), lt, axis=0)
    at = me.color_attributes.get("col") or me.color_attributes.new("col", 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set("color", colL.astype(np.float32).ravel())
    for si, slot in enumerate(ob.material_slots):
        tipo, tr = mats[si]
        slot.material = mat_emisor("pg_cristal_" + ob.name, fuerza or 4.0) if tipo == "cristal" else mat_pintado("pg_%s_%d" % (ob.name, si), rug, espec, canto=canto, luz=luz, deg_z=deg, rastro=(tr, rastro) if tr else None, emis=emis)
    ob["repintado"] = 1; print("PINTADO repintado %-14s caras %5d islas %4d madera %3.0f %% hierro %3.0f %%" % (ob.name, nP, ni, 100 * ar[clase == 0].sum() / ar.sum(), 100 * ar[clase == 1].sum() / ar.sum()))

def tejas_escalon(ml, Mp, ancho, largo, rnd, tam=(0.30, 0.44, 0.05), paso=(0.31, 0.30), paleta=None, cuna=0.5, onda=0.0, dv=0.05):
    paleta = paleta or PAL["teja"]; n = 0; w0, L0, H = tam
    def cuad(p, c):
        n0 = len(ml.V); ml.V += [Mp @ Vector(q) for q in p]; ml.F.append([n0, n0 + 1, n0 + 2, n0 + 3]); cs = c if isinstance(c, list) else [c] * 4; ml.C += [(x[0], x[1], x[2], 1.0) for x in cs]; ml.UV += [(0.0, 0.0)] * 4
    for r in range(int(largo / paso[1]) + 1):
        y0r = r * paso[1]; x = -(r % 2) * paso[0] / 2 - rnd.uniform(0, 0.05)
        while x < ancho + 0.01:
            w = w0 * rnd.uniform(0.92, 1.06); xa, xb = max(x, -0.02), min(x + w, ancho + 0.02)
            if xb - xa > 0.05:
                c = varia(rnd.choice(paleta), rnd, dv, 0.008); y0 = y0r + rnd.uniform(-0.012, 0.012) + onda * math.sin(x * 2.4 + r * 1.3); y3 = y0 + L0; zt = lambda y: H * (1 - cuna * (y - y0) / L0)
                k = lambda f: (c[0] * f, c[1] * f, c[2] * f); som = (c[0] * 0.66, c[1] * 0.63, c[2] * 0.76); ya, yb, yc = y0 + 0.040, y0 + paso[1] * 0.84, y0 + paso[1] + 0.02
                tira = lambda u, v, col: cuad([(xa, u, zt(u)), (xb, u, zt(u)), (xb, v, zt(v)), (xa, v, zt(v))], col)
                tira(y0, ya, k(1.20)); tira(ya, yb, [k(1.07), k(1.07), k(0.98), k(0.98)]); tira(yb, yc, som); tira(yc, y3, k(0.5))
                cuad([(xa, y0, 0), (xb, y0, 0), (xb, y0, H), (xa, y0, H)], [k(0.44), k(0.44), k(0.56), k(0.56)])
                cuad([(xa, y0, 0), (xa, y0, H), (xa, y3, zt(y3)), (xa, y3, 0)], k(0.55)); cuad([(xb, y0, 0), (xb, y3, 0), (xb, y3, zt(y3)), (xb, y0, H)], k(0.55)); n += 1
            x += w + 0.012
    return n
def paja_trazo(ml, Mp, ancho, y0, y1, rnd, n, base, largo=(0.30, 0.85), grueso=(0.014, 0.032), z=0.012, tonos=((0.90, 0.96), (1.03, 1.08)), sesgo=0.05, libre=False):
    for _ in range(n):
        L_ = rnd.uniform(*largo); w = rnd.uniform(*grueso); x = rnd.uniform(0, ancho); y = rnd.uniform(y0, y1) if libre else rnd.uniform(y0 + L_ / 2, max(y0 + L_ / 2 + 0.01, y1 - L_ / 2)); a = rnd.gauss(0, sesgo); f = rnd.uniform(*rnd.choice(tonos)); c = varia(base, rnd, 0.02, 0.006)
        ca, sa = math.cos(a), math.sin(a); zz = z + rnd.uniform(0, 0.004)
        ml.fan([Mp @ Vector((x + px * ca - py * sa, y + px * sa + py * ca, zz)) for px, py in ((0, -L_ / 2), (w / 2, -L_ * 0.22), (w / 2, L_ * 0.25), (0, L_ / 2), (-w / 2, L_ * 0.25), (-w / 2, -L_ * 0.22))], (c[0] * f, c[1] * f, c[2] * f, 1.0))
def _mez(a, b, t): return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))
def mat_copa3(nombre, paleta, emis=0.50, celda=6.5, racimo=0.10):
    m, nt, N, L = _nt(nombre); out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); at = N("ShaderNodeAttribute"); at.attribute_name = "col"; tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
    nd = N("ShaderNodeTexNoise"); nd.inputs["Scale"].default_value = 0.55; nd.inputs["Detail"].default_value = 1.0; L(tc.outputs["Object"], nd.inputs["Vector"]); dv = N("ShaderNodeVectorMath"); dv.operation = "MULTIPLY_ADD"; L(nd.outputs["Color"], dv.inputs[0]); dv.inputs[1].default_value = (0.18, 0.18, 0.18); L(tc.outputs["Object"], dv.inputs[2])
    v1 = N("ShaderNodeTexNoise"); v1.inputs["Scale"].default_value = celda * 0.8; v1.inputs["Detail"].default_value = 1.5; L(dv.outputs[0], v1.inputs["Vector"]); s1 = N("ShaderNodeSeparateColor"); L(v1.outputs["Color"], s1.inputs[0]); nohoja = _op(nt, 'SUBTRACT', 1.0, sp.outputs[2])
    t = _op(nt, 'ADD', sp.outputs[0], _op(nt, 'MULTIPLY', nohoja, _op(nt, 'ADD', _op(nt, 'MULTIPLY', _op(nt, 'SUBTRACT', nd.outputs[0], 0.5), 0.07), _op(nt, 'MULTIPLY', _op(nt, 'SUBTRACT', s1.outputs[0], 0.5), 0.26))))
    t0, t1, t2 = _mez(paleta[0], paleta[1], 0.30), _mez(paleta[1], paleta[2], 0.55), _mez(paleta[2], paleta[3], 0.55)
    cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = (*t0, 1); e[1].position = 1.0; e[1].color = (*t2, 1)
    for pos, c in ((0.37, t0), (0.42, t1), (0.63, t1), (0.68, t2)): x = e.new(pos); x.color = (*c, 1)
    L(t, cr.inputs[0]); v2 = N("ShaderNodeTexNoise"); v2.inputs["Scale"].default_value = celda * 1.7; v2.inputs["Detail"].default_value = 0.0; L(dv.outputs[0], v2.inputs["Vector"]); s2 = N("ShaderNodeSeparateColor"); L(v2.outputs["Color"], s2.inputs[0])
    col = _por(nt, cr.outputs[0], _rango(nt, s2.outputs[0], 0.3, 0.7, 1 - racimo / 2, 1 + racimo / 2))
    L(col, bs.inputs["Base Color"]); L(col, bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emis; bs.inputs["Roughness"].default_value = 1.0; bs.inputs["Specular IOR Level"].default_value = 0.0
    L(bs.outputs[0], out.inputs[0]); m["painted"] = 1; return m
def arce5(col, pos, alto_tronco=3.6, radio=3.0, paleta="arce_naranja", semilla=1, nombre=None, masas=11, hojas=800, luz=None, ojo=(0.68, -16.18, 1.3), tam_hoja=(0.10, 0.17), racimos=0, tam_racimo=(0.10, 0.19)):
    global _ICO
    if _ICO is None:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); bm.verts.index_update(); _ICO = ([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]); bm.free()
    rnd = random.Random(semilla); nombre = nombre or "arbol_%s_%d" % (paleta, semilla); Lz = (luz or Vector((0.50, -0.25, 0.82))).normalized(); p0 = Vector(pos); cc = p0 + Vector((0, 0, alto_tronco + radio * 0.62)); mc = Malla(); blobs = []; ojo = Vector(ojo)
    for k in range(masas):
        if k == 0: c = cc.copy(); r = radio * 0.62
        else:
            u = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 0.8))).normalized(); c = cc + Vector((u.x * radio * 0.62, u.y * radio * 0.55, u.z * radio * 0.46 + (0.12 * radio if u.z > 0 else 0))); r = radio * rnd.uniform(0.34, 0.50)
        blobs.append((c, r))
    borde = []; cara = []
    for c, r in blobs:
        n0 = len(mc.V); ts = []; sem = Vector((rnd.uniform(0, 99), rnd.uniform(0, 99), rnd.uniform(0, 99)))
        for v in _ICO[0]:
            d = 1 + 0.13 * noise.noise(v * 1.7 + sem) + 0.05 * noise.noise(v * 4.1 + sem); w = c + Vector((v.x * r * d * 1.08, v.y * r * d, v.z * r * d * 0.90)); mc.V.append(w)
            ng = w - cc; ng.z *= 1.15; ng.normalize(); t = min(0.97, max(0.03, 0.53 + 0.40 * ng.dot(Lz) + 0.08 * v.dot(Lz) - 0.22 * max(0.0, -v.z))); ts.append(t)
            if all((w - c2).length > r2 * 0.99 for c2, r2 in blobs if c2 is not c):
                vd = (w - ojo).normalized()
                if abs(v.dot(vd)) < 0.46: borde.append((w, v.copy(), t, vd))
                if v.dot(vd) < 0.25: cara.append((w, v.copy(), t))
        for f in _ICO[1]: mc.F.append([n0 + i for i in f]); mc.C += [(ts[i], 0.0, 0.0, 1.0) for i in f]; mc.UV += [(0, 0)] * 3
    for _ in range(hojas if borde else 0):
        w, n, t, vd = rnd.choice(borde); tam = rnd.uniform(*tam_hoja); nz = -vd; ty = n - nz * n.dot(nz)
        if ty.length < 0.2: ty = Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1))); ty = ty - nz * ty.dot(nz)
        ty.normalize(); ty = Matrix.Rotation(rnd.uniform(-0.7, 0.7), 3, nz) @ ty; tx = ty.cross(nz); o = w - ty * tam * 0.30 + nz * 0.03 + tx * rnd.uniform(-0.16, 0.16) + ty * rnd.uniform(-0.05, 0.04)
        mc.fan([o + tx * (x * tam) + ty * (y * tam) for x, y in _HOJA], (t, 0.0, 1.0, 1.0), o + ty * tam * 0.45)
    for _ in range(racimos if cara else 0):
        w, n, t = rnd.choice(cara)
        if rnd.random() > 0.28 + 0.72 * (1 - t): continue
        tono = 0.52 if (t < 0.40 or t >= 0.655) else (0.20 if rnd.random() < 0.65 else 0.85); tam = rnd.uniform(*tam_racimo); ty = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))); ty = ty - n * ty.dot(n)
        if ty.length < 0.1: continue
        ty.normalize(); tx = ty.cross(n); o = w + n * 0.03 + tx * rnd.uniform(-0.18, 0.18) + ty * rnd.uniform(-0.18, 0.18); mc.fan([o + tx * (x * tam) + ty * (y * tam) for x, y in _HOJA], (tono, 0.0, 1.0, 1.0), o + ty * tam * 0.45)
    oc = mc.objeto(nombre + "_copa", col, bpy.data.materials.get("pg_copa3_" + paleta) or mat_copa3("pg_copa3_" + paleta, PAL[paleta]), "codigo:mundo_arbol", wn=False)
    mt = Malla(); B = PAL["corteza"]
    mt.torno(T(p0) @ R(rnd.uniform(-0.04, 0.04), 'Y'), [(0.34, 0.0), (0.27, 0.25), (0.22, alto_tronco * 0.5), (0.19, alto_tronco + radio * 0.3), (0.0, alto_tronco + radio * 0.32)], B, n=14, deg=0.15, luz=0.34)
    for k in range(3):
        a = rnd.uniform(0, 6.28); inc = rnd.uniform(0.5, 0.9); mt.torno(T(p0 + Vector((0, 0, alto_tronco * rnd.uniform(0.72, 0.95)))) @ R(a, 'Z') @ R(inc, 'Y'), [(0.13, 0.0), (0.08, radio * 0.5), (0.0, radio * 0.8)], varia(B, rnd, 0.05), n=10, luz=0.34)
    mt.objeto(nombre + "_tronco", col, M_("madera"), "codigo:mundo_arbol"); print("PINTADO arce5 %s: %d hojas de borde sobre %d puntos de contorno" % (nombre, hojas if borde else 0, len(borde))); return oc
def cielo_png5(ruta, ancho_m=80.0, alto_m=64.0, ppm=25, nubes=None, semilla=4, tope=None, alto_col=None):
    W, H = int(ancho_m * ppm), int(alto_m * ppm); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X = xx / ppm - ancho_m / 2; Z = yy / ppm; rnd = random.Random(semilla)
    paradas = [(0.0, (188, 200, 230)), (18.0, (158, 176, 222)), (34.0, (132, 154, 212)), (41.0, (116, 142, 206)), (45.0, (86, 114, 186)), (49.0, (58, 88, 162)), (tope or alto_m, alto_col[0] if alto_col else (46, 74, 148))] + ([(alto_m, alto_col[1] if alto_col else (40, 66, 138))] if tope else []); img = np.zeros((H, W, 3), np.float32)
    for (za, ca), (zb, cb) in zip(paradas[:-1], paradas[1:]):
        m = (Z >= za) & (Z <= zb); t = ((Z - za) / (zb - za))[..., None]; img = np.where(m[..., None], np.array(ca, np.float32) * (1 - t) + np.array(cb, np.float32) * t, img)
    nubes = nubes or [(15.5, 42.7, 14.0, 4.4), (-17.0, 43.4, 10.0, 3.4), (3.0, 23.0, 30.0, 9.0), (-27.0, 14.0, 24.0, 7.0), (28.0, 30.0, 18.0, 5.5)]
    blanco = np.array((243, 234, 218), np.float32); crema = np.array((218, 201, 216), np.float32); lila = np.array((170, 154, 200), np.float32)
    def sst(v): v = np.clip(v, 0, 1); return v * v * (3 - 2 * v)
    for cx, zb, w, h in nubes:
        lob = []; nb = max(5, int(w / (h * 0.55)))
        for k in range(nb):
            u = (k + 0.5) / nb; r = h * (0.30 + 0.30 * math.sin(math.pi * u) + rnd.uniform(-0.07, 0.13)); lob.append((cx - w / 2 + w * u + rnd.uniform(-0.3, 0.3) * h * 0.2, zb + r * 0.62 + h * 0.20 * math.sin(math.pi * u) * rnd.uniform(0.6, 1.3), r))
        for k in range(3): lob.append((cx + rnd.uniform(-0.24, 0.24) * w, zb + h * rnd.uniform(0.62, 0.86), h * rnd.uniform(0.26, 0.40)))
        base = zb + 0.10 * h * np.cos((X - cx) / w * 5.0); d = np.full((H, W), 1e9, np.float32)
        for x0, z0, r in lob: d = np.minimum(d, np.sqrt((X - x0) ** 2 + (Z - z0) ** 2) - r)
        d = np.maximum(d, base - Z); a = np.clip(0.5 - d * ppm / 2.5, 0, 1)[..., None]
        c = crema + (blanco - crema) * sst((Z - (zb + h * 0.25)) / (h * 0.6))[..., None]
        for x0, z0, r in sorted(lob, key=lambda q: -q[1]):
            dl = np.sqrt((X - x0) ** 2 + (Z - z0) ** 2) - r; al = np.clip(0.5 - dl * ppm / 2.0, 0, 1)[..., None]; s = sst(((Z - z0) * 0.85 + (X - x0) * 0.40) / (r * 1.1) * 0.5 + 0.62)[..., None]
            c = c * (1 - al) + (crema + (blanco - crema) * s) * al
        tb = sst((Z - base) / (h * 0.20))[..., None]; c = lila + (c - lila) * tb
        img = img * (1 - a) + c * a
    rgba = np.concatenate([np.clip(img / 255.0, 0, 1), np.ones((H, W, 1), np.float32)], 2); im = bpy.data.images.new("cielo_pintado5", W, H, alpha=False); im.pixels.foreach_set(rgba.ravel()); im.filepath_raw = ruta; im.file_format = 'PNG'; im.save(); return im
def campana_metal(col, M0, a2, f2, alto, nombre="fragua_campana5", color=None, n_rem=16):
    color = color or srgb(98, 100, 114); claro = tuple(v * 1.9 for v in color); zc = alto + 0.07; rb = min(a2, f2) + 0.14; sx, sy = a2 / rb + 0.06, f2 / rb + 0.10; E = M0 @ T((0, 0, zc)) @ Matrix.Diagonal((sx, sy, 1, 1)); mh = Malla(); ma = Malla()
    mh.torno(E, [(rb + 0.005, 0.0), (rb + 0.005, 0.16), (rb - 0.02, 0.19), (0.20, 0.97), (0.185, 1.0)], color, n=40, deg=0.34, luz=0.60)
    for z, r, g in ((0.0, rb + 0.005, 0.030), (0.155, rb + 0.005, 0.022), (0.955, 0.20, 0.030)): ma.torno(E @ T((0, 0, z)), [(r, 0.0), (r + 0.014, 0.004), (r + 0.014, g - 0.004), (r, g)], claro, n=40, luz=0.45, tapas=(False, False))
    for i in range(n_rem):
        th = 2 * math.pi * (i + 0.5) / n_rem; ma.torno(M0 @ T((sx * (rb + 0.004) * math.cos(th), sy * (rb + 0.004) * math.sin(th), zc + 0.092)) @ R(th, 'Z') @ R(math.pi / 2, 'Y'), [(0.022, 0.0), (0.019, 0.010), (0.010, 0.017), (0.0, 0.019)], claro, n=8, luz=0.45, tapas=(False, True))
    mm = bpy.data.materials.get("pg_campana") or mat_pintado("pg_campana", 0.46, 0.38, emis=0.30); o1 = mh.objeto(nombre, col, mm); o2 = ma.objeto(nombre + "_aros", col, mm); return o1, o2
def resplandor(col, nombre, loc, w, quien, color=(1.0, 0.40, 0.10), radio=0.35):
    ld = bpy.data.lights.new(nombre, 'POINT'); ld.energy = w; ld.color = color; ld.shadow_soft_size = radio; ld.use_shadow = False; lo = bpy.data.objects.new(nombre, ld); col.objects.link(lo); lo.location = loc; lo.visible_camera = False; lo.visible_glossy = False
    cr = bpy.data.collections.new("rc_" + nombre); lo.light_linking.receiver_collection = cr
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(tuple(quien)): cr.objects.link(o)
    return lo
def halo(col, nombre, pos, tam=0.36, color=(1.0, 0.42, 0.08), fuerza=0.3):
    m, nt, N, L = _nt(nombre); out = N("ShaderNodeOutputMaterial"); ad = N("ShaderNodeAddShader"); tr = N("ShaderNodeBsdfTransparent"); em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-1, -1, 0); mp.inputs["Scale"].default_value = (2, 2, 2); gr = N("ShaderNodeTexGradient"); gr.gradient_type = 'SPHERICAL'
    L(tc.outputs["UV"], mp.inputs[0]); L(mp.outputs[0], gr.inputs[0]); L(_op(nt, 'MULTIPLY', _op(nt, 'POWER', gr.outputs[0], 2.0), fuerza), em.inputs["Strength"]); L(tr.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], out.inputs[0]); m["sin_bruma"] = 1
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); h = tam / 2; f = bm.faces.new([bm.verts.new(v) for v in ((-h, 0, -h), (h, 0, -h), (h, 0, h), (-h, 0, h))])
    for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
    bm.to_mesh(me); bm.free(); me.materials.append(m); ob = bpy.data.objects.new(nombre, me); col.objects.link(ob); ob.location = pos; ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False; ob["origen"] = "codigo:fx_fuego"; ob["clase"] = "fx"; return ob
def sol_parcial(col, nombre, az, el, fuerza, quien, color=(1.0, 0.82, 0.60), angulo=0.8):
    e_, a_ = math.radians(el), math.radians(az); al = Vector((math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_)))
    sd = bpy.data.lights.new(nombre, 'SUN'); sd.energy = fuerza; sd.angle = math.radians(angulo); sd.color = color; so = bpy.data.objects.new(nombre, sd); col.objects.link(so); so.rotation_euler = (-al).to_track_quat('-Z', 'Y').to_euler(); so.visible_glossy = False
    cr = bpy.data.collections.new("rc_" + nombre); so.light_linking.receiver_collection = cr
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(tuple(quien)): cr.objects.link(o)
    return so
def _tarjeta_aditiva(col, nombre, pts, color, fuerza_nodo):
    m, nt, N, L = _nt(nombre); out = N("ShaderNodeOutputMaterial"); ad = N("ShaderNodeAddShader"); tr = N("ShaderNodeBsdfTransparent"); em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"], sp.inputs[0])
    L(fuerza_nodo(nt, sp.outputs[0], sp.outputs[1]), em.inputs["Strength"]); L(tr.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], out.inputs[0]); m["sin_bruma"] = 1
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); f = bm.faces.new([bm.verts.new(v) for v in pts])
    for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
    bm.to_mesh(me); bm.free(); me.materials.append(m); ob = bpy.data.objects.new(nombre, me); col.objects.link(ob); ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False; ob["origen"] = "codigo:fx_luz"; ob["clase"] = "fx"; return ob
def rayos_sol(col, al_sol, ojo, centro, n=4, intensidad=0.07, velo=0.03, ancho=(0.8, 1.5), largo=8.5, sep=1.7, color=(1.0, 0.86, 0.62), semilla=3, nombre="fx_rayo_sol", inclina=1.0):

    rnd = random.Random(semilla); c = Vector(centro); fw = Vector((c.x - ojo[0], c.y - ojo[1], 0)).normalized(); der = Vector((fw.y, -fw.x, 0)); up = Vector((0, 0, 1)); d = -Vector(al_sol); e = Vector((d.dot(der) * inclina, d.z));
    e = e.normalized() if e.length > 1e-4 else Vector((0, -1))
    eje = der * e.x + up * e.y; lado = der * (-e.y) + up * e.x; obs = []
    for k in range(n):
        b = c + der * ((k - (n - 1) / 2) * sep + rnd.uniform(-0.3, 0.3) * sep) + fw * (0.02 * k); w = rnd.uniform(*ancho) / 2; g = intensidad * rnd.uniform(0.6, 1.0)
        def fz(nt, u, v, g=g): return _op(nt, 'MULTIPLY', _op(nt, 'MULTIPLY', _op(nt, 'POWER', _op(nt, 'SUBTRACT', 1.0, _op(nt, 'POWER', _op(nt, 'ABSOLUTE', _op(nt, 'MULTIPLY_ADD', u, 2.0, -1.0)), 2.0)), 2.0), g), _op(nt, 'MULTIPLY', _rango(nt, v, 0.0, 0.30, 0.0, 1.0, True), _rango(nt, v, 0.60, 1.0, 1.0, 0.0, True)))
        obs.append(_tarjeta_aditiva(col, "%s_%d" % (nombre, k), [b - lado * w, b + lado * w, b - eje * largo + lado * w, b - eje * largo - lado * w], color, fz))
    if velo > 0:
        a2 = n * sep / 2 + 3.0; b = c + fw * 0.10
        def fv(nt, u, v): return _op(nt, 'MULTIPLY', _op(nt, 'MULTIPLY', _op(nt, 'SUBTRACT', 1.0, _op(nt, 'POWER', _op(nt, 'ABSOLUTE', _op(nt, 'MULTIPLY_ADD', u, 2.0, -1.0)), 2.0)), velo), _rango(nt, v, 0.0, 1.0, 1.0, 0.0, True))
        obs.append(_tarjeta_aditiva(col, nombre + "_velo", [b - der * a2, b + der * a2, b + der * a2 + up * 3.4, b - der * a2 + up * 3.4], color, fv))
    return obs
def pincel(cosas, mancha=(1.3, 0.11), union=(0.14, 0.16)):
    n = 0
    for x in cosas:
        for m in ([x] if isinstance(x, bpy.types.Material) else [sl.material for sl in x.material_slots if sl.material]):
            if not m.node_tree or m.get("pincel"): continue
            nt = m.node_tree; bs = next((q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'), None)
            if not bs or not bs.inputs["Base Color"].links: continue
            src = bs.inputs["Base Color"].links[0].from_socket; f = None; tc = nt.nodes.new("ShaderNodeTexCoord")
            if mancha:
                nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = mancha[0]; nz.inputs["Detail"].default_value = 2.0; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); f = _rango(nt, nz.outputs[0], 0.32, 0.68, 1 - mancha[1] / 2, 1 + mancha[1] / 2, True)
            if union:
                ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = union[0]; ao.samples = 6; u = _rango(nt, ao.outputs["AO"], 0.35, 0.95, 1 - union[1], 1.0, True); f = u if f is None else _op(nt, 'MULTIPLY', f, u)
            if f is None: continue
            c2 = _por(nt, src, f); nt.links.new(c2, bs.inputs["Base Color"])
            if bs.inputs["Emission Color"].links: nt.links.new(c2, bs.inputs["Emission Color"])
            m["pincel"] = 1; n += 1
    print("PINTADO pincel: %d materiales" % n); return n
def pies(sc, fuerza=1.2, escala=1.0, reflejo=0.40, largo=0.14, ancho=0.10):
    m = bpy.data.materials.get("p2d_contacto")
    if m and m.node_tree:
        for q in m.node_tree.nodes:
            if q.type == 'MATH' and q.operation == 'MULTIPLY': q.inputs[1].default_value = fuerza; q.use_clamp = True
    cam = sc.camera.matrix_world.translation if sc.camera else Vector((0, -10, 1)); mr = bpy.data.materials.get("p2d_reflejo_pie")
    if not mr and reflejo > 0:
        mr, nt, N, L = _nt("p2d_reflejo_pie"); out = N("ShaderNodeOutputMaterial"); mx = N("ShaderNodeMixShader"); tr = N("ShaderNodeBsdfTransparent"); df = N("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0.03, 0.02, 0.03, 1); tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"], sp.inputs[0])
        a = _op(nt, 'POWER', sp.outputs[1], 1.5); b = _op(nt, 'SUBTRACT', 1.0, _op(nt, 'POWER', _op(nt, 'ABSOLUTE', _op(nt, 'MULTIPLY_ADD', sp.outputs[0], 2.0, -1.0)), 2.0)); L(_op(nt, 'MULTIPLY', _op(nt, 'MULTIPLY', a, b), reflejo, clamp=True), mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(df.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    n = 0
    for o in [o for o in bpy.data.objects if o.get("contacto") and not o.get("pies")]:
        if o.name not in sc.objects: sc.collection.objects.link(o)
        o.scale = (o.scale.x * escala, o.scale.y * escala, 1.0); o["pies"] = 1; n += 1
        if reflejo <= 0: continue
        p = o.location.copy(); d = Vector((cam.x - p.x, cam.y - p.y, 0)).normalized(); sd = Vector((-d.y, d.x, 0)); me = bpy.data.meshes.new("p2d_r_" + o.name); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
        f = bm.faces.new([bm.verts.new(v) for v in (p + d * largo - sd * ancho * 0.4, p + d * largo + sd * ancho * 0.4, p + sd * ancho * 0.5, p - sd * ancho * 0.5)])
        for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
        bm.to_mesh(me); bm.free(); me.materials.append(mr); r = bpy.data.objects.new(me.name, me); sc.collection.objects.link(r); r.location.z = 0.001; r["p2d"] = 1; r["origen"] = "codigo:personaje_reflejo_pie"; r["clase"] = "fx"; r.visible_shadow = False; r.visible_glossy = False
    print("PINTADO pies: %d contactos, fuerza %.2f, reflejo %.2f" % (n, fuerza, reflejo)); return n
def linea(objs, grosor=0.008, intensidad=1.0, irregular=0.45, color=(0.035, 0.022, 0.018), nombre="pg_linea"):

    m = bpy.data.materials.get(nombre)
    if not m:
        m, nt, N, L = _nt(nombre); out = N("ShaderNodeOutputMaterial"); mx = N("ShaderNodeMixShader"); tr = N("ShaderNodeBsdfTransparent"); em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.0; geo = N("ShaderNodeNewGeometry"); lp = N("ShaderNodeLightPath")
        L(_op(nt, 'MULTIPLY', _op(nt, 'MULTIPLY', _op(nt, 'SUBTRACT', 1.0, geo.outputs["Backfacing"]), lp.outputs["Is Camera Ray"]), intensidad), mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); m["sin_bruma"] = 1
    n = 0
    for ob in objs:
        if ob.type != 'MESH' or ob.modifiers.get("linea"): continue
        me = ob.data; me.materials.append(m); vg = ob.vertex_groups.new(name="linea"); Mw = ob.matrix_world
        for v in me.vertices: vg.add([v.index], min(1.0, max(0.0, 0.5 + 0.9 * noise.noise((Mw @ v.co) * 1.6))), 'REPLACE')
        md = ob.modifiers.new("linea", 'SOLIDIFY'); md.thickness = grosor; md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False; md.use_even_offset = True; md.material_offset = len(me.materials) - 1; md.vertex_group = "linea"; md.thickness_vertex_group = 1.0 - irregular; n += 1
    print("PINTADO linea %s: %d piezas, grosor %.4f m" % (nombre, n, grosor)); return n
def _mat_linea(nombre, color=(0.035, 0.022, 0.018), intensidad=0.85):
    m = bpy.data.materials.get(nombre)
    if not m:
        m, nt, N, L = _nt(nombre); out = N("ShaderNodeOutputMaterial"); mx = N("ShaderNodeMixShader"); tr = N("ShaderNodeBsdfTransparent"); em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.0; geo = N("ShaderNodeNewGeometry"); lp = N("ShaderNodeLightPath")
        L(_op(nt, 'MULTIPLY', _op(nt, 'MULTIPLY', _op(nt, 'SUBTRACT', 1.0, geo.outputs["Backfacing"]), lp.outputs["Is Camera Ray"]), intensidad), mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); m["sin_bruma"] = 1
    return m
def _solo_camara(ob):
    ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False; ob.visible_transmission = False; ob.visible_volume_scatter = False; ob["origen"] = "codigo:linea"; ob["clase"] = "fx"; return ob
def linea_sobre(objs, eje, valor, grosor=0.008, intensidad=0.85, irregular=0.35, color=(0.035, 0.022, 0.018), nombre="pg_linea_pared", margen=2.0, col=None):

    inv = bpy.data.materials.get("pg_invisible")
    if not inv:
        inv, nt, N, L = _nt("pg_invisible"); out = N("ShaderNodeOutputMaterial"); tr = N("ShaderNodeBsdfTransparent"); L(tr.outputs[0], out.inputs[0]); inv["sin_bruma"] = 1
    res = []; lim = valor - margen * grosor - 0.002
    for ob in objs:
        if ob.type != 'MESH' or bpy.data.objects.get(ob.name + "_linea"): continue
        me = ob.data.copy(); me.name = ob.name + "_linea"; me.materials.clear(); me.materials.append(inv); Mw = ob.matrix_world.copy(); Mi = Mw.inverted()
        for p in me.polygons: p.material_index = 0
        for v in me.vertices:
            w = Mw @ v.co
            if w[eje] > lim: w[eje] = lim; v.co = Mi @ w
        cp = bpy.data.objects.new(ob.name + "_linea", me); cp.matrix_world = Mw; (col or bpy.context.scene.collection).objects.link(cp); _solo_camara(cp)
        linea([cp], grosor=grosor, intensidad=intensidad, irregular=irregular, color=color, nombre=nombre); res.append(cp)
    print("PINTADO linea_sobre %s: %d piezas, grosor %.4f m, plano %s=%.3f" % (nombre, len(res), grosor, "xyz"[eje], valor)); return res
def linea_tramo(col, p0, p1, grosor=0.012, intensidad=0.85, color=(0.035, 0.022, 0.018), nombre="pg_linea_tramo", fondo=0.003):

    a, b = Vector(p0), Vector(p1); d = b - a; lon = d.length; ex = d.normalized(); ez = Vector((0, 0, 1)); ey = ez.cross(ex).normalized(); ez = ex.cross(ey)
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free(); me.materials.append(_mat_linea(nombre + "_mat", color, intensidad))
    ob = bpy.data.objects.new(nombre, me); col.objects.link(ob); M = Matrix.Identity(4)
    for i, (e, k) in enumerate(((ex, lon), (ey, fondo), (ez, grosor))):
        for r in range(3): M[r][i] = e[r] * k
    c = (a + b) / 2
    for r in range(3): M[r][3] = c[r]
    ob.matrix_world = M; ob["linea_tramo"] = 1; return _solo_camara(ob)

def _sillares(ml, Mp, ancho, alto, rnd, fondo, paleta, alto_fila, largo, junta, bisel, huecos):
    nf = max(1, int(round(alto / (sum(alto_fila) / 2)))); hf = alto / nf; n = 0
    for r in range(nf):
        z = r * hf; x = -rnd.uniform(0.0, largo[0] * 0.8); libres = [(0.0, ancho)]
        for a, z0, b, z1 in huecos:
            if z + hf * 0.5 > z0 and z + hf * 0.5 < z1: libres = [q for u, v in libres for q in ((u, min(v, a)), (max(u, b), v)) if q[1] - q[0] > 0.04]
        while x < ancho:
            w = rnd.uniform(*largo); x0, x1 = x, x + w; x += w + junta
            for u, v in libres:
                a, b = max(u, x0), min(v, x1)
                if v - b < 0.12: b = v if b > a else b
                if b - a < 0.08: continue
                ml.caja(Mp @ T(((a + b) / 2, rnd.uniform(-0.006, 0.006), z + hf / 2)), (b - a, fondo, hf - junta), varia(rnd.choice(paleta), rnd, 0.06, 0.008), bisel=min(bisel, (hf - junta) * 0.3), seg=3, deg=0.08, canto=0.34, eje=0, rnd=rnd); n += 1
    return n
def prisma(ml, M, pts, y0, y1, color, bisel=0.02, seg=2, canto=0.32, luz=0.18, deg=0.06, rnd=None):
    bm = bmesh.new(); a = [bm.verts.new((x, y0, z)) for x, z in pts]; b = [bm.verts.new((x, y1, z)) for x, z in pts]; n = len(pts); bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): j = (i + 1) % n; bm.faces.new((a[j], a[i], b[i], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); planas = {f.normal.copy().freeze() for f in bm.faces}
    if bisel > 0:
        ed = [e for e in bm.edges if e.calc_face_angle(0.0) > 0.45]; bmesh.ops.bevel(bm, geom=ed, offset=bisel, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0008); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update(); bm.verts.index_update(); M3 = M.to_3x3(); n0 = len(ml.V); W = [M @ v.co for v in bm.verts]; ml.V += W; z0 = min(w.z for w in W); dz = max(1e-4, max(w.z for w in W) - z0); ou = rnd.uniform(0, 50) if rnd else 0.0
    for f in bm.faces:
        nw = (M3 @ f.normal).normalized(); d = nw.dot(LUZ_P); bis = not any(f.normal.dot(p) > 0.9995 for p in planas); k = (1.04 + canto * max(0.0, d) - canto * 0.7 * max(0.0, -d)) if bis else (1 + luz * max(0.0, d) - luz * 0.9 * max(0.0, -d)); ids = [v.index for v in f.verts]; ml.F.append([n0 + i for i in ids])
        for i in ids: g = k * (1 - deg * (1 - (W[i].z - z0) / dz)); ml.C.append((color[0] * g, color[1] * g, color[2] * g, 1.0)); ml.UV.append((W[i].x + ou, W[i].z))
    bm.free()
def placa(ml, M, contorno, huecos, y0, y1, color, z_ref=5.0, abajo=(0.83, 0.85, 0.90), arriba=(1.05, 1.04, 1.01), intrados=0.80):
    from mathutils.geometry import tessellate_polygon
    lazos = [contorno] + list(huecos); P = [p for l in lazos for p in l]; tri = tessellate_polygon([[Vector((x, z, 0.0)) for x, z in l] for l in lazos])
    def c(z, k=1.0): t = z / z_ref; return tuple(color[i] * (abajo[i] + (arriba[i] - abajo[i]) * t) * k for i in range(3)) + (1.0,)
    for y, delante in ((y0, True), (y1, False)):
        n0 = len(ml.V); ml.V += [M @ Vector((x, y, z)) for x, z in P]
        for t in tri:
            a, b, d = [P[i] for i in t]; s = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]); q = list(t) if (s > 0) == delante else list(t)[::-1]; ml.F.append([n0 + i for i in q]); ml.C += [c(P[i][1], 1.0 if delante else 0.7) for i in q]; ml.UV += [(P[i][0], P[i][1]) for i in q]
    for li, l in enumerate(lazos):
        s = sum(l[i][0] * l[(i + 1) % len(l)][1] - l[(i + 1) % len(l)][0] * l[i][1] for i in range(len(l))); L_ = l if (s > 0) == (li == 0) else l[::-1]; n = len(L_)
        for i in range(n):
            a, b = L_[i], L_[(i + 1) % n]; n0 = len(ml.V); ml.V += [M @ Vector(v) for v in ((a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1]))]; ml.F.append([n0, n0 + 1, n0 + 2, n0 + 3]); k = 0.95 if li == 0 else intrados; ml.C += [c(a[1], k), c(a[1], k), c(b[1], k), c(b[1], k)]; ml.UV += [(0, 0)] * 4
def _arco_pt(luz, t, r, apuntado):
    if not apuntado: a = math.pi * (1 - t); R_ = luz / 2 + r; return (R_ * math.cos(a), R_ * math.sin(a))
    Rg = luz * (0.85 if apuntado is True else float(apuntado)); cx = Rg - luz / 2; am = math.acos(cx / Rg); lado = -1 if t <= 0.5 else 1; u = (t if t <= 0.5 else 1 - t) * 2; a = am * u; return (lado * ((Rg + r) * math.cos(a) - cx), (Rg + r) * math.sin(a))
def arco_dovelas(ml, M, luz, z_arranque, grueso, fondo, n, apuntado=False, rnd=None, paleta=None, clave=1.12, sale_clave=0.03, junta=0.010, bisel=0.022, y0=0.0):
    rnd = rnd or random.Random(5); paleta = paleta or PAL["piedra"]; pesos = [1.0] * n; med = n // 2 if n % 2 else None
    if med is not None: pesos[med] = clave
    tot = sum(pesos); t = 0.0
    for i in range(n):
        t0, t1 = t / tot, (t + pesos[i]) / tot; t += pesos[i]; dj = junta / (math.pi * luz / 2) / 2; ex = sale_clave if i == med else 0.0; g = grueso + ex * 1.6; q = 5 if n < 12 else 3
        pts = [_arco_pt(luz, t0 + dj + (t1 - t0 - 2 * dj) * k / (q - 1), 0.0, apuntado) for k in range(q)] + [_arco_pt(luz, t1 - dj * 0.8 - (t1 - t0 - 1.6 * dj) * k / (q - 1), g, apuntado) for k in range(q)]
        prisma(ml, M @ T((0, 0, z_arranque)), pts, y0 - ex + rnd.uniform(-0.004, 0.004), y0 + fondo, varia(rnd.choice(paleta), rnd, 0.06, 0.008), bisel=bisel, seg=3, rnd=rnd)
    return n
def arco_hueco(cx, luz, z0, z_arranque, m=16, apuntado=False):
    return [(cx - luz / 2, z0)] + [(cx + p[0], z_arranque + p[1]) for p in (_arco_pt(luz, k / m, 0.0, apuntado) for k in range(m + 1))] + [(cx + luz / 2, z0)]

def mat_cal(nombre="pg_cal", rug=0.85, borde=0.05, emis=0.12, filo=(0.50, 0.44, 0.40)):
    m = bpy.data.materials.get(nombre)
    if m: return m
    m, nt, N, L = _nt(nombre); out = N("ShaderNodeOutputMaterial"); mx = N("ShaderNodeMixShader"); tr = N("ShaderNodeBsdfTransparent"); df = N("ShaderNodeBsdfDiffuse"); df.inputs["Roughness"].default_value = rug; at = N("ShaderNodeAttribute"); at.attribute_name = "col"; f = N("ShaderNodeAttribute"); f.attribute_name = "cubre"
    L(_rango(nt, f.outputs["Fac"], 0.5 - borde, 0.5 + borde, 0.0, 0.98, True), mx.inputs[0]); mf = N("ShaderNodeMix"); mf.data_type = 'RGBA'; mf.inputs[6].default_value = (*filo, 1.0); mf.inputs[7].default_value = (1, 1, 1, 1); L(_rango(nt, f.outputs["Fac"], 0.60, 0.82, 0.0, 1.0, True), mf.inputs[0]); cc = _por(nt, at.outputs["Color"], mf.outputs[2]); em = N("ShaderNodeEmission"); em.inputs[1].default_value = emis; L(cc, em.inputs[0]); ad = N("ShaderNodeAddShader"); L(cc, df.inputs["Color"]); L(df.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(tr.outputs[0], mx.inputs[1]); L(ad.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); m["painted"] = 1; m["sin_bruma"] = 1; return m
def marcas_cal(col, puntos, largo=0.60, ancho=0.20, doble=(), losas="patio_losas", color=None, desgaste=0.215, alto=0.0035, paso=0.007, semilla=8, nombre="marca_cal", cruz=0.30):

    from mathutils.bvhtree import BVHTree
    lo = bpy.data.objects[losas]; me = lo.data; bvh = BVHTree.FromPolygons([lo.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); arriba = [len(p.vertices) > 6 for p in me.polygons]; color = color or srgb(250, 236, 204); obs = []
    def raya(V, F, C, K, c, ang, la, an, s, gasto):
        ca, sa = math.cos(ang), math.sin(ang); mg = 0.03; nu, nv = int((an + 2 * mg) / paso) + 1, int((la + 2 * mg) / paso) + 1; n0 = len(V); fila = []
        for j in range(nv):
            for i in range(nu):
                u = -an / 2 - mg + i * (an + 2 * mg) / (nu - 1); v = -la / 2 - mg + j * (la + 2 * mg) / (nv - 1); x, y = c[0] + u * ca - v * sa, c[1] + u * sa + v * ca; h = bvh.ray_cast(Vector((x, y, 1.0)), Vector((0, 0, -1))); z = h[0].z if h[0] and arriba[h[2]] else -9.0
                ond = 0.020 * noise.noise(Vector((v * 7.0, s, 0.3))) + 0.008 * noise.noise(Vector((v * 31.0, s, 1.3))); ondv = 0.050 * noise.noise(Vector((u * 30.0, s, 4.1)))
                d = min(an / 2 - abs(u + ond) + 0.4 * ond, la / 2 - abs(v + ondv)); f = 0.5 + max(-0.5, min(0.5, d / 0.045))
                des = 0.56 + 0.34 * noise.noise(Vector((x * 9.0, y * 9.0, s))) + 0.24 * noise.noise(Vector((x * 34.0, y * 34.0, s + 3))) + 0.34 * noise.noise(Vector((u * 75.0, v * 4.0, s + 7))); pisa = math.exp(-(v / (la * 0.26)) ** 2) * 0.03; f = min(f, 0.5 + (des - (gasto - 0.05) - pisa) * 2.2 + 0.06)
                if z < -8: f = 0.0
                fila.append((x, y, z)); K.append(max(0.0, min(1.0, f))); t = 0.96 + 0.10 * noise.noise(Vector((x * 5, y * 5, s + 11))) + 0.26 * noise.noise(Vector((u * 62.0, v * 2.6, s + 13))); C.append((color[0] * t, color[1] * t, color[2] * t * 0.99, 1.0))
        zz = [p[2] for p in fila]
        for j in range(nv):
            for i in range(nu):
                k = j * nu + i
                if zz[k] < -8: ve = [zz[jj * nu + ii] for jj in range(max(0, j - 6), min(nv, j + 7)) for ii in range(max(0, i - 6), min(nu, i + 7)) if zz[jj * nu + ii] > -8]; z = max(ve) if ve else 0.0
                else: z = zz[k]
                V.append((fila[k][0], fila[k][1], z + alto))
        for j in range(nv - 1):
            for i in range(nu - 1):
                a = n0 + j * nu + i
                if max(K[a], K[a + 1], K[a + nu], K[a + nu + 1]) > 0.40: F.append((a, a + 1, a + nu + 1, a + nu))
    for q, (x, y) in enumerate(puntos):
        V, F, C, K = [], [], [], []; s = semilla * 13.7 + q * 5.1; rnd = random.Random(semilla * 100 + q); g = desgaste * rnd.uniform(0.88, 1.12)
        if q in doble:
            for dx in (-0.155, 0.155): raya(V, F, C, K, (x + dx, y), rnd.uniform(-0.03, 0.03), largo, ancho, s + dx * 9, g * 0.80)
            xc = x - 0.155 - ancho / 2 - 0.12 - cruz / 2
            raya(V, F, C, K, (xc, y), math.pi / 4, cruz * 1.5, ancho * 0.55, s + 2, g * 0.6); raya(V, F, C, K, (xc, y), -math.pi / 4, cruz * 1.5, ancho * 0.55, s + 4, g * 0.6)
        else: raya(V, F, C, K, (x, y), rnd.uniform(-0.05, 0.05), largo, ancho, s, g)
        m = bpy.data.meshes.new("%s_%d" % (nombre, q + 1)); m.from_pydata(V, [], F); a = m.color_attributes.new("col", 'FLOAT_COLOR', 'POINT'); a.data.foreach_set("color", np.array(C, np.float32).ravel()); a = m.attributes.new("cubre", 'FLOAT', 'POINT'); a.data.foreach_set("value", np.array(K, np.float32))
        m.materials.append(mat_cal()); m.update(); o = bpy.data.objects.new(m.name, m); col.objects.link(o); o.visible_shadow = False; o["origen"] = "codigo:mundo_suelo"; o["clase"] = "mundo"; obs.append(o)
    print("PINTADO marcas de cal: %d" % len(obs)); return obs

def matas(col, puntos, alto=(0.20, 0.35), semilla=6, nombre="matas", colores=None, luz=None, hojas=(9, 12)):
    rnd = random.Random(semilla); ml = Malla(); colores = colores or [srgb(150, 146, 66), srgb(176, 164, 80), srgb(122, 124, 60)]; Lz = luz or LUZ_P
    for p in puntos:
        p0 = Vector((p[0], p[1], p[2] if len(p) > 2 else 0.0)); h = rnd.uniform(*alto); n = rnd.randint(*hojas)
        for i in range(n):
            a = 6.283 * i / n + rnd.uniform(-0.3, 0.3); ab = rnd.uniform(0.15, 0.62); L_ = h * rnd.uniform(0.72, 1.08); w = rnd.uniform(0.020, 0.032) * (h / 0.28); d = Vector((math.cos(a), math.sin(a), 0)); lado = Vector((-d.y, d.x, 0)); lado = (lado + Vector((1, 0, 0)) * (0.8 if lado.x >= 0 else -0.8)).normalized(); c0 = varia(rnd.choice(colores), rnd, 0.06, 0.012); n0 = len(ml.V); m = 7; ce = []
            for k in range(m):
                t = k / (m - 1); c = p0 + d * (0.02 + L_ * math.sin(ab) * t ** 1.6 * 0.9) + Vector((0, 0, L_ * (t * math.cos(ab * 0.6) - 0.16 * ab * t * t))); an = w * (0.75 + 0.55 * math.sin(math.pi * min(1.0, t * 1.1 + 0.05))) * (1.0 if k < m - 1 else 0.42); ml.V += [c - lado * an, c + Vector((0, 0, 0.006)) + d * 0.006, c + lado * an]; ce.append(t)
            g0 = 0.94 + 0.16 * max(-1.0, min(1.0, d.dot(Vector((Lz.x, Lz.y, 0))) * 1.5))
            for k in range(m - 1):
                for q, gl in ((0, 0.90), (1, 1.08)):
                    ml.F.append([n0 + 3 * k + q, n0 + 3 * k + q + 1, n0 + 3 * k + q + 4, n0 + 3 * k + q + 3])
                    for t in (ce[k], ce[k], ce[k + 1], ce[k + 1]): g = g0 * gl * (0.60 + 0.50 * t); ml.C.append((c0[0] * g, c0[1] * g, c0[2] * g * (1.12 - 0.2 * t), 1.0)); ml.UV.append((0, 0))
    ob = ml.objeto(nombre, col, bpy.data.materials.get("pg_mata") or mat_pintado("pg_mata", 0.9, 0.06, emis=0.18), "codigo:mundo_hierba", wn=False); ob.visible_shadow = False; print("PINTADO matas: %d" % len(puntos)); return ob
def cielo_fondo(sc, ruta_png, x0=-210.0, x1=90.0, y=151.0, alto_m=130.0, ppm=10, nubes=None, en_reflejo=0.45, tope=64.0, alto_col=((62, 96, 172), (72, 110, 184)), nombre="cielo_fondo"):
    cx, an = (x0 + x1) / 2, x1 - x0; nubes = nubes if nubes is not None else [(-60.0, 44.0, 20.0, 6.0), (-86.0, 26.0, 26.0, 8.0), (-16.0, 73.0, 22.0, 6.5), (13.0, 80.0, 16.0, 5.0), (-150.0, 86.0, 44.0, 13.0)]
    im = cielo_png5(ruta_png, an, alto_m, ppm, [(a - cx, b, c, d) for a, b, c, d in nubes], semilla=12, tope=tope, alto_col=alto_col); im.name = nombre
    m, nt, N, L = _nt(nombre); out = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); tx = N("ShaderNodeTexImage"); tx.image = im; tx.extension = 'EXTEND'; lp = N("ShaderNodeLightPath"); L(tx.outputs["Color"], e.inputs["Color"]); L(_op(nt, 'MULTIPLY_ADD', lp.outputs["Is Glossy Ray"], en_reflejo - 1.0, 1.0), e.inputs["Strength"]); L(e.outputs[0], out.inputs[0]); m["sin_bruma"] = 1
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); f = bm.faces.new([bm.verts.new(v) for v in ((x0, y, 0), (x1, y, 0), (x1, y, alto_m), (x0, y, alto_m))])
    for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
    bm.to_mesh(me); bm.free(); me.materials.append(m); ob = bpy.data.objects.new(nombre, me); sc.collection.objects.link(ob); ob["origen"] = "codigo:mundo_cielo"; ob["clase"] = "mundo"
    ob.visible_diffuse = False; ob.visible_shadow = False; ob.visible_transmission = False; ob.visible_volume_scatter = False; return ob
def loma(col, y, alto, color, semilla=1, x0=-190.0, x1=90.0, bruma=None, nombre=None, paso=0.6, campos=None):
    nombre = nombre or "loma_%d" % semilla; bruma = bruma or srgb(196, 200, 224); s = semilla * 17.3
    def h(x): t = 0.5 + 0.5 * (0.70 * math.sin(x * 0.045 + s) + 0.30 * math.sin(x * 0.121 + s * 2.1)) + 0.10 * noise.noise(Vector((x * 0.16, s, 0))); return alto[0] + (alto[1] - alto[0]) * max(0.0, min(1.0, t))
    V, F, C = [], [], []; n = int((x1 - x0) / paso); nb = 28; fr = [k / nb for k in range(nb + 1)]; campo = campos or [(1.0, 1.0, 1.0)]
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; H = h(x)
        for f in fr:
            V.append((x, y + (1 - f) * -3.0, H * f)); q_ = f * H * 0.75 + 0.9 * noise.noise(Vector((x * 0.05, s, 2.0))) + x * 0.018; i_ = int(math.floor(q_)); u_ = q_ - i_; ca = campo[(i_ + int(math.floor(x * 0.045 + i_ * 0.37))) % len(campo)]; b = 0.34 * (1 - f) ** 1.5; seto = 0.72 if (campos and u_ < 0.20) else 1.0
            k = seto * (1.10 if f > 0.94 else 1.0) * (1 + 0.10 * noise.noise(Vector((x * 0.22, f * 7, s + 5)))); C.append(tuple((color[j] * ca[j] * (1 - b) + bruma[j] * b) * k for j in range(3)) + (1.0,))
    q = len(fr)
    for i in range(n):
        for k in range(q - 1): F.append((i * q + k, (i + 1) * q + k, (i + 1) * q + k + 1, i * q + k + 1))
    me = bpy.data.meshes.new(nombre); me.from_pydata(V, [], F); a = me.color_attributes.new("col", 'FLOAT_COLOR', 'POINT'); a.data.foreach_set("color", np.array(C, np.float32).ravel()); me.materials.append(bpy.data.materials.get("pg_loma") or mat_emisor("pg_loma", 0.95)); me.update()
    o = bpy.data.objects.new(nombre, me); col.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; o["origen"] = "codigo:mundo_terreno"; o["clase"] = "mundo"; return o, h

def enlucido(nombre="pg_yeso_viejo", repisa=(3.6, 4.80), base=(0.90, 1.75), esquina=(2.0, 3.1)):
    m = bpy.data.materials.get(nombre)
    if m: return m
    m = mat_pintado(nombre, 0.88, 0.12, punteado=(1.6, 0.06)); nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; bs = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); src = bs.inputs["Base Color"].links[0].from_socket; tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0]); X, Z = _op(nt, 'ABSOLUTE', sp.outputs[0]), sp.outputs[2]
    def ruido(esc, giro=0.0, det=2.0, dis=0.0, mov=0.0):
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = esc; mp.inputs["Rotation"].default_value = (0, giro, 0); mp.inputs["Location"].default_value = (mov, 0, mov); L(tc.outputs["Object"], mp.inputs[0]); q = N("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = 1.0; q.inputs["Detail"].default_value = det; q.inputs["Distortion"].default_value = dis; L(mp.outputs[0], q.inputs["Vector"]); return q.outputs[0]
    def tinte(c, f, a, b): q = N("ShaderNodeMix"); q.data_type = 'RGBA'; q.inputs[6].default_value = (*a, 1); q.inputs[7].default_value = (*b, 1); L(f, q.inputs[0]); return _por(nt, c, q.outputs[2])
    c = tinte(src, _rango(nt, ruido((1.5, 1, 3.4), 0.7, 2.0, 0.9), 0.38, 0.62, 0, 1, True), (0.945, 0.94, 0.945), (1.05, 1.045, 1.03))
    c = tinte(c, _rango(nt, ruido((4.6, 1, 1.5), 0.35, 1.0, 0.4, 7.0), 0.42, 0.62, 0, 1, True), (0.95, 0.945, 0.94), (1.02, 1.02, 1.01))
    c = tinte(c, _rango(nt, ruido((0.55, 1, 0.55), 0, 1.0, 0, 3.0), 0.36, 0.64, 0, 1, True), (0.93, 0.93, 0.98), (1.03, 1.0, 0.93))
    ao = N("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.55; c = tinte(c, _rango(nt, ao.outputs["AO"], 0.42, 0.96, 0, 1, True), (0.75, 0.72, 0.74), (1.03, 1.03, 1.03))
    ch = _op(nt, 'MULTIPLY', _rango(nt, ruido((6.5, 1, 0.45), 0, 2.0, 0, 5.0), 0.46, 0.60, 0, 1, True), _op(nt, 'MULTIPLY', _rango(nt, Z, repisa[0], repisa[1], 0, 1, True), _rango(nt, Z, repisa[1] + 0.05, repisa[1] + 0.10, 1, 0))); c = tinte(c, ch, (1, 1, 1), (0.84, 0.82, 0.82))
    hu = _rango(nt, _op(nt, 'ADD', Z, _op(nt, 'MULTIPLY', ruido((1.8, 1, 0.6), 0, 2.0, 0, 11.0), -0.9)), base[0] - 0.45, base[1] - 0.45, 0, 1, True); c = tinte(c, hu, (0.82, 0.80, 0.83), (1, 1, 1))
    ca = _op(nt, 'ADD', ruido((1.9, 1, 2.3), 0, 3.0, 0.3, 21.0), _op(nt, 'ADD', _op(nt, 'MULTIPLY', _rango(nt, X, esquina[0], esquina[1], 0, 1), 0.07), _op(nt, 'MULTIPLY', _rango(nt, Z, base[0], base[1] + 0.6, 1, 0), 0.09)))
    c = tinte(c, _rango(nt, ca, 0.628, 0.640, 0, 1, True), (1, 1, 1), (1.09, 1.09, 1.08)); c = tinte(c, _rango(nt, ca, 0.646, 0.654, 0, 1, True), (1, 1, 1), (0.71, 0.69, 0.71))
    L(c, bs.inputs["Base Color"])
    if bs.inputs["Emission Color"].links: L(c, bs.inputs["Emission Color"])
    m["pincel"] = 1; return m
def iglesia(col, pos, rz=0.0, ancho=6.8, alto_alero=5.0, alto_hastial=7.0, espadana=None, vanos=None, nave=5.0, grueso=0.80, puerta=None, semilla=61, nombre="iglesia", linea_k=1.8, campana=None):

    global LUZ_P
    es = dict(ancho=3.30, hombro=7.60, pinon=8.70); es.update(espadana or {}); va = dict(luz=0.95, eje=0.70, z0=5.0, arranque=6.55, dov=9); va.update(vanos or {}); M0 = T(pos) @ R(rz, 'Z'); luz0 = LUZ_P; LUZ_P = (M0.to_3x3().inverted() @ luz0).normalized(); I = Matrix.Identity(4)
    rnd = random.Random(semilla); a2, e2 = ancho / 2, es["ancho"] / 2; YE, PI, VI, HI = PAL["yeso"], PAL["piedra"], PAL["viga"], PAL["hierro"]; claro = [PI[0], PI[2], tuple((PI[2][i] + YE[i]) / 2 for i in range(3)), PI[1]]; mado = srgb(118, 78, 54); obs = []; zs = alto_alero + (alto_hastial - alto_alero) * (a2 - e2) / a2
    def ob(ml, suf, mat, **k): o = ml.objeto(nombre + "_" + suf, col, mat, **k); obs.append(o); return o
    try:
        cont = [(-a2, 0.0), (a2, 0.0), (a2, alto_alero), (e2, zs), (e2, es["hombro"]), (0.0, es["pinon"]), (-e2, es["hombro"]), (-e2, zs), (-a2, alto_alero)]
        Z0P, ZA, LP = 0.45, 2.65, 1.90; g1, g2 = 0.28, 0.27; hu = [arco_hueco(0.0, LP + 0.9, 0.02, ZA, 24)] + [arco_hueco(s * va["eje"], va["luz"], va["z0"], va["arranque"], 16) for s in (-1, 1)] + [arco_hueco(s * 2.45, 0.32, 2.50, 3.54, 8) for s in (-1, 1)]
        manchas = [(-2.28, 1.62, 0.40, 0.30), (2.32, 1.46, 0.36, 0.26), (-2.16, 4.42, 0.40, 0.22), (2.28, 4.34, 0.34, 0.24), (1.00, 7.56, 0.17, 0.11), (-1.20, 4.22, 0.21, 0.14)]
        for cx, cz, rx, rz_ in manchas: hu.append([(cx + rx * (1 + 0.42 * noise.noise(Vector((math.cos(q) * 1.6, math.sin(q) * 1.6, cx * 3)))) * math.cos(q), cz + rz_ * (1 + 0.42 * noise.noise(Vector((math.cos(q) * 1.6, math.sin(q) * 1.6, cx * 3 + 9)))) * math.sin(q)) for q in [2 * math.pi * k / 22 for k in range(22)]])
        my = Malla(); placa(my, I, cont, hu, 0.0, grueso, YE, z_ref=es["pinon"]); ob(my, "yeso", enlucido(), wn=False, liso=False)
        mz = Malla(); L0 = a2 - 1.5
        for x0 in (-a2, 1.5): piedras(mz, T((x0 - (0.06 if x0 < 0 else 0), 0.10, 0)), L0 + 0.06, 0.90, rnd, fondo=0.40, alto_fila=(0.27, 0.35), largo=(0.36, 0.74), bisel=0.05); mz.caja(T((x0 + L0 / 2, 0.12, 0.44)), (L0 - 0.02, 0.30, 0.86), tuple(c * 0.55 for c in PI[3]), bisel=0.0, deg=0.0, luz=0.0)
        for s in (-1, 1): piedras(mz, T((s * (a2 - 0.02), 0.12, 0)) @ R(math.pi / 2, 'Z'), grueso - 0.10, 0.90, rnd, fondo=0.22, alto_fila=(0.27, 0.35), largo=(0.36, 0.60), bisel=0.05)
        ob(mz, "zocalo", M_("piedra"))
        ms = Malla(); hq = (alto_alero - 0.92) / 13
        for s in (-1, 1):
            for k in range(13):
                w = (0.55 if k % 2 else 0.35) * rnd.uniform(0.95, 1.06); f = (0.42 if k % 2 else 0.62); ms.caja(T((s * (a2 + 0.022 - w / 2), -0.022 + f / 2, 0.92 + hq * (k + 0.5))), (w, f, hq - 0.012), varia(rnd.choice(PI), rnd, 0.06, 0.008), bisel=0.022, seg=3, deg=0.08, canto=0.34, eje=0, rnd=rnd)
                if f < 0.6: ms.caja(T((s * (a2 + 0.022 - 0.15), 0.43 + (grueso - 0.43) / 2, 0.92 + hq * (k + 0.5))), (0.30, grueso - 0.44, hq - 0.012), varia(rnd.choice(PI), rnd, 0.06, 0.008), bisel=0.022, seg=3, deg=0.08, canto=0.34, eje=1, rnd=rnd)
            n_e = 5; h_e = (es["hombro"] - 0.02 - zs - 0.05) / n_e
            for k in range(n_e): w = 0.30 if k % 2 else 0.20; ms.caja(T((s * (e2 + 0.018 - w / 2), grueso / 2, zs + 0.05 + h_e * (k + 0.5))), (w, grueso + 0.036, h_e - 0.012), varia(rnd.choice(PI), rnd, 0.06, 0.008), bisel=0.02, seg=3, deg=0.08, canto=0.34, eje=0, rnd=rnd)
        ob(ms, "sillares", M_("piedra"))
        md = Malla()
        for im_, (cx, cz, rx, rz_) in enumerate(manchas): piedras(md, T((cx - rx - 0.22, 0.09, cz - rz_ - 0.2)), 2 * rx + 0.44, 2 * rz_ + 0.4, rnd if im_ < 4 else random.Random(90 + im_), fondo=0.10, sillar=True, paleta=[tuple(v * 0.94 for v in c) for c in PI]); md.caja(T((cx, 0.17, cz)), (2 * rx + 0.4, 0.06, 2 * rz_ + 0.36), tuple(c * 0.5 for c in PI[3]), bisel=0.0, deg=0.0, luz=0.0)
        ob(md, "desconchones", M_("piedra"))
        mv = Malla(); mo = Malla()
        for s in (-1, 1):
            Ms = T((s * 2.45, 0, 0)); arco_dovelas(mv, Ms, 0.32, 3.54, 0.17, 0.22, 5, rnd=rnd, y0=-0.028, bisel=0.016)
            for lado in (-1, 1):
                for k in range(4): w = 0.21 if k % 2 else 0.14; mv.caja(Ms @ T((lado * (0.16 + w / 2), 0.08, 2.50 + 0.26 * (k + 0.5))), (w, 0.21, 0.25), varia(rnd.choice(PI), rnd, 0.06, 0.008), bisel=0.018, seg=3, deg=0.06, canto=0.34, eje=0, rnd=rnd)
            mv.caja(Ms @ T((0, 0.04, 2.44)), (0.82, 0.30, 0.11), varia(PI[2], rnd, 0.04), bisel=0.025, seg=3, canto=0.36, rnd=rnd); mo.caja(Ms @ T((0, 0.42, 3.1)), (0.6, 0.05, 1.5), tuple(c * 0.10 for c in VI), bisel=0.0, deg=0.0, luz=0.0)
            for k in (-1, 0, 1): mo.caja(Ms @ T((k * 0.10, 0.20, 3.1)), (0.018, 0.018, 1.30), HI, bisel=0.004, seg=2, canto=0.5)
        VL, VA, VZ, VE = va["luz"], va["arranque"], va["z0"], va["eje"]; hv = (VA - 0.05 - VZ) / 5
        for s in (-1, 1):
            arco_dovelas(mv, T((s * VE, 0, 0)), VL, VA, 0.195, grueso + 0.05, va["dov"], rnd=rnd, y0=-0.025, bisel=0.02)
            for k in range(5): w = 0.30 if k % 2 else 0.20; mv.caja(T((s * (VE + VL / 2 + w / 2 - 0.004), grueso / 2, VZ + hv * (k + 0.5))), (w, grueso + 0.03, hv - 0.012), varia(rnd.choice(PI), rnd, 0.06, 0.008), bisel=0.02, seg=3, deg=0.06, canto=0.34, eje=0, rnd=rnd)
        mach = 2 * VE - VL
        for k in range(5): mv.caja(T((0, grueso / 2, VZ + hv * (k + 0.5))), (mach + 0.008, grueso + 0.03, hv - 0.012), varia(rnd.choice(PI), rnd, 0.06, 0.008), bisel=0.02, seg=3, deg=0.06, canto=0.34, eje=0, rnd=rnd)
        for c0, w in ((0.0, mach + 0.10), (-(VE + VL / 2 + e2) / 2 + 0.02, e2 - VE - VL / 2 + 0.10), ((VE + VL / 2 + e2) / 2 - 0.02, e2 - VE - VL / 2 + 0.10)): mv.caja(T((c0, grueso / 2, VA - 0.01)), (w, grueso + 0.13, 0.09), varia(PI[2], rnd, 0.04), bisel=0.025, seg=3, canto=0.38, rnd=rnd)
        arco_dovelas(mv, T((0, 0, 0)), 0.36, 7.90, 0.09, 0.16, 8, rnd=rnd, y0=-0.025, bisel=0.012, sale_clave=0.0); arco_dovelas(mv, T((0, 0, 7.90)) @ R(math.pi, 'Y'), 0.36, 0.0, 0.09, 0.16, 8, rnd=rnd, y0=-0.025, bisel=0.012, sale_clave=0.0)
        mo.torno(T((0, 0.0, 7.90)) @ R(math.pi / 2, 'X'), [(0.0, 0.0), (0.19, 0.002), (0.19, 0.006), (0.0, 0.007)], tuple(c * 0.62 for c in YE), n=24, luz=0.0)
        ob(mv, "vanos", M_("piedra")); ob(mo, "huecos", M_("liso"))
        me = Malla(); cl = srgb(184, 172, 158)
        for z, u, sal, dentro in ((0.0, 1.70, 1.52, 0.30), (0.15, 1.60, 1.16, 0.30), (0.30, 1.50, 0.80, 0.62)):
            fr = Malla; y0 = -sal; hu_ = 0.40 if z < 0.3 else sal + dentro; me.caja(T((0, (-sal + dentro) / 2 + 0.03, z + 0.06)), (2 * u - 0.06, sal + dentro - 0.06, 0.12), tuple(c * 0.5 for c in PI[3]), bisel=0.0, deg=0.0, luz=0.0)
            filas = [(y0, hu_)] if z < 0.3 else [(y0, 0.52), (y0 + 0.52, hu_ - 0.52)]
            for yf, hf in filas:
                nl = 3 if (yf == y0) else 2; cor = [-u] + sorted(-u + 2 * u * (k + 1) / nl + rnd.uniform(-0.14, 0.14) for k in range(nl - 1)) + [u]
                for a, b in zip(cor[:-1], cor[1:]):
                    if yf > y0: a, b = max(a, -LP / 2 - g1 - g2), min(b, LP / 2 + g1 + g2)
                    c0 = varia(cl, rnd, 0.05, 0.008); me.caja(T(((a + b) / 2, yf + hf / 2, z + 0.075)), (b - a - 0.012, hf - 0.008, 0.15), c0, bisel=0.030, seg=3, deg=0.10, canto=0.36, eje=0, rnd=rnd)
            for s in (-1, 1): me.caja(T((s * (u - 0.22), y0 + 0.40 + (sal - 0.42) / 2, z + 0.075)), (0.44, sal - 0.42, 0.146), varia(cl, rnd, 0.05, 0.008), bisel=0.03, seg=3, deg=0.10, canto=0.36, eje=1, rnd=rnd)
        ob(me, "escalones", bpy.data.materials.get("pg_peldano") or mat_pintado("pg_peldano", 0.5, 0.30, punteado=(2.4, 0.07)))
        mi, mx = Malla(), Malla(); hj = (ZA - 0.10 - Z0P) / 6; arco_dovelas(mi, I, LP, ZA, g1, 0.42, 15, rnd=rnd, y0=0.04); arco_dovelas(mx, I, LP + 2 * g1, ZA, g2, 0.42, 17, rnd=rnd, y0=-0.10, paleta=claro)
        for s in (-1, 1):
            for k in range(6):
                zc = Z0P + hj * (k + 0.5); mi.caja(T((s * (LP / 2 + g1 / 2), 0.25, zc)), (g1, 0.42, hj - 0.012), varia(rnd.choice(PI), rnd, 0.06, 0.008), bisel=0.022, seg=3, deg=0.06, canto=0.34, eje=0, rnd=rnd)
            hx = (ZA - 0.10) / 7
            for k in range(7): mx.caja(T((s * (LP / 2 + g1 + g2 / 2 + 0.002), 0.11, hx * (k + 0.5))), (g2, 0.42, hx - 0.012), varia(rnd.choice(claro), rnd, 0.06, 0.008), bisel=0.022, seg=3, deg=0.06, canto=0.34, eje=0, rnd=rnd)
            cx = s * (LP / 2 + g1 - 0.115); mi.torno(T((cx, -0.065, Z0P)), [(0.0, 0.0), (0.145, 0.0), (0.15, 0.03), (0.15, 0.09), (0.125, 0.12), (0.135, 0.15), (0.108, 0.18), (0.108, 1.72), (0.130, 1.74), (0.130, 1.78), (0.108, 1.80), (0.125, 1.90), (0.0, 1.905)], varia(PI[2], rnd, 0.04), n=22, luz=0.34, deg=0.10)
            mi.caja(T((cx, -0.065, Z0P + 1.98)), (0.27, 0.27, 0.16), varia(PI[2], rnd, 0.04), bisel=0.035, seg=3, canto=0.36, rnd=rnd); mx.caja(T((s * (LP / 2 + (g1 + g2) / 2 + 0.01), 0.07, ZA - 0.05)), (g1 + g2 + 0.10, 0.52, 0.10), varia(PI[2], rnd, 0.04), bisel=0.028, seg=3, canto=0.38, rnd=rnd)
        mq_ = Malla(); mor = tuple(c * 0.55 for c in PI[3])
        for lz, gr, y_, fo in ((LP + 0.05, g1 - 0.05, 0.085, 0.36), (LP + 2 * g1 + 0.05, g2 - 0.05, -0.055, 0.34)):
            arco_dovelas(mq_, I, lz, ZA, gr, fo, 24, rnd=rnd, y0=y_, bisel=0.0, junta=0.0, sale_clave=0.0, clave=1.0, paleta=[mor])
            for s in (-1, 1): mq_.caja(T((s * (lz + gr) / 2, y_ + fo / 2, ZA / 2 + 0.2)), (gr, fo, ZA - 0.42), mor, bisel=0.0, deg=0.0, luz=0.0)
        ob(mq_, "mortero", M_("liso"), wn=False, liso=False); ob(mi, "portada", M_("piedra")); ob(mx, "arquivolta", M_("piedra"))
        mk = Malla(); mk.caja(T((0, 0.72, 2.0)), (3.0, 0.05, 4.0), tuple(c * 0.10 for c in VI), bisel=0.0, deg=0.0, luz=0.0); ob(mk, "fondo_puerta", M_("liso"))
        if puerta is not None:
            d = puerta.dimensions; dd = puerta.data; xs = [v.co.x for v in dd.vertices]; zs_ = [v.co.z for v in dd.vertices]; dd.transform(Matrix.Diagonal((2.22 / (max(xs) - min(xs)), 0.85, (ZA + LP / 2 + 0.03 - Z0P) / (max(zs_) - min(zs_)), 1))); ym = min(v.co.y for v in dd.vertices); dd.transform(T((0, 0.33 - ym, Z0P + 0.004))); puerta.matrix_world = I; puerta.name = nombre + "_puerta"; obs.append(puerta)
        mm = Malla(); Mm = T((0, 0.01, 4.415)) @ R(math.pi / 2, 'X'); mm.torno(Mm, [(0.165, 0.0), (0.165, 0.035), (0.180, 0.055), (0.205, 0.055), (0.222, 0.035), (0.222, 0.0)], PI[2], n=36, luz=0.34, tapas=(False, False)); mm.torno(Mm, [(0.0, 0.012), (0.17, 0.011)], tuple(c * 0.80 for c in PI[0]), n=36, luz=0.0, tapas=(False, False))
        for q in range(4): prisma(mm, T((0, 0, 4.415)) @ R(q * math.pi / 2, 'Y'), [(-0.018, 0.0), (0.018, 0.0), (0.045, 0.135), (-0.045, 0.135)], -0.045, 0.0, PI[2], bisel=0.010)
        ob(mm, "medallon", M_("piedra")); mr = Malla(); cor = [-1.95, -0.70, 0.62, 1.95]
        for a, b in zip(cor[:-1], cor[1:]): mr.caja(T(((a + b) / 2, -0.42 / 2 + 0.03, 4.90)), (b - a - 0.012, 0.48, 0.20), varia(rnd.choice(claro), rnd, 0.05, 0.008), bisel=0.040, seg=3, deg=0.12, canto=0.40, eje=0, rnd=rnd)
        for u in (-1.6, -0.8, 0.0, 0.8, 1.6): prisma(mr, T((u, 0, 0)) @ R(math.pi / 2, 'Z') @ R(math.pi, 'X') @ T((0, 0, -4.80)), [(-0.33, 0.0), (0.02, 0.0), (0.02, 0.155), (-0.14, 0.150), (-0.27, 0.105), (-0.33, 0.045)], -0.085, 0.085, varia(PI[2], rnd, 0.05), bisel=0.016, seg=3)
        fs = math.atan2(zs - alto_alero, a2 - e2); Ls = math.hypot(zs - alto_alero, a2 - e2) + 0.16; fe = math.atan2(es["pinon"] - es["hombro"], e2); Le = math.hypot(es["pinon"] - es["hombro"], e2) + 0.20; mt, mb = Malla(), Malla()
        for s in (-1, 1):
            for ang, L_, x_a, z_a, nf in ((fs, Ls, a2 + 0.14, alto_alero - 0.02, 2), (fe, Le, e2 + 0.17, es["hombro"] + 0.02, 2)):
                ca, sa = math.cos(ang), math.sin(ang)
                for k in range(nf): t = (k + 0.5) / nf * L_; mb.caja(T((s * (x_a - t * ca), grueso / 2, z_a + t * sa)) @ R(s * ang, 'Y'), (L_ / nf - 0.010, grueso + 0.20, 0.13), varia(PI[2], rnd, 0.05), bisel=0.030, seg=3, deg=0.0, canto=0.38, eje=0, rnd=rnd)
                y_ = Vector((-s * ca, 0, sa)); n_ = Vector((s * sa, 0, ca)); x_ = y_.cross(n_); o_ = Vector((s * x_a, grueso / 2 - x_.y * (grueso / 2 + 0.17), z_a)) + n_ * 0.065 - y_ * 0.05; Mt = Matrix((x_, y_, n_)).transposed().to_4x4(); Mt.translation = o_; tejas_escalon(mt, Mt, grueso + 0.34, L_ - 0.36, rnd, tam=(0.27, 0.40, 0.05), paso=(0.28, 0.27), onda=0.04, dv=0.08)
        ob(mb, "cornisa", M_("piedra")); ob(mr, "repisa", M_("piedra")); ob(mt, "tejas", M_("teja"), wn=False, liso=False)
        mc = Malla(); zc = es["pinon"] + 0.11; mc.torno(T((0, -0.21, zc)) @ R(-math.pi / 2, 'X'), [(0.0, 0.0), (0.105, 0.015), (0.115, 0.06), (0.115, grueso + 0.36), (0.105, grueso + 0.41), (0.0, grueso + 0.42)], PAL["teja"][3], n=16, luz=0.34, canto=0.45, canto_color=(0.52, 0.50, 0.50)); mc.caja(T((0, 0.10, zc + 0.12)), (0.26, 0.26, 0.16), varia(PI[2], rnd, 0.04), bisel=0.03, seg=3, canto=0.38, rnd=rnd); ob(mc, "caballete", M_("piedra"))
        mh = Malla(); zb = zc + 0.18; hc = 0.70; mh.caja(T((0, 0.10, zb + hc / 2)), (0.055, 0.045, hc), HI, bisel=0.012, seg=2, canto=0.55); mh.caja(T((0, 0.10, zb + hc * 0.64)), (0.44, 0.045, 0.055), HI, bisel=0.012, seg=2, canto=0.55)
        for p, q in (((0, zb + hc), 0), ((-0.22, zb + hc * 0.64), 0), ((0.22, zb + hc * 0.64), 0)): prisma(mh, T((p[0], 0.10, p[1])), [(-0.052, 0), (0, -0.052), (0.052, 0), (0, 0.052)], -0.03, 0.03, HI, bisel=0.010)
        ob(mh, "cruz", M_("metal"))
        ZY = 6.62; Yc = 0.36; mw = Malla()
        for s in (-1, 1): mw.caja(T((-VE + s * (VL / 2 - 0.05), Yc, ZY - 0.14)), (0.14, 0.18, 0.12), PI[2], bisel=0.02, canto=0.36, rnd=rnd)
        ob(mw, "mensulas", M_("piedra")); eje = bpy.data.objects.new(nombre + "_campana_eje", None); col.objects.link(eje); eje.empty_display_size = 0.2; eje.location = M0 @ Vector((-VE, Yc, ZY)); eje.rotation_euler = (0, 0, rz)
        my_ = Malla(); my_.caja(I, (VL - 0.04, 0.17, 0.17), varia(mado, rnd, 0.05), bisel=0.03, seg=3, canto=0.40, eje=0, rnd=rnd)
        for x in (-0.13, 0.13): my_.caja(T((x, 0, -0.01)), (0.035, 0.185, 0.19), HI, bisel=0.008, seg=2, canto=0.5)
        yu = my_.objeto(nombre + "_campana_yugo", col, M_("madera")); BR = srgb(176, 128, 58); mca = Malla()
        mca.torno(T((0, 0, -0.74)), [(0.262, 0.03), (0.300, 0.0), (0.306, 0.018), (0.296, 0.055), (0.268, 0.085), (0.262, 0.10), (0.268, 0.115), (0.256, 0.135), (0.222, 0.22), (0.196, 0.33), (0.182, 0.44), (0.186, 0.452), (0.180, 0.465), (0.168, 0.53), (0.135, 0.585), (0.085, 0.612), (0.050, 0.62), (0.050, 0.66), (0.0, 0.665)], BR, n=40, deg=0.22, luz=0.42, canto=0.35, canto_color=(0.80, 0.56, 0.26), tapas=(False, True))
        mca.torno(T((0, 0, -0.74)), [(0.262, 0.03), (0.235, 0.10), (0.180, 0.30), (0.150, 0.50), (0.0, 0.57)], tuple(c * 0.30 for c in BR), n=32, luz=0.0, tapas=(False, False)); mca.torno(T((0, 0, -0.80)), [(0.0, 0.0), (0.035, 0.012), (0.045, 0.05), (0.030, 0.09), (0.014, 0.12), (0.012, 0.62)], HI, n=14, luz=0.4)
        if campana: ca_ = bpy.data.objects.new(nombre + "_campana", campana); col.objects.link(ca_)
        else: ca_ = mca.objeto(nombre + "_campana", col, bpy.data.materials.get("pg_bronce") or mat_pintado("pg_bronce", 0.38, 0.55, emis=0.06))
        mcu = Malla(); pts = [(0.13 + 0.03 * math.sin(k * 0.9), (-0.10, -0.24, -0.27, -0.335, -0.345, -0.30, -0.22, -0.15, -0.12, -0.12)[k], -0.06 - 0.17 * k) for k in range(10)]
        for a, b in zip(pts[:-1], pts[1:]): va_, vb_ = Vector(a), Vector(b); mcu.torno(T(va_) @ (vb_ - va_).to_track_quat('Z', 'Y').to_matrix().to_4x4(), [(0.014, 0.0), (0.016, 0.085), (0.014, (vb_ - va_).length + 0.01)], srgb(176, 142, 96), n=8, luz=0.3, tapas=(False, False))
        cu_ = mcu.objeto(nombre + "_cuerda", col, M_("liso"))
        for o in (yu, ca_): o.parent = eje
        obs.append(cu_); cu_.data.transform(T((-VE, Yc, ZY)))
        if nave:
            mn, mnt = Malla(), Malla(); zn, zq = 3.30, 4.85; w2 = a2 - 0.25; mn.caja(T((0, grueso + nave / 2 - 0.02, zn / 2)), (2 * w2, nave, zn), YE, bisel=0.02, deg=0.18, canto=0.1); n0 = len(mn.V); mn.V += [Vector((-w2, grueso + nave - 0.03, zn)), Vector((w2, grueso + nave - 0.03, zn)), Vector((0, grueso + nave - 0.03, zq))]; mn.F.append([n0 + 1, n0, n0 + 2]); mn.C += [(*YE, 1.0)] * 3; mn.UV += [(0, 0)] * 3
            an = math.atan2(zq - zn, w2); Ln = math.hypot(zq - zn, w2) + 0.30
            for s in (-1, 1):
                ca, sa = math.cos(an), math.sin(an); y_ = Vector((-s * ca, 0, sa)); n_ = Vector((s * sa, 0, ca)); x_ = y_.cross(n_); o_ = Vector((s * (w2 + 0.27), grueso + (0.0 if x_.y > 0 else nave + 0.25), zn - 0.10)); Mt = Matrix((x_, y_, n_)).transposed().to_4x4(); Mt.translation = o_; tejas(mnt, Mt, nave + 0.25, Ln, rnd)
                mn.caja(T(Vector((s * (w2 + 0.27), grueso + nave / 2 + 0.12, zn - 0.12)) + y_ * Ln / 2) @ R(s * an, 'Y'), (Ln, nave + 0.25, 0.10), tuple(c * 0.5 for c in PAL["teja"][3]), bisel=0.02, deg=0.0)
                for k in range(8): mn.caja(T((s * (w2 + 0.10), grueso + 0.3 + k * 0.62, zn - 0.10)), (0.24, 0.11, 0.13), varia(VI, rnd), bisel=0.02, canto=0.36, rnd=rnd)
            mnt.torno(T((0, grueso, zq + 0.06)) @ R(-math.pi / 2, 'X'), [(0.0, 0.0), (0.12, 0.02), (0.12, nave + 0.25), (0.0, nave + 0.27)], PAL["teja"][3], n=14, luz=0.30); ob(mn, "nave", M_("yeso")); ob(mnt, "nave_tejas", M_("teja"))
        if linea_k:
            por = {o.name[len(nombre) + 1:]: o for o in obs}; linea([por[k] for k in ("cornisa", "repisa", "cruz", "caballete")], grosor=0.011 * linea_k, nombre="pg_linea_iglesia"); linea([ca_, yu], grosor=0.0075 * linea_k, intensidad=0.85, nombre="pg_linea_campana")
            obs += linea_sobre([por["sillares"], por["vanos"]], 1, 0.0120 * linea_k - 0.006, grosor=0.0060 * linea_k, intensidad=0.80, nombre="pg_linea_iglesia_pared", col=col); obs += linea_sobre([por["arquivolta"]], 1, 0.0150 * linea_k - 0.018, grosor=0.0075 * linea_k, intensidad=0.85, nombre="pg_linea_iglesia_arco", col=col)
            for x0, x1 in ((-a2 - 0.05, -1.5), (1.5, a2 + 0.05)): t = linea_tramo(col, (x0, -0.012, 0.905), (x1, -0.012, 0.905), grosor=0.0075 * linea_k, nombre=nombre + "_linea_zocalo"); obs.append(t)
            for o in obs:
                if o.type == 'MESH' and o.modifiers.get("linea"): o.modifiers["linea"].use_even_offset = False
    finally: LUZ_P = luz0
    bpy.context.view_layer.update()
    for o in obs:
        if o.parent is None: o.matrix_world = M0 @ o.matrix_world
    bpy.context.view_layer.update(); obs += [yu, ca_]; print("PINTADO iglesia: %d objetos, %d caras" % (len(obs), sum(len(o.data.polygons) for o in obs if o.type == 'MESH')))
    return {"M": M0, "C": M0 @ Vector((0, 0, 0)), "n": M0.to_3x3() @ Vector((0, -1, 0)), "u": M0.to_3x3() @ Vector((1, 0, 0)), "F4": M0 @ Vector((VE, -0.05, VZ)), "rollo": M0 @ Vector((0, -0.22, VZ)), "campana_eje": eje, "farol": M0 @ Vector((1.78, 0.0, 2.30)), "objetos": obs}
