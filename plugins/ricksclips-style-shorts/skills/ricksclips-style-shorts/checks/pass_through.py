"""pass_through.py - "nothing goes through anything", checked in ANY Blender scene (runs in the background, nobody opens Blender).

For every frame it takes each flat puppet card (a one-face plane with a picture on it) and looks for 3D objects that cut through it
WHERE THE DRAWING IS (the transparent part of a card does not count). It reads the picture of that very frame, so an arm that swings
into a post is caught on the frame it happens. Objects listed in also= are checked solid against solid as well.

  blender -b <scene.blend> --python pass_through.py -- [frames=0-131] [step=4] [allow=card:object,...] [ignore=name,...]
                                                       [also=name,...] [feet=4] [min=1.0] [alpha=0.5]

frames / step   which frames to test (default: the scene's own range, every 4th)
allow           pairs that are MEANT to touch: the puppet that holds the bar (allow=p2d_herrero*:barra_hierro). A * at the end matches a prefix.
ignore          objects to leave out (the ground is left out on its own: anything that only touches the lowest `feet` cm of the drawing)
also            3D objects to test against every other 3D object (a hammer, a bucket that is carried)
min             shortest cut, in cm, that counts (default 1.0)
It prints one line per pair that goes through: frames, the longest cut in cm and how high on the card it is (0 % = feet, 100 % = top),
and ends with PASS-THROUGH OK or FAILS n (exit code 1). Fix every line or allow it with a reason; never hide the object.
"""
import bpy, sys, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

A = dict(a.split("=", 1) for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if "=" in a)
sc = bpy.context.scene
if "frames" in A:
    FR = []
    for t in A["frames"].split(","):
        a, b = [int(v) for v in t.split("-")] if "-" in t else (int(t), int(t)); FR += list(range(a, b + 1))
else: FR = list(range(sc.frame_start, sc.frame_end + 1))
FR = FR[::int(A.get("step", 4))]; FEET = float(A.get("feet", 4)) / 100; MIN = float(A.get("min", 1.0)) / 100; ALPHA = float(A.get("alpha", 0.5))
def lst(k): return [v for v in A.get(k, "").split(",") if v]
def match(name, pats): return any(name == p or (p.endswith("*") and name.startswith(p[:-1])) for p in pats)
ALLOW = [tuple(p.split(":")) for p in lst("allow")]; IGNORE = lst("ignore"); ALSO = lst("also")


def picture(ob):
    for s in ob.material_slots:
        if s.material and s.material.use_nodes:
            for n in s.material.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image: return n
    return None
def is_card(ob): return ob.type == 'MESH' and len(ob.data.polygons) == 1 and len(ob.data.vertices) == 4 and picture(ob) is not None
def seen(ob): return ob.type == 'MESH' and not ob.hide_render and ob.visible_camera and len(ob.data.polygons) > 0      # shadow-only helpers do not count

_alpha = {}
def alpha_of(node, frame):
    img = node.image; path = bpy.path.abspath(img.filepath_from_user(image_user=node.image_user) if img.source == 'SEQUENCE' else img.filepath)
    if img.source == 'SEQUENCE':
        import re
        iu = node.image_user; k = min(max(frame - iu.frame_start + 1, 1), max(iu.frame_duration, 1)) + iu.frame_offset; m = re.search(r"(\d+)(\.\w+)$", bpy.path.abspath(img.filepath))
        if m: path = bpy.path.abspath(img.filepath)[:m.start(1)] + str(k).zfill(len(m.group(1))) + m.group(2)
    if path not in _alpha:
        if len(_alpha) > 12: _alpha.clear()
        if not os.path.exists(path): _alpha[path] = None
        else:
            t = bpy.data.images.load(path, check_existing=False); w, h = t.size; k = max(1, max(w, h) // 512); t.scale(max(1, w // k), max(1, h // k)); w, h = t.size
            px = np.empty(w * h * 4, np.float32); t.pixels.foreach_get(px); bpy.data.images.remove(t); _alpha[path] = px.reshape(h, w, 4)[:, :, 3].copy()
    return _alpha[path]

def tris_world(ob, dg):
    e = ob.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); M = e.matrix_world
    v = [M @ q.co for q in me.vertices]; t = [tuple(q.vertices) for q in me.loop_triangles]; e.to_mesh_clear(); return v, t
def box(v): return (Vector((min(p.x for p in v), min(p.y for p in v), min(p.z for p in v))), Vector((max(p.x for p in v), max(p.y for p in v), max(p.z for p in v))))
def boxes_touch(a, b): return all(a[0][k] <= b[1][k] and b[0][k] <= a[1][k] for k in range(3))

cards = [o for o in sc.objects if is_card(o) and seen(o) and not match(o.name, IGNORE)]
solids = [o for o in sc.objects if seen(o) and not is_card(o) and not match(o.name, IGNORE) and len(o.data.polygons) < 400000]
print("PASS-THROUGH %d cards, %d solid objects, %d frames (%d..%d)" % (len(cards), len(solids), len(FR), FR[0], FR[-1]))
static = {}; found = {}
for f in FR:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); geo = {}
    def geom(o):
        if o.name in geo: return geo[o.name]
        key = tuple(round(x, 5) for r in o.matrix_world for x in r); moving = bool(o.modifiers) or bool(o.data.shape_keys) or o.find_armature() is not None
        if not moving and static.get(o.name, (None,))[0] == key: geo[o.name] = static[o.name][1]; return geo[o.name]
        v, t = tris_world(o, dg); g = (v, t, BVHTree.FromPolygons(v, t) if t else None, box(v)); geo[o.name] = g
        if not moving: static[o.name] = (key, g)
        return g
    def near(o, bb):
        bbw = [o.matrix_world @ Vector(c) for c in o.bound_box]; return boxes_touch(box(bbw), bb)
    for c in cards:
        node = picture(c); al = alpha_of(node, f)
        if al is None: continue
        me = c.data; M = c.matrix_world; P = [M @ me.vertices[i].co for i in me.polygons[0].vertices]; uvl = me.uv_layers.active
        UV = [Vector(uvl.data[l].uv) for l in me.polygons[0].loop_indices] if uvl else [Vector(q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))]
        e1, e2 = P[1] - P[0], P[3] - P[0]; n = e1.cross(e2).normalized(); cb = BVHTree.FromPolygons(P, [(0, 1, 2), (0, 2, 3)]); bb = box(P); H = al.shape[0]
        rows = np.where((al > ALPHA).any(axis=1))[0]
        if not len(rows): continue
        height = e2.length; low = rows[0] / H                                        # lowest drawn row, as a fraction of the card (uv v goes up)
        def drawn(p):
            d = p - P[0]; a = d.dot(e1) / e1.length_squared; b = d.dot(e2) / e2.length_squared
            if not (0 <= a <= 1 and 0 <= b <= 1): return None
            uv = UV[0] + (UV[1] - UV[0]) * a + (UV[3] - UV[0]) * b; y = min(H - 1, max(0, int(uv.y * H))); x = min(al.shape[1] - 1, max(0, int(uv.x * al.shape[1])))
            return uv.y if al[y, x] > ALPHA else None
        for o in solids:
            if any(match(c.name, [a]) and match(o.name, [b]) for a, b in ALLOW) or not near(o, bb): continue
            v, t, bvh, _ = geom(o)
            if bvh is None: continue
            cut = 0.0; where = []
            for ti in {b for a, b in cb.overlap(bvh)}:
                q = [v[i] for i in t[ti]]; s = [(p - P[0]).dot(n) for p in q]; pts = []
                for i in range(3):
                    j = (i + 1) % 3
                    if (s[i] > 0) != (s[j] > 0): pts.append(q[i].lerp(q[j], s[i] / (s[i] - s[j])))
                if len(pts) == 2:
                    for k in range(5):
                        y = drawn(pts[0].lerp(pts[1], (k + 0.5) / 5))
                        if y is not None and (y - low) * height > FEET: cut += (pts[1] - pts[0]).length / 5; where.append((y - low) / max(1e-6, rows[-1] / H - low))
            if cut >= MIN:
                r = found.setdefault((c.name, o.name), {"frames": [], "cut": 0.0, "at": 0.0}); r["frames"].append(f)
                if cut > r["cut"]: r["cut"] = cut; r["at"] = float(np.median(where))
    for name in ALSO:
        a = sc.objects.get(name)
        if a is None or not seen(a): continue
        va, ta, ba, bba = geom(a)
        for o in solids:
            if o is a or any(match(a.name, [x]) and match(o.name, [y]) for x, y in ALLOW) or not near(o, bba): continue
            v, t, bvh, _ = geom(o)
            if bvh is not None and ba is not None:
                n_ov = len(ba.overlap(bvh))
                if n_ov > 2:
                    r = found.setdefault((a.name, o.name), {"frames": [], "cut": 0.0, "at": -1.0}); r["frames"].append(f); r["cut"] = max(r["cut"], n_ov / 100.0)

def spans(fr):
    out = []; a = b = fr[0]
    for x in fr[1:]:
        if x - b <= int(A.get("step", 4)): b = x
        else: out.append((a, b)); a = b = x
    out.append((a, b)); return ", ".join("f%d" % a if a == b else "f%d-f%d" % (a, b) for a, b in out)
for (a, b), r in sorted(found.items(), key=lambda kv: -kv[1]["cut"]):
    print("  GOES THROUGH  %-22s x %-28s %s  %s" % (a[:22], b[:28], spans(r["frames"]), ("longest cut %.1f cm at %.0f %% of the figure's height" % (r["cut"] * 100, r["at"] * 100)) if r["at"] >= 0 else "%d touching faces" % round(r["cut"] * 100)))
print("PASS-THROUGH " + ("OK" if not found else "FAILS %d" % len(found)))
sys.stdout.flush(); os._exit(1 if found else 0)
