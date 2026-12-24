# studio/ - the recipe our published shorts are made with

This folder is the real chain behind the short "The red-hot iron": drawn puppets on flat cards, a world built by code with a painted
finish, one sun plus a sky fill, fire and sparks, shadows, the shot assembly and the render recipe. Blender does the pictures and
always runs in the background: nobody has to open it or know it.

```
python studio.py check        # what is installed, what is missing, in plain words
python studio.py forge        # the worked example, every step, three test stills (frames 0, 42, 100 at 540x960)
python studio.py blank        # a neutral stage with the same light, to look at puppets before a world exists
```

## What you need
- **Blender 5.x** (free: https://www.blender.org/download/). Made and tested on 5.2 LTS. Found through the `BLENDER` environment
  variable, the PATH, or the usual install folders on Windows, macOS and Linux.
- **Node 18+** (draws the puppets) and **Python 3.9+ with `numpy` and `opencv-python`** (measures the cards).
- The first run downloads, once: a small headless browser to turn drawings into PNG (about 100 MB, kept in `puppets/.browser`,
  or set `STUDIO_CHROME` to a Chrome / Edge you already have), four CC0 models from Poly Haven and the pack of six credited models
  (5.6 MB, see `CREDITS.md` at the top of the repository; `STUDIO_FORGE_MODELS` can point at a local copy of the zip).
- A graphics card is optional. The render picks OptiX, CUDA, HIP, oneAPI or Metal when there is one and falls back to the processor.

## The pieces (each folder has its own README with the functions and their parameters)

| Folder | What it builds | Entry |
|---|---|---|
| `puppets/` | The cast: ink-ring heads, bean bodies with painted clothes, ink-stick limbs, ball hands. Cards as PNG + a data file | `node puppets/make.mjs <sheet.ts> --out <folder>` |
| `world/` | Painted materials, flagstones, timber walls, thatch, forge, trees, sky, **the light**; models repainted to match; falling leaves | functions of `painted.py`, `models.py`, `forge_kit.py`, `leaves.py` |
| `fx/` | Fire that loops, embers, sparks, a bar that glows red, steam, water | functions of `fire.py`, `fx_forge.py` |
| `cards/` | The card material (the drawing takes the light of the place) and the double shadow + contact under the feet | `mat_tarjeta`, `sombra_doble`, `contacto_pies` |
| `render/` | The render recipe: device, samples, denoise | `render_recipe.ajustar(...)` |
| `example_forge/` | The worked example: the forge yard and its first shot, with the written direction, the acting data and the approved camera | `python studio.py forge` |
| `blank_stage/` | Plain floor and backdrop with the same light | `python studio.py blank` |

Code names are in Spanish (it is the studio's working code, unchanged so that it rebuilds the same picture): `sol` = sun,
`cielo` = sky, `suelo` = ground, `tarjeta` = card, `sombra` = shadow, `herrero` = blacksmith, `cura` = priest, `rico` = rich man,
`barra` = bar, `fragua` = forge, `brasero` = brazier, `losa` = flagstone, `madera` = wood, `hierro` = iron.

## How the chain goes (what `studio.py forge` runs)

| Step | What happens | Where it lands in the work folder |
|---|---|---|
| `models` | downloads the 10 models | `models/` |
| `cards` | draws the standing cards and the 133 acting frames of the three puppets (two layers each: body, hands) | `cards/` |
| `kit` | Blender repaints the models in the style of the world | `kit_models.blend` |
| `world` | Blender builds the forge yard by code and lights it | `forge_world.blend` |
| `prep` | measures the cards (feet, hands, heads) so they stand, hold and cast shadows correctly | `shot_boxes_*.json`, `shot_heads_*.json` |
| `shot` | puts puppets, bar, fire, sparks and the approved camera in the world | `forge_shot.blend` |
| `render` | renders the frames you ask for | `out/f_####.png` |

Measured from an empty folder, on the processor only: 9 minutes for the three test stills (models 9 s, cards 3 min, kit and world 40 s,
measuring 1.5 min, shot 12 s, render 3 min). With a graphics card the render step drops to under half a minute.

Each step is skipped when its result already exists; `--from <step>` redoes from there, `--only <step>` runs one.
Every scene script takes `key=value` numbers after the command (for example `sol=4.0 cielo=0.55`), so a fix is one number, not a rewrite.

## Making your own short with it
1. Characters: add them to `puppets/cast.ts`, look at them on the blank stage.
2. World: copy `example_forge/world_forge.py`, keep the functions, change what is built. Models go through `world/models.py`.
3. Light: `painted.luz_suave(...)`. Check the ground with `checks/ground_colour.py`.
4. Acting: write the direction first (see `example_forge/DIRECTION.md`), then a sheet like `example_forge/acting/forge_acting.ts`.
5. Nothing through anything: `checks/pass_through.py` on the assembled scene.
6. Camera: the keys in `example_forge/camera_approved.json` show the form; never still, never shaking.
7. First three seconds: `checks/held_pose.py` on a strip, then `checks/side_by_side.py` against your reference frames.
