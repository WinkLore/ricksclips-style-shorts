// cards.ts - the standing card of each character at full resolution, PNG with transparency: hd_<name> (whole), hd_<name>_cuerpo (without the hand
// balls) and hd_<name>_manos (only the hand balls), same scale and framing, plus hd_<name>.json with the boxes in pixels.
// node make.mjs cards.ts --out <dir> [-- herrero cura ...]   (no names = the whole cast)
import * as fs from "fs";
import { sale } from "./out";
import { g } from "./engine";
import { figura, Pose } from "./figure";
import { TODOS } from "./cast";
import { BASE } from "./poses";
const W = 600, H = 930, X0 = 300, Y0 = 900, ALTO: Record<string, number> = { herrero: 4096, cura: 4096, rico: 4096, vecino: 2048, viejo: 2048 };
const SOLO = process.argv.slice(2);
for (const n of Object.keys(ALTO).filter((q) => !SOLO.length || SOLO.includes(q))) { const K = ALTO[n] / H, w = Math.round(W * K), sol = process.env.SOL ? { sol: +process.env.SOL } : {};
  const dib = (manos?: "sin" | "solo") => figura(TODOS[n], { ...BASE[n], ...sol, manos } as Pose);
  const d = dib(); sale("hd_" + n, w, ALTO[n], g(d.svg, `transform="scale(${K}) translate(${X0} ${Y0})"`));
  sale("hd_" + n + "_cuerpo", w, ALTO[n], g(dib("sin").svg, `transform="scale(${K}) translate(${X0} ${Y0})"`));
  sale("hd_" + n + "_manos", w, ALTO[n], g(dib("solo").svg, `transform="scale(${K}) translate(${X0} ${Y0})"`));
  const px = (v: number, o: number) => Math.round((v + o) * K);
  fs.writeFileSync(`hd_${n}.json`, JSON.stringify({ personaje: n, escala_px_por_unidad: K, ancho: w, alto: ALTO[n], suelo_y: px(0, Y0), centro_x: px(0, X0),
    piezas: d.piezas.map((p) => ({ n: p.n, capa: p.capa, caja_px: [px(p.caja[0], X0), px(p.caja[1], Y0), px(p.caja[2], X0), px(p.caja[3], Y0)], ...(p.c ? { centro_px: [px(p.c[0], X0), px(p.c[1], Y0)], giro_grados: Math.round(-p.ang! * 10) / 10 } : {}) })) }, null, 1)); }
