import sys, os, json
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import studio_paths as sp
def leer(ruta): return cv2.imdecode(np.fromfile(ruta, np.uint8), cv2.IMREAD_UNCHANGED)
ACC = sys.argv[1] if len(sys.argv) > 1 else "forge_acting"
cj = json.load(open(sp.WORK + "/shot_boxes_%s.json" % ACC, encoding="utf8")); D = cj["dir"]; N = cj["fotogramas"]; K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45)); sal = {"accion": ACC, "personajes": {}}
for n in ("herrero", "cura", "rico"):
    L = []
    for f in range(N):
        im = leer(D + "%s_cuerpo_%03d.png" % (n, f)); a = im[:, :, 3] > 128; b, g, r = im[:, :, 0].astype(int), im[:, :, 1].astype(int), im[:, :, 2].astype(int)
        blanco = (a & (np.minimum(np.minimum(b, g), r) > 185) & (np.maximum(np.maximum(b, g), r) - np.minimum(np.minimum(b, g), r) < 40)).astype(np.uint8)
        nc, lab, st, _ = cv2.connectedComponentsWithStats(blanco, 8); i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); cx0, cy0, cw, ch = [int(v) for v in st[i, :4]]
        gordo = cv2.morphologyEx(a.astype(np.uint8), cv2.MORPH_OPEN, K)
        tinta = 22; arr = gordo[:cy0 + ch + tinta, max(0, cx0 - cw // 2):cx0 + cw + cw // 2]; ys, xs = np.nonzero(arr)
        hx0, hx1, hy0, hy1 = int(xs.min()) + max(0, cx0 - cw // 2), int(xs.max()) + max(0, cx0 - cw // 2), int(ys.min()), cy0 + ch + tinta
        hx0, hx1 = min(hx0, cx0 - tinta), max(hx1, cx0 + cw + tinta)
        ab = gordo[hy1 + 4:, :]; nc2, lab2, st2, _ = cv2.connectedComponentsWithStats(ab, 8)
        if nc2 > 1:
            j = 1 + int(np.argmax(st2[1:, cv2.CC_STAT_AREA])); jx, jy, jw, jh = [int(v) for v in st2[j, :4]]; jud = [jx, jy + hy1 + 4, jx + jw, jy + hy1 + 4 + jh]
        else: jud = [hx0, hy1, hx1, hy1 + (hy1 - hy0)]
        L.append({"f": f, "cara": [cx0, cy0, cx0 + cw, cy0 + ch], "cabeza": [hx0, hy0, hx1, hy1], "judia": jud})
    sal["personajes"][n] = L; c = np.array([q["cabeza"] for q in L]); j = np.array([q["judia"] for q in L])
    print("CABEZAS %s: cabeza ancho %d-%d px, alto %d-%d px, barbilla y %d-%d; judía y %d-%d a %d-%d" % (n, (c[:, 2] - c[:, 0]).min(), (c[:, 2] - c[:, 0]).max(), (c[:, 3] - c[:, 1]).min(), (c[:, 3] - c[:, 1]).max(), c[:, 3].min(), c[:, 3].max(), j[:, 1].min(), j[:, 1].max(), j[:, 3].min(), j[:, 3].max()))
json.dump(sal, open(sp.work("shot_heads_%s.json" % ACC), "w", encoding="utf8")); print("CABEZAS OK ->", "shot_heads_%s.json" % ACC)
