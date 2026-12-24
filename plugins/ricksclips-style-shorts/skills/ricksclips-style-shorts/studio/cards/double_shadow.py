import bpy, bmesh, math
from mathutils import Vector

def sombra_doble(sc, sol, tarjetas=None):
    tarjetas = tarjetas or [o for o in sc.objects if o.get("personaje") and not o.get("proxy_sombra")]
    for o in [o for o in sc.objects if o.get("proxy_sombra")]: bpy.data.objects.remove(o, do_unlink=True)
    if not tarjetas: return []
    al_sol = (sol.matrix_world.to_quaternion() @ Vector((0, 0, 1))).normalized(); rs = math.atan2(al_sol.y, al_sol.x) + math.pi / 2; proxies = []
    for ob in tarjetas:
        ob.visible_shadow = False; rz = ob.rotation_euler.z
        px = bpy.data.objects.new(ob.name + "_sombra", ob.data); (ob.users_collection[0] if ob.users_collection else sc.collection).objects.link(px)
        px.location = ob.location; px.scale = ob.scale; px.rotation_euler = (0, 0, rs + (math.pi if math.cos(rs - rz) < 0 else 0)); px["p2d"] = 1; px["proxy_sombra"] = 1
        px.visible_camera = False; px.visible_glossy = False; px.visible_diffuse = False; px.visible_transmission = False; px.visible_volume_scatter = False; px.visible_shadow = True; proxies.append(px)
    for n in ("sd_mundo", "sd_tarjetas", "sd_bloquean"):
        if n in bpy.data.collections: bpy.data.collections.remove(bpy.data.collections[n])
    cm, ct, cb = [bpy.data.collections.new(n) for n in ("sd_mundo", "sd_tarjetas", "sd_bloquean")]
    for o in sc.objects:
        if o.type not in ("MESH", "CURVE", "SURFACE", "FONT", "META", "VOLUME"): continue
        (ct if o in tarjetas else cm).objects.link(o)
        if o not in proxies: cb.objects.link(o)
    viejo = bpy.data.objects.get("sol_tarjetas")
    if viejo: bpy.data.objects.remove(viejo, do_unlink=True)
    s2 = sol.copy(); s2.data = sol.data.copy(); s2.name = "sol_tarjetas"; s2["p2d"] = 1
    for c in sol.users_collection: c.objects.link(s2)
    sol.light_linking.receiver_collection = cm; s2.light_linking.receiver_collection = ct; s2.light_linking.blocker_collection = cb
    for o in sc.objects:
        if o.type == 'LIGHT' and o not in (sol, s2): o.light_linking.blocker_collection = cb
    print("INFO sombra doble: %d tarjetas, acimut de la copia %.0f grados" % (len(tarjetas), math.degrees(rs))); return proxies

def contacto_pies(sc, ob, dxs, fuerza=0.8, rx=0.13, ry=0.065):
    m = bpy.data.materials.get("p2d_contacto")
    if not m:
        m = bpy.data.materials.new("p2d_contacto"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
        out = N("ShaderNodeOutputMaterial"); mx = N("ShaderNodeMixShader"); tr = N("ShaderNodeBsdfTransparent"); df = N("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0.02, 0.012, 0.016, 1)
        tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-1, -1, 0); mp.inputs["Scale"].default_value = (2, 2, 2)
        gr = N("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"; mul = N("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = fuerza; mul.use_clamp = True
        L(tc.outputs["UV"], mp.inputs[0]); L(mp.outputs[0], gr.inputs[0]); L(gr.outputs[0], mul.inputs[0]); L(mul.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(df.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    rz = ob.rotation_euler.z; hechos = []
    for i, dx in enumerate(dxs):
        me = bpy.data.meshes.new("p2d_c_%s_%d" % (ob.name, i)); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
        fc = bm.faces.new([bm.verts.new(c) for c in ((-rx, -ry, 0), (rx, -ry, 0), (rx, ry, 0), (-rx, ry, 0))])
        for l, u2 in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u2
        bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(me.name, me); (ob.users_collection[0] if ob.users_collection else sc.collection).objects.link(o)
        o.location = (ob.location.x + dx * math.cos(rz), ob.location.y + dx * math.sin(rz), ob.location.z + 0.004); o.rotation_euler = (0, 0, rz); o["p2d"] = 1; o["contacto"] = 1; o.visible_shadow = False; o.visible_glossy = False; hechos.append(o)
    return hechos
