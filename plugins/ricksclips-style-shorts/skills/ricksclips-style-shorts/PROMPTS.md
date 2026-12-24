# Prompts (copy, paste, change the parts in [brackets])

## The 7 prompts, in order

These seven build on each other, so **the order matters**: the world is lit only once it exists, the acting is written for characters
that already look right, the camera frames acting that already works, and the first three seconds are judged last, when everything
in them is real. Paste one, do its quick test by eye, and only then paste the next. Each one uses the pieces in `studio/`
(the recipe our published shorts are made with; Blender works in the background, you never open it).

Before the first one:
> Use the ricksclips-style-shorts skill. Read SKILL.md, PROMPTS.md, reference/STYLE_NUMBERS.md and reference/GATE.md first. My story is: [one paragraph].

> Use the studio route. Run `python studio/studio.py check` and tell me in plain words what is missing. Then run `python studio/studio.py forge` once so I can see the worked example come out on my computer.

### 1. The characters
> Make the characters as cards like starter/src/puppet.ts: the head always faces the camera, the torso keeps the same outline, the clothes are drawn wrapped around a cylinder so the pattern slides when they turn, the face shadow follows the real lights, and the fixed shine is on every character in every frame.

> Draw them with studio/puppets: add [my characters] to cast.ts by copying the closest one, and show them to me on the blank stage (`python studio/studio.py blank --cast [names]`).

**Quick test:** put one of yours next to a reference character at the same size. Thick uneven outline, a shine on the head, bare stick arms and legs, all the clothes painted on the body? If you can tell which one is yours in a second, it is not done.

### 2. The world
> Build [the location] as small reusable functions (like starter/src/world.ts): floor, walls, columns, lamps, props. Closed set: no wall ends inside the camera path. Painted textures with 3-5 tones, worn edges, dirt in the corners.

> Build it with the functions of studio/world/painted.py, starting from a copy of studio/example_forge/world_forge.py. Bring every real object in as a free 3D model through studio/world/models.py, repainted to match, with its author in CREDITS. Show me one still with the characters hidden.

**Quick test:** cover the characters with your hand. Does the background alone read as a painting, not as a 3D render or a photo? Any wall that just ends, any surface that is one flat colour, any empty corner?

### 3. The light
> The light looks flat. Don't tweak it. Compare with the reference frame and tell me what they are doing that we aren't, with numbers, then do that.

> Make every lamp a real light that throws a warm pool and a real shadow. Shadows lean violet, never grey.

> Light it with `luz_suave` from studio/world/painted.py (one warm sun, one sky fill, neutral view) and run checks/ground_colour.py on the still, with my reference frame as --ref if I gave one.

**Quick test:** look only at the ground where the sun hits it. Sand or gold: good. Pink or purple: failed (paste: "The room came out purple. Orange lamps plus a blue fill, both weak in green, add up to purple. Push them toward yellow and cyan and measure the wall colour again."). Then look at one shadow: it has an edge and a colour, not grey.

### 4. The acting
> Write the direction for this gag before building it (templates/DIRECTION.md): who does what, frame by frame, with anticipation, action, overshoot and settle, and who reacts how many frames later.

> Rule: no turning the body just because it looks 3D. Every turn needs a reason in the scene. No reason, it's out.

> Use studio/example_forge/DIRECTION.md and acting/forge_acting.ts as the model: a few timed keys per body part, every character with its own task. Show me a strip with one frame every 0.5 s and run checks/held_pose.py on it with one box per character.

**Quick test:** watch the strip with no sound. In one second, do you know what is happening and what is at stake? Is anyone standing like a statue for more than half a second?

### 5. Nothing goes through anything
> [Prop] goes through [other prop] at frame [N]. Fix it and run the collision check on every shot from now on.

> On the studio route the collision check is checks/pass_through.py on the assembled scene. Things that are held are allowed by name, with the reason written next to it. A hand that holds something is on it in every frame.

**Quick test:** stop on five frames at random and look only at hands and feet. Every hand that holds something is really on it, feet are on the ground, nothing crosses a body, a face or another object.

### 6. The camera
> still_frame is low. Don't add camera shakes or zooms. Their camera never shakes: every move speeds up, peaks once and slows down. Get the motion from the acting: a bigger physical action of the protagonist and reactions of the others.

> Write the camera as a few keys, like studio/example_forge/camera_approved.json: it opens wide, pushes in and travels to what the voice names, one trajectory per stretch. It never stops and it never cuts a character with the edge of the frame.

**Quick test:** follow one corner of the picture with your eyes. Does the picture ever stop dead, or jerk? Is a head or a hand cut by the edge? Is the bottom fifth free for captions?

### 7. The first three seconds
> The hook: frame 0 already mid-action, one protagonist doing a physical action in cycles, he looks at the lens. The camera makes one smooth push from wide to close and reveals [what is at stake] on the word "[word]".

> Render frames 0, 45 and 90 with studio/studio.py at 540x960 and put them above my reference frames with checks/side_by_side.py. Name every difference you see before I do.

**Quick test:** look at frame 0 alone, small, as if it were the thumbnail: is something already happening? Then watch the three seconds once: if anything made you wait, it is too slow.

### After every fix
> [Describe the mistake]. Fix it, then turn it into a rule in NOTES.md and, if it can be measured, into a check that runs on every shot.

That is what keeps a fix fixed: the note stays in NOTES.md with your own words, and the next shot is checked against the whole list before you see it.

### The final gate
> Fill reference/GATE.md for [shot] with evidence in every row. Look at the motion strip yourself. If one row fails, fix it before showing me. Then tell me honestly where the reference still wins.

---

## Every prompt, by step of the workflow

Start every session with:
> Use the ricksclips-style-shorts skill. Read SKILL.md, PROMPTS.md, reference/STYLE_NUMBERS.md and reference/GATE.md first. My story is: [one paragraph].

## Step 1 - Measure them
> I put [N] reference shorts in [folder]. Pull full frames, not crops, for every kind of shot my story needs: faces up close, [the main location], night, trees, a crowd. Measure how bright, how colourful and how dark the shadows are, and compare with reference/STYLE_NUMBERS.md. Then run checks/still_frame.py ref on the folder.

> From now on, judge every frame we make right next to the matching reference frame, at the same size. If it doesn't hold up there, don't show it to me.

> Before you build [a crowd / a court / a market], check how many characters the references really use and how they repeat them.

## Step 2 - One sheet per short
> Turn the script into one table (templates/ONE_SHEET.md): every shot, what we see, and the word every gag lands on. Anchor gags to words, not seconds.

> Fit the script to my voice, not the other way around. My voice reads at [N] words per minute; cut words until it fits [60] seconds without speeding it up more than 3 %.

> Start NOTES.md: a numbered list of every note I give. Check every frame against the whole list before you show me anything.

## Step 3 - Build the world once
> Build [the location] as small reusable functions (like starter/src/world.ts): floor, walls, columns, lamps, props. Closed set: no wall ends inside the camera path. Painted textures with 3-5 tones, worn edges, dirt in the corners.

> The light looks flat. Don't tweak it. Compare with the reference frame and tell me what they are doing that we aren't, with numbers, then do that.

> If colours look grey or everything has one tint: use neutral tone mapping (not ACES, which greys painted colours), a clean warm-white sun and fill, and no single colour preset over the whole scene. Measure again against the reference.

> Make every lamp a real light that throws a warm pool and a real shadow. Shadows lean violet, never grey.

> Add one finishing pass every set uses: fog only by distance and dust floating in the light.

> Check [the key object] against real photos. If it doesn't match, it doesn't go in.

## Step 4 - Characters
> Make the characters as cards like starter/src/puppet.ts: the head always faces the camera, the torso keeps the same outline, the clothes are drawn wrapped around a cylinder so the pattern slides when they turn, the face shadow follows the real lights, and the fixed shine is on every character in every frame.

> The [servants] all have the same face. Same uniform, [8] different faces. Two neighbours are never identical.

> The movement of [character] looks wrong. Before touching the motion, check the poses: is anything swapped, crossed or bent backwards?

## Step 5 - Acting and camera
> Write the direction for this gag before building it (templates/DIRECTION.md): who does what, frame by frame, with anticipation, action, overshoot and settle, and who reacts how many frames later.

> Rule: no turning the body just because it looks 3D. Every turn needs a reason in the scene. No reason, it's out.

> The hook: frame 0 already mid-action, one protagonist doing a physical action in cycles, he looks at the lens. The camera makes one smooth push from wide to close and reveals [what is at stake] on the word "[word]".

## Step 6 - Checks (and the cheat to watch for)
> Run checks/still_frame.py, checks/smooth_camera.py and starter/checks/collisions.ts on [shot]. Show me the numbers and a strip with one frame every 0.5 s next to the reference.

> still_frame is low. Don't add camera shakes or zooms. Their camera never shakes: every move speeds up, peaks once and slows down. Get the motion from the acting: a bigger physical action of the protagonist and reactions of the others.

> [Describe the mistake]. Fix it, then turn it into a rule in NOTES.md and, if it can be measured, into a check that runs on every shot.

Correction prompts that solved real problems:
> When [character] points, his hand turns white. Find why (a white shape stuck on a dark hand?) and add the rule: hands never change colour.

> The room came out purple. Orange lamps plus a blue fill, both weak in green, add up to purple. Push them toward yellow and cyan and measure the wall colour again.

> [Prop] goes through [other prop] at frame [N]. Fix it and run the collision check on every shot from now on.

Reference frames for the atmosphere (the "12 frames" prompt from the GPT-6.3 Astra video):
> I added [12] frames from a professional [pirate-ship] short in [folder]. This is the target ATMOSPHERE and finish: match it as closely as possible. Study them first and write down what makes them look the way they do (light direction and colour, warm pools against cool blue, clean soft gradients, painted non-plastic materials, haze and light beams, outline, detail density). Then redo the shot with that atmosphere: same characters, same story, same timing. Use the frames only to study the look; never copy or show them.

## Step 7 - Sound and colour
> Pin every sound effect to a frame, about 3 per second. One free music track, about 20 LU under the voice. Word-by-word captions, always on.

> I graded this frame myself and I like mine better. Measure my edit (contrast, saturation, warmth, shadow colour) and save it as a LUT every next short starts with.

## Step 8 - Gate
> Fill reference/GATE.md for [shot] with evidence in every row. Look at the motion strip yourself. If one row fails, fix it before showing me. Then tell me honestly where the reference still wins.
