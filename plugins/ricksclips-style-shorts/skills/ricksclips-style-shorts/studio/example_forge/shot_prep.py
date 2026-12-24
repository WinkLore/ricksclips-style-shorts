import sys, os, json
import cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import studio_paths as sp
def leer(ruta): return cv2.imdecode(np.fromfile(ruta, np.uint8), cv2.IMREAD_UNCHANGED)
ACC = sys.argv[1] if len(sys.argv) > 1 else "forge_acting"; AD = sp.WORK + "/cards/%s/" % ACC
j = json.load(open(AD + "accion.json", encoding="utf8")); N = j["fotogramas"]; SY = j["suelo_y_px"]; out = {"accion": ACC, "fotogramas": N, "personajes": {}}
def corridas(m, hueco=10, minimo=18):
    xs = np.where(m)[0]; r = []
    if len(xs) == 0: return r
    a = b = int(xs[0])
    for x in xs[1:]:
        x = int(x)
        if x - b > hueco:
            if b - a >= minimo: r.append((a, b))
            a = x
        b = x
    if b - a >= minimo: r.append((a, b))
    return r
for n in ("herrero", "cura", "rico"):
    L = []
    for f in range(N):
        c = leer(AD + "%s_cuerpo_%03d.png" % (n, f))[..., 3]; m = leer(AD + "%s_manos_%03d.png" % (n, f))[..., 3]
        u = np.maximum(c, m) > 40; ys = np.where(u.any(1))[0]; xs = np.where(u.any(0))[0]
        pies = [round((a + b) / 2.0, 1) for a, b in corridas((c[SY - 7:SY + 12] > 128).any(0))]
        nb, lab, st, cen = cv2.connectedComponentsWithStats((m > 128).astype(np.uint8), 8); bolas = [[round(float(cen[i][0]), 1), round(float(cen[i][1]), 1), round(float(np.sqrt(st[i, cv2.CC_STAT_AREA] / np.pi)), 1)] for i in range(1, nb) if st[i, cv2.CC_STAT_AREA] > 200]
        L.append({"f": f, "caja": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], "bajo_px": int(ys.max()) - SY, "pies": pies, "bolas": bolas})
    out["personajes"][n] = L; print("PREP", n, "caja x %d-%d y %d-%d; tinta bajo el suelo %d-%d px; pies apoyados por fotograma (min/max) %d/%d; bolas en la capa de manos %d-%d" % (min(q["caja"][0] for q in L), max(q["caja"][2] for q in L), min(q["caja"][1] for q in L), max(q["caja"][3] for q in L), min(q["bajo_px"] for q in L), max(q["bajo_px"] for q in L), min(len(q["pies"]) for q in L), max(len(q["pies"]) for q in L), min(len(q["bolas"]) for q in L), max(len(q["bolas"]) for q in L)))
H = j["personajes"]["herrero"]; con = j.get("contacto_f"); con = con if con is not None else [q["f"] for q in H if q.get("agarra")][0]; NP, FP = 133, 22
out["contacto_declarado"] = con; out["dir"] = AD
if N < NP or con != FP:
    des = FP - con; mapa = [min(N - 1, max(0, f - des)) for f in range(NP)]; D2 = sp.WORK + "/cards/%s_remap/" % ACC; os.makedirs(D2, exist_ok=True)
    for viejo_ in os.listdir(D2): os.remove(D2 + viejo_)
    for n in ("herrero", "cura", "rico"):
        for capa in ("cuerpo", "manos"):
            for f, s_ in enumerate(mapa):
                a, b = AD + "%s_%s_%03d.png" % (n, capa, s_), D2 + "%s_%s_%03d.png" % (n, capa, f)
                try: os.link(a, b)
                except OSError: import shutil; shutil.copyfile(a, b)
    j2 = dict(j); j2["fotogramas"] = NP; j2["contacto_f"] = FP; j2["remapeado"] = {"origen": ACC, "fotogramas_origen": N, "contacto_origen": con, "desfase": des}; j2["personajes"] = {n: [dict(j["personajes"][n][s_], f=f) for f, s_ in enumerate(mapa)] for n in j["personajes"]}
    if "cambio_de_mano_f" in j: j2["cambio_de_mano_f"] = [v + des for v in j["cambio_de_mano_f"]]
    json.dump(j2, open(D2 + "accion.json", "w", encoding="utf8")); out["personajes"] = {n: [dict(out["personajes"][n][s_], f=f) for f, s_ in enumerate(mapa)] for n in out["personajes"]}; out["fotogramas"] = NP; out["dir"] = D2; out["remapeado"] = j2["remapeado"]
    print("PREP REMAPEADO: contacto f%d -> f%d (desfase %+d), %d -> %d fotogramas (del f%d en adelante se aguanta el ultimo dibujo): %s" % (con, FP, des, N, NP, N - 1 + des, D2))
json.dump(out, open(sp.work("shot_boxes_%s.json" % ACC), "w", encoding="utf8")); print("PREP OK", ACC, out["fotogramas"], "fotogramas; contacto declarado f%d; tarjetas en %s" % (con, out["dir"]))
