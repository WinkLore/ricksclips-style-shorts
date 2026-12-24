import bpy, math, random
import numpy as np
from mathutils import Vector, Euler

PALETA = [(0.60, 0.05, 0.02), (0.72, 0.10, 0.02), (0.85, 0.22, 0.02), (0.90, 0.36, 0.03), (0.93, 0.55, 0.05), (0.80, 0.16, 0.03), (0.95, 0.66, 0.10)]
CANTIDAD = {"cerca": 1, "media": 6, "fondo": 10}

def _plantilla():
    der = [(0.0, 0.0), (0.20, 0.10), (0.47, 0.02), (0.38, 0.25), (0.60, 0.43), (0.34, 0.45), (0.37, 0.68), (0.17, 0.60), (0.0, 1.0)]
    cont = der + [(-x, y) for x, y in der[-2:0:-1]]; pts = [(0.0, 0.45)] + cont
    V = [(x, y - 0.45, 0.16 * abs(x) - 0.12 * (y - 0.45) ** 2) for x, y in pts]; n = len(cont)
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]; K = [0.88] + [0.97 + 0.18 * math.hypot(x, y - 0.45) for x, y in cont]
    return V, F, K

def material_hoja():
    m = bpy.data.materials.get("hoja_cae") or bpy.data.materials.new("hoja_cae")
    if m.get("hecho"): return m
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "col"; nt.links.new(a.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.55
    nt.links.new(b.outputs[0], o.inputs[0]); m["hecho"] = 1; m["sin_bruma"] = 1
    return m

def _malla(nombre, color, tam):
    V, F, K = _plantilla(); me = bpy.data.meshes.new(nombre); me.from_pydata([(x * tam, y * tam, z * tam) for x, y, z in V], [], F)
    at = me.color_attributes.new("col", 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set("color", np.array([(color[0] * k, color[1] * k, color[2] * k, 0.5) for k in K], np.float32).ravel()); me.update()
    return me

def _trayecto(rnd, p0, f0, viento, suelo, vz, paso=2):
    x, y, z = p0; t = 0.0; dt = paso / 30.0; fase = rnd.uniform(0, 6.283); hz = rnd.uniform(0.55, 1.05); amp = rnd.uniform(0.16, 0.40)
    rumbo = rnd.uniform(0, 6.283); d_rumbo = rnd.uniform(-0.7, 0.7); giro = rnd.uniform(0, 6.283); w_giro = rnd.uniform(-2.4, 2.4)
    voltea = rnd.random() < 0.15; vuelta = 0.0; w_vuelta = rnd.uniform(4, 7) * rnd.choice((-1, 1)); r_f = rnd.uniform(0, 6.283); r_hz = rnd.uniform(0.12, 0.3)
    sal = []; f = f0
    while True:
        zs = suelo(x, y) + 0.012
        if z <= zs or t > 40:
            sal.append((f, Vector((x, y, zs)), Euler((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), giro)))); break
        ph = fase + 6.283 * hz * t; sw = math.sin(ph); cw = math.cos(ph)
        ax = Vector((math.cos(rumbo), math.sin(rumbo), 0)); racha = 0.55 + 0.45 * math.sin(r_f + 6.283 * r_hz * t) + 0.25 * math.sin(1.7 * r_f + 6.283 * r_hz * 2.3 * t)
        cerca_suelo = min(1.0, max(0.0, (z - zs) / 0.5))
        if voltea: tilt = vuelta; vuelta += w_vuelta * dt; vlat = ax * (0.55 * amp * 6.283 * hz * 0.4); vzz = vz * 1.2
        else: tilt = 1.0 * sw * (0.25 + 0.75 * cerca_suelo); vlat = ax * (amp * 6.283 * hz * cw) * cerca_suelo; vzz = vz * (0.42 + 1.1 * cw * cw)
        sal.append((f, Vector((x, y, z)), Euler((tilt * -math.sin(rumbo - giro), tilt * math.cos(rumbo - giro), giro))))
        x += (vlat.x + viento[0] * racha) * dt; y += (vlat.y + viento[1] * racha) * dt; z -= vzz * dt
        rumbo += d_rumbo * dt + rnd.uniform(-0.25, 0.25) * dt * 3; giro += w_giro * dt; t += dt; f += paso
    return sal

def _dist_seg(p, a, b):
    ab = b - a; u = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-6, ab.length_squared))); return (p - (a + ab * u)).length

def sembrar(coleccion, f_ini=1, f_fin=301, camara=(0, -6, 1.5), mira=(0, 0, 1.2), densidad=1.0, viento=(0.45, -0.15), prohibidas=(), suelo=None,
            semilla=7, material=None, paleta=None, nombre="hoja_cae", cantidades=None, fov_h=0.6):
    rnd = random.Random(semilla); suelo = suelo or (lambda x, y: 0.0); material = material or material_hoja(); paleta = paleta or PALETA
    cam = Vector(camara); mir = Vector(mira); eje = (mir - cam); eje.z = 0; D = eje.length; eje.normalize(); lado = Vector((eje.y, -eje.x, 0))
    cant = dict(CANTIDAD); cant.update(cantidades or {}); obs = []; rechazadas = 0; esc = densidad * (f_fin - f_ini) / 300.0
    for banda in ("cerca", "media", "fondo"):
        n = max(1, int(round(cant[banda] * esc))) if cant[banda] else 0
        for i in range(n):
            for intento in range(40):
                if banda == "cerca":
                    d = rnd.uniform(1.2, 2.4); u = rnd.choice((-1, 1)) * rnd.uniform(0.55, 0.95) * d * math.tan(fov_h / 2)
                    p0 = cam + eje * d + lado * u; p0.z = cam.z + rnd.uniform(0.5, 1.2); tam = rnd.uniform(0.085, 0.105); vz = rnd.uniform(0.55, 0.75)
                elif banda == "media":
                    d = D + rnd.uniform(-2.4, 2.4); p0 = cam + eje * d + lado * rnd.uniform(-3.0, 3.0); p0.z = rnd.uniform(2.6, 4.4); tam = rnd.uniform(0.12, 0.15); vz = rnd.uniform(0.5, 0.8)
                else:
                    d = D + rnd.uniform(3.0, 13.0); p0 = cam + eje * d + lado * rnd.uniform(-0.42, 0.42) * d; p0.z = rnd.uniform(3.5, 7.0); tam = rnd.uniform(0.16, 0.22); vz = rnd.uniform(0.5, 0.85)
                dur = p0.z / (vz * 0.95) * 30
                f0 = int(f_ini - dur * 0.7 + (i + rnd.uniform(0.0, 1.0)) * (f_fin - f_ini + dur * 0.6) / n) if banda != "cerca" else int(f_ini + (i + rnd.uniform(0.25, 0.75)) * (f_fin - f_ini) / n - 25)
                tr = _trayecto(rnd, tuple(p0), f0, viento, suelo, vz)
                mal = any(z["f"][0] <= f <= z["f"][1] and _dist_seg(p, Vector(z.get("camara", camara)), Vector(z["centro"])) < z["radio"] + tam for z in prohibidas for (f, p, e) in tr)
                if not mal: break
                rechazadas += 1
            else: continue
            ob = bpy.data.objects.new("%s_%s_%02d" % (nombre, banda, i), _malla("%s_%s_%02d" % (nombre, banda, i), rnd.choice(paleta), tam)); ob.data.materials.append(material)
            coleccion.objects.link(ob); ob["hoja_banda"] = banda
            if tr[0][0] > f_ini:
                ob.hide_render = True; ob.hide_viewport = True; ob.keyframe_insert("hide_render", frame=f_ini); ob.keyframe_insert("hide_viewport", frame=f_ini)
                ob.hide_render = False; ob.hide_viewport = False; ob.keyframe_insert("hide_render", frame=tr[0][0]); ob.keyframe_insert("hide_viewport", frame=tr[0][0])
            for (f, p, e) in tr:
                ob.location = p; ob.rotation_euler = e; ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)
            obs.append(ob)
    print("HOJAS: %d sembradas, %d trayectos rechazados por zonas prohibidas" % (len(obs), rechazadas))
    return obs
