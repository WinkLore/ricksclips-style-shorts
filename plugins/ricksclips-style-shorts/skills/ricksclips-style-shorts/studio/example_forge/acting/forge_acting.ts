// forge_acting.ts - the acting of the forge hook, frame by frame (133 frames at 30 fps), for the three puppets.
// Blacksmith: looks, anticipates, reaches into the brazier, CONTACT on frame 22, holds, lifts the bar in one arc, lowers it on the outside,
// changes hand in front of the body (frames 64-68), turns only 30 degrees and offers the bar. Rich man and priest are never frozen: their task
// keeps cycling (laugh, hands, shiver) and every small action has a reason. Every channel is a list of keys [frame, value, held] (see keys.ts).
// node make.mjs forge_acting.ts --out <dir>  -> <name>_cuerpo_###.png + <name>_manos_###.png per puppet and accion.json (hands, feet, grip per frame).
// Preview modes: PREV=a,b,step (one strip), MP4=1 (frames on grey), MIDE=1 (measurements only).
import * as fs from "fs";
import { sale } from "../../puppets/out";
import { g } from "../../puppets/engine";
import { figura, Pose, Cara, Mano, D, sombraGiro } from "../../puppets/figure";
import { TODOS } from "../../puppets/cast";
import { ev, K } from "../../puppets/keys";
export const NF = 133, X: Record<string, number> = { herrero: 0, cura: 600, rico: 1180 };
const S = true, TENSO = 0.975;
const ss = (t: number) => { const u = Math.max(0, Math.min(1, t)); return u * u * (3 - 2 * u); };
const campana = (f: number, a: number, b: number) => f <= a || f >= b ? 0 : Math.sin(Math.PI * (f - a) / (b - a)) ** 2;

const hG: K[] = [[0, 24, S], [63, 24, S], [72, -6, S], [132, -6, S]];
const hGC: K[] = [[0, 10, S], [8, 10, S], [12, 16, S], [28, 16, S], [36, 10, S], [56, 10, S], [60, 15, S], [65, 12, S], [71, -13, S], [77, -13, S], [91, -16, S], [104, -16, S], [107, -10, S], [111, -22, S], [114, -16, S], [132, -16, S]];
const hDx: K[] = [[0, 0.05, S], [14, 0.05, S], [17, 0.085, S], [22, -0.02, S], [28, -0.035, S], [36, 0.02], [42, 0.13, S], [46, 0.115, S], [54, 0.12, S], [57, 0.09, S], [62, 0.1, S], [72, 0.23, S], [77, 0.22, S], [91, 0.225, S], [95, 0.28, S], [98, 0.27, S], [132, 0.275, S]];
const hInc: K[] = [[0, 3, S], [14, 3.4, S], [17, 8, S], [22, -12, S], [28, -13.5, S], [36, -5], [42, 11, S], [46, 9, S], [54, 9.6, S], [57, 6.5, S], [61, 2, S], [66, 3, S], [73, 9, S], [77, 7.5, S], [91, 8, S], [95, 14.5, S], [98, 13.6, S], [132, 14, S]];
const hDob: K[] = [[0, 0.03, S], [14, 0.03, S], [17, 0.065, S], [22, -0.06, S], [28, -0.07, S], [36, -0.02], [42, 0.07, S], [46, 0.06, S], [57, 0.05, S], [64, 0, S], [73, -0.03, S], [132, -0.03, S]];
const hCR: K[] = [[0, 4, S], [8, 4, S], [12, -3, S], [17, -1, S], [22, -8, S], [28, -8, S], [36, -2], [42, 7, S], [46, 6, S], [56, 6.4, S], [61, -3, S], [66, -2, S], [72, 4, S], [132, 4.6, S]];
const hCX: K[] = [[0, 0.02, S], [132, 0.02, S]];

const hRI: K[] = [[0, 0, S], [54, 0, S], [57, 1, S], [132, 1, S]], hRD: K[] = [[0, 0, S], [56, 0, S], [60, 1, S], [132, 1, S]];
const hMx: K[] = [[0, -0.6, S], [14, -0.61, S], [17, -0.62, S], [19, -0.8], [20, -0.98], [21, -1.1], [22, -1.08, S], [30, -1.08, S], [33, -1.05], [36, -1.0], [37, -1.06], [38, -1.1], [39, -1.0], [40, -0.8], [41, -0.62], [42, -0.52, S], [46, -0.52, S], [55, -0.52, S], [57, -0.5, S], [58, -0.72], [59, -0.98], [60, -1.07], [61, -0.92], [62, -0.53], [63, -0.13], [64, 0.10, S], [68, 0.195, S], [70, 0.0], [72, -0.16], [75, -0.27, S], [91, -0.28, S], [95, -0.13, S], [132, -0.13, S]];
const hMy: K[] = [[0, -2.86, S], [14, -2.87, S], [17, -2.95, S], [19, -2.7], [20, -2.36], [21, -1.84], [22, -1.3, S], [30, -1.3, S], [33, -1.38], [36, -1.52], [37, -1.76], [38, -2.1], [39, -2.48], [40, -2.8], [41, -2.99], [42, -3.07, S], [46, -2.98, S], [55, -2.97, S], [57, -3.04, S], [58, -2.81], [59, -2.49], [60, -2.07], [61, -1.6], [62, -1.28], [63, -1.2], [64, -1.24, S], [68, -1.26, S], [70, -1.22], [72, -1.25], [75, -1.27, S], [132, -1.27, S]];

const hNx: K[] = [[0, 0.64, S], [16, 0.64, S], [24, 0.84, S], [32, 0.84, S], [38, 0.7], [45, 0.8, S], [60, 0.8, S], [61, 0.74], [62, 0.55], [63, 0.335], [64, 0.21, S], [68, 0.305, S], [69, 0.59], [70, 0.96], [71, 1.3], [72, 1.5], [73, 1.575], [74, 1.586, S], [77, 1.54, S], [91, 1.545, S], [95, 1.70, S], [98, 1.68, S], [132, 1.685, S]];
const hNy: K[] = [[0, -1.24, S], [16, -1.24, S], [24, -1.42, S], [32, -1.4, S], [38, -1.3], [45, -1.16, S], [60, -1.16, S], [61, -1.21], [62, -1.17], [63, -1.18], [64, -1.21, S], [68, -1.23, S], [69, -1.16], [70, -1.2], [71, -1.39], [72, -1.61], [73, -1.78], [74, -1.875, S], [77, -1.785, S], [91, -1.785, S], [95, -1.735, S], [132, -1.73, S]];
const hPDx: K[] = [[0, 0.3, S], [62, 0.3, S], [72, 0.54, S], [132, 0.54, S]], hPDy: K[] = [[0, 0, S], [62, 0, S], [67, -0.09], [72, 0, S], [132, 0, S]];
const hGP: K[] = [[0, 24, S], [62, 24, S], [72, -10, S], [132, -10, S]];
const caraHerrero = (f: number): Cara => {
  const pp = (a: number) => f === a || f === a + 1;
  if (pp(49) || pp(82) || pp(121)) return { ojos: "cerrado", boca: f >= 118 ? "mueca" : "neutra", cejas: [-6, -6, 0.03, 0.03] };
  if (f < 8) return { ojos: "luna", boca: "sonrisa", cejas: [-6, -6, 0.04, 0.04] };
  if (f < 22) return { ojos: "luna", boca: "sonrisa", cejas: [-4, -10, 0.01, 0.05], mira: -1 };
  if (f < 28) return { ojos: "luna", boca: "neutra", cejas: [-6, -6, 0.03, 0.03], mira: -1 };
  if (f < 52) return { ojos: "media", boca: "neutra", cejas: [-4, -4, 0.02, 0.02] };
  if (f < 73) return { ojos: "media", boca: "neutra", cejas: [-4, -4, 0.02, 0.02], mira: f >= 58 && f < 66 ? 0 : 1 };
  if (f < 118) return { ojos: "media", boca: "neutra", cejas: [-4, -12, 0.02, 0.07], mira: 1 };
  return { ojos: "media", boca: "mueca", cejas: [-4, -8, 0.02, 0.04], mira: 1 }; };
const poseHerrero = (f: number, manos?: "sin" | "solo"): Pose => ({
  giro: ev(hG, f), giroCabeza: ev(hGC, f), dx: ev(hDx, f), inclina: ev(hInc, f), dobla: ev(hDob, f), baja: 0, cabeza: { rot: ev(hCR, f), dx: ev(hCX, f), dy: -0.005 }, cara: caraHerrero(f),
  mI: { en: [ev(hMx, f), ev(hMy, f)], codo: -1, delante: true, rigido: ev(hRI, f) }, mD: { en: [ev(hNx, f), ev(hNy, f)], codo: -1, delante: true, rigido: ev(hRD, f) },
  pI: [-0.42, 0], pD: [ev(hPDx, f), ev(hPDy, f)], giroPies: ev(hGP, f), manos, tenso: TENSO, piernasRectas: true, brazosRectos: true,

  sol: -0.7 - 0.3 * (Math.sin(ev(hG, f) * Math.PI / 180) - Math.sin(24 * Math.PI / 180)), sombraCara: sombraGiro(ev(hGC, f)) });

type Tr = { f0: number; b: Pose; ant: number; k: number; mov: number; sob: number; set?: number };
const E = (t: number) => 1 - Math.pow(1 - Math.pow(t, 1.15), 2.4);
const prog = (d: number, t: Tr): number => { const set = t.set ?? 8;
  if (d <= 0) return 0; if (d < t.ant) return -t.k * ss(d / t.ant); d -= t.ant;
  if (d < t.mov) return -t.k + (1 + t.sob + t.k) * E(d / t.mov); d -= t.mov;
  if (d < set) return 1 + t.sob * (1 - ss(d / set)); return 1; };
const mz = (a: number | undefined, b: number | undefined, t: number) => (a ?? 0) + ((b ?? 0) - (a ?? 0)) * t;
const mzM = (a: Mano, b: Mano, t: number): Mano => { const q = t >= 0.5 ? b : a; return { ...q, en: [mz(a.en[0], b.en[0], t), mz(a.en[1], b.en[1], t)], ...(a.dedo !== undefined && b.dedo !== undefined ? { dedo: mz(a.dedo, b.dedo, t) } : {}) }; };
const mez = (a: Pose, b: Pose, t: number): Pose => ({ ...a, giro: mz(a.giro, b.giro, t), giroCabeza: mz(a.giroCabeza, b.giroCabeza, t), dx: mz(a.dx, b.dx, t), inclina: mz(a.inclina, b.inclina, t), dobla: mz(a.dobla, b.dobla, t), baja: Math.max(0, mz(a.baja, b.baja, t)),
  cabeza: { rot: mz(a.cabeza?.rot, b.cabeza?.rot, t), dx: mz(a.cabeza?.dx, b.cabeza?.dx, t), dy: mz(a.cabeza?.dy, b.cabeza?.dy, t) }, mI: mzM(a.mI!, b.mI!, t), mD: mzM(a.mD!, b.mD!, t),
  pI: [mz(a.pI![0], b.pI![0], t), mz(a.pI![1], b.pI![1], t)], pD: [mz(a.pD![0], b.pD![0], t), mz(a.pD![1], b.pD![1], t)] });
const linea = (p0: Pose, T: Tr[], f: number): Pose => { let a = p0; for (let i = 0; i < T.length; i++) { if (f < T[i].f0) break; if (i === T.length - 1 || f < T[i + 1].f0) return mez(a, T[i].b, prog(f - T[i].f0, T[i])); a = T[i].b; } return a; };

const cadena = (p0: Pose, T: Tr[], f: number, dI = 2, dD = 5): Pose => { const t = linea(p0, T, f), c = linea(p0, T, f - 1); return { ...t, giroCabeza: c.giroCabeza, cabeza: c.cabeza, mI: linea(p0, T, f - dI).mI, mD: linea(p0, T, f - dD).mD }; };
const con = (p: Pose, c: Partial<Pose>): Pose => ({ ...p, ...c });
const suma = (p: Pose, o: { dx?: number; inc?: number; gc?: number; rot?: number; cdx?: number; cdy?: number; mI?: [number, number]; mD?: [number, number] }): Pose => ({ ...p, dx: (p.dx ?? 0) + (o.dx ?? 0), inclina: (p.inclina ?? 0) + (o.inc ?? 0), giroCabeza: (p.giroCabeza ?? 0) + (o.gc ?? 0),
  cabeza: { rot: (p.cabeza?.rot ?? 0) + (o.rot ?? 0), dx: (p.cabeza?.dx ?? 0) + (o.cdx ?? 0), dy: (p.cabeza?.dy ?? 0) + (o.cdy ?? 0) },
  mI: { ...p.mI!, en: [p.mI!.en[0] + (o.mI?.[0] ?? 0), p.mI!.en[1] + (o.mI?.[1] ?? 0)] }, mD: { ...p.mD!, en: [p.mD!.en[0] + (o.mD?.[0] ?? 0), p.mD!.en[1] + (o.mD?.[1] ?? 0)] } });

const R0: Pose = { giro: 30, giroCabeza: 14, dx: -0.14, inclina: -13, dobla: -0.06, baja: 0, cabeza: { rot: -6, dx: 0.06, dy: 0 }, mI: { en: [-1.42, -2.02], codo: 1, delante: true, dedo: 180 }, mD: { en: [0.5, -1.3], codo: 1, delante: true }, pI: [-0.26, 0], pD: [0.16, 0], giroPies: 20 };
const R0b = con(R0, { mD: { en: [0.02, -1.62], codo: 1, delante: true } });
const R1 = con(R0b, { dx: -0.1, inclina: -8, dobla: -0.03, cabeza: { rot: -1, dx: 0.04, dy: -0.005 }, mI: { en: [-1.34, -1.86], codo: 1, delante: true, dedo: 190 } });
const R2 = con(R1, { giro: 20, giroCabeza: 9, dx: 0.03, inclina: 3, dobla: 0.04, cabeza: { rot: 5, dx: 0.02, dy: -0.01 }, mI: { en: [-0.56, -1.2], codo: 1, delante: true }, mD: { en: [0.6, -1.42], codo: 1, delante: true } });
const R3 = con(R2, { giro: 14, giroCabeza: 5, dx: 0.15, inclina: 14, dobla: 0.1, cabeza: { rot: 11, dx: 0.02, dy: -0.01 }, mI: { en: [-0.5, -2.6], codo: 1, delante: true }, mD: { en: [1.3, -2.25], codo: -1, delante: true } });
const R4 = con(R3, { dx: 0.22, inclina: 12, pD: [0.66, 0], mI: { en: [-0.3, -2.6], codo: 1, delante: true }, mD: { en: [1.46, -2.25], codo: -1, delante: true } });
const R5 = con(R4, { inclina: 9, dobla: 0.16, baja: 0, cabeza: { rot: 13, dx: 0.03, dy: 0.045 }, mI: { en: [0.3, -1.68], codo: 1, delante: true }, mD: { en: [0.56, -1.7], codo: -1, delante: true } });
const RT: Tr[] = [{ f0: 8, b: R0b, ant: 2, k: 0.05, mov: 5, sob: 0.05 }, { f0: 29, b: R1, ant: 1, k: 0.03, mov: 4, sob: 0, set: 0 }, { f0: 48, b: R2, ant: 1, k: 0.04, mov: 5, sob: 0.06 }, { f0: 73, b: R3, ant: 1, k: 0.04, mov: 5, sob: 0.07, set: 5 },
  { f0: 84, b: R4, ant: 1, k: 0.04, mov: 9, sob: 0.03, set: 4 }, { f0: 98, b: R5, ant: 1, k: 0.04, mov: 4, sob: 0.05, set: 6 }];
const rPDy: K[] = [[0, 0, S], [84, 0, S], [89, -0.08], [94, 0, S], [132, 0, S]];
const rPeso: K[] = [[0, 0, S], [36, 0, S], [44, 0.035, S], [62, 0.035, S], [69, 0.05, S], [73, 0.075, S], [132, 0.075, S]];
const rMira: K[] = [[0, 0, S], [34, 0, S], [42, -6, S], [48, -6, S], [54, 0, S], [62, 0, S], [66, 4, S], [70, 1, S], [73, -2, S], [132, -2, S]];
const rTraga: K[] = [[0, 0, S], [117, 0, S], [120, 0.04, S], [124, 0, S], [132, 0, S]];
const rSomb: K[] = [[0, 0, S], [75, 0, S], [78, -0.12, S], [81, 0.012], [84, 0, S], [132, 0, S]];
const poseRico = (f: number, manos?: "sin" | "solo"): Pose => { let p = cadena(R0, RT, f, 1, 4);
  const e = f < 29 ? Math.max(0.22, campana(f, 1, 13), campana(f, 14, 27)) * (f > 26 ? (29 - f) / 3 : 1) : 0, o = Math.sin(2 * Math.PI * f / 5), o2 = Math.sin(2 * Math.PI * (f - 1.5) / 5);
  const atras = 7 * (campana(f, 0, 12) + campana(f, 13, 26));
  const miedo = f < 70 ? 0 : f < 76 ? (f - 70) / 6 * 0.6 : f < 98 ? 1 : 0.55, sep = ss((f - 71) / 3) * (f < 75 ? 1 : 0), t = Math.sin(2 * Math.PI * f / 4) * miedo, t2 = Math.sin(2 * Math.PI * (f - 1) / 4) * miedo;
  p = suma(p, { dx: ev(rPeso, f), inc: 1.5 * o * e + 0.35 * t + ev(rPeso, f) * 12, rot: atras * 0.9 + 1.2 * o * e + ev(rMira, f), cdy: 0.014 * o * e - atras * 0.002 + ev(rTraga, f), cdx: atras * 0.004,
    mI: [0.02 * o2 * e + 0.011 * t2 - 0.1 * sep, 0.035 * o2 * e + 0.012 * t - 0.08 * sep], mD: [0.012 * t, 0.03 * o2 * e + 0.012 * t2] });
  return { ...p, pD: [p.pD![0], ev(rPDy, f)], tocadoDy: -0.045 * Math.max(0, o) * e + ev(rSomb, f) - (f >= 124 ? 0.04 * Math.sin(Math.PI * (f - 124) / 4) ** 2 : 0), cara: caraRico(f), manos, tenso: TENSO, piernasRectas: true, brazosRectos: true, sombraCara: sombraGiro(p.giroCabeza ?? 0) }; };
const caraRico = (f: number): Cara => { const pp = (a: number) => f === a || f === a + 1;
  if (f < 30) return { ojos: "arco", boca: Math.floor(f / 3) % 2 ? "abierta" : "risa", cejas: [12, 12, 0.05, 0.05] };
  if (pp(40) || pp(64)) return { ojos: "cerrado", boca: f < 51 ? "seria" : "o", cejas: [-8, -12, 0.05, 0.08] };
  if (f < 48) return { ojos: "punto", boca: "seria", cejas: [-6, -12, 0.04, 0.08], mira: -1 };
  if (f < 51) return { ojos: "plato", boca: "seria", cejas: [-12, -12, 0.1, 0.1] };
  if (f < 74) return { ojos: "plato", boca: "o", cejas: [-12, -12, 0.1, 0.1], ...(f >= 63 ? { mira: f < 66 ? -1 : f < 69 ? 0 : 1 } : {}) };
  if (f < 98) return { ojos: "OO", boca: "grito", cejas: [-18, -18, 0.09, 0.09] };
  if (pp(110)) return { ojos: "cerrado", boca: "baja", cejas: [-16, -16, 0.06, 0.06] };
  if (f < 118) return { ojos: "plato", boca: "baja", cejas: [-16, -16, 0.06, 0.06], mira: -1 };
  if (f < 124) return { ojos: "plato", boca: "seria", cejas: [-16, -16, 0.05, 0.05], mira: -1 };
  return { ojos: "punto", boca: "baja", cejas: [-16, -16, 0.06, 0.06], mira: -1 }; };

const C0: Pose = { giro: 20, giroCabeza: 9, dx: -0.01, inclina: -6, dobla: 0.04, baja: 0, cabeza: { rot: -8, dx: -0.03, dy: 0.01 }, mI: { en: [-1.12, -1.52], codo: 1, delante: true }, mD: { en: [0.1, -1.84], codo: -1, delante: true }, pI: [-0.1, 0], pD: [0.06, 0] };
const C1 = con(C0, { giro: 16, giroCabeza: 6, dx: 0.03, inclina: -3, cabeza: { rot: -4, dx: -0.02, dy: 0.01 }, mI: { en: [-0.055, -1.85], codo: 1, delante: true } });
const CT: Tr[] = [{ f0: 26, b: C1, ant: 2, k: 0.04, mov: 6, sob: 0.03, set: 6 }];
const cGC: K[] = [[0, 0, S], [34, 0, S], [42, 4, S], [50, 4, S], [52, 7, S], [56, 7, S], [59, 2, S], [60, 2, S], [68, -3, S], [99, -3, S], [102, -8, S], [106, -8, S], [110, -3, S], [132, -3, S]];
const cPeso: K[] = [[0, 0, S], [40, 0, S], [48, 0.03, S], [60, 0.03, S], [70, 0.075, S], [84, 0.075, S], [94, 0.045, S], [116, 0.045, S], [126, 0.06, S], [132, 0.06, S]];
const cAs: K[] = [[0, 0, S], [7, 0, S], [10, 1, S], [13, 0, S], [58, 0, S], [60, 0.8, S], [63, 0, S], [109, 0, S], [111, 0.8, S], [114, 0, S], [132, 0, S]];
const poseCura = (f: number, manos?: "sin" | "solo"): Pose => { let p = cadena(C0, CT, f, 2, 2);
  const da = 0;
  const k = ss((f - 34) / 6), a = 2 * Math.PI * f / 14;
  const as = ev(cAs, f);
  p = suma(p, { dx: ev(cPeso, f), inc: ev(cPeso, f) * 40 - 1.2 * da, gc: ev(cGC, f), rot: -2.2 * da + 4.5 * as, cdy: 0.022 * as, mI: [-0.07 * da + 0.02 * k * Math.cos(a), -0.02 * da + 0.022 * k * Math.sin(a)], mD: [-0.02 * k * Math.cos(a), -0.022 * k * Math.sin(a)] });
  return { ...p, cara: caraCura(f), manos, tenso: TENSO, brazosRectos: true, sombraCara: sombraGiro(p.giroCabeza ?? 0) }; };
const caraCura = (f: number): Cara => { const pp = (a: number) => f === a || f === a + 1;
  if (pp(20)) return { ojos: "cerrado", boca: "neutra", cejas: [-6, -6, 0.03, 0.03] };
  if (f < 37) return { ojos: "luna", boca: "neutra", cejas: [-6, -6, 0.03, 0.03], mira: -1 };
  if (f < 38) return { ojos: "media", boca: "mueca", cejas: [-6, -6, 0.03, 0.03] };
  if (f === 51 || f === 57) return { ojoI: "media", ojoD: "cerrado", boca: "mueca", cejas: [-4, -10, 0, 0.05], mira: -1 };
  if (f > 51 && f < 57) return { ojoI: "luna", ojoD: "cerrado", boca: "mueca", cejas: [-4, -14, 0, 0.07], mira: -1 };
  if (f === 100 || f === 108) return { ojoI: "media", ojoD: "cerrado", boca: "sonrisa", cejas: [-4, -10, 0, 0.05], mira: 1 };
  if (f > 100 && f < 108) return { ojoI: "luna", ojoD: "cerrado", boca: "sonrisa", cejas: [-4, -14, 0, 0.07], mira: 1 };
  return { ojos: "cerrado", boca: f < 58 ? "mueca" : "sonrisa", cejas: [-8, -8, 0.03, 0.03] }; };
export const poseDe = (n: string, f: number, manos?: "sin" | "solo"): Pose => n === "herrero" ? poseHerrero(f, manos) : n === "rico" ? poseRico(f, manos) : poseCura(f, manos);
const fig = (n: string, f: number, manos?: "sin" | "solo") => figura(TODOS[n], poseDe(n, f, manos));
const ORDEN = ["cura", "rico", "herrero"], XI = -340, AN = 2000, FONDO: Record<string, number> = { cura: 0.94 };
const grupo = (f: number) => ORDEN.map((n) => g(fig(n, f).svg, `transform="translate(${X[n] - XI} ${FONDO[n] ? -16 : 0}) scale(${FONDO[n] ?? 1})"`)).join("");
const z = (f: number) => String(f).padStart(3, "0");
if (process.env.PREV) { const [a, b, st] = process.env.PREV.split(",").map(Number), k = 0.29, cw = Math.round(AN * k), ch = 372, col = 3; let o = ""; const fs_: number[] = []; for (let f = a; f <= b; f += st) fs_.push(f);
  fs_.forEach((f, i) => { const x = (i % col) * cw, y = Math.floor(i / col) * ch; o += g(grupo(f), `transform="translate(${x} ${y + ch - 12}) scale(${k})"`) + `<text x="${x + 8}" y="${y + 26}" font-family="Arial" font-size="22" font-weight="bold" fill="#2E2E2E">f${f}</text>`; });
  sale("acc3_tira", cw * col, ch * Math.ceil(fs_.length / col), o, "#8C8C8C"); }
else if (process.env.MIDE) { const Kp = 1080 / 930, out: any = {};
  for (const n of ["herrero", "cura", "rico"]) { out[n] = []; for (let f = 0; f < NF; f++) { const d = fig(n, f), c = (q: string) => { const p = d.piezas.find((e) => e.n === q)!; const v = p.c ?? [(p.caja[0] + p.caja[2]) / 2, (p.caja[1] + p.caja[3]) / 2]; return [v[0] * Kp, v[1] * Kp]; };
    const q = (k: string) => { const p = d.piezas.find((e) => e.n === k)!; return { capa: p.capa, caja: p.caja.map((v: number) => v * Kp) }; };
    out[n].push({ f, cajas: { cabeza: q("cabeza"), torso: q("torso"), mano_i: q("mano_i"), mano_d: q("mano_d") }, cabeza: c("cabeza"), mano_i: c("mano_i"), mano_d: c("mano_d"), hombro_i: c("hombro_i"), hombro_d: c("hombro_d"), pie_i: c("pie_i"), pie_d: c("pie_d") }); } }
  fs.writeFileSync("acc3_mide.json", JSON.stringify(out)); }
else if (process.env.MP4) { const Kp = 1080 / 930, w = 2 * Math.round(AN * Kp / 2); const RG = (process.env.RANGO ?? "0,999").split(",").map(Number); for (let f = Math.max(0, RG[0]); f < NF && f <= RG[1]; f++) sale("acc3_" + z(f), w, 1080, g(grupo(f), `transform="translate(0 ${1080 - 36}) scale(${Kp})"`), "#8C8C8C"); }
else { const W = 760, H = 930, X0 = 380, Y0 = 900, AL = 2048, Kp = AL / H, w = Math.round(W * Kp), U = 0.0025, r1 = (v: number) => Math.round(v * 10) / 10, solo = process.argv[2];
  const out: any = { fps: 30, fotogramas: NF, ancho_px: w, alto_px: AL, px_por_unidad: Kp, m_por_unidad: U, suelo_y_px: Math.round(Y0 * Kp), centro_x_px: Math.round(X0 * Kp),
    contacto_f: 22, cambio_de_mano_f: [64, 68], mano_de_la_barra: "mano_i en f22-63; las dos en f64-67; mano_d desde f68",
    leeme: ["Gancho P01 v2.1 (accion3), 133 f (f0-132). Una tarjeta por personaje (misma caja en todos los fotogramas): <n>_cuerpo_%03d.png y <n>_manos_%03d.png. posicion_grupo = x del centro de cada tarjeta respecto al herrero.",
      "unidades y tarjeta_m = [x, z] en el plano de la tarjeta, origen en el suelo bajo el centro de la figura; x a la derecha de pantalla, z arriba. giro_grados = direccion del brazo en la mano (angulo de la muneca), antihorario en pantalla con y hacia abajo, 0 = derecha.",
      "herrero.agarra = true desde f22 (contacto y cambio de padre de la barra a mano_i). Mano quieta f22-f30. Barra en alto: llega f42, asentada f46. Baja por fuera f57-f64 (brazo = palo recto de largo fijo) hasta el centro bajo de la judia. Cambio de mano: mano_d coge en f64 pegada a mano_i, las dos f64-67 con los brazos en V, mano_i suelta en f68 (cambio de padre a mano_d en f68). Giro de la ropa f63-f72 (24 -> -6 grados). Ofrecida con mano_d: llega f73-74, asentada f77; un palmo mas f91-f95.",
      "herrero[f].barra = la mano que manda en la barra en ese fotograma (posicion, capa) y giro_grados DE LA BARRA: en linea con el brazo hasta f67, gira f68-72 y desde f73 es 0 = HORIZONTAL apuntando al rico (el brazo que ofrece va 16 grados por debajo de la horizontal, bola a la altura del pecho).",
      "Pasos (dentro de la tarjeta, que no se mueve): herrero pie_d despega f62 y apoya f72 (+0,24 D = 0,12 m a la derecha); rico pie_d despega f84 y apoya f94. pie_i y pie_d por fotograma en el json."],
    posicion_grupo: Object.fromEntries(Object.keys(X).map((n) => [n, { unidades: X[n], m: X[n] * U, fondo_m: n === "cura" ? 0.8 : 0 }])), personajes: {} };
  const RG = (process.env.RANGO ?? "0,999").split(",").map(Number);
  for (const n of ["herrero", "rico", "cura"]) { const cu: any[] = [];
    for (let f = 0; f < NF; f++) { const d = fig(n, f), m = (q: string) => { const p = d.piezas.find((e) => e.n === q)!; const v = p.c ?? [(p.caja[0] + p.caja[2]) / 2, (p.caja[1] + p.caja[3]) / 2]; return { unidades: [r1(v[0]), r1(-v[1])], tarjeta_m: [Math.round(v[0] * U * 1e4) / 1e4, Math.round(-v[1] * U * 1e4) / 1e4], px: [Math.round((v[0] + X0) * Kp), Math.round((v[1] + Y0) * Kp)], capa: p.capa, ...(p.ang !== undefined ? { giro_grados: r1(p.ang) } : {}) }; };
      cu.push({ f, ...(n === "herrero" ? { agarra: f >= 22, mano_barra: f < 64 ? "mano_i" : f < 68 ? "ambas" : "mano_d", barra: (() => { const b: any = m(f < 68 ? "mano_i" : "mano_d"); if (f >= 68) b.giro_grados = f >= 73 ? 0 : r1(b.giro_grados * (73 - f) / 5); return b; })() } : {}), giro_cuerpo: r1(poseDe(n, f).giro ?? 0), mano_i: m("mano_i"), mano_d: m("mano_d"), pie_i: m("pie_i"), pie_d: m("pie_d") });
      if ((!solo || solo === n) && f >= RG[0] && f <= RG[1]) { sale(`${n}_cuerpo_${z(f)}`, w, AL, g(fig(n, f, "sin").svg, `transform="scale(${Kp}) translate(${X0} ${Y0})"`)); sale(`${n}_manos_${z(f)}`, w, AL, g(fig(n, f, "solo").svg, `transform="scale(${Kp}) translate(${X0} ${Y0})"`)); } }
    out.personajes[n] = cu; }
  fs.writeFileSync("accion.json", JSON.stringify(out, null, 1)); }
