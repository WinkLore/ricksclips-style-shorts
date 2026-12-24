# render/ - the render recipe

`render_recipe.ajustar(sc, muestras=48, dispositivo="auto", umbral=0.01, minimo=16, filtro=1.1)`
Cycles with adaptive sampling, OpenImageDenoise, persistent data. `dispositivo="auto"` takes the first that works of OptiX, CUDA,
HIP, oneAPI, Metal and falls back to the processor; `"cpu"` forces the processor. Returns what it chose.

| Use | Size | Samples | Time per frame (measured) |
|---|---|---|---|
| look at a still | 540x960 | 20-48 | measured at 48 samples: 50-70 s on a desktop processor, about 3 s on an RTX 3060 Ti (OptiX); same picture |
| final | 1080x1920 | 48 | graphics card recommended |

Always test at 540x960 first. Render three stills (start, peak of the action, end) before a whole shot.
