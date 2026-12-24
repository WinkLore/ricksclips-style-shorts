# cards/ - how a drawing lives in a lit 3D world

`card_material.mat_tarjeta(nombre, img, em=0.3, tl=0.3, kd=0.62, fuerza=1.0)`
The material of a puppet card. The drawing keeps its own colours (`em`, the part that glows by itself so ink and shine never go
muddy), takes the light and shadow of the place (`kd`, how much), and lets light through from behind (`tl`), so a puppet with the
sun at its back gets a warm rim instead of turning black. The forge shot uses `em=0.3, tl=0.27, kd=0.85`.

`double_shadow.sombra_doble(sc, sol, tarjetas)`
A flat card seen edge-on by the sun would cast a thin line. This gives each card a hidden twin turned to face the sun, which casts
the shadow with the puppet's full shape, while the card itself is lit by a copy of the sun that ignores the twin.

`double_shadow.contacto_pies(sc, ob, dxs, fuerza=0.8, rx=0.13, ry=0.065)`
A small soft dark patch under each foot (`dxs` = where the feet are, in metres from the card's centre): what plants a puppet.

Never put two cards in exactly the same plane: one cuts the other. Stagger them a few centimetres in depth.
