"""blank_stage.py - a neutral stage to look at puppets before a world exists: plain floor, plain curved backdrop, the SAME light as the forge yard
(warm low sun + strong lilac sky fill), the card material and the double shadow. One still.

    blender -b --factory-startup --python blank_stage.py -- cast=herrero,cura,rico res=540x960 spp=48 device=auto out=<file.png>

It reads the standing cards <work>/cards/hd_<name>.png + .json (made by puppets/cards.ts).
Numbers you can change with key=value: az / el (sun direction and height, degrees), sol (sun strength), cielo (sky fill), sep (metres between
puppets), suelo and fondo as r,g,b 0-255 (floor and backdrop colour), dist (camera distance factor), save=1 (also keep blank_stage.blend).
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import studio_paths as sp
import painted as pg, render_recipe
from painted import srgb
from card_material import mat_tarjeta
from double_shadow import sombra_doble, contacto_pies

P = sp.ARGS; par = sp.par
M_PER_UNIT = 0.0026817      # one drawing unit in metres: the standing blacksmith is 1.75 m tall

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def coleccion(n):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
C_SET, C_CAST, C_LIGHT = coleccion("STAGE"), coleccion("PUPPETS"), coleccion("LIGHT")
def rgb(key, default):
    v = [float(x) for x in P[key].split(",")] if key in P else default; return srgb(*v)

# ---- the light of the forge yard: sun from behind-right, warm; sky fill lilac. Neutral view, no colour preset on top.
SUN, TO_SUN = pg.luz_suave(sc, C_LIGHT, az=par("az", 14.0), el=par("el", 38.0), sol=par("sol", 4.6), cielo_f=par("cielo", 0.48), color_sol=(1.0, 0.87, 0.68), color_cielo=(0.56, 0.60, 1.0), angulo=1.6)

# ---- plain floor and a backdrop that curves up from it (no horizon line)
def plain(name, colour, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs["Base Color"].default_value = (*colour, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = 0.25; return m
def strip(name, prof, mat, half=30.0):
    bm = bmesh.new(); rows = [(bm.verts.new((-half, y, z)), bm.verts.new((half, y, z))) for y, z in prof]
    for k in range(len(rows) - 1): bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0])).smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); ob = bpy.data.objects.new(name, me); C_SET.objects.link(ob); return ob
def stage(depth=9.0, radius=3.0, height=16.0, steps=16):
    cove = [(depth - radius + radius * math.sin(a), radius - radius * math.cos(a)) for a in [math.pi / 2 * k / steps for k in range(steps + 1)]]
    strip("stage_floor", [(-22.0, 0.0), (depth - radius, 0.0)], plain("stage_floor", rgb("suelo", (214, 186, 150)), 0.62))
    back = strip("stage_backdrop", cove + [(depth, height)], plain("stage_backdrop", rgb("fondo", (226, 214, 200)), 0.9)); back.visible_shadow = False     # the sun comes from behind it, as in the yard
stage()

# ---- the puppets: one card each, standing on the floor, facing the camera (cards look towards -Y)
cast = [c for c in P.get("cast", "herrero,cura,rico").split(",") if c]; sep = par("sep", 1.05); cards = []
for i, name in enumerate(cast):
    d = json.load(open(sp.WORK + "/cards/hd_%s.json" % name, encoding="utf8")); img = bpy.data.images.load(sp.WORK + "/cards/hd_%s.png" % name); img.alpha_mode = "STRAIGHT"
    mpp = M_PER_UNIT / d["escala_px_por_unidad"]; W, H, CX, SY = d["ancho"], d["alto"], d["centro_x"], d["suelo_y"]
    x0, x1, z0, z1 = -CX * mpp, (W - CX) * mpp, -(H - SY) * mpp, SY * mpp
    me = bpy.data.meshes.new("p2d_" + name); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); fc = bm.faces.new([bm.verts.new(v) for v in ((x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1))])
    for l, u in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
    bm.to_mesh(me); bm.free(); me.materials.append(mat_tarjeta("p2d_" + name, img, par("em", 0.3), par("tl", 0.27), par("kd", 0.85)))
    ob = bpy.data.objects.new("p2d_" + name, me); C_CAST.objects.link(ob); ob.location = ((i - (len(cast) - 1) / 2) * sep, 0.06 * i, 0.012)      # never two cards in the same plane: one would cut the other; ob["p2d"] = 1; ob["personaje"] = name; cards.append(ob)
    feet = [((q["caja_px"][0] + q["caja_px"][2]) / 2 - CX) * mpp for q in d["piezas"] if q["n"] in ("pie_i", "pie_d")]
    bpy.context.view_layer.update(); contacto_pies(sc, ob, feet)
bpy.context.view_layer.update(); sombra_doble(sc, SUN, cards)

# ---- camera: vertical frame, the group whole with air on both sides, feet at about 62 % of the height
width = (len(cast) - 1) * sep + 1.5; lens = 80.0; dist = par("dist", 1.0) * max(5.5, (width / 2) / math.tan(math.atan(18.0 / lens)) * 1.12)
cd = bpy.data.cameras.new("cam"); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = lens; cd.clip_start = 0.1; cd.clip_end = 300
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); view_h = dist * (36.0 / lens) * 16 / 9; look_z = (0.62 - 0.5) * view_h * 1.0
cam.location = (0.0, -dist, 1.30); cam.rotation_euler = (Vector((0.0, 0.0, look_z)) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam

Wr, Hr = [int(v) for v in P.get("res", "540x960").split("x")]; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = Wr, Hr, 100
dev = render_recipe.ajustar(sc, muestras=int(P.get("spp", 48)), dispositivo=P.get("device", "auto"))
im = sc.render.image_settings
if hasattr(im, "media_type"): im.media_type = "IMAGE"
im.file_format = "PNG"; im.color_mode = "RGB"; out = os.path.abspath(P.get("out", sp.work("out", "blank_stage.png"))); os.makedirs(os.path.dirname(out), exist_ok=True)
if P.get("save") == "1": bpy.ops.wm.save_as_mainfile(filepath=sp.work("blank_stage.blend"), compress=True)
sc.render.filepath = out; bpy.ops.render.render(write_still=True); print("BLANK stage: %d puppets (%s), %s, %dx%d -> %s" % (len(cast), ", ".join(cast), dev, Wr, Hr, out))
