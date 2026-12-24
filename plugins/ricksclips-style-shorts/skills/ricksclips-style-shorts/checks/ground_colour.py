"""ground_colour.py - measures the colour of the ground in the sun and in the shadow, and flags pink or purple casts.

Rule of the style: the sunlit ground is warm sand / gold; ONLY the shadows lean violet. A ground that is pink or purple in the sun
means the lights are wrong (an orange light plus a blue fill, both weak in green, add up to purple: push them to yellow and cyan).
Works on any still (png / jpg) of any project.

  python ground_colour.py frame.png [more.png ...] [--box x0,y0,x1,y1] [--ref reference.png]

--box is the piece of the picture that is ground, as fractions of the frame (default 0.0,0.62,1.0,1.0: the bottom 38 %).
Sunlit = the brightest third of that piece, shadow = the darkest fifth (very saturated spots such as leaves or fire are left out).
It prints the average colour of both, their hue in CIE Lab (0 = red-pink, 60-100 = sand to gold, 270-330 = violet) and a verdict:
  OK           sunlit hue between 55 and 105 degrees (sand to gold)
  PINK CAST    sunlit hue under 55 degrees (red or pink is winning over yellow)
  PURPLE CAST  sunlit ground with more blue than yellow
  GREY         no colour at all in the sun (chroma under 4): flat light
and for the shadow: violet / warm / grey / blue (blue or grey shadows are a note, not a failure).
Measured on a real case: a ground that "came out pink" read 47 degrees; after the fix (yellower sun, cyan-leaning fill) it read 77.
With --ref the verdict is taken AGAINST THE REFERENCE instead: OK when your sunlit ground is within 12 degrees of hue and 8 of chroma of
the reference frame's ground (use this when the reference world has, on purpose, a floor that is not sand, such as rosy flagstones).
Exit code 1 if any frame fails.
Needs: numpy, opencv-python.
"""
import math, sys
try:
    import numpy as np, cv2
except ImportError:
    sys.exit("This check needs two free Python packages. Run:  %s -m pip install numpy opencv-python" % sys.executable)


def measure(path, box):
    im = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)
    if im is None: raise SystemExit("cannot read " + path)
    H, W = im.shape[:2]; x0, y0, x1, y1 = box; g = im[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]; g = cv2.resize(g, (max(8, g.shape[1] // 2), max(8, g.shape[0] // 2)), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(g.astype(np.float32) / 255.0, cv2.COLOR_BGR2LAB).reshape(-1, 3); rgb = g.reshape(-1, 3)[:, ::-1].astype(np.float32); L = lab[:, 0]; C = np.hypot(lab[:, 1], lab[:, 2])
    calm = C < np.percentile(C, 90)                                   # leaves, embers and reflections of fire are not "the ground"
    hi = calm & (L >= np.percentile(L[calm], 67)); lo = calm & (L <= np.percentile(L[calm], 20)); out = {}
    for name, m in (("sun", hi), ("shadow", lo)):
        a, b = float(lab[m, 1].mean()), float(lab[m, 2].mean()); out[name] = {"rgb": [int(round(v)) for v in rgb[m].mean(0)], "L": float(L[m].mean()), "chroma": math.hypot(a, b), "hue": math.degrees(math.atan2(b, a)) % 360, "a": a, "b": b}
    return out


def verdict_sun(s):
    if s["chroma"] < 4: return "GREY"
    if s["b"] < 0: return "PURPLE CAST"
    if s["hue"] < 55 or s["hue"] > 300: return "PINK CAST"
    if s["hue"] > 105: return "GREEN CAST"
    return "OK"


def name_shadow(s):
    if s["chroma"] < 3: return "grey"
    h = s["hue"]; return "violet" if 270 <= h <= 345 else "blue" if 200 <= h < 270 else "warm" if h < 110 or h > 345 else "green"


def line(tag, path, m, ref=None):
    s, d = m["sun"], m["shadow"]; v = verdict_sun(s)
    if ref is not None:
        dh = abs((s["hue"] - ref["sun"]["hue"] + 180) % 360 - 180); dc = abs(s["chroma"] - ref["sun"]["chroma"]); v = "OK (like the reference)" if dh <= 12 and dc <= 8 else "OFF THE REFERENCE (hue %+.0f, chroma %+.0f)" % (s["hue"] - ref["sun"]["hue"], s["chroma"] - ref["sun"]["chroma"])
    print("%-9s %-24s sun rgb %-15s hue %5.1f chroma %4.1f  %-11s | shadow rgb %-15s hue %5.1f chroma %4.1f (%s)" % (tag, path.replace("\\", "/").split("/")[-1][:24], tuple(s["rgb"]), s["hue"], s["chroma"], v, tuple(d["rgb"]), d["hue"], d["chroma"], name_shadow(d))); return v


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(2)
    box = [float(v) for v in a[a.index("--box") + 1].split(",")] if "--box" in a else [0.0, 0.62, 1.0, 1.0]; ref = a[a.index("--ref") + 1] if "--ref" in a else None
    skip = set()
    for k in ("--box", "--ref"):
        if k in a: skip |= {a.index(k), a.index(k) + 1}
    paths = [p for i, p in enumerate(a) if i not in skip]; bad = 0; R = None
    if ref: R = measure(ref, box); line("reference", ref, R)
    for p in paths:
        v = line("ours", p, measure(p, box), R); bad += not v.startswith("OK")
    print("GROUND " + ("OK" if not bad else "FAILS %d (%s)" % (bad, "your ground is not the colour of the reference's" if R else "sunlit ground must be warm sand or gold; only shadows lean violet"))); sys.exit(1 if bad else 0)


if __name__ == "__main__": main()
