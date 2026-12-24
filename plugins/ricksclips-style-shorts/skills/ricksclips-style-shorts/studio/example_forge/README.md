# example_forge/ - the worked example: the first shot of "The red-hot iron"

A blacksmith in his yard pulls a glowing bar out of the brazier with his bare hand, lifts it, changes hands and offers it to a rich
man, who steps back; the priest watches. 132 frames (4.4 s), one continuous camera. This is the shot the published short opens
with, rebuilt by `python ../studio.py forge`.

| File | What it is |
|---|---|
| `DIRECTION.md` | the written direction: what each puppet does, when and why, and what the camera does |
| `acting/forge_acting.ts` | that direction as acting data: a few timed keys per body part, per puppet |
| `acting/hook_poses.ts` | the key poses (used to place the brazier at the reach of the hand) |
| `camera_approved.json` | the approved camera, as the numbers the shot script takes |
| `models.json`, `models_forge.py` | the 10 models (brazier, anvil, blacksmith equipment, tongs, water tub, tool set, hammer, bucket, barrel, lantern) and how each is scaled and repainted |
| `world_forge.py` | the yard: flagstones, timber wall with thatch, brick forge, brazier, anvil, tools, maples, houses, sky, sun, rays, leaves |
| `shot_prep.py`, `shot_heads.py` | measure the acting cards (feet, hands, heads) |
| `shot_forge.py` | the shot: cards in the world, the bar in the hand, heat, sparks, shadows, camera, its own checks, render |

## Numbers you can change without rewriting (add them to the command as key=value)
`world_forge.py`: `az`, `el`, `sol`, `cielo`, `expo` (the light) and the layout numbers at its top.
`shot_forge.py`: everything in `camera_approved.json`, plus `em`, `tl`, `kd` (card material), `reflejo` (floor reflection of the
cards), `contacto` (feet contact shadow), `mb=0` (no motion blur); to render: `render=0,42,100 res=540x960 spp=48 device=auto dir=<folder>`.

## What the shot script checks while it builds (read its log, `log/shot.log`)
Puppets whole inside the frame with air at the sides, the bar never across a face, feet on the stones, hands on the bar on every
frame, nothing touching the set, the size of the figure through the move. A line that says a rule is not met is a note to fix.

## A note on the ground colour check
`checks/ground_colour.py` on its own reads this yard's sunlit flagstones as rosy (hue about 40 degrees) and says PINK CAST: the
stones are terracotta on purpose and the shot was approved like that. For this world compare against an approved frame instead
(`--ref`), which is what the check is for when a floor is not meant to be sand.
