#!/usr/bin/env python3
"""studio.py - one command for the studio route. Blender always runs in the background: nobody has to open it.

    python studio.py check                      what is installed and what is missing, in plain words
    python studio.py forge                      the worked example: the forge-yard shot of "The red-hot iron", all steps, 3 test stills
    python studio.py forge --frames 0-131       the whole shot (132 frames) ...
    python studio.py forge --video              ... and join the frames into forge.mp4 (needs ffmpeg)
    python studio.py blank --cast herrero,cura  a neutral stage (plain floor and backdrop, same light) to look at puppets before a world exists

Options (forge and blank):
    --work DIR      where everything is built (default ./studio_work). Safe to delete; it is rebuilt.
    --out DIR       where the pictures go (default <work>/out)
    --frames LIST   0,42,100 or 0-131 or a mix (default 0,42,100)
    --res WxH       540x960 for tests (default), 1080x1920 for the final
    --samples N     48 (default). 20 is enough to judge a still.
    --device D      auto (default: OptiX > CUDA > HIP > oneAPI > Metal > CPU) or cpu
    --from STEP     start again from this step: models, cards, kit, world, prep, shot, render
    --only STEP     run just this step
    key=value       extra numbers for the scene scripts (for example sol=4.0 or rico_dx=0.3)

Blender is found through the BLENDER environment variable, then the PATH, then the usual install folders (Windows, macOS, Linux).
The forge models pack is downloaded from the assets folder of the skill's repository; STUDIO_FORGE_MODELS can point at a local copy of the zip.
"""
import glob, json, os, re, shutil, subprocess, sys, time
import functools
print = functools.partial(print, flush=True)      # progress shows up at once, also when the output goes to a file

HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, "/")
STEPS = ("models", "cards", "kit", "world", "prep", "shot", "render")


# ---------------------------------------------------------------- finding the tools
def find_blender():
    cands = [os.environ.get("BLENDER"), os.environ.get("STUDIO_BLENDER"), shutil.which("blender")]
    if sys.platform == "win32":
        for base in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"), os.environ.get("LOCALAPPDATA")):
            if base: cands += sorted(glob.glob(os.path.join(base, "Blender Foundation", "Blender*", "blender.exe")), reverse=True)
        cands += sorted(glob.glob("C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe"))
    elif sys.platform == "darwin":
        cands += ["/Applications/Blender.app/Contents/MacOS/Blender", os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender")]
    else:
        cands += ["/usr/bin/blender", "/usr/local/bin/blender", "/snap/bin/blender", "/var/lib/flatpak/exports/bin/org.blender.Blender", os.path.expanduser("~/blender/blender")]
    for c in cands:
        if c and os.path.exists(c): return c
    return None


def blender_version(b):
    try:
        out = subprocess.run([b, "--version"], capture_output=True, text=True, timeout=60).stdout
        m = re.search(r"Blender (\d+)\.(\d+)(?:\.(\d+))?", out); return tuple(int(x or 0) for x in m.groups()) if m else None
    except Exception: return None


def find_node():
    return shutil.which("node")


def has_cv2():
    try:
        import cv2, numpy  # noqa: F401
        return True
    except Exception: return False


def check(quiet=False):
    b = find_blender(); v = blender_version(b) if b else None; n = find_node(); ok = True; lines = []
    if b and v: lines.append("Blender %d.%d.%d  %s%s" % (*v, b, "" if v >= (5, 0) else "   <- older than 5.0: the recipe was made and tested on Blender 5.2 LTS"))
    else: ok = False; lines.append("Blender: NOT FOUND. It is a free download from https://www.blender.org/download/ (install it and run this again; nobody has to open it).\n         If it is installed somewhere unusual, set the BLENDER environment variable to the blender executable.")
    if n: lines.append("Node     %s  %s" % (subprocess.run([n, "-v"], capture_output=True, text=True).stdout.strip(), n))
    else: ok = False; lines.append("Node: NOT FOUND. Install Node 18 or newer from https://nodejs.org/ (it draws the puppet cards).")
    if has_cv2(): lines.append("Python   %s with numpy and opencv" % sys.version.split()[0])
    else: ok = False; lines.append("Python %s is missing packages. Run:  %s -m pip install numpy opencv-python" % (sys.version.split()[0], sys.executable))
    lines.append("ffmpeg   %s" % (shutil.which("ffmpeg") or "not found (only needed for --video and the video checks)"))
    if not quiet or not ok: print("\n".join(lines))
    return ok, b, n


# ---------------------------------------------------------------- running things
class Run:
    def __init__(s, work, blender, node):
        s.work = work; s.blender = blender; s.node = node; s.log = work + "/log"; os.makedirs(s.log, exist_ok=True); s.times = []
        s.env = dict(os.environ, STUDIO_WORK=work, PYTHONIOENCODING="utf-8")

    def cmd(s, name, argv, cwd=None, show=None):
        t = time.time(); log = "%s/%s.log" % (s.log, name)
        with open(log, "w", encoding="utf8", errors="replace") as f:
            r = subprocess.run(argv, cwd=cwd or s.work, env=s.env, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        dt = time.time() - t; s.times.append((name, dt)); txt = open(log, encoding="utf8", errors="replace").read()
        bad = r.returncode != 0 or re.search(r"^Traceback \(most recent call last\)|^Error: Python:", txt, re.M)
        keep = [l[:200] for l in txt.splitlines() if show and re.search(show, l)]
        print("[%-6s] %5.0f s  %s" % (name, dt, "FAILED (see %s)" % log if bad else "ok"))
        for l in (keep[-6:] if not bad else txt.splitlines()[-14:]): print("         " + l[:200])
        if bad: raise SystemExit(1)

    def bl(s, name, script, blend=None, args=(), factory=False, show=None):
        argv = [s.blender, "-b"] + (["--factory-startup"] if factory else ["-y"]) + ([blend] if blend else []) + ["--python", script, "--"] + list(args)
        s.cmd(name, argv, show=show)


def frames_list(spec):
    out = []
    for tr in spec.split(","):
        a, b = [int(v) for v in tr.split("-")] if "-" in tr else (int(tr), int(tr)); out += list(range(a, b + 1))
    return out


def ensure_puppet_tools(r):
    pup = HERE + "/puppets"
    if not os.path.isdir(pup + "/node_modules/esbuild") and not os.path.isdir(HERE + "/../starter/node_modules/esbuild"):
        npm = shutil.which("npm") or "npm"; r.cmd("npm", [npm, "install", "--no-audit", "--no-fund"], cwd=pup)


def make_cards(r, name, sheet, out, extra=(), sheet_args=()):
    r.cmd(name, [r.node, HERE + "/puppets/make.mjs", sheet, "--out", out] + list(extra) + (["--"] + list(sheet_args) if sheet_args else []), show=r"cards ->|drawings described|FAILED|downloading")


# ---------------------------------------------------------------- the forge example
def forge(o):
    ok, b, n = check(quiet=True)
    if not ok: raise SystemExit(2)
    w = o["work"]; r = Run(w, b, n); EX = HERE + "/example_forge"; ACT = "forge_acting"; t0 = time.time()
    first = STEPS.index(o["from"]) if o.get("from") else 0; only = o.get("only")
    def want(step, done):
        if only: return step == only
        if o.get("from"): return STEPS.index(step) >= first
        return not done
    if want("models", os.path.exists(w + "/models/forge_models_v1/brazier.glb") and os.path.exists(w + "/models/polyhaven/wooden_lantern_01/wooden_lantern_01_1k.gltf")):
        r.cmd("models", [sys.executable, HERE + "/world/fetch_models.py", EX + "/models.json", "--work", w], show=r"^polyhaven|^pack|MODELS OK|Could not")
    nf = json.load(open(w + "/cards/%s/accion.json" % ACT, encoding="utf8"))["fotogramas"] if os.path.exists(w + "/cards/%s/accion.json" % ACT) else 0
    if want("cards", nf and len(glob.glob(w + "/cards/%s/*_cuerpo_*.png" % ACT)) == 3 * nf and os.path.exists(w + "/cards/hd_herrero.png") and os.path.exists(w + "/cards/hook/hd_herrero_b_alcance.json")):
        ensure_puppet_tools(r)
        make_cards(r, "cards1", HERE + "/puppets/cards.ts", w + "/cards", sheet_args=["herrero", "cura", "rico"])
        make_cards(r, "cards2", EX + "/acting/hook_poses.ts", w + "/cards/hook", extra=["--no-png"])
        make_cards(r, "cards3", EX + "/acting/forge_acting.ts", w + "/cards/" + ACT)
    if want("kit", os.path.exists(w + "/kit_models.blend")):
        r.bl("kit", EX + "/models_forge.py", factory=True, show=r"^KIT OK")
    if want("world", os.path.exists(w + "/forge_world.blend")):
        r.bl("world", EX + "/world_forge.py", factory=True, args=o["extra"], show=r"^RINCON OK")
    if want("prep", os.path.exists(w + "/shot_heads_%s.json" % ACT)):
        r.cmd("prep", [sys.executable, EX + "/shot_prep.py", ACT], show=r"^PREP OK")
        r.cmd("heads", [sys.executable, EX + "/shot_heads.py", ACT], show=r"^CABEZAS OK")
    if want("shot", os.path.exists(w + "/forge_shot.blend")):
        cam = json.load(open(EX + "/camera_approved.json", encoding="utf8"))["args"]
        r.bl("shot", EX + "/shot_forge.py", blend=w + "/forge_world.blend", args=["ACCION=" + ACT] + ["%s=%s" % kv for kv in cam.items()] + o["extra"], show=r"^P01 (MONTADO|CUADRO|CURA)")
    if want("render", False):
        r.bl("render", EX + "/shot_forge.py", blend=w + "/forge_shot.blend", args=["render=" + o["frames"], "res=" + o["res"], "dir=" + o["out"], "spp=%d" % o["samples"], "device=" + o["device"], "rehacer=1"] + o["extra"], show=r"^P01 RENDER")
        if o.get("video"): video(o["out"], frames_list(o["frames"]), o["out"] + "/forge.mp4")
    print("steps: " + "  ".join("%s %.0f s" % t for t in r.times) + "   total %.0f s" % (time.time() - t0))
    print("pictures: " + o["out"])


def video(folder, frames, dest):
    ff = shutil.which("ffmpeg")
    if not ff: print("ffmpeg not found: frames are in " + folder); return
    subprocess.run([ff, "-v", "error", "-y", "-framerate", "30", "-start_number", str(frames[0]), "-i", folder + "/f_%04d.png", "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "14", dest], stdin=subprocess.DEVNULL)
    print("video: " + dest)


# ---------------------------------------------------------------- the blank stage
def blank(o):
    ok, b, n = check(quiet=True)
    if not ok: raise SystemExit(2)
    w = o["work"]; r = Run(w, b, n); cast = [c for c in o.get("cast", "herrero,cura,rico").split(",") if c]
    if not all(os.path.exists(w + "/cards/hd_%s.png" % c) for c in cast):
        ensure_puppet_tools(r); make_cards(r, "cards", HERE + "/puppets/cards.ts", w + "/cards", sheet_args=cast)
    r.bl("blank", HERE + "/blank_stage/blank_stage.py", factory=True, args=["cast=" + ",".join(cast), "res=" + o["res"], "spp=%d" % o["samples"], "device=" + o["device"], "out=" + o["out"] + "/blank_stage.png"] + o["extra"], show=r"^BLANK")
    print("picture: " + o["out"] + "/blank_stage.png")


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help", "help"): print(__doc__); return
    what = a[0]; o = {"extra": [x for x in a[1:] if "=" in x and not x.startswith("--")]}
    def opt(k, d=None): return a[a.index("--" + k) + 1] if "--" + k in a else d
    o["work"] = os.path.abspath(opt("work", os.environ.get("STUDIO_WORK") or "studio_work")).replace(os.sep, "/"); os.makedirs(o["work"], exist_ok=True)
    o["out"] = os.path.abspath(opt("out", o["work"] + "/out")).replace(os.sep, "/"); o["frames"] = opt("frames", "0,42,100"); o["res"] = opt("res", "540x960")
    o["samples"] = int(opt("samples", 48)); o["device"] = opt("device", "auto"); o["from"] = opt("from"); o["only"] = opt("only"); o["video"] = "--video" in a; o["cast"] = opt("cast", "herrero,cura,rico")
    for k in ("from", "only"):
        if o[k] and o[k] not in STEPS: raise SystemExit("--%s must be one of: %s" % (k, ", ".join(STEPS)))
    if what == "check": raise SystemExit(0 if check()[0] else 2)
    elif what == "forge": forge(o)
    elif what == "blank": blank(o)
    else: raise SystemExit("unknown command %r. Try: python studio.py --help" % what)


if __name__ == "__main__": main()
