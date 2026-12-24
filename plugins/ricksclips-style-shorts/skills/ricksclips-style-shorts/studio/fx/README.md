# fx/ - fire, sparks, steam, water

Effects that loop cleanly and carry their own light, so the world reacts to them. `import fire`, `import fx_forge`.

| Function | What it makes | Main parameters |
|---|---|---|
| `fire.llama_real(col, pos, ancho, alto, intensidad, bucle, semilla)` | a flame in layers that loops every `bucle` frames | size, strength, loop length |
| `fire.brasas_vivas(ob, intensidad, bucle)` | embers that breathe | strength |
| `fire.chispas_reales(col, origen, n, intensidad, altura)` | loose sparks that rise and die | count, height |
| `fire.luz_viva(col, nombre, pos, vatios, bucle, temblor)` | the flickering light of a fire | watts, flicker |
| `fx_forge.chispas(col, origen, f0, n, direccion, apertura, velocidad, vida)` | a burst of sparks on a given frame (a hammer blow) | frame, count, cone, speed |
| `fx_forge.hierro_al_rojo(ob, calor, eje, punta, zona, luz)` / `enfriar(ob, f0, f1)` | an object that glows red at one end, and cools | which end, how much of it, light |
| `fx_forge.vapor(...)`, `hilo_vapor(...)`, `humo_fino(...)`, `polvo_suelo(...)` | steam, a thread of steam, thin smoke, dust | start frame, strength, wind |
| `fx_forge.agua_lanzada(...)`, `corona(...)`, `salpicadura(...)`, `charco(...)`, `chapuzon(...)` | thrown water, crown splash, drops, puddle, a hot thing plunged in water | points, frames |
| `fx_forge.ajustes_render(sc)` | the render settings volumes need | - |

Rule: one or two effects at a time, each with its light on the same frame, and only when the action asks for it.
