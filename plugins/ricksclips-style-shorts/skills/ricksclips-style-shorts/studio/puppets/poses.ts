// poses.ts - named standing poses per character (BASE), example action poses (ACCION, MUNDO) and three drawn hand props (hammer, tongs, stick).
import { P, TINTA, trazo, relleno, lineal, g, f, pincel } from "./engine";
import { Pose, D } from "./figure";

export const martillo = (mano: P, ang: number): string => g(
  trazo(`M0 ${0.17 * D}L0 ${-0.4 * D}`, 0.07 * D) + trazo(`M0 ${0.17 * D}L0 ${-0.4 * D}`, 0.036 * D, "#A8763F") + pincel([[-0.008 * D, 0.14 * D], [-0.01 * D, -0.1 * D], [-0.008 * D, -0.3 * D]], 2.4, "#E0B27A", 0.9) + trazo(`M${0.012 * D} ${0.15 * D}V${-0.3 * D}`, 1.6, "#6E4722") +
  `<rect x="${-0.19 * D}" y="${-0.6 * D}" width="${0.38 * D}" height="${0.22 * D}" rx="5" fill="${lineal([0, -0.6 * D], [0, -0.38 * D], [[0, "#AEB6C4"], [0.45, "#7F8796"], [0.5, "#5B6270"], [1, "#454B58"]])}" stroke="${TINTA}" stroke-width="${0.034 * D}"/>` +
  `<rect x="${-0.19 * D}" y="${-0.6 * D}" width="${0.07 * D}" height="${0.22 * D}" fill="#2B1526" opacity="0.22"/>` + pincel([[-0.1 * D, -0.56 * D], [0.02 * D, -0.565 * D], [0.13 * D, -0.555 * D]], 3.4, "#F4F6FA", 0.95) + pincel([[0.15 * D, -0.5 * D], [0.155 * D, -0.43 * D]], 2.4, "#C9CED8", 0.8) + trazo(`M${-0.04 * D} ${-0.38 * D}V${-0.6 * D}M${0.04 * D} ${-0.38 * D}V${-0.6 * D}`, 1.6, "#3A3F4B"),
  `transform="translate(${f(mano[0])} ${f(mano[1])}) rotate(${f(ang)})"`);
export const tenazas = (mano: P, ang: number): string => g(
  trazo(`M${-0.02 * D} ${0.2 * D}L${0.015 * D} ${-0.3 * D}M${0.02 * D} ${0.2 * D}L${-0.015 * D} ${-0.3 * D}`, 0.045 * D) + trazo(`M${-0.02 * D} ${0.2 * D}L${0.015 * D} ${-0.3 * D}M${0.02 * D} ${0.2 * D}L${-0.015 * D} ${-0.3 * D}`, 0.018 * D, "#8D95A3") +
  `<rect x="${-0.11 * D}" y="${-0.4 * D}" width="${0.22 * D}" height="${0.1 * D}" rx="3" fill="${lineal([0, -0.4 * D], [0, -0.3 * D], [[0, "#FFE9A0"], [0.5, "#F59A3A"], [1, "#D2502A"]])}" stroke="${TINTA}" stroke-width="${0.026 * D}"/>`,
  `transform="translate(${f(mano[0])} ${f(mano[1])}) rotate(${f(ang)})"`);
export const baston = (mano: P, ang: number): string => g(trazo(`M0 ${-0.1 * D}L0 ${1.1 * D}`, 0.06 * D) + trazo(`M0 ${-0.1 * D}L0 ${1.1 * D}`, 0.028 * D, "#8A6A48"), `transform="translate(${f(mano[0])} ${f(mano[1])}) rotate(${f(ang)})"`);
export const BASE: Record<string, Pose> = {
  herrera: { giro: 28, giroCabeza: 10, dx: 0.03, inclina: -3, cabeza: { rot: 5, dx: 0.01 }, cara: { ojos: "luna", boca: "sonrisa", cejas: [0, -4, 0, 0.03] }, mD: { en: [0.5, -1.22], codo: 1, delante: true }, objeto: martillo, objMano: "D", objAng: 22, mI: { en: [-0.5, -1.28], codo: 1, delante: true }, pI: [-0.17, 0], pD: [0.13, 0] },
  herrero: { giro: 22, giroCabeza: 8, dx: 0.1, inclina: -6, dobla: 0.04, cabeza: { rot: 7, dx: 0.02 }, cara: { ojos: "luna", boca: "sonrisa", cejas: [0, -6, 0, 0.03] }, mI: { en: [-0.34, -1.5], codo: 1, delante: true }, mD: { en: [0.56, -1.2], codo: -1, delante: true }, pI: [-0.1, 0], pD: [0.03, 0] },
  viejo: { giro: -24, giroCabeza: -10, inclina: 8, dx: -0.06, dobla: -0.05, cabeza: { rot: -6, dx: -0.05, dy: 0.02 }, cara: { ojos: "luna", boca: "seria", cejas: [-10, -4, 0.01, -0.01] }, mI: { en: [-0.46, -1.3], codo: -1, delante: true }, mD: { en: [0.3, -1.28], codo: 1, delante: true }, pI: [-0.02, 0], pD: [0.12, 0] },
  poderoso: { giro: 26, giroCabeza: 12, inclina: -5, dx: 0.08, dobla: 0.05, cabeza: { rot: -7, dy: -0.01 }, cara: { ojos: "duro", boca: "mueca", cejas: [12, -8, 0, 0.04] }, mI: { en: [-0.36, -1.68], codo: 1, delante: true }, mD: { en: [0.66, -1.98], codo: 1, delante: true, dedo: -68 }, pI: [-0.12, 0], pD: [0.04, 0] },
  rico: { giro: 26, giroCabeza: 12, inclina: -14, dx: 0.12, dobla: 0.03, cabeza: { rot: -7, dy: -0.01 }, cara: { ojos: "duro", boca: "mueca", cejas: [12, -8, 0, 0.04] }, mI: { en: [-0.34, -1.5], codo: 1, delante: true }, mD: { en: [0.72, -1.85], codo: 1, delante: true, dedo: -68 }, pI: [-0.12, 0], pD: [0.04, 0] },
  cura: { giro: -20, giroCabeza: -10, inclina: 6, dx: -0.06, dobla: -0.04, cabeza: { rot: -6, dx: -0.04, dy: 0.02 }, cara: { ojos: "luna", boca: "sonrisa", cejas: [-6, -12, 0, 0.04], mira: 1 }, mI: { en: [-0.1, -1.5], codo: 1, delante: true }, mD: { en: [0.0, -1.49], codo: -1, delante: true }, pI: [-0.02, 0], pD: [0.13, 0] },
  vecino: { giro: -22, giroCabeza: -10, inclina: 6, dx: -0.07, dobla: -0.04, cabeza: { rot: 8, dx: -0.03 }, cara: { ojos: "punto", boca: "o", cejas: [-12, -10, 0.03, 0.045] }, mD: { en: [0.5, -1.24], codo: 1, delante: true }, mI: { en: [-0.42, -1.36], codo: -1, delante: true }, pI: [-0.05, 0], pD: [0.11, 0] },
};

export const ACCION: { n: string; p: Pose }[] = [
  { n: "levanta el martillo", p: { giro: 30, giroCabeza: 14, inclina: -5, cara: { ojos: "duro", boca: "seria", cejas: [10, 10, 0, 0] }, mD: { en: [0.55, -2.6], codo: 1, sobreCabeza: true }, objeto: martillo, objMano: "D", objAng: 24, mI: { en: [-0.55, -1.45], codo: -1, delante: true }, pI: [-0.22, 0], pD: [0.2, 0] } },
  { n: "golpea", p: { giro: 34, giroCabeza: 20, inclina: -14, baja: 0.1, cara: { ojos: "duro", boca: "dientes", cejas: [14, 14, 0, 0] }, mD: { en: [-0.62, -1.3], codo: -1, delante: true }, objeto: martillo, objMano: "D", objAng: -112, mI: { en: [-0.5, -1.05], codo: -1, delante: true }, pI: [-0.3, 0], pD: [0.22, 0] } },
  { n: "saca la pieza al rojo", p: { giro: -30, giroCabeza: -16, inclina: 6, cara: { ojos: "luna", boca: "neutra", cejas: [4, 4, 0, 0] }, mD: { en: [0.82, -1.62], codo: 1, delante: true }, objeto: tenazas, objMano: "D", objAng: 78, mI: { en: [-0.52, -1.22], codo: -1, delante: true }, pI: [-0.16, 0], pD: [0.26, 0] } },
  { n: "camina, martillo al hombro", p: { giro: 58, giroCabeza: 30, cara: { ojos: "luna", boca: "sonrisa" }, mD: { en: [0.36, -1.9], codo: 1, delante: true }, objeto: martillo, objMano: "D", objAng: 38, pI: [-0.42, 0], pD: [0.36, -0.06] } },
  { n: "explica", p: { giro: -24, giroCabeza: -10, cara: { ojos: "luna", boca: "abierta", cejas: [-6, -6, 0.02, 0.03] }, mD: { en: [0.9, -2.15], codo: 1, delante: true }, mI: { en: [-0.36, -1.28], codo: -1, delante: true }, pI: [-0.12, 0], pD: [0.14, 0] } },
  { n: "se seca la frente y ríe", p: { giro: 14, giroCabeza: 6, cabeza: { rot: -5 }, cara: { ojos: "arco", boca: "risa", cejas: [-8, -8, 0.02, 0.02] }, mI: { en: [-0.3, -2.52], codo: -1, sobreCabeza: true }, mD: { en: [0.5, -1.2], codo: 1, delante: true }, objeto: martillo, objMano: "D", objAng: 170, pI: [-0.14, 0], pD: [0.16, 0] } },
];

export const MUNDO: Record<string, Record<string, Pose>> = {

  sola: { herrero: { giro: 24, giroCabeza: 12, dx: 0.03, inclina: -3, cabeza: { rot: 5, dx: 0.01 }, cara: { ojos: "luna", boca: "sonrisa", cejas: [2, -9, 0, 0.045] },
    mD: { en: [0.66, -1.5], codo: 1, delante: true }, objeto: martillo, objMano: "D", objAng: 28, mI: { en: [-0.47, -1.36], codo: 1, delante: true }, pI: [-0.28, 0], pD: [0.22, 0] }, herrera: { giro: 24, giroCabeza: 12, dx: 0.04, inclina: -4, cabeza: { rot: 6, dx: 0.015 }, cara: { ojos: "luna", boca: "sonrisa", cejas: [2, -9, 0, 0.045] },
    mD: { en: [0.56, -1.56], codo: 1, delante: true }, objeto: martillo, objMano: "D", objAng: 28, mI: { en: [-0.37, -1.44], codo: 1, delante: true }, pI: [-0.2, 0], pD: [0.12, 0] } },
};
