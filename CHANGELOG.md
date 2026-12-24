# Changelog

## v1.4.0

- New `studio/` folder: the recipe our published shorts are made with, portable (Windows, macOS, Linux; no fixed paths). Puppets drawn by code, a painted world built by code, the light, fire and sparks, the card material and the double shadow, shot assembly and the render recipe (OptiX, CUDA, HIP, oneAPI, Metal or the processor, chosen automatically). One command: `python studio/studio.py forge`.
- Worked example `studio/example_forge/`: the first shot of "The red-hot iron" with its written direction, acting data and approved camera. A neutral `blank_stage/` with the same light.
- The ten models of the forge yard are downloaded by script: four CC0 models from Poly Haven and six CC BY 4.0 models in one pack (`forge_models_v1.zip`, in `assets/` of this repository). Authors and links in `CREDITS.md`.
- `PROMPTS.md` opens with "The 7 prompts, in order", each with a quick test by eye; then "after every fix" and the final gate. The earlier prompts are kept below.
- Four checks that work on any project: `checks/side_by_side.py`, `checks/ground_colour.py`, `checks/held_pose.py`, `checks/pass_through.py`.
- `SKILL.md` explains the two routes (fast three.js preview, studio route) and what has to be installed, in plain words.

## v1.3.0

- Hook defaults to the first 150 frames of the rum short (TRAMO1), including the fractional voice timing, acting, barrel contacts and camera path. Select `v1` in Studio or use `--props=v1.json` for tutorial 4. The Blender export stays on the tutorial set.
- Bundled both ships, rock formations, the afternoon HDR environment, textures, Neutral tone mapping, lanterns, sea and distance haze inside the starter.
- Ported the opening's muneco3 rig, paint shader, shine and cylinder profile. Turning the clothes preserves the silhouette.
- Added the lighting recipe, asset credits, Montserrat license and a full-frame comparison script with SSIM and colour measurements for all 150 frames. The collision check now compiles with TypeScript and supports both decks.
