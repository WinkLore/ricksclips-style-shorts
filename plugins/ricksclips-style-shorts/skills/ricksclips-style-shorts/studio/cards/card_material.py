import bpy
def mat_tarjeta(nombre, img, em=0.3, tl=0.3, kd=0.62, fuerza=1.0):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    tx = N("ShaderNodeTexImage"); tx.image = img; tx.extension = "CLIP"; tx.interpolation = "Cubic"
    osc = N("ShaderNodeMixRGB"); osc.blend_type = "MULTIPLY"; osc.inputs[0].default_value = 1; osc.inputs[2].default_value = (kd, kd, kd, 1); L(tx.outputs["Color"], osc.inputs[1])
    df = N("ShaderNodeBsdfDiffuse"); tr = N("ShaderNodeBsdfTranslucent"); e = N("ShaderNodeEmission"); e.inputs["Strength"].default_value = fuerza
    L(osc.outputs[0], df.inputs["Color"]); L(osc.outputs[0], tr.inputs["Color"]); L(tx.outputs["Color"], e.inputs["Color"])
    m1 = N("ShaderNodeMixShader"); m1.inputs[0].default_value = tl; L(df.outputs[0], m1.inputs[1]); L(tr.outputs[0], m1.inputs[2])
    m2 = N("ShaderNodeMixShader"); m2.inputs[0].default_value = em; L(m1.outputs[0], m2.inputs[1]); L(e.outputs[0], m2.inputs[2])
    t = N("ShaderNodeBsdfTransparent"); m3 = N("ShaderNodeMixShader"); L(tx.outputs["Alpha"], m3.inputs[0]); L(t.outputs[0], m3.inputs[1]); L(m2.outputs[0], m3.inputs[2])
    out = N("ShaderNodeOutputMaterial"); L(m3.outputs[0], out.inputs[0]); m["sin_bruma"] = 1; return m
