// hook_poses.ts - the key poses of the forge hook as stills (blacksmith anticipates / reaches / lifts, rich man points, priest prays).
// The world uses hd_herrero_b_alcance.json (where the reaching hand is) to place the brazier, the bar and the three puppets.
// PREV=1 -> one small sheet to look at.
import * as fs from "fs";
import { sale } from "../../puppets/out";
import { g } from "../../puppets/engine";
import { figura, Pose } from "../../puppets/figure";
import { TODOS } from "../../puppets/cast";
export const GANCHO: { id: string; n: string; p: Pose }[] = [
  { id: "herrero_a_anticipa", n: "herrero", p: { giro: 24, giroCabeza: 10, dx: 0.16, inclina: 13, dobla: 0.08, baja: 0.03, cabeza: { rot: 10, dx: 0.03 }, cara: { ojos: "luna", boca: "sonrisa", cejas: [-4, -10, 0.01, 0.05], mira: -1 },
      mI: { en: [-0.76, -1.62], codo: 1, delante: true }, mD: { en: [0.74, -1.32], codo: -1, delante: true }, pI: [-0.22, 0], pD: [0.2, 0] } },
  { id: "herrero_b_alcance", n: "herrero", p: { giro: 34, giroCabeza: 14, dx: -0.18, inclina: -27, dobla: -0.08, baja: 0.1, cabeza: { rot: -10, dx: -0.04, dy: 0.02 }, cara: { ojos: "luna", boca: "neutra", cejas: [0, -2, 0.02, 0.02], mira: -1 },
      mI: { en: [-1.2, -1.2], codo: -1 }, mD: { en: [0.62, -1.72], codo: 1, delante: true }, pI: [-0.5, 0], pD: [0.36, 0] } },
  { id: "herrero_c_alza", n: "herrero", p: { giro: 20, giroCabeza: 6, dx: 0.18, inclina: 14, dobla: 0.09, baja: 0.05, cabeza: { rot: 7, dx: 0.02 }, cara: { ojos: "luna", boca: "sonrisa", cejas: [-6, -6, 0.04, 0.04] },
      mI: { en: [-0.58, -2.3], codo: -1, delante: true }, mD: { en: [0.78, -1.34], codo: -1, delante: true }, pI: [-0.36, 0], pD: [0.2, 0] } },
  { id: "rico_senala", n: "rico", p: { giro: 30, giroCabeza: 14, dx: -0.14, inclina: -14, dobla: -0.06, cabeza: { rot: -9, dx: 0.07 }, cara: { ojos: "duro", boca: "risa", cejas: [14, -6, 0, 0.05] },
      mI: { en: [-1.3, -1.66], codo: 1, delante: true, dedo: 176 }, mD: { en: [0.36, -1.42], codo: 1 }, pI: [-0.26, 0], pD: [0.16, 0] } },
  { id: "cura_reza", n: "cura", p: { giro: -14, giroCabeza: -6, dx: -0.03, inclina: 5, dobla: -0.04, cabeza: { rot: 11, dx: 0.02, dy: 0.03 }, cara: { ojos: "arco", boca: "neutra", cejas: [-8, -8, 0.03, 0.03] },
      mI: { en: [-0.07, -1.88], codo: 1, delante: true }, mD: { en: [0.055, -1.89], codo: -1, delante: true }, pI: [-0.06, 0], pD: [0.1, 0] } },
];
const W = 760, H = 930, X0 = 380, Y0 = 900, ALTO = 4096;
if (process.env.PREV) { const S = 1; sale("gancho_prev", W * 5 * S, H * S, GANCHO.map((e, i) => g(figura(TODOS[e.n], e.p).svg, `transform="scale(${S}) translate(${X0 + i * W} ${Y0})"`)).join(""), "#DEB887"); }
else for (const e of GANCHO) { const K = ALTO / H, w = Math.round(W * K), nom = "hd_" + e.id;
  const dib = (manos?: "sin" | "solo") => figura(TODOS[e.n], { ...e.p, manos } as Pose);
  const d = dib(); sale(nom, w, ALTO, g(d.svg, `transform="scale(${K}) translate(${X0} ${Y0})"`));
  sale(nom + "_cuerpo", w, ALTO, g(dib("sin").svg, `transform="scale(${K}) translate(${X0} ${Y0})"`));
  sale(nom + "_manos", w, ALTO, g(dib("solo").svg, `transform="scale(${K}) translate(${X0} ${Y0})"`));
  const px = (v: number, o: number) => Math.round((v + o) * K);
  fs.writeFileSync(`${nom}.json`, JSON.stringify({ personaje: e.n, postura: e.id, escala_px_por_unidad: K, m_por_unidad: 0.0025, ancho: w, alto: ALTO, suelo_y: px(0, Y0), centro_x: px(0, X0), giro_grados_cuerpo: e.p.giro,
    piezas: d.piezas.map((p) => ({ n: p.n, capa: p.capa, caja_px: [px(p.caja[0], X0), px(p.caja[1], Y0), px(p.caja[2], X0), px(p.caja[3], Y0)], ...(p.c ? { centro_px: [px(p.c[0], X0), px(p.c[1], Y0)], giro_grados: Math.round(-p.ang! * 10) / 10 } : {}) })) }, null, 1)); }
