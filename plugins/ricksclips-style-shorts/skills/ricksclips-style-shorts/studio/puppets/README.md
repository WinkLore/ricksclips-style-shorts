# puppets/ - the cast

Draws the characters as flat cards: a white ball head with an uneven ink ring, a bean body with ALL the clothes painted on it (they
turn around the body like a label on a cylinder, which is what gives volume without 3D), bare ink-stick arms and legs, ball hands.
No sleeves, no fingers, no shoes with volume. Drawings are made as SVG by code and turned into PNG by a headless browser.

```
node make.mjs cards.ts --out <folder> -- herrero cura rico        # one standing card per character (hd_<name>.png + .json)
node make.mjs ../example_forge/acting/forge_acting.ts --out <folder>   # an acting sheet: one PNG per frame, per character, per layer
   options: --only <regex of file names>   --no-png (data only)   --jobs N   --keep (keep the .svg)
```

| File | What it is |
|---|---|
| `engine.ts` | the drawing engine: ink line, paint, the cylinder that wraps clothes around the body, shine |
| `figure.ts` | one figure from a pose: head, face, body, limbs, hands; `SKULL` is the uneven head outline |
| `cast.ts` | the characters (`TODOS`): colours, hats, hair, clothes, props. Add yours here by copying one |
| `poses.ts` | base poses and the pose type (angles of body, head, arms, legs; turn of the body; face) |
| `keys.ts` | `ev(keys, frame)`: keyframes with easing, so acting is written as a few timed poses |
| `out.ts` | `sale(...)`: writes the drawings and the data file of a sheet |
| `cards.ts` | the standing-card sheet |
| `make.mjs` | the command: bundles a sheet, runs it, rasterises the result |

A card's `.json` says where things are in the picture (pixels per unit, ground line, centre, boxes of feet and hands); the world
uses it to stand the card on the floor at the right size (1 unit = 2.68 mm: the blacksmith is 1.75 m).
An acting sheet writes `<name>_cuerpo_###.png` (body), `<name>_manos_###.png` (hands, so they can pass in front of what they hold)
and `accion.json` (per frame: feet, hands, head, what is held).
