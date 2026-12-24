# world/ - the world, painted, and its light

Everything is built by code inside Blender (`import painted as pg` after `import studio_paths`). Real shapes, painted finish: flat
colour families with a little variation per piece, soft worn edges, a faint trace of texture, no photo look.

## painted.py - main functions
| Function | Builds | Main parameters |
|---|---|---|
| `luz_suave(sc, col, az, el, sol, cielo_f, color_sol, color_cielo, expo, angulo)` | **the light**: one sun + a sky fill + neutral view. Returns the sun and its direction | `az`/`el` sun direction and height (degrees), `sol` sun strength, `cielo_f` sky fill, `angulo` softness of shadow edges |
| `suelo_losas(col, X0, Y0, X1, Y1, lim, junta, bisel, ...)` | irregular flagstone floor with joints and a soft low reflection | area, stone size range `lim`, joint width, tints |
| `pared_entramado(col, x0, x1, y, postes, ...)` | timber-framed wall with plaster panels, plinth, optional door | post positions, heights, `diagonales` |
| `tejado_paja(col, x0, x1, y_al, z_al, y_cu, z_cu, ...)` | thatched roof with ridge roll | eave and ridge lines, thickness |
| `casa(col, pos, rz, ancho, fondo, alto, cumbre)` | a whole house for the background | size |
| `tapia(col, x0, x1, y, alto)`, `piedras(...)`, `ladrillos(...)`, `tejas(...)` | stone wall, stonework, brickwork, tiles | sizes, palette |
| `fragua(col, pos, rz, ancho, fondo, alto, alto_tubo)` | brick forge with arch and chimney | size |
| `arce5(col, pos, alto_tronco, radio, paleta, hojas, ...)` | autumn tree made of painted leaf masses | size, palette, leaf count |
| `cielo_png5(ruta, ...)` + `cielo(sc, cx, ruta, ...)` | paints a sky with clouds to a PNG and hangs it far away | size, clouds, strength |
| `rayos_sol(col, al_sol, ojo, centro, n, intensidad, ...)` | soft sun rays | count, strength |
| `repintar(ob, madera, hierro, rastro, ...)` | repaints a downloaded model: sorts each part into wood or iron by its own colour, paints it with the world's palette and keeps a trace of its texture | palettes, `rastro` (how much texture shows, 0.10) |
| `mat_pintado(...)`, `mat_losa(...)`, `mat_emisor(...)` | the painted materials themselves | roughness, grain, edge wear |
| `Malla` (`caja`, `torno`, `fan`, `objeto`) | the small mesh builder everything above uses | - |

## The light rule
Sunlit ground is warm sand or gold; only the shadows lean violet. The sun is warm **yellow** (not orange) and the fill leans
**cyan-lilac**: an orange sun plus a blue fill are both weak in green and add up to pink. The forge yard uses
`luz_suave(az=14, el=38, sol=4.6, cielo_f=0.48, color_sol=(1.0, 0.87, 0.68), color_cielo=(0.56, 0.60, 1.0))`.
Check any frame with `checks/ground_colour.py`.

## models.py - downloaded models that match the world
`empezar()`, then one `item(name, path, source, author, licence, clase, fam, medida, eje, ...)` per model (scales it to a real
measure, cleans it, repaints it, sets the grip point if it is held), then `guardar(blend, info_json)`.
`fetch_models.py <manifest.json>` downloads what a manifest lists (Poly Haven by its public API; a credited pack by URL, with an
environment variable to use a local copy). See `example_forge/models.json` and `models_forge.py`.

## forge_kit.py, leaves.py
`brasero(col, pos, radio, alto, potencia, chispas, llamas)` brazier with live embers · `barra(col, largo, lado)` the iron bar,
`temperatura(ob, grados, frame)` makes it glow by temperature · `yunque(col, pos, rz)` anvil ·
`leaves.sembrar(coleccion, f_ini, f_fin, camara, mira, densidad, viento, prohibidas, suelo)` leaves that fall, land and stay.
