"""held_pose.py - finds statues: stretches where nothing acts, from a strip of stills (no video needed).

Rule of the style: nobody is a statue. Something acts every half second, and there is no gap longer than 12 frames without a gesture.
The camera may be moving, so the check first cancels the camera (it finds how the background moved between two stills and undoes
it); what still changes after that is the acting. Works on any project: it only needs numbered stills.

  python held_pose.py <folder or list of stills in time order> [--step 2] [--max-hold 12] [--box name:x0,y0,x1,y1 ...] [--allow f0-f1,...]

--step      frames (at 30 fps) between one still and the next (default: read from the file names when they are numbered, else 1)
--max-hold  longest stretch, in frames, that may stay still (default 12)
--box       a piece of the frame to watch, as fractions, with a name: one per character (default: the whole frame)
--allow     frame ranges you froze ON PURPOSE (a hold on an impact)
A still pair counts as "held" when under 0.25 % of the watched pixels changed. It prints one row per box (a dot per pair that moves,
an underscore per pair that is held), the longest hold, and FAILS. Exit code 1 if a hold is too long.
Do not fix a hold with camera shake: the camera is cancelled here, so it would not even pass. Add acting.
Needs: numpy, opencv-python.
"""
import os, re, sys
try:
    import numpy as np, cv2
except ImportError:
    sys.exit("This check needs two free Python packages. Run:  %s -m pip install numpy opencv-python" % sys.executable)

W = 360          # working width
THR = 14         # grey levels (0-255) for "this pixel changed"
HELD = 0.0025    # fraction of the box


def read(p):
    im = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_GRAYSCALE)
    if im is None: raise SystemExit("cannot read " + p)
    return cv2.GaussianBlur(cv2.resize(im, (W, round(W * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA), (0, 0), 1.0)


def camera(a, b):
    """2x3 matrix that carries still a onto still b following the background (most of the picture)."""
    orb = cv2.ORB_create(1200); ka, da = orb.detectAndCompute(a, None); kb, db = orb.detectAndCompute(b, None)
    if da is None or db is None or len(ka) < 12 or len(kb) < 12: return np.float32([[1, 0, 0], [0, 1, 0]])
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    if len(m) < 12: return np.float32([[1, 0, 0], [0, 1, 0]])
    M, _ = cv2.estimateAffinePartial2D(np.float32([ka[q.queryIdx].pt for q in m]), np.float32([kb[q.trainIdx].pt for q in m]), method=cv2.RANSAC, ransacReprojThreshold=1.5)
    return np.float32([[1, 0, 0], [0, 1, 0]]) if M is None else M.astype(np.float32)


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(2)
    def opt(k, d): return a[a.index(k) + 1] if k in a else d
    boxes = []; files = []; i = 0
    while i < len(a):
        if a[i] == "--box": n, v = a[i + 1].split(":"); boxes.append((n, [float(x) for x in v.split(",")])); i += 2
        elif a[i] in ("--step", "--max-hold", "--allow"): i += 2
        elif os.path.isdir(a[i]): files += [os.path.join(a[i], f) for f in sorted(os.listdir(a[i])) if f.lower().endswith((".png", ".jpg", ".jpeg"))]; i += 1
        else: files.append(a[i]); i += 1
    if len(files) < 3: raise SystemExit("give at least 3 stills in time order")
    nums = [re.findall(r"(\d+)(?=\.[A-Za-z]+$)", os.path.basename(f)) for f in files]; nums = [int(n[0]) for n in nums] if all(nums) else list(range(len(files)))
    step = int(opt("--step", 0)) or None
    frames = nums if step is None else [k * step for k in range(len(files))]
    maxh = int(opt("--max-hold", 12)); allow = [tuple(int(x) for x in r.split("-")) for r in opt("--allow", "").split(",") if r]
    boxes = boxes or [("frame", [0.0, 0.0, 1.0, 1.0])]; ims = [read(f) for f in files]; H = ims[0].shape[0]; rows = {n: [] for n, _ in boxes}
    for k in range(len(ims) - 1):
        M = camera(ims[k], ims[k + 1]); w = cv2.warpAffine(ims[k], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); ok = cv2.warpAffine(np.full((H, W), 255, np.uint8), M, (W, H)) > 250
        d = (cv2.absdiff(w, ims[k + 1]) > THR) & ok; d = cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
        for n, (x0, y0, x1, y1) in boxes:
            q = d[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]; rows[n].append(float(q.mean()) if q.size else 0.0)
    bad = 0; print("%d stills, frames %d-%d; a hold may last %d frames" % (len(files), frames[0], frames[-1], maxh))
    for n, _ in boxes:
        r = rows[n]; held = [v < HELD for v in r]; runs = []; k = 0
        while k < len(held):
            if held[k]:
                j = k
                while j < len(held) and held[j]: j += 1
                f0, f1 = frames[k], frames[j]; free = any(f0 >= a0 and f1 <= a1 for a0, a1 in allow)
                if f1 - f0 > maxh and not free: runs.append((f0, f1))
                k = j
            else: k += 1
        longest = max([frames[j] - frames[i] for i in range(len(held)) for j in range(i + 1, len(held) + 1) if all(held[i:j])] or [0])
        print("  %-10s %s  longest hold %d f  moving %.0f %% of the pairs  %s" % (n[:10], "".join("_" if h else "." for h in held), longest, 100 * (1 - sum(held) / len(held)), "STATUE " + ", ".join("f%d-f%d" % t for t in runs) if runs else "ok")); bad += len(runs)
    print("HELD POSE " + ("OK" if not bad else "FAILS %d (add acting there: a gesture, a reaction, a blink; never a camera shake)" % bad)); sys.exit(1 if bad else 0)


if __name__ == "__main__": main()
