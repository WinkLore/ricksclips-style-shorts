"""Where things live in the studio route. Every Blender script starts with:

    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    import studio_paths as sp

ROOT  = this folder (read only: the recipe).
WORK  = the user's work folder, where every file that gets built goes (models, cards, .blend files, renders).
        It is the STUDIO_WORK environment variable, or ./studio_work when it is not set. studio.py sets it.
ARGS  = the key=value arguments after "--" on the Blender command line.
"""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, "/")
for _d in ("world", "fx", "cards", "render", "example_forge", "blank_stage"):
    _p = ROOT + "/" + _d
    if _p not in sys.path: sys.path.insert(0, _p)

WORK = os.path.abspath(os.environ.get("STUDIO_WORK") or "studio_work").replace(os.sep, "/")
ARGS = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}


def work(*parts, folder=False):
    """Path inside the work folder, with forward slashes; creates the folder it lives in."""
    p = "/".join((WORK,) + tuple(str(q).strip("/") for q in parts))
    os.makedirs(p if folder else os.path.dirname(p), exist_ok=True)
    return p


def par(key, default):
    """A number from the command line (key=value), or its default."""
    return float(ARGS.get(key, default))
