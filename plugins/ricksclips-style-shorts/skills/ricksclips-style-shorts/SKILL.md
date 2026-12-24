---
name: ricksclips-style-shorts
description: Make vertical animated story shorts (1080x1920, 30 fps, ~60 s) in the Ricks Clips style - flat 2D card characters with bean heads inside a lit, painted 3D world - with Remotion + three.js, using a measured 8-step workflow, the 7 prompts in order, the studio recipe of our published shorts (Blender in the background), and automatic checks (still-frame meter, smooth-camera test, collision check). Use when the user wants a Ricks Clips style short, a cartoon history/story short with 2D characters in 3D, or asks to measure, build, direct, check or fix such a short.
---

# Ricks Clips style shorts (Remotion + three.js)

You are building a short where every frame is code: the world, the characters, the acting and the camera.
The look: flat 2D card characters (bean heads, ink outline, white luminous faces with a fixed shine) inside a
painted 3D world with real warm lights, violet shadows, fog by distance and dust in the light.

**The one idea that makes it work:** every mistake becomes a check that runs before a human sees the video.
A passing number is NOT an approval: always look at the frames next to the reference at the same size.

## Two routes (tell the user which one you are on)
| | Fast preview | Studio route |
|---|---|---|
| What | Remotion + three.js (`starter/`). Frames in seconds, good to block a story and try acting | `studio/`: **the recipe our published shorts are made with** (drawn puppets on cards, a world built by code with a painted finish, real light, fire and sparks). Blender makes the pictures **in the background; the user never opens it** |
| Use it for | first drafts, timing against the voice, the starter exercise | the look of the finished short; the worked example is the first shot of "The red-hot iron" |
| Start | `cd starter && npm install` | `python studio/studio.py check`, then `python studio/studio.py forge` |

**What the user has to install, in plain words:** Blender, a free download from blender.org (just install it, never open it), and
Node. Everything else you set up yourself: Python packages (`pip install numpy opencv-python`), the puppet tools (`studio.py` runs
`npm install` and fetches a small headless browser the first time) and the 3D models (downloaded by script, credited in CREDITS.md).
Run `python studio/studio.py check` and tell the user, without jargon, only what is missing. No graphics card is needed: the render
falls back to the processor (slower, same picture). Test at 540x960 first, always.

**The order of the 7 prompts matters.** `PROMPTS.md` opens with "The 7 prompts, in order": characters, world, light, acting,
nothing goes through anything, camera, the first three seconds. They build on each other; do one, do its quick test, then the next.
After every fix, write the rule in NOTES.md and, if it can be measured, add a check. Finish with the gate.

## What is in this folder
| Path | What |
|---|---|
| `PROMPTS.md` | The exact prompts for every step, and the correction prompts. Read it with the user at the start. |
| `reference/STYLE_NUMBERS.md` | Measured targets: colour, light, framing, acting timing, camera. Use these numbers, not taste. |
| `reference/FINAL_LOOK.md` | Reproduce TRAMO1, its afternoon light, cloth projection and shine. Check the 150 frame pairs. |
| `reference/GATE.md` | The single gate: 27 rows a shot must pass before anyone sees it. |
| `templates/` | `ONE_SHEET.md` (the shot table), `NOTES.md` (numbered list of every note), `DIRECTION.md` (how to write a gag). |
| `starter/` | Remotion + three.js. The five-second rum opening lives in `src/opening/`. The four-second tutorial uses `puppet.ts`, `world.ts`, `assets/deck.glb`, `anim.ts`, `direction.ts` and `Shot.tsx`. |
| `checks/still_frame.py` | Still-frame meter: how much the picture changes every 0.5 s, against the reference. |
| `checks/smooth_camera.py` | Smooth-camera test: one bell per move, no shakes, no sudden zooms, never dead. |
| `starter/checks/collisions.ts` | Collision check on every frame without rendering (props, hands, bodies). |
| `studio/` | **Studio route.** `studio.py` (one command), `puppets/`, `world/` (+ the light), `fx/`, `cards/`, `render/`, `example_forge/` (worked example with direction, acting and approved camera), `blank_stage/`. Each piece has a short README with its functions and parameters. Start at `studio/README.md`. |
| `checks/side_by_side.py` | Your stills above the reference stills, same size, one sheet to look at. Works on any project. |
| `checks/ground_colour.py` | Ground in sun and in shadow: flags pink or purple casts (sunlit ground is warm sand or gold; only shadows lean violet). |
| `checks/held_pose.py` | Finds statues from a strip of stills, with the camera cancelled. |
| `checks/pass_through.py` | Nothing goes through anything, in any Blender scene (cards against objects, frame by frame). |
| `blender/` | Blender (pro) route: `build_shot.py` rebuilds the tutorial shot from `direction.json` and renders it in Cycles, headless. |

The default look is `final`. Its camera and lights follow the film. Adjust `bodyTurn` to turn the captain’s clothes. The `lampX` and `cameraAngle` controls belong to `v1`. For tutorial 4 select `v1` in Studio or append `--props=v1.json` to a render.

Setup: Node 18+, `cd starter && npm ci`, preview with `npx remotion studio`, render with
`npx remotion render Hook out/hook.mp4`. Checks need Python 3 with `numpy opencv-python` and ffmpeg on PATH.

## The workflow (8 steps). Do them in order; never skip the checks.

### 1. Measure who you copy
- Ask the user for 10-30 reference shorts on disk (they download them; never stream-watch).
- Extract FULL frames (not crops) for every kind of shot the story needs: close faces, the main room, night, trees, crowds.
- Measure brightness, colour and shadow darkness (`reference/STYLE_NUMBERS.md` has the method and our numbers).
- Run `python checks/still_frame.py ref <folder>` once to get the motion thresholds from their hooks.
- From now on every frame you make is judged NEXT TO THEIRS at the same size. If it does not hold up there, the user never sees it.
- Copy HOW they do things (counts, light, timing), never their characters, scripts, shots or gags.
- Example of measuring saving work: a "royal court of 40 servants" is, in the reference, 3 characters and one uniform copied. Build one and copy it.

### 2. One sheet per short
- Turn the script into ONE table (`templates/ONE_SHEET.md`): every shot, what we see, and the WORD each gag lands on.
- Anchor gags to words, not seconds: when the final voice arrives, only the word-timing file changes and every gag slides to its word.
- Fit the script to the user's natural voice speed; do not speed the voice up more than 2-3 %.
- Keep `NOTES.md`: a numbered list of EVERY note the user gives. Every frame is checked against all of it before the user sees it. Add each new note the moment it is given.
- Split the roles if you can: one Claude writes direction and reviews; another builds. The reviewer gets only the render and the reference frame, never the builder's excuses.

### 3. Build the world once
- Nobody models by hand: every pillar, lamp and tile is a small function (`starter/src/world.ts`). The next video reuses every piece.
- Colour first: neutral tone mapping (ACES greys painted colours) and no single tint over the whole scene (our rum short's version one had both).
- Light is the hard part. Lamps must be REAL lights: each one throws a warm pool and a real shadow. Shadows lean violet, never grey or blue-black.
- When it looks flat, do not ask for tweaks. Ask: "what do they do that we don't?" and measure it.
- One shared finishing pass: fog only by distance, dust floating in the light, painted textures with 3-5 tones, worn edges, dirt in corners. Nothing flat, nothing plastic.
- Key story objects are checked against real photos. If it does not match the photo, it does not go in.
- Closed sets: no wall ever ends inside the camera's path.

### 4. Characters that feel 3D
- Cards: the head ALWAYS faces the camera; the torso keeps its outline as the clothes turn (`starter/src/puppet.ts`).
- Clothes are drawn wrapped around a cylinder, so a turn slides the pattern around (volume without 3D).
- The face's shadow side comes from the real scene lights and moves as the character passes a lamp.
- Every character has the fixed shine on head, hair and clothes, in every frame.
- Faces swap in 1 frame and hold; never in-between a face. Copies need variety: same uniform, different faces; two neighbours are never identical.
- When movement looks wrong, check the POSES first (e.g. left and right swapped in a sitting pose) before tuning motion.

### 5. Acting and camera
- Every gesture and every body turn needs a reason in the scene (looking at the sword). No reason, it is out.
- Fast action: anticipation 4-6 f, action 1-2 f, overshoot, settle 6-10 f, then something wobbles or reacts.
- Others react 6-9 frames later (chain reaction). At least two characters change pose every second; nobody is a statue, nobody trembles.
- The hook: frame 0 is already mid-action and readable at phone size; ONE protagonist doing a physical action in cycles; he looks at the lens.
- Camera: one smooth bell per move (ease in, one peak, ease out), from wide to close, reveal the consequence on the key word. Never a shake. At most a 1-frame accent (+2 % zoom) on a real impact.
- Write the direction of each gag before building it (`templates/DIRECTION.md`).

### 6. Turn every mistake into a check
Run all three before showing anything:
```
npm run collisions                    (in starter/)  -> NO COLLISIONS
python checks/smooth_camera.py out/shot.mp4                    -> PASS
python checks/still_frame.py out/shot.mp4                           -> FAILS 0
```
- **Never satisfy a number with fake motion.** If `still_frame` is low, add ACTING (a bigger physical action of the protagonist, reactions), never camera shakes or sudden zooms; `smooth_camera` will fail you if you try.
- Hand Claude what makes the number, not the number: "their camera never shakes; every move speeds up, peaks once and slows down".
- Every new mistake the user finds becomes a new rule in `NOTES.md` and, if it can be measured, a new check. Examples: hands never change colour; orange + blue light both weak in green make purple walls, so push them to yellow and cyan; a prop went through another prop, so every shot runs the collision check.

### 7. Sound and colour
- Every sound effect is pinned to a frame, about 3 per second. One free music track, ~20 LU under the voice. Word-by-word captions, always on.
- Colour: high contrast, saturation up (~x1.3), warm, shadows without blue. Measure one graded frame the user likes and save it as a LUT that every next short starts with.

### 8. The result and the gate
- Before showing anything, fill `reference/GATE.md` for the shot with evidence in every row, and LOOK at a strip of the motion (one frame every 0.5 s) next to the reference. One failed row = not shown.
- Say what still loses to the reference, honestly, and make it the first note for the next short. At some point, deliver.

## Starter exercise (do this first with a new user)
Render the starter hook (`npx remotion render Hook out/hook.mp4 --scale=0.5 --props=v1.json`) and run the three checks. Use `npm run collisions -- v1` for the tutorial.
Collisions and camera pass. `still_frame` shows `<MED` in the first 3 s: the hook is calmer than the reference.
Fix it the right way (bigger chewing cycle, the swordsman's laugh, the captain's reaction earlier), never with shakes,
until all three pass. That loop - check, find the real cause, fix, re-check - is the whole method.

## Studio route (the recipe of the published shorts)
`python studio/studio.py forge` rebuilds the first shot of "The red-hot iron" end to end: downloads the 10 models, draws the puppet
cards, repaints the models, builds and lights the forge yard, assembles the shot with the approved camera and renders stills
(default frames 0, 42, 100 at 540x960, 48 samples). `--frames 0-131 --video` renders the whole shot; `--res 1080x1920` the final.
Each step is skipped when its result exists (`--from <step>` redoes from there). For a new short, copy `example_forge/` and change
what is built: the functions, the light and the checks stay. Still frames are checked with `checks/side_by_side.py`,
`ground_colour.py`, `held_pose.py` and the assembled scene with `pass_through.py`:
```
python checks/side_by_side.py --ours out/f_0000.png out/f_0042.png out/f_0100.png --ref ref/a.png ref/b.png ref/c.png --out sheet.jpg
python checks/ground_colour.py out/f_0042.png [--ref ref/b.png]      -> GROUND OK
python checks/held_pose.py out/strip/ --box hero:0.1,0.2,0.5,0.7     -> HELD POSE OK
blender -b work/forge_shot.blend --python checks/pass_through.py -- step=4 "allow=p2d_herrero*:barra_hierro"   -> PASS-THROUGH OK
```
Needs Blender 5.x (made and tested on 5.2 LTS), Node 18+, Python with numpy and opencv-python. Details: `studio/README.md`.

## Blender (pro) route
The tutorial `v1` direction file, rendered by Blender in the background (the user never opens Blender). Real bounced light, soft
shadows, glossy lacquer and a polished floor, at the same camera and timing as the three.js render.
1. `cd starter && npm run export-direction` (bakes `direction.ts` to `blender/direction.json` + `blender/tex/`).
2. Test frames: `blender -b -P blender/build_shot.py -- --frames 1,41,110 --res 540x960 --out out/blender/`;
   put them next to the three.js frames and the reference; tune light with `--look` only if needed.
3. Whole shot at 540x960 (`--frames 1-120`), run `smooth_camera.py` and `still_frame.py` on `out/blender/hook_blender.mp4`,
   then the final at `--res 1080x1920`. Measured: ~0.6-1 s/frame at 540x960, ~2.5 s/frame at 1080x1920 (RTX 3060 Ti).
Details and options: `blender/README.md`. Needs Blender 5.0+.

## Rules that never change
- 1080x1920, 30 fps. Full figures at 25-50 % of the frame height in story shots; dialogue figure 34-44 % of the height.
- Faces to camera; nobody cut off or covered; keep the caption zone clear.
- Something new to look at every 1-1.5 s. Every key action lands within ±2 frames of its word.
- Nothing floats or goes through anything; feet planted; hands that hold things actually hold them.
- Deterministic frames: never `Math.random()` (use `hash()`), everything a function of the frame.
- Show the user progress as small contact sheets (~800 px) with the failures named, not only the final video.
