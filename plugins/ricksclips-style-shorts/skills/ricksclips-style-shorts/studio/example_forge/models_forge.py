"""models_forge.py - adapts the 10 downloaded models of the forge yard and saves them as one kit: <work>/kit_models.blend + kit_models.json.

    blender -b --factory-startup --python models_forge.py

Each line says: name in the kit, file, where it comes from, author, licence, then how to adapt it (see world/models.py).
Run fetch_models.py with models.json first.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import studio_paths as sp
import models as mk
from models import srgb

PACK = sp.WORK + "/models/forge_models_v1/"; PH = sp.WORK + "/models/polyhaven/"; CC = "CC BY 4.0"
sf = lambda u: "sketchfab:" + u
ph = lambda i, r: (PH + i + "/" + i + "_" + r + ".gltf", "polyhaven:" + i, "Poly Haven", "CC0")
ANVIL = (PACK + "anvil.glb", sf("970427a0aff3465689ac509f4fde9d94"), "crazyshroomz", CC)
EQUIP = (PACK + "blacksmith_equipment.glb", sf("0f358eaab21d4e70836ad855de34c423"), "Mike Farrant", CC)

mk.empezar()
mk.item("brasero", PACK + "brazier.glb", sf("cff29e533e3a4298a5d112cf7bb2558c"), "Sky_Hunter", CC, fam="metal", fija=True, medida=0.78, eje="z", bisel=0.004, redondo=10, pal=srgb(62, 70, 88), canto=0.45, dual=0.0)
mk.item("yunque", *ANVIL, fam="metal", fija=True, liso=1.0, medida=0.62, eje="largo", filtro=lambda n, lo, hi: n > 1000 and lo.z > 0.7)      # only the anvil: no log, straps or wedge
mk.item("tocon_ancho", *EQUIP, fam="madera", fija=True, medida=0.68, eje="largo", filtro=lambda n, lo, hi: lo.x > -0.80 and hi.x < -0.05 and lo.y > -0.95 and hi.y < -0.20 and hi.z < 0.44)      # the wide low stump of the pack
mk.item("tenazas", PACK + "tongs.glb", sf("600aa2be1d3143a5a3257ec4f03a7282"), "Dominick.Navarro", CC, fam="metal", modo="piezas", medida=0.56, eje="largo", mano=True)
mk.item("abrevadero", PACK + "water_tub.glb", sf("13825d1524a7471ca213d39949062846"), "AspectStudios", CC, fam="madera", medida=0.70, eje="z")
mk.item("herramientas", PACK + "tools_set.glb", sf("e543a102465a4fbdb2eb89e3b8d3afb0"), "Thangzy", CC, fam="metal", modo="piezas", medida=1.05, eje="z")
mk.item("martillo", *ph("cross_pein_hammer", "2k"), fam="metal", mano=True, modo="piezas")
mk.item("cubo", *ph("wooden_bucket_01", "2k"), fam="metal", fija=True)
mk.item("barril", *ph("wine_barrel_01", "1k"), fam="metal", fija=True)
mk.item("farol", *ph("wooden_lantern_01", "1k"))
mk.guardar(sp.work("kit_models.blend"), sp.work("kit_models.json"))
