"""fetch_models.py - downloads the free 3D models a scene needs into <work>/models/. Plain Python, no packages.

    python fetch_models.py <manifest.json> [--work <folder>]

The manifest lists two kinds of sources:
  "polyhaven": {"<asset id>": "<1k|2k|4k>", ...}   CC0 models, fetched from Poly Haven's public API  -> models/polyhaven/<id>/<id>_<res>.gltf
  "pack": {"url": ..., "env": ..., "folder": ..., "files": [...]}   one zip of models that carry a credit (CC BY), hosted with the skill's release
                                                                     -> models/<folder>/*.glb + CREDITS.md
For the pack, the environment variable named in "env" wins over the url: it can be a local .zip, a folder already unpacked, or another url.
Files already there are not downloaded again.
"""
import json, os, sys, shutil, zipfile, urllib.request

UA = {"User-Agent": "ricksclips-style-shorts-skill/1.4 (model fetch)"}


def get(url, dest=None):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        data = r.read()
    if dest is None: return data
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest + ".part", "wb") as f: f.write(data)
    os.replace(dest + ".part", dest); return len(data)


def polyhaven(asset, res, root):
    d = os.path.join(root, "polyhaven", asset); main = os.path.join(d, "%s_%s.gltf" % (asset, res))
    files = json.loads(get("https://api.polyhaven.com/files/" + asset))["gltf"][res]["gltf"]; todo = [(files["url"], main, files.get("size"))]
    for rel, inc in files.get("include", {}).items():
        dest = os.path.normpath(os.path.join(d, rel))
        if not dest.startswith(os.path.normpath(d)): raise SystemExit("unsafe path in the Poly Haven answer: " + rel)
        todo.append((inc["url"], dest, inc.get("size")))
    n = 0
    for url, dest, size in todo:
        if os.path.exists(dest) and (size is None or os.path.getsize(dest) == size): continue
        n += get(url, dest)
    print("polyhaven %-22s %s  %s" % (asset, res, "downloaded %.1f MB" % (n / 2 ** 20) if n else "already here")); return main


def pack(spec, root):
    d = os.path.join(root, spec["folder"]); need = [os.path.join(d, f) for f in spec["files"]]
    if all(os.path.exists(p) for p in need): print("pack %s: already here" % spec["folder"]); return d
    src = os.environ.get(spec.get("env", "")) or spec["url"]
    if os.path.isdir(src):
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(src): shutil.copy2(os.path.join(src, f), os.path.join(d, f))
    else:
        z = src
        if src.startswith(("http://", "https://")):
            z = os.path.join(root, "_pack.zip")
            try: print("pack %s: downloading %s (%.1f MB)" % (spec["folder"], src, get(src, z) / 2 ** 20))
            except Exception as e:
                raise SystemExit("Could not download the model pack from %s (%s).\nDownload that file by hand and point %s at it (the .zip or the unpacked folder), then run this again." % (src, e, spec.get("env", "the pack variable")))
        with zipfile.ZipFile(z) as zf:
            for m in zf.infolist():
                name = m.filename.replace("\\", "/")
                if m.is_dir() or name.startswith("/") or ".." in name.split("/"): continue
                parts = name.split("/"); rel = "/".join(parts[1:]) if parts[0] == spec["folder"] and len(parts) > 1 else name
                dest = os.path.join(d, rel); os.makedirs(os.path.dirname(dest), exist_ok=True)
                with zf.open(m) as a, open(dest, "wb") as b: shutil.copyfileobj(a, b)
        if z != src: os.remove(z)
    missing = [os.path.basename(p) for p in need if not os.path.exists(p)]
    if missing: raise SystemExit("the model pack is missing: " + ", ".join(missing))
    print("pack %s: %d models ready (credits: %s)" % (spec["folder"], len(need), os.path.join(d, "CREDITS.md"))); return d


def main():
    a = sys.argv[1:]
    if not a: raise SystemExit(__doc__)
    work = os.path.abspath(a[a.index("--work") + 1] if "--work" in a else os.environ.get("STUDIO_WORK") or "studio_work"); root = os.path.join(work, "models"); os.makedirs(root, exist_ok=True)
    man = json.load(open(a[0], encoding="utf8"))
    for asset, res in man.get("polyhaven", {}).items(): polyhaven(asset, res, root)
    if man.get("pack"): pack(man["pack"], root)
    print("MODELS OK -> " + root)


if __name__ == "__main__": main()
