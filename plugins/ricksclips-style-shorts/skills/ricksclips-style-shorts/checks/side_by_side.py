"""side_by_side.py - puts YOUR stills above the REFERENCE stills at the same size, in one sheet you can look at.

A passing number is not an approval: every frame is judged next to its reference frame, same size, before anyone else sees it.
Works on any project: it only needs still pictures (png / jpg).

  python side_by_side.py --ours a.png b.png c.png --ref r1.png r2.png r3.png --out sheet.jpg
  python side_by_side.py --ours shot_folder --every 15 --out strip.jpg          (contact sheet of a folder: one still every 15)
  options: --width 1400 (maximum width of the sheet), --labels (file names over each tile), --cols N (for a contact sheet)

Top row = ours, bottom row = reference. Tiles keep their proportions; a reference with another shape is cropped around its centre.
It also prints, for each pair, the mean brightness and saturation of both, so a dull or dark frame is named before you look.
Needs: numpy, opencv-python.
"""
import os, sys
try:
    import numpy as np, cv2
except ImportError:
    sys.exit("This check needs two free Python packages. Run:  %s -m pip install numpy opencv-python" % sys.executable)


def read(p):
    im = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
    if im is None: raise SystemExit("cannot read " + p)
    return im


def fit(im, w, h):
    H, W = im.shape[:2]; k = max(w / W, h / H); im = cv2.resize(im, (max(w, round(W * k)), max(h, round(H * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    y = (im.shape[0] - h) // 2; x = (im.shape[1] - w) // 2; return im[y:y + h, x:x + w]


def label(im, text):
    cv2.rectangle(im, (0, 0), (min(im.shape[1], 9 * len(text) + 12), 22), (0, 0, 0), -1); cv2.putText(im, text, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA); return im


def stats(im):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB); return float(lab[..., 0].mean()) * 100 / 255, float(hsv[..., 1].mean()) * 100 / 255


def files(args):
    out = []
    for a in args:
        if os.path.isdir(a): out += [os.path.join(a, f) for f in sorted(os.listdir(a)) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
        else: out.append(a)
    return out


def main():
    a = sys.argv[1:]
    if "--ours" not in a or "--out" not in a: print(__doc__); sys.exit(2)
    def lst(k):
        if k not in a: return []
        i = a.index(k) + 1; j = i
        while j < len(a) and not a[j].startswith("--"): j += 1
        return a[i:j]
    def opt(k, d): return a[a.index(k) + 1] if k in a else d
    ours = files(lst("--ours")); ref = files(lst("--ref")); width = int(opt("--width", 1400)); every = int(opt("--every", 1)); labels = "--labels" in a; out = opt("--out", "sheet.jpg")
    ours = ours[::every]
    if ref:
        n = min(len(ours), len(ref)); ours, ref = ours[:n], ref[:n]; first = read(ours[0]); tw = min(width // n, first.shape[1]); th = round(tw * first.shape[0] / first.shape[1]); rows = []
        for group, tag in ((ours, "ours"), (ref, "reference")):
            rows.append(np.hstack([label(fit(read(p), tw, th), "%s: %s" % (tag, os.path.basename(p))) if labels else fit(read(p), tw, th) for p in group]))
        sheet = np.vstack(rows)
        for p, q in zip(ours, ref):
            (l1, s1), (l2, s2) = stats(read(p)), stats(read(q)); note = ("  <- darker" if l1 < l2 - 5 else "  <- brighter" if l1 > l2 + 5 else "") + ("  <- duller" if s1 < s2 - 5 else "  <- more saturated" if s1 > s2 + 5 else "")
            print("%-28s brightness %4.1f sat %4.1f | %-28s brightness %4.1f sat %4.1f%s" % (os.path.basename(p)[:28], l1, s1, os.path.basename(q)[:28], l2, s2, note))
    else:
        cols = int(opt("--cols", min(len(ours), 8))); first = read(ours[0]); tw = min(width // cols, first.shape[1]); th = round(tw * first.shape[0] / first.shape[1]); tiles = [label(fit(read(p), tw, th), os.path.basename(p)) if labels else fit(read(p), tw, th) for p in ours]
        while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
        sheet = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
    ok, enc = cv2.imencode(os.path.splitext(out)[1] or ".jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 90]); enc.tofile(out); print("sheet %dx%d -> %s  (look at it)" % (sheet.shape[1], sheet.shape[0], out))


if __name__ == "__main__": main()
