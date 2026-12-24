# blank_stage/ - a neutral stage

Plain floor, plain backdrop, the same light as the forge yard, the card material and the double shadow. Use it to look at a cast
(shine, outline, clothes, size, shadow, feet on the ground) before a world exists, or to test a light.

```
python ../studio.py blank --cast herrero,cura,rico [--res 540x960] [--samples 48] [--device auto] [key=value ...]
```
Numbers: `az`, `el` (sun direction and height), `sol` (sun strength), `cielo` (sky fill), `sep` (metres between puppets),
`suelo=r,g,b` and `fondo=r,g,b` (floor and backdrop colour, 0-255), `dist` (camera distance factor), `save=1` (keep the .blend).
