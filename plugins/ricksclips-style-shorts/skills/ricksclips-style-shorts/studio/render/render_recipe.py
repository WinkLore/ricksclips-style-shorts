"""render_recipe.py - the render recipe of the studio route (Cycles), for any scene.

    import render_recipe
    name = render_recipe.ajustar(scene, muestras=48, dispositivo="auto")      # returns e.g. "GPU OPTIX" or "CPU"

dispositivo: "auto" picks the first that exists of OptiX, CUDA, HIP, oneAPI, Metal and falls back to the CPU; "cpu" forces the CPU;
             "gpu" is the same as auto.
muestras:    samples per pixel. 48 with adaptive sampling (noise threshold 0.01, at least 16) plus the OpenImageDenoise denoiser fed with
             colour, albedo and normal is the look of the short. 20 is enough for stills. More than 64 only wastes time.
The picture: PNG, 8 bit RGB, Blackman-Harris pixel filter 1.1 px, 24 transparent bounces (cards, fire and haze are stacked transparent planes).
"""
import bpy

ORDER = ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL")


def elegir_dispositivo(quiero="auto"):
    """Turns on the best render device there is. Returns ("GPU", "OPTIX") ... or ("CPU", "CPU")."""
    try: pr = bpy.context.preferences.addons["cycles"].preferences
    except Exception: return "CPU", "CPU"
    if str(quiero).lower() != "cpu":
        for tipo in ORDER:
            try: pr.compute_device_type = tipo
            except TypeError: continue      # this build of Blender does not have it
            try: (pr.refresh_devices if hasattr(pr, "refresh_devices") else pr.get_devices)()
            except Exception: pass
            mias = [d for d in pr.devices if d.type == tipo]
            if mias:
                for d in pr.devices: d.use = d.type == tipo
                return "GPU", tipo
    try: pr.compute_device_type = "NONE"
    except TypeError: pass
    return "CPU", "CPU"


def ajustar(sc, muestras=48, dispositivo="auto", umbral=0.01, minimo=16, filtro=1.1, prefiltro="ACCURATE"):
    donde, tipo = elegir_dispositivo(dispositivo)
    cy = sc.cycles; sc.render.engine = "CYCLES"; cy.device = donde; cy.samples = int(muestras)
    cy.use_adaptive_sampling = True; cy.adaptive_threshold = umbral; cy.adaptive_min_samples = min(int(minimo), int(muestras))
    cy.filter_width = filtro; cy.pixel_filter_type = 'BLACKMAN_HARRIS'
    cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.denoising_prefilter = prefiltro; cy.transparent_max_bounces = 24
    for k, v in (("denoising_quality", "HIGH"), ("denoising_use_gpu", donde == "GPU")):
        if hasattr(cy, k):
            try: setattr(cy, k, v)
            except Exception: pass
    return donde if donde == "CPU" else "GPU " + tipo
