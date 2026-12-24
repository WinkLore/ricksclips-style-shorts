// cast.ts - the characters: each one is a head ball, a bean body and the clothes painted on the invisible cylinder (shirt, apron, cassock, coat,
// hats, hair). TODOS is the whole cast by name. Copy one, change shapes and colours, and you have a new character with the same build.
import { P, TINTA, f, suave, relleno, trazo, dentroDe, lineal, g, difumina, pincel, oscuro, SOMBRA } from "./engine";
import { D, Cil, Personaje, bola, judia, cil, parche, raya, toque, puntada, rect, metal, hebilla, rayasV, canale, cuadros, motas, rasgos } from "./figure";

const r = Math.PI / 180;
const gr = (pts: [number, number][], ky = 1): P[] => pts.map(([a, y]) => [a * r, y * ky]);
const ACERO: [string, string, string] = ["#FFFFFF", "#C9CED6", "#737B88"];
const TODO = `M${-2 * D} ${-2 * D}H${2 * D}V${2 * D}H${-2 * D}Z`;

const pelo = (c: Cil, pts: P[], color: string, sombra: string, veta: string, borde?: [number, number], w = 0.017 * D) => { const d = c.cara(pts, 10); if (!d) return "";
  return `<path d="${d}" fill="#6B5580" opacity="0.2" transform="translate(2.4 6)"/>` + relleno(d, color) + dentroDe(d, relleno(TODO, lineal([-0.3 * D, -0.5 * D], [0.35 * D, 0.45 * D], [[0, veta, 0.85], [0.32, veta, 0], [0.55, sombra, 0], [1, sombra, 0.75]]))) + (borde ? trazo(c.linea(pts.slice(borde[0], borde[1] + 1)), w, oscuro(color, 0.4)) : trazo(d, w, oscuro(color, 0.4))); };
const borron = (c: Cil, th: number, y: number, rx: number, ry: number, color: string, op: number) => c.pega(th, y, `<ellipse rx="${rx}" ry="${ry}" fill="${color}" opacity="${op}" filter="${difumina(Math.min(rx, ry) * 0.5)}"/>`, 0.2);
const velado = (h: string, op: number) => g(h, `opacity="${op}"`);

const herreraT = { ancho0: 0.6, ancho1: 0.76, alto: 0.86, tuerce: 0.014 }, HtH = herreraT.alto * D;
const LINO = "#EAD7A6", LINO_O = "#8E7648", CUERO = "#AB6A3A", CUERO_O = "#5C331B", CUERO_C = "#DCA26C", TEJA = "#D9562E", TEJA_O = "#8A2C14";
const delantal = (Y: number, fuerte = false) => (c: Cil): string => { let o = "";

  o += canale(c, -180 * r, 180 * r, 0, Y, 26, "#C6AE78", 1.7, 0.75);
  [[-76, 0.36, -71, 0.47], [79, 0.37, 73, 0.47], [-84, 0.58, -77, 0.7], [102, 0.3, 97, 0.46], [150, 0.6, 145, 0.76], [212, 0.3, 216, 0.46], [250, 0.58, 256, 0.72]].forEach(([a, y0, b, y1]) => { o += toque(c, gr([[a, y0], [(a + b) / 2 + 1.5, (y0 + y1) / 2], [b, y1]], Y), 3.4, LINO_O, 0.55); });
  o += parche(c, rect(-180 * r, 180 * r, 0.83 * Y, 1.2 * Y), "#4F4759") + raya(c, [[-180 * r, 0.832 * Y], [180 * r, 0.832 * Y]], 2.4, "#2B2634") + toque(c, gr([[120, 0.87], [126, 0.97]], Y), 3, "#2B2634", 0.6) + toque(c, gr([[200, 0.86], [196, 0.97]], Y), 3, "#2B2634", 0.6);
  o += parche(c, rect(64 * r, 296 * r, 0.47 * Y, 0.535 * Y), "#7C4E2B", 2.3, CUERO_O, 8, 3) + toque(c, gr([[150, 0.485], [210, 0.485]], Y), 2, CUERO_C, 0.5);
  o += parche(c, gr([[-31, 0.34], [-20, 0.33], [-44, 0.02], [-56, 0.02]], Y), "#7C4E2B", 2.3, CUERO_O, 8, 3) + parche(c, gr([[31, 0.34], [20, 0.33], [44, 0.02], [56, 0.02]], Y), "#7C4E2B", 2.3, CUERO_O, 8, 3);
  o += parche(c, gr([[-27, 0.31], [27, 0.31], [30, 0.47], [63, 0.5], [68, 1.2], [-68, 1.2], [-63, 0.5], [-30, 0.47]], Y), CUERO, 2.8, CUERO_O, 8, 4);

  o += toque(c, gr([[-18, 0.36], [-15.5, 0.62], [-18, 0.98]], Y), 8, CUERO_C, 0.42) + toque(c, gr([[-11, 0.5], [-10, 0.6]], Y), 3, "#F1C594", 0.6);
  o += toque(c, gr([[-52, 0.62], [-47, 0.8]], Y), 4, CUERO_C, 0.4) + toque(c, gr([[30, 0.87], [45, 0.9]], Y), 3, CUERO_C, 0.45) + toque(c, gr([[7, 0.4], [20, 0.425]], Y), 2.4, CUERO_C, 0.5) + toque(c, gr([[-40, 0.95], [-28, 0.93]], Y), 2.4, CUERO_C, 0.4);
  o += toque(c, gr([[38, 0.55], [31, 0.67]], Y), 3.6, CUERO_O, 0.5) + toque(c, gr([[-36, 0.55], [-29, 0.65]], Y), 3.6, CUERO_O, 0.5) + toque(c, gr([[-57, 0.86], [-49, 1.02]], Y), 4.4, CUERO_O, 0.4) + toque(c, gr([[50, 0.6], [57, 0.76]], Y), 3.4, CUERO_O, 0.4) + toque(c, gr([[24, 0.86], [26, 0.97]], Y), 3, CUERO_O, 0.35);
  o += puntada(c, gr([[-23, 0.34], [23, 0.34], [26, 0.5], [59, 0.535], [63, 1.2]], Y), "#F0DDB4") + puntada(c, gr([[-23, 0.34], [-26, 0.5], [-59, 0.535], [-63, 1.2]], Y), "#F0DDB4");
  o += parche(c, gr([[-21, 0.62], [21, 0.615], [19, 0.8], [-18, 0.81]], Y), "#93592F", 2.4, CUERO_O, 8, 3) + puntada(c, gr([[-18, 0.65], [18, 0.645]], Y), "#F0DDB4", 1.8) + toque(c, gr([[-16, 0.77], [-4, 0.785]], Y), 2.4, CUERO_C, 0.5);

  o += raya(c, gr([[-5, 0.625], [-7.5, 0.52]], Y), 6.4, "#3D3540") + toque(c, gr([[-6.6, 0.6], [-8.2, 0.535]], Y), 1.6, "#9C93A4", 0.9) + raya(c, gr([[7, 0.625], [10, 0.545]], Y), 5, "#8B93A1") + toque(c, gr([[6.4, 0.61], [9, 0.555]], Y), 1.5, "#EEF1F6", 0.95);
  [[-21, 0.355], [21, 0.355], [-57, 0.52], [57, 0.52]].forEach(([a, y]) => { o += c.pega(a * r, y * Y, `<circle cx="1.6" cy="2.6" r="6" fill="#2B1526" opacity="0.35"/>`) + metal(c, a * r, y * Y, 5.4, ...ACERO); });
  o += parche(c, gr([[38, 0.5], [54, 0.5], [52, 0.73], [47, 0.7], [41, 0.75]], Y), "#AFC0C5", 2.2, "#55686F", 8, 3) + toque(c, gr([[46, 0.52], [45, 0.69]], Y), 2, "#6F8188", 0.8) + toque(c, gr([[50.5, 0.52], [50, 0.62]], Y), 1.6, "#6F8188", 0.6) + borron(c, 47 * r, 0.66 * Y, 5, 4, "#2A1D1A", 0.35);
  o += borron(c, -40 * r, 0.7 * Y, 11, 7, "#2A1D1A", 0.3) + borron(c, 14 * r, 0.92 * Y, 12, 6, "#2A1D1A", 0.26) + borron(c, -84 * r, 0.3 * Y, 7, 9, "#2A1D1A", 0.16);

  o += parche(c, rect(-180 * r, 180 * r, -0.1 * Y, 0.17 * Y), TEJA) + raya(c, gr([[-180, 0.17], [-40, 0.165]], Y), 2.4, TEJA_O) + raya(c, gr([[34, 0.165], [180, 0.17]], Y), 2.4, TEJA_O);
  o += parche(c, gr([[-40, 0.15], [34, 0.15], [2, 0.335]], Y), TEJA, 2.6, TEJA_O, 8, 3.5);
  o += toque(c, gr([[-22, 0.165], [-8, 0.24], [0, 0.3]], Y), 2.6, TEJA_O, 0.7) + toque(c, gr([[16, 0.165], [8, 0.23], [4, 0.285]], Y), 2.2, TEJA_O, 0.6) + toque(c, gr([[-30, 0.175], [-12, 0.2]], Y), 2.4, "#F58C62", 0.7) + puntada(c, gr([[-32, 0.19], [1, 0.305], [27, 0.19]], Y), "#F8C9B2", 1.4, "2 4.4");
  o += parche(c, gr([[52, 0.19], [64, 0.2], [70, 0.34], [58, 0.3]], Y), "#BC4B27", 2.2, TEJA_O, 8, 2.5) + parche(c, gr([[44, 0.13], [58, 0.11], [62, 0.2], [50, 0.215]], Y), "#E0683F", 2.2, TEJA_O, 8, 2.5);
  if (fuerte) {
    o += toque(c, gr([[-24, 0.39], [-8, 0.44], [10, 0.43]], Y), 3, CUERO_O, 0.5) + toque(c, gr([[22, 0.39], [12, 0.47]], Y), 3, CUERO_O, 0.45) + toque(c, gr([[-36, 0.06], [-26, 0.28]], Y), 2, "#D9A774", 0.7) + toque(c, gr([[36, 0.06], [26, 0.28]], Y), 2, "#D9A774", 0.6); }
  return o; };
const herreraTorso = delantal(HtH);
const monyo = (cx: number, y: number) => { const R = 0.168 * D, d = suave([[cx - R, y + 0.02 * D], [cx - R * 0.86, y - R * 0.62], [cx - R * 0.24, y - R * 1.04], [cx + R * 0.5, y - R * 0.9], [cx + R * 1.02, y - R * 0.14], [cx + R * 0.74, y + R * 0.6], [cx, y + R * 0.9], [cx - R * 0.74, y + R * 0.6]], true, 0.85);
  return trazo(d, 0.075 * D) + relleno(d, "#6B4227") + dentroDe(d, `<path d="${d}" fill="#3A2114" opacity="0.6" transform="translate(${0.07 * D} ${0.06 * D})"/>` +
    pincel([[cx - R * 0.62, y - R * 0.3], [cx - R * 0.3, y - R * 0.72], [cx + R * 0.2, y - R * 0.78]], 6, "#B98050", 0.9) + pincel([[cx - R * 0.2, y - R * 0.1], [cx + R * 0.2, y - R * 0.36], [cx + R * 0.6, y - R * 0.2]], 2.6, "#3A2114", 0.9) + pincel([[cx - R * 0.5, y + R * 0.2], [cx, y - R * 0.02], [cx + R * 0.5, y + R * 0.16]], 2.2, "#3A2114", 0.8) +
    trazo(`M${cx - R} ${y + R * 0.66}H${cx + R}`, 0.078 * D, TEJA) + pincel([[cx - R * 0.5, y + R * 0.6], [cx + R * 0.1, y + R * 0.58]], 2.4, "#F58C62", 0.9)); };
export const herrera: Personaje = {
  nombre: "herrera",
  cabeza: { forma: bola("herrera", 0.024),
    pinta: (c, cara) => pelo(c, gr([[-180, 0.6], [-106, 0.6], [-88, 0.22], [-76, -0.02], [-66, -0.15], [-57, -0.12], [-50, -0.25], [-37, -0.04], [-20, -0.3], [-3, -0.345], [6, -0.28], [15, -0.335], [35, -0.3], [44, -0.225], [52, -0.26], [64, -0.1], [72, -0.14], [81, 0.06], [91, 0.27], [104, 0.6], [180, 0.6], [180, -0.7], [-180, -0.7]], D), "#6B4227", "#3A2114", "#A06A3F", [1, 19]) +
      parche(c, gr([[-88, 0.22], [-76, -0.02], [-70, 0.03], [-80, 0.26]], D), "#4E2D19") + parche(c, gr([[81, 0.06], [91, 0.27], [85, 0.3], [75, 0.1]], D), "#4E2D19") +
      toque(c, gr([[-44, -0.38], [-24, -0.44], [-8, -0.39]], D), 6, "#B98050", 0.8) + toque(c, gr([[22, -0.42], [42, -0.385], [56, -0.3]], D), 4.4, "#B98050", 0.7) + toque(c, gr([[-70, -0.26], [-62, -0.34]], D), 3, "#B98050", 0.6) +
      toque(c, gr([[-37, -0.04], [-30, -0.26], [-16, -0.47]], D), 2.8, "#3A2114", 0.9) + toque(c, gr([[-42, -0.1], [-40, -0.24]], D), 4, "#B98050", 0.6) + toque(c, gr([[6, -0.28], [9, -0.4]], D), 2, "#3A2114", 0.7) + toque(c, gr([[40, -0.2], [46, -0.32]], D), 2.2, "#3A2114", 0.7) +
      toque(c, gr([[150, -0.3], [160, 0], [156, 0.3]], D), 3, "#3A2114", 0.6) + toque(c, gr([[200, -0.34], [196, -0.05], [204, 0.28]], D), 3, "#3A2114", 0.6) + toque(c, gr([[176, -0.4], [180, -0.1]], D), 5, "#B98050", 0.5) +
      rasgos(c, cara, { semilla: "herrera" }),
    detras: (c, giro) => Math.cos(Math.PI - giro) < 0 ? monyo(0.16 * D * Math.sin(Math.PI - giro), -0.5 * D) : "",
    encima: (c, giro) => Math.cos(Math.PI - giro) >= 0 ? monyo(0.16 * D * Math.sin(Math.PI - giro), -0.47 * D) : "" },
  torso: { forma: judia(herreraT, "herrera"), base: LINO, pinta: herreraTorso, sombra: "#3A1420", brillo: "#FFF1D0" },
  piernas: 1.2, brazos: 0.78,
};

const mandil = (Y: number) => (c: Cil): string => { let o = "";
  o += parche(c, rect(-180 * r, 180 * r, 0.86 * Y, 1.2 * Y), "#4F4759") + raya(c, [[-180 * r, 0.862 * Y], [180 * r, 0.862 * Y]], 2.6, "#2B2634");
  o += parche(c, gr([[-34, 0.36], [-22, 0.35], [-46, 0.02], [-58, 0.02]], Y), "#7C4E2B", 2.6, CUERO_O) + parche(c, gr([[34, 0.36], [22, 0.35], [46, 0.02], [58, 0.02]], Y), "#7C4E2B", 2.6, CUERO_O);
  o += parche(c, gr([[-30, 0.33], [30, 0.33], [31, 0.42], [35, 0.5], [43, 0.57], [54, 0.63], [63, 0.71], [68, 0.82], [70, 1.2], [-70, 1.2], [-68, 0.82], [-63, 0.71], [-54, 0.63], [-43, 0.57], [-35, 0.5], [-31, 0.42]], Y), CUERO, 3, CUERO_O, 8, 4);
  o += toque(c, gr([[-20, 0.4], [-17, 0.66], [-20, 1.0]], Y), 9, CUERO_C, 0.4);

  o += toque(c, gr([[180, 0.2], [181, 0.5], [180, 0.84]], Y), 2.6, "#8E7648", 0.55) + toque(c, gr([[150, 0.3], [148, 0.56]], Y), 2.4, "#8E7648", 0.35) + toque(c, gr([[212, 0.34], [214, 0.58]], Y), 2.4, "#8E7648", 0.35);
  o += parche(c, gr([[122, 0.02], [136, 0.02], [211, 0.68], [198, 0.7]], Y), "#7C4E2B", 2.6, CUERO_O) + parche(c, gr([[238, 0.02], [224, 0.02], [149, 0.68], [162, 0.7]], Y), "#7C4E2B", 2.6, CUERO_O);
  o += toque(c, gr([[130, 0.06], [170, 0.4]], Y), 2.2, CUERO_C, 0.45) + toque(c, gr([[230, 0.06], [190, 0.4]], Y), 2.2, CUERO_C, 0.35);
  o += parche(c, gr([[112, 0.69], [180, 0.665], [248, 0.69], [248, 0.75], [180, 0.725], [112, 0.75]], Y), "#93592F", 2.6, CUERO_O);
  o += c.pega(180 * r, 0.71 * Y, `<g stroke="${CUERO_O}" stroke-width="2.6" stroke-linejoin="round"><path d="M0 0C-9 -15 -27 -15 -25 -1C-24 9 -9 7 0 0Z" fill="#A9683A"/><path d="M0 0C9 -15 27 -15 25 -1C24 9 9 7 0 0Z" fill="#93592F"/><path d="M-3 3L-11 27L-4 28L1 6Z" fill="#93592F"/><path d="M3 3L12 25L5 28L-1 6Z" fill="#7C4E2B"/><ellipse rx="5.5" ry="6.5" fill="#B87644"/></g>`);

  o += parche(c, gr([[-20, 0.64], [20, 0.64], [18, 0.82], [-18, 0.82]], Y), "#93592F", 2.6, CUERO_O) + puntada(c, gr([[-17, 0.675], [17, 0.675]], Y), "#F0DDB4", 1.8);
  [[-24, 0.375], [24, 0.375]].forEach(([a, y]) => { o += metal(c, a * r, y * Y, 5.6, ...ACERO); });
  o += borron(c, 40 * r, 0.9 * Y, 12, 7, "#2A1D1A", 0.3);
  o += parche(c, rect(-180 * r, 180 * r, -0.1 * Y, 0.17 * Y), TEJA) + raya(c, gr([[-180, 0.17], [-40, 0.165]], Y), 2.6, TEJA_O) + raya(c, gr([[34, 0.165], [180, 0.17]], Y), 2.6, TEJA_O);
  o += parche(c, gr([[-40, 0.15], [34, 0.15], [2, 0.335]], Y), TEJA, 2.8, TEJA_O, 8, 3.5) + toque(c, gr([[-30, 0.175], [-12, 0.2]], Y), 2.6, "#F58C62", 0.7);
  o += raya(c, gr([[100, 0.168], [260, 0.168]], Y), 2.6, TEJA_O);
  o += c.pega(180 * r, 0.165 * Y, `<g stroke="${TEJA_O}" stroke-width="2.6" stroke-linejoin="round"><path d="M-2 2L-17 24L-6 27L1 7Z" fill="${TEJA}"/><path d="M2 2L15 26L5 28L-1 7Z" fill="#C24A26"/><ellipse rx="7" ry="6" fill="${TEJA}"/></g>`);
  return o; };

const jubon = (Y: number) => (c: Cil): string => { let o = "";
  o += parche(c, rect(-180 * r, 180 * r, 0.84 * Y, 1.2 * Y), "#2F2A3C") + raya(c, [[-180 * r, 0.84 * Y], [180 * r, 0.84 * Y]], 2.8, "#16121F") + hebilla(c, 6 * r, 0.9 * Y, 20, 15);
  o += raya(c, gr([[6, 0.3], [6, 0.84]], Y), 2.4, "#5A1220");
  [0.4, 0.53, 0.66].forEach((t) => { o += metal(c, 6 * r, t * Y, 7.4); });
  o += parche(c, gr([[-180, -0.1], [180, -0.1], [180, 0.2], [70, 0.22], [36, 0.26], [6, 0.34], [-24, 0.26], [-58, 0.22], [-180, 0.2]], Y), "#8A6240", 3, "#4A3220", 8, 4);
  [-60, -34, -10, 22, 48, 74].forEach((a, i) => { o += toque(c, gr([[a, 0.05 + (i % 2) * 0.04], [a + 3, 0.14 + (i % 2) * 0.04]], Y), 3, "#4A3220", 0.7); });

  [112, 138, 162, 188, 214, 240].forEach((a, i) => { o += toque(c, gr([[a, 0.05 + (i % 2) * 0.04], [a + 3, 0.14 + (i % 2) * 0.04]], Y), 3, "#4A3220", 0.7); });
  o += raya(c, gr([[180, 0.21], [180, 0.6]], Y), 2.4, "#5A1220") + toque(c, gr([[150, 0.3], [154, 0.6]], Y), 2.6, "#5A1220", 0.6) + toque(c, gr([[210, 0.3], [206, 0.6]], Y), 2.6, "#5A1220", 0.6);
  o += parche(c, gr([[180, 0.6], [187, 0.84], [173, 0.84]], Y), "#5E1424", 2.4, "#3A0C16");
  o += metal(c, 168 * r, 0.6 * Y, 6) + metal(c, 192 * r, 0.6 * Y, 6);
  return o; };
const habito = (Y: number) => (c: Cil): string => { let o = "";
  o += raya(c, gr([[-30, 0.0], [0, 0.3], [30, 0.0]], Y), 3, "#2E2018");
  o += c.pega(0, 0.36 * Y, `<g><path d="M0 -15V17M-11 -4H11" stroke="#1E1419" stroke-width="12" stroke-linecap="round"/><path d="M0 -15V17M-11 -4H11" stroke="#E2B565" stroke-width="6" stroke-linecap="round"/></g>`);
  o += raya(c, [[-180 * r, 0.66 * Y], [180 * r, 0.66 * Y]], 11, "#1E1419") + raya(c, [[-180 * r, 0.66 * Y], [180 * r, 0.66 * Y]], 6.5, "#F1E6C8");
  o += raya(c, gr([[20, 0.66], [22, 0.9]], Y), 9.5, "#1E1419") + raya(c, gr([[20, 0.66], [22, 0.9]], Y), 5, "#F1E6C8") + c.pega(20 * r, 0.665 * Y, `<circle r="8" fill="#F1E6C8" stroke="#1E1419" stroke-width="3"/>`);
  o += toque(c, gr([[-50, 0.75], [-48, 0.98]], Y), 3, "#4A3A2E", 0.6) + toque(c, gr([[-12, 0.74], [-11, 0.98]], Y), 3, "#4A3A2E", 0.6) + toque(c, gr([[52, 0.74], [50, 0.98]], Y), 3, "#4A3A2E", 0.6);

  o += raya(c, gr([[122, 0.1], [150, 0.2], [180, 0.235], [210, 0.2], [238, 0.1]], Y), 2.6, "#2E2018") + toque(c, gr([[180, 0.24], [181, 0.45], [180, 0.62]], Y), 2.8, "#4A3A2E", 0.65);
  o += toque(c, gr([[140, 0.3], [143, 0.58]], Y), 2.6, "#4A3A2E", 0.4) + toque(c, gr([[220, 0.3], [217, 0.58]], Y), 2.6, "#4A3A2E", 0.4);
  o += toque(c, gr([[150, 0.75], [152, 0.98]], Y), 3, "#4A3A2E", 0.6) + toque(c, gr([[180, 0.74], [180, 0.98]], Y), 3, "#4A3A2E", 0.6) + toque(c, gr([[212, 0.74], [210, 0.98]], Y), 3, "#4A3A2E", 0.6);
  return o; };
const camisa = (Y: number) => (c: Cil): string => { let o = "";
  o += parche(c, rect(-180 * r, 180 * r, 0.8 * Y, 1.2 * Y), "#6B5136") + raya(c, [[-180 * r, 0.8 * Y], [180 * r, 0.8 * Y]], 2.8, "#3A2A18");
  o += parche(c, gr([[-22, -0.1], [22, -0.1], [3, 0.3]], Y), "#F3E6CC", 2.6, "#2F4E78") + raya(c, gr([[3, 0.3], [3, 0.8]], Y), 2.2, "#2F4E78");
  [0.45, 0.62].forEach((t) => { o += c.pega(3 * r, t * Y, `<circle r="4.6" fill="#F3E6CC" stroke="#2F4E78" stroke-width="2"/>`); });
  o += raya(c, gr([[-70, 0.0], [60, 0.8]], Y), 12, "#1E1419") + raya(c, gr([[-70, 0.0], [60, 0.8]], Y), 7, "#A8733F");
  return o; };
const chaleco = (Y: number) => (c: Cil): string => { let o = "";
  o += parche(c, rect(-180 * r, 180 * r, 0.84 * Y, 1.2 * Y), "#4F4759") + raya(c, [[-180 * r, 0.84 * Y], [180 * r, 0.84 * Y]], 2.8, "#2B2634");
  o += raya(c, gr([[-4, 0.22], [-4, 0.84]], Y), 2.4, "#3A4A24");
  [0.36, 0.52, 0.68].forEach((t) => { o += c.pega(-4 * r, t * Y, `<circle r="5.4" fill="#B98A52" stroke="#3A2A18" stroke-width="2.2"/>`); });
  o += parche(c, rect(-180 * r, 180 * r, -0.1 * Y, 0.2 * Y), "#D9A53C", 2.8, "#7A5412") + parche(c, gr([[24, 0.16], [44, 0.16], [42, 0.5], [28, 0.48]], Y), "#D9A53C", 2.6, "#7A5412", 8, 3) + toque(c, gr([[-40, 0.05], [-10, 0.07]], Y), 3, "#F2CE7A", 0.7);
  return o; };

const barbaDentro = (c: Cil) => parche(c, gr([[-78, 0.08], [-64, 0.2], [-44, 0.27], [-22, 0.315], [0, 0.33], [22, 0.315], [44, 0.27], [64, 0.2], [78, 0.08], [88, 0.6], [-88, 0.6]], D), "#F6F3FA", 3.2, "#7F7790", 8, 3) + toque(c, gr([[-70, 0.2], [-46, 0.305], [-22, 0.355], [0, 0.37], [22, 0.355], [46, 0.305], [70, 0.2]], D), 9, "#B9AFCB", 0.5) +
  [[-40, 0.33, -37, 0.43], [-14, 0.36, -13, 0.46], [14, 0.36, 15, 0.46], [40, 0.33, 37, 0.43]].map(([a, y0, b, y1]) => toque(c, gr([[a, y0], [b, y1]], D), 2.4, "#A9A2B6", 0.85)).join("");
const cejasBlancas = (c: Cil) => [-1, 1].map((s) => c.pega(s * 17 * r, -0.2 * D, `<g transform="rotate(${s * 7})"><path d="M${-0.085 * D} 0Q0 ${-0.04 * D} ${0.085 * D} 0" fill="none" stroke="#1E1419" stroke-width="${0.085 * D}" stroke-linecap="round"/><path d="M${-0.085 * D} 0Q0 ${-0.04 * D} ${0.085 * D} 0" fill="none" stroke="#FFFFFF" stroke-width="${0.05 * D}" stroke-linecap="round"/></g>`)).join("");
const herreroT = { ancho0: 0.93, ancho1: 0.8, alto: 1.06, n: 2.6, tuerce: 0.016 }, HtO = herreroT.alto * D;
const PEL = "#4A2E1E", PEL_O = "#2B190E", PEL_C = "#8E6240";
const GOR = "#8F5A31", GOR_O = "#4A2814", GOR_C = "#D29A62", GOR_B = "#B67A44";

const gorro = (cx: number) => { const q = (pts: [number, number][]): P[] => pts.map(([x, y]) => [x * D + cx, y * D] as P);
  const bajo = q([[-0.5, -0.2], [-0.4, -0.33], [-0.2, -0.42], [0.02, -0.445], [0.24, -0.42], [0.41, -0.32], [0.5, -0.19]]);
  const alto = q([[0.535, -0.37], [0.45, -0.57], [0.27, -0.69], [0.04, -0.735], [-0.2, -0.705], [-0.4, -0.6], [-0.525, -0.41]]);
  const banda = q([[0.52, -0.29], [0.42, -0.41], [0.24, -0.505], [0.02, -0.53], [-0.2, -0.51], [-0.4, -0.42], [-0.515, -0.3]]);
  const d = suave([...bajo, ...alto], true, 0.8), dB = suave([...bajo, ...banda], true, 0.7);
  const cuerpo = relleno(d, GOR) + dentroDe(d,
    `<path d="${d}" fill="${GOR_O}" opacity="0.55" transform="translate(${0.13 * D} ${0.07 * D})"/>` +
    pincel(q([[-0.42, -0.5], [-0.3, -0.62], [-0.1, -0.68]]), 0.05 * D, GOR_C, 0.6) + pincel(q([[-0.35, -0.53], [-0.27, -0.6]]), 0.018 * D, "#F3CFA0", 0.75) +
    relleno(dB, GOR_B) + dentroDe(dB, `<path d="${dB}" fill="${GOR_O}" opacity="0.5" transform="translate(${0.2 * D} ${0.03 * D})"/>` + pincel(q([[-0.44, -0.33], [-0.3, -0.43], [-0.1, -0.475]]), 0.022 * D, "#E9B983", 0.7)) +
    trazo("M" + banda.map((p) => f(p[0]) + " " + f(p[1])).join("L"), 0.013 * D, GOR_O, 'stroke-linejoin="round"') +
    "");
  return g(trazo(d, 0.088 * D, TINTA, 'stroke-linejoin="round"') + cuerpo, `transform="rotate(-8 0 ${-0.3 * D}) translate(0 ${-0.4 * D}) scale(0.94 0.8) translate(0 ${0.4 * D})"`); };
export const herrero: Personaje = {
  nombre: "herrero",
  cabeza: { forma: bola("herrero", 0.022, 0.93),
    pinta: (c, cara) => pelo(c, gr([[-180, 0.6], [-102, 0.6], [-90, 0.04], [-78, -0.14], [-66, -0.21], [-58, -0.3], [-53, -0.12], [-47, -0.02], [-41, -0.26], [-27, -0.33], [-14, -0.29], [3, -0.35], [16, -0.3], [30, -0.345], [45, -0.27], [57, -0.29], [69, -0.2], [80, -0.17], [91, 0.04], [103, 0.6], [180, 0.6], [180, -0.7], [-180, -0.7]], D), PEL, PEL_O, PEL_C, [1, 19]) +
      parche(c, gr([[-90, 0.04], [-78, -0.14], [-69, -0.1], [-72, 0.2], [-85, 0.24]], D), PEL, 2.2, PEL_O) + parche(c, gr([[80, -0.17], [91, 0.04], [87, 0.24], [74, 0.2], [70, -0.08]], D), PEL, 2.2, PEL_O) + toque(c, gr([[78, -0.06], [80, 0.14]], D), 3, PEL_C, 0.7) +
      toque(c, gr([[-62, -0.24], [-60, -0.32]], D), 2.4, PEL_C, 0.7) + toque(c, gr([[62, -0.26], [64, -0.33]], D), 2.2, PEL_C, 0.6) +
      toque(c, gr([[150, -0.3], [158, 0.05], [152, 0.32]], D), 3, PEL_O, 0.7) + toque(c, gr([[205, -0.32], [200, 0], [207, 0.3]], D), 3, PEL_O, 0.7) + toque(c, gr([[178, -0.42], [182, -0.12]], D), 5, PEL_C, 0.5) +
      `<path d="M${-0.6 * D} ${-0.6 * D}H${0.6 * D}V${-0.33 * D}Q0 ${-0.5 * D} ${-0.6 * D} ${-0.33 * D}Z" fill="#2B1526" opacity="0.22" filter="${difumina(0.014 * D)}" transform="translate(${0.02 * D} ${0.03 * D})"/>` +
      toque(c, gr([[27, 0.15], [34, 0.135], [41, 0.15]], D), 5.4, "#4A3A3C", 0.5) + toque(c, gr([[30, 0.19], [37, 0.185]], D), 3.6, "#4A3A3C", 0.4) +
      rasgos(c, cara, { semilla: "herrero", yOjos: -0.09, yBoca: 0.13 }),
    encima: (c, giro) => gorro(0.05 * D * Math.sin(-giro)) },
  torso: { forma: judia(herreroT, "herrero"), base: LINO, pinta: mandil(HtO), sombra: "#4A2A1E", brillo: "#FFF1D0", velo: 0.3, borde: 0.075 },
  piernas: 1.18, brazos: 0.92, arqueo: 0.03, solapa: 0.1,
};

const viejoT = { ancho0: 0.5, ancho1: 0.56, alto: 0.96, tuerce: -0.02 }, HtV = viejoT.alto * D;
const viejoTorso = (c: Cil): string => { const Y = HtV; let o = "";
  o += canale(c, -180 * r, 180 * r, 0, Y, 30, "#44552F", 2.2, 0.6) + canale(c, -177 * r, 183 * r, 0, Y, 30, "#A3B67A", 1, 0.6);
  o += parche(c, rect(-180 * r, 180 * r, 0.86 * Y, 1.2 * Y), "#6A5647") + raya(c, [[-180 * r, 0.86 * Y], [180 * r, 0.86 * Y]], 3);
  o += rayasV(c, -180 * r, 180 * r, 0.8 * Y, 0.86 * Y, 36, "#44552F", 0.45, 0.7) + raya(c, [[-180 * r, 0.8 * Y], [180 * r, 0.8 * Y]], 1.8, "#44552F");

  o += parche(c, gr([[-2, 0.2], [14, 0.2], [13, 0.86], [3, 0.86]], Y), "#E9E0CB", 0) + raya(c, gr([[-2, 0.2], [3, 0.86]], Y), 3) + raya(c, gr([[14, 0.2], [13, 0.86]], Y), 3);
  [0.36, 0.52, 0.68].forEach((t) => { o += raya(c, [[-9 * r, t * Y], [8 * r, t * Y]], 1.8, TINTA) + metal(c, -9 * r, t * Y, 6.6, "#E3B67C", "#A8713C", "#6E4420"); });
  o += parche(c, gr([[-58, 0.56], [-30, 0.56], [-31, 0.74], [-57, 0.74]], Y), "#63763F", 2.6) + puntada(c, gr([[-55, 0.59], [-33, 0.59]], Y), "#D2DCB0", 1.4);
  o += parche(c, gr([[40, 0.5], [60, 0.48], [62, 0.66], [42, 0.68]], Y), "#93714D", 2.4) + puntada(c, gr([[43, 0.525], [58, 0.51], [59, 0.64], [45, 0.655], [43, 0.525]], Y), "#EBD8AE", 1.3, "3 3");

  o += parche(c, rect(-180 * r, 180 * r, -0.1 * Y, 0.22 * Y), "#D09A3A", 0) + rayasV(c, -180 * r, 180 * r, -0.1 * Y, 0.22 * Y, 18, "#935F1C", 0.3, 0.85) + raya(c, [[-180 * r, 0.22 * Y], [180 * r, 0.22 * Y]], 3);
  o += parche(c, gr([[20, 0.16], [44, 0.15], [47, 0.56], [24, 0.58]], Y), "#D09A3A", 3);
  [0.26, 0.34, 0.42, 0.5].forEach((t) => { o += raya(c, gr([[21.5, t], [45.5, t - 0.01]], Y), 4.2, "#935F1C"); });
  [26, 31, 36, 41, 45].forEach((a) => { o += raya(c, gr([[a, 0.575], [a, 0.64]], Y), 2.4, "#935F1C"); });
  return o; };
const barba = (giro: number) => { const k = Math.cos(giro); if (k < -0.15) return ""; const sx = 0.45 + 0.55 * Math.max(0, k), x0 = -0.33 * D * Math.sin(giro);
  const pts = ([[-0.36, 0.1], [-0.3, 0.06], [-0.2, 0.17], [-0.09, 0.115], [0, 0.15], [0.09, 0.115], [0.2, 0.17], [0.3, 0.06], [0.36, 0.1], [0.37, 0.3], [0.27, 0.46], [0.16, 0.52], [0.1, 0.62], [0, 0.69], [-0.08, 0.6], [-0.17, 0.53], [-0.28, 0.45], [-0.37, 0.3]] as P[]).map(([x, y]) => [x * D, y * D] as P);
  const d = suave(pts, true, 0.55);
  return g(trazo(d, 0.058 * D) + relleno(d, "#F3F0EC") + dentroDe(d, relleno(TODO, lineal([-0.3 * D, 0.1 * D], [0.3 * D, 0.65 * D], [[0, "#FFFFFF", 0.6], [0.4, "#FFFFFF", 0], [0.55, "#A297AC", 0], [1, "#A297AC", 0.8]])) +
    trazo(`M${-0.2 * D} ${0.3 * D}Q${-0.17 * D} ${0.4 * D} ${-0.1 * D} ${0.46 * D}M${0.04 * D} ${0.36 * D}Q${0.04 * D} ${0.48 * D} 0 ${0.56 * D}M${0.22 * D} ${0.3 * D}Q${0.2 * D} ${0.38 * D} ${0.15 * D} ${0.43 * D}`, 2, "#A79DAE")), `transform="translate(${f(x0)} 0) scale(${f(sx * 100) / 100} 1)"`); };
const bigote = (c: Cil, color: string, sombra: string, w = 0.2, caida = 0.07) => c.pega(0, 0.108 * D, (() => { const d = `M0 ${-0.03 * D}C${w * 0.4 * D} ${-0.075 * D} ${w * 0.9 * D} ${-0.03 * D} ${w * D} ${caida * D}C${w * 0.7 * D} ${0.03 * D} ${w * 0.3 * D} ${0.04 * D} 0 ${0.012 * D}C${-w * 0.3 * D} ${0.04 * D} ${-w * 0.7 * D} ${0.03 * D} ${-w * D} ${caida * D}C${-w * 0.9 * D} ${-0.03 * D} ${-w * 0.4 * D} ${-0.075 * D} 0 ${-0.03 * D}Z`;
  return trazo(d, 0.03 * D) + relleno(d, color) + trazo(`M0 ${-0.02 * D}V${0.01 * D}`, 1.6, sombra); })());
const viejoFin = (c: Cil): string => { const Y = HtV; let o = viejoTorso(c);
  [[-50, 0.5, -44, 0.68], [44, 0.52, 39, 0.7], [-22, 0.6, -19, 0.74], [100, 0.4, 96, 0.6], [150, 0.5, 154, 0.7], [215, 0.4, 211, 0.6], [262, 0.5, 266, 0.68]].forEach(([a, y0, b, y1]) => { o += toque(c, gr([[a, y0], [(a + b) / 2 + 1.5, (y0 + y1) / 2], [b, y1]], Y), 3.6, "#3C4A26", 0.6); });
  o += toque(c, gr([[-34, 0.3], [-31, 0.46], [-33, 0.62]], Y), 6, "#B9CF86", 0.5) + toque(c, gr([[-26, 0.52], [-25, 0.6]], Y), 2.6, "#E6F5BC", 0.6) + toque(c, gr([[20, 0.74], [34, 0.76]], Y), 2.4, "#B9CF86", 0.45);
  o += borron(c, 30 * r, 0.7 * Y, 10, 6, "#2A2418", 0.25) + borron(c, -60 * r, 0.4 * Y, 7, 9, "#2A2418", 0.2);
  return o; };

export const viejo: Personaje = {
  nombre: "viejo",
  cabeza: { forma: bola("viejo2", 0.02, 0.98),
    pinta: (c, cara) => barbaDentro(c) + pelo(c, gr([[90, 0.6], [72, 0.2], [66, -0.02], [84, -0.16], [112, -0.22], [180, -0.24], [248, -0.22], [276, -0.16], [294, -0.02], [288, 0.2], [270, 0.6]], D), "#B9B2B4", "#7E7482", "#F4F1F2", [0, 10]) +
      raya(c, gr([[-20, -0.36], [-6, -0.4]], D), 2.4) + raya(c, gr([[2, -0.37], [16, -0.4]], D), 2.4) +
      toque(c, gr([[-40, -0.4], [-22, -0.46], [-6, -0.44]], D), 5, "#FFFFFF", 0.9) + toque(c, gr([[130, -0.1], [140, 0.2]], D), 3, "#7E7482", 0.7) + toque(c, gr([[225, -0.12], [218, 0.2]], D), 3, "#7E7482", 0.7) + toque(c, gr([[178, -0.2], [182, 0.1]], D), 5, "#F4F1F2", 0.6) + rasgos(c, cara, { yOjos: -0.08, yBoca: 0.2, semilla: "viejo" }) + cejasBlancas(c) + bigote(c, "#F3F0EC", "#A79DAE", 0.2, 0.075),
    },
  torso: { forma: judia(viejoT, "viejo"), base: "#71854C", pinta: chaleco(HtV), sombra: "#141C12", brillo: "#F1FFD0" },
  piernas: 1.22, brazos: 0.84, solapa: 0.1, arqueo: 0.03,
};

const podeT = { ancho0: 0.68, ancho1: 0.78, alto: 0.92, n: 2.7, tuerce: 0.01 }, HtP = podeT.alto * D;
const podeTorso = (c: Cil): string => { const Y = HtP; let o = "";
  o += motas(c, -180 * r, 180 * r, 0.1 * Y, 0.9 * Y, 30, 9, 4.4, "#5A1220", 0.6) + cuadros(c, -180 * r, 180 * r, 0.1 * Y, 0.9 * Y, 15, 0, "#C0667A", 1, 0.3);
  o += parche(c, rect(-180 * r, 180 * r, 0.88 * Y, 1.2 * Y), "#37324A") + raya(c, [[-180 * r, 0.88 * Y], [180 * r, 0.88 * Y]], 3);

  o += raya(c, gr([[8, 0.18], [10, 0.88]], Y), 3);
  [0.3, 0.42, 0.54, 0.66].forEach((t) => { o += raya(c, gr([[-12, t], [9, t]], Y), 5.6, TINTA) + raya(c, gr([[-12, t], [9, t]], Y), 3, "#E9C95F") + metal(c, 3 * r, t * Y, 6.8); });

  o += parche(c, rect(-46 * r, 46 * r, 0.78 * Y, 0.885 * Y), "#2F2A3C", 2.8) + hebilla(c, -14 * r, 0.832 * Y, 21, 16);

  const cu = gr([[-180, -0.1], [180, -0.1], [180, 0.2], [70, 0.22], [34, 0.27], [8, 0.36], [-18, 0.27], [-56, 0.22], [-180, 0.2]], Y);
  o += parche(c, cu, "#8A6240", 3, "#4A3220", 8, 4) + raya(c, gr([[8, 0.1], [8, 0.36]], Y), 2.4, "#4A3220");
  for (let i = 0; i < 26; i++) { const a = -175 + i * 13.6, y = 0.03 + ((i * 7) % 5) * 0.028; o += toque(c, gr([[a, y], [a + 3, y + 0.075]], Y), 2.6, i % 3 ? "#4A3220" : "#C79B6C", 0.75); }
  o += toque(c, gr([[-50, 0.06], [-30, 0.09], [-12, 0.07]], Y), 5, "#C79B6C", 0.55);
  [[-30, 0.62, -26, 0.76], [24, 0.6, 21, 0.76], [-8, 0.66, -7, 0.77], [38, 0.3, 35, 0.42]].forEach(([a, y0, b, y1]) => { o += toque(c, gr([[a, y0], [(a + b) / 2 + 1.5, (y0 + y1) / 2], [b, y1]], Y), 3.6, "#4E0F1C", 0.65); });
  o += toque(c, gr([[-33, 0.22], [-30, 0.4], [-32, 0.62]], Y), 7, "#E07A8C", 0.4) + toque(c, gr([[-25, 0.46], [-24, 0.56]], Y), 2.6, "#FFC2CC", 0.6);
  o += borron(c, 6 * r, 0.2 * Y, 46, 12, "#160A12", 0.3);
  return o; };
const sombrero = (giro: number) => { const U = D, y0 = -0.3 * U;
  const ala = ([[-0.74, 0.03], [-0.6, -0.045], [-0.3, -0.03], [0, -0.01], [0.3, -0.03], [0.6, -0.06], [0.72, -0.02], [0.6, 0.06], [0.32, 0.125], [0, 0.15], [-0.32, 0.13], [-0.6, 0.085]] as P[]).map(([x, y]) => [x * U, y0 + y * U] as P);
  const copa = ([[-0.43, 0.02], [-0.4, -0.2], [-0.36, -0.4], [-0.26, -0.47], [0, -0.5], [0.24, -0.48], [0.35, -0.41], [0.4, -0.2], [0.44, 0.02], [0.2, 0.07], [0, 0.08], [-0.2, 0.07]] as P[]).map(([x, y]) => [x * U, y0 + y * U] as P);
  const dA = suave(ala, true, 0.8), dC = suave(copa, true, 0.8), cc = cil(copa, giro, 0.08);
  let o = trazo(dA, 0.062 * U) + relleno(dA, lineal([-0.7 * U, 0], [0.7 * U, 0], [[0, "#4A5874"], [0.4, "#3B4864"], [1, "#252E45"]])) + pincel([[-0.62 * U, y0 + 0.05 * U], [-0.35 * U, y0 + 0.115 * U], [-0.05 * U, y0 + 0.135 * U]], 4, "#8FA0C4", 0.9);

  const thP = 62 * r, kp = Math.cos(thP - giro), xp = 0.4 * U * Math.sin(thP - giro), b: P = [xp, y0 - 0.02 * U];
  const dP = `M${b[0]} ${b[1]}C${b[0] + 0.1 * U} ${b[1] - 0.25 * U} ${b[0] + 0.2 * U} ${b[1] - 0.45 * U} ${b[0] + 0.02 * U} ${b[1] - 0.66 * U}C${b[0] - 0.06 * U} ${b[1] - 0.5 * U} ${b[0] - 0.08 * U} ${b[1] - 0.25 * U} ${b[0]} ${b[1]}Z`;
  const pl = trazo(dP, 0.05 * U) + relleno(dP, lineal([b[0] - 0.1 * U, 0], [b[0] + 0.18 * U, 0], [[0, "#EDB850"], [1, "#B9722A"]])) + dentroDe(dP, trazo(`M${b[0]} ${b[1]}Q${b[0] + 0.09 * U} ${b[1] - 0.3 * U} ${b[0] + 0.03 * U} ${b[1] - 0.6 * U}`, 2, "#7A4A18") +
    [0.15, 0.25, 0.35, 0.45].map((t) => trazo(`M${b[0] + 0.05 * U} ${b[1] - t * U}l${0.08 * U} ${-0.05 * U}M${b[0] + 0.03 * U} ${b[1] - t * U}l${-0.06 * U} ${-0.05 * U}`, 1.4, "#7A4A18")).join(""));
  if (kp < 0) o += pl;
  o += trazo(dC, 0.062 * U) + relleno(dC, "#3B4864") + dentroDe(dC, relleno(TODO, lineal([-0.44 * U, 0], [0.44 * U, 0], [[0, "#3A4763"], [0.12, "#66769A"], [0.3, "#4C5A7A"], [0.62, "#333F5B"], [1, "#1B2236"]])) +
    relleno(`M${-U} ${y0 - 0.52 * U}H${U}V${y0 - 0.36 * U}H${-U}Z`, lineal([0, y0 - 0.5 * U], [0, y0 - 0.36 * U], [[0, "#9FADCB", 0.65], [1, "#9FADCB", 0]])) +
    parche(cc, rect(-180 * r, 180 * r, y0 - 0.1 * U, y0 + 0.2 * U), "#8A2434", 0) + raya(cc, [[-180 * r, y0 - 0.1 * U], [180 * r, y0 - 0.1 * U]], 2.6) + hebilla(cc, 20 * r, y0 - 0.035 * U, 17, 14) +
    relleno(TODO, lineal([-0.44 * U, 0], [0.44 * U, 0], [[0.55, "#120A1A", 0], [1, "#120A1A", 0.45]])) +
    pincel([[-0.29 * U, y0 - 0.36 * U], [-0.335 * U, y0 - 0.24 * U], [-0.345 * U, y0 - 0.13 * U]], 7, "#B9C6E2", 0.9) + pincel([[-0.22 * U, y0 - 0.4 * U], [-0.05 * U, y0 - 0.445 * U], [0.1 * U, y0 - 0.44 * U]], 4, "#8FA0C4", 0.75) + pincel([[-0.25 * U, y0 - 0.055 * U], [-0.1 * U, y0 - 0.035 * U]], 3, "#D8566C", 0.9));
  if (kp >= 0) o += pl;
  return o; };

const mostacho = (c: Cil) => c.pega(0, 0.07 * D, (() => { const d = `M0 ${-0.035 * D}C${0.05 * D} ${-0.075 * D} ${0.15 * D} ${-0.065 * D} ${0.215 * D} ${0.03 * D}C${0.2 * D} ${0.075 * D} ${0.16 * D} ${0.085 * D} ${0.12 * D} ${0.06 * D}C${0.08 * D} ${0.04 * D} ${0.03 * D} ${0.04 * D} 0 ${0.055 * D}C${-0.03 * D} ${0.04 * D} ${-0.08 * D} ${0.04 * D} ${-0.12 * D} ${0.06 * D}C${-0.16 * D} ${0.085 * D} ${-0.2 * D} ${0.075 * D} ${-0.215 * D} ${0.03 * D}C${-0.15 * D} ${-0.065 * D} ${-0.05 * D} ${-0.075 * D} 0 ${-0.035 * D}Z`;
  return `<path d="${d}" fill="#6B5580" opacity="0.22" transform="translate(2 5)"/>` + relleno(d, "#3A241A") + pincel([[-0.15 * D, -0.01 * D], [-0.09 * D, -0.035 * D], [-0.03 * D, -0.03 * D]], 0.016 * D, "#8A5A3C", 0.8) + pincel([[0.05 * D, -0.035 * D], [0.11 * D, -0.03 * D]], 0.012 * D, "#8A5A3C", 0.6) + pincel([[0, -0.03 * D], [0, 0.045 * D]], 0.008 * D, "#1E120C", 0.8); })());
export const poderoso: Personaje = {
  nombre: "poderoso",
  cabeza: { forma: bola("poderoso", 0.015, 1.0),
    pinta: (c, cara) => pelo(c, gr([[90, 0.6], [74, 0.16], [70, -0.5], [180, -0.5], [290, -0.5], [286, 0.16], [270, 0.6]], D), "#4A2E22", "#22140F", "#8A5A3C", [0, 1]) + raya(c, gr([[286, 0.16], [270, 0.6]], D), 0.017 * D) +
      rasgos(c, cara, { yOjos: -0.07, semilla: "poderoso", kBoca: 1.5, yBoca: 0.235 }) + mostacho(c),
    encima: (c, giro) => sombrero(giro) },
  torso: { forma: judia(podeT, "poderoso"), base: "#9A2A3E", pinta: jubon(HtP), sombra: "#160A12", brillo: "#FFD9C9" },
  piernas: 1.08, brazos: 0.88, solapa: 0.1, arqueo: 0.03,
};

const veciT = { ancho0: 0.45, ancho1: 0.5, alto: 0.98, tuerce: -0.01 }, HtN = veciT.alto * D;
const veciTorso = (c: Cil): string => { const Y = HtN; let o = "";
  o += cuadros(c, -180 * r, 180 * r, 0, Y, 40, 26, "#3F6490", 1.2, 0.34);
  o += parche(c, rect(-180 * r, 180 * r, 0.8 * Y, 1.2 * Y), "#735840") + raya(c, [[-180 * r, 0.8 * Y], [180 * r, 0.8 * Y]], 3) + puntada(c, [[-180 * r, 0.77 * Y], [180 * r, 0.77 * Y]], "#D3DFEA", 1.4);

  o += parche(c, gr([[-13, 0.1], [17, 0.1], [3, 0.42]], Y), "#EBE2CE", 3);
  [0.19, 0.27, 0.35].forEach((t, i) => { const w = 11 - i * 3.4; o += raya(c, gr([[2 - w, t - 0.035], [2 + w, t + 0.035]], Y), 2, "#7A5A3A") + raya(c, gr([[2 + w, t - 0.035], [2 - w, t + 0.035]], Y), 2, "#7A5A3A"); });

  o += parche(c, rect(-180 * r, 180 * r, 0.56 * Y, 0.615 * Y), "#D0B074", 2.6) + rayasV(c, -180 * r, 180 * r, 0.56 * Y, 0.615 * Y, 40, "#8C6C38", 0.3, 0.9);
  o += raya(c, gr([[-33, 0.635], [-37, 0.8]], Y), 5.4, TINTA) + raya(c, gr([[-33, 0.635], [-37, 0.8]], Y), 2.6, "#D0B074") + raya(c, gr([[-27, 0.635], [-25, 0.76]], Y), 5.4, TINTA) + raya(c, gr([[-27, 0.635], [-25, 0.76]], Y), 2.6, "#D0B074");
  o += parche(c, gr([[-36, 0.545], [-24, 0.545], [-23, 0.635], [-37, 0.635]], Y), "#D0B074", 2.6);

  o += parche(c, gr([[30, 0.3], [52, 0.29], [54, 0.44], [32, 0.45]], Y), "#B07A4E", 2.4) + puntada(c, gr([[33, 0.32], [50, 0.31], [51, 0.42], [34, 0.43], [33, 0.32]], Y), "#F1E3C4", 1.3, "3 3");

  o += parche(c, gr([[-64, 0.02], [-50, 0.02], [70, 0.9], [56, 0.9]], Y), "#8A5C34", 2.4, "#4A2E18", 10, 4) + puntada(c, gr([[-55, 0.06], [62, 0.86]], Y), "#E8CFA0", 1.4, "4 4.6 5 3.8") + c.pega(-22 * r, 0.3 * Y, `<circle cx="1.5" cy="2.5" r="6" fill="#2B1526" opacity="0.35"/>`) + metal(c, -22 * r, 0.3 * Y, 5, ...ACERO);
  [[-40, 0.4, -36, 0.55], [20, 0.4, 17, 0.55], [-12, 0.44, -11, 0.55], [48, 0.62, 52, 0.76], [-50, 0.64, -53, 0.77], [110, 0.36, 106, 0.55], [180, 0.36, 183, 0.55], [250, 0.36, 254, 0.55]].forEach(([a, y0, b, y1]) => { o += toque(c, gr([[a, y0], [(a + b) / 2 + 1.5, (y0 + y1) / 2], [b, y1]], Y), 3.6, "#2F4E78", 0.6); });
  o += toque(c, gr([[-36, 0.14], [-33, 0.3], [-35, 0.5]], Y), 6.5, "#CFE4FA", 0.45) + toque(c, gr([[-28, 0.62], [-27, 0.74]], Y), 3, "#CFE4FA", 0.5) + toque(c, gr([[-20, 0.575], [0, 0.58]], Y), 2, "#F4E3B4", 0.8);
  o += borron(c, 20 * r, 0.7 * Y, 12, 7, "#3A3020", 0.22) + borron(c, -70 * r, 0.3 * Y, 7, 10, "#3A3020", 0.18) + borron(c, 2 * r, 0.14 * Y, 40, 10, "#151A26", 0.3);
  return o; };
const remolino = (cx: number) => { const y = -0.455 * D, d = `M${cx - 0.06 * D} ${y + 0.03 * D}C${cx - 0.05 * D} ${y - 0.1 * D} ${cx + 0.02 * D} ${y - 0.17 * D} ${cx + 0.1 * D} ${y - 0.15 * D}C${cx + 0.05 * D} ${y - 0.1 * D} ${cx + 0.05 * D} ${y - 0.04 * D} ${cx + 0.07 * D} ${y + 0.03 * D}Z`;
  return trazo(d, 0.07 * D) + relleno(d, "#CDA650") + pincel([[cx - 0.03 * D, y - 0.01 * D], [cx, y - 0.1 * D], [cx + 0.06 * D, y - 0.14 * D]], 3, "#F5E3A4", 0.9); };

const paja = (cx: number) => { const q = (pts: [number, number][]): P[] => pts.map(([x, y]) => [x * D + cx, y * D] as P);
  const ala = q([[-0.78, -0.2], [-0.6, -0.31], [-0.3, -0.335], [0, -0.33], [0.3, -0.345], [0.62, -0.33], [0.8, -0.25], [0.66, -0.17], [0.34, -0.13], [0, -0.12], [-0.34, -0.125], [-0.64, -0.15]]);
  const copa = q([[-0.4, -0.3], [-0.39, -0.47], [-0.31, -0.6], [-0.1, -0.655], [0.14, -0.65], [0.32, -0.59], [0.4, -0.46], [0.41, -0.3], [0.2, -0.26], [0, -0.25], [-0.2, -0.26]]);
  const dA = suave(ala, true, 0.8), dC = suave(copa, true, 0.8), PJ = "#E6C56A", PJ_O = "#9A7426", PJ_C = "#FBE9A8";
  let o = trazo(dA, 0.085 * D, TINTA, 'stroke-linejoin="round"') + relleno(dA, PJ) + dentroDe(dA, `<path d="${dA}" fill="${PJ_O}" opacity="0.5" transform="translate(${0.3 * D} ${0.05 * D})"/>` +
    [-0.62, -0.46, -0.3, -0.14, 0.02, 0.18, 0.34, 0.5, 0.64].map((x, i) => pincel(q([[x, -0.3], [x * 1.06 + 0.01, -0.22], [x * 1.1, -0.14]]), 0.008 * D, PJ_O, 0.55 + (i % 2) * 0.2)).join("") + pincel(q([[-0.66, -0.2], [-0.4, -0.16], [-0.1, -0.15]]), 0.03 * D, PJ_C, 0.7));
  o += trazo(dC, 0.085 * D, TINTA, 'stroke-linejoin="round"') + relleno(dC, PJ) + dentroDe(dC, `<path d="${dC}" fill="${PJ_O}" opacity="0.5" transform="translate(${0.16 * D} ${0.05 * D})"/>` +
    [-0.5, -0.56, -0.44].map((y, i) => pincel(q([[-0.38, y + 0.03], [0, y - 0.02 + i * 0.01], [0.4, y + 0.03]]), 0.007 * D, PJ_O, 0.6)).join("") + [-0.28, -0.12, 0.06, 0.22].map((x) => pincel(q([[x, -0.63], [x + 0.02, -0.45]]), 0.006 * D, PJ_O, 0.45)).join("") +
    trazo("M" + q([[-0.42, -0.36], [-0.2, -0.325], [0, -0.315], [0.2, -0.325], [0.43, -0.36]]).map((p) => f(p[0]) + " " + f(p[1])).join("L"), 0.085 * D, "#B5532E") + trazo("M" + q([[-0.42, -0.405], [-0.2, -0.37], [0, -0.36], [0.2, -0.37], [0.43, -0.405]]).map((p) => f(p[0]) + " " + f(p[1])).join("L"), 0.011 * D, "#6E2A12") +
    pincel(q([[-0.33, -0.34], [-0.15, -0.315]]), 0.02 * D, "#E98A5E", 0.8) + pincel(q([[-0.31, -0.48], [-0.24, -0.57], [-0.1, -0.61]]), 0.035 * D, PJ_C, 0.75));
  return g(o, `transform="rotate(5 0 ${-0.3 * D})"`); };
export const vecino: Personaje = {
  nombre: "vecino",
  cabeza: { forma: bola("vecino", 0.018, 0.97),
    pinta: (c, cara) => pelo(c, gr([[-180, 0.6], [-100, 0.6], [-86, 0.12], [-72, -0.1], [-62, -0.07], [-52, -0.22], [-40, -0.2], [-30, -0.29], [-10, -0.31], [2, -0.25], [12, -0.3], [26, -0.27], [38, -0.02], [50, -0.2], [62, -0.1], [78, -0.12], [90, 0.14], [102, 0.6], [180, 0.6], [180, -0.7], [-180, -0.7]], D), "#CDA650", "#8A6524", "#F0D892", [1, 17]) + parche(c, gr([[-86, 0.12], [-72, -0.1], [-66, -0.05], [-79, 0.16]], D), "#A47C30") + parche(c, gr([[78, -0.12], [90, 0.14], [84, 0.18], [72, -0.06]], D), "#A47C30") +
      toque(c, gr([[-46, -0.36], [-26, -0.43], [-6, -0.41]], D), 6, "#F5E3A4", 0.85) + toque(c, gr([[18, -0.4], [34, -0.36]], D), 4, "#F5E3A4", 0.7) + toque(c, gr([[38, -0.02], [36, -0.22], [28, -0.4]], D), 2.6, "#8A6524", 0.9) + toque(c, gr([[2, -0.25], [4, -0.38]], D), 2, "#8A6524", 0.7) + toque(c, gr([[-52, -0.22], [-48, -0.36]], D), 2, "#8A6524", 0.7) +
      toque(c, gr([[150, -0.3], [158, 0.05], [152, 0.32]], D), 3, "#8A6524", 0.6) + toque(c, gr([[205, -0.32], [200, 0], [207, 0.3]], D), 3, "#8A6524", 0.6) + toque(c, gr([[178, -0.42], [182, -0.12]], D), 5, "#F5E3A4", 0.5) +
      [[-26, 0.1], [-19, 0.13], [-23, 0.15], [24, 0.1], [30, 0.13], [19, 0.14]].map(([a, y]) => c.pega(a * r, y * D, `<circle r="2.1" fill="#C9906A" opacity="0.85"/>`)).join("") + rasgos(c, cara, { yOjos: -0.07, yBoca: 0.15, semilla: "vecino" }),
    encima: (c, giro) => paja(0.04 * D * Math.sin(-giro)) },
  torso: { forma: judia(veciT, "vecino"), base: "#6F9AC6", pinta: camisa(HtN), sombra: "#151A26", brillo: "#EAF4FF" },
  piernas: 1.25, brazos: 0.84, arqueo: 0.03,
};

const HAB = "#8A7460", HAB_O = "#4A3A2E", HAB_C = "#C2AD92";
const curaT = { ancho0: 0.7, ancho1: 0.78, alto: 0.98, n: 3.0, tuerce: -0.015 }, HtC = curaT.alto * D;
const curaTorso = (c: Cil): string => { const Y = HtV; let o = "";
  o += canale(c, -180 * r, 180 * r, 0, HtC * 1.1, 34, "#6E5B4A", 1.5, 0.6) + motas(c, -180 * r, 180 * r, 0.05 * Y, HtC, 26, 18, 2.2, "#B7A186", 0.35);
  [-150, -100, -52, -16, 22, 58, 104, 150].forEach((a, i) => { o += toque(c, [[a * r, (1.02 + (i % 3) * 0.06) * Y], [(a + 2) * r, 1.4 * Y], [(a - 1) * r, HtC - 0.05 * D]], 4.4, HAB_O, 0.5); });
  o += toque(c, [[-34 * r, 1.05 * Y], [-32 * r, 1.4 * Y], [-34 * r, HtC - 0.1 * D]], 7, HAB_C, 0.4) + parche(c, rect(-180 * r, 180 * r, HtC - 0.075 * D, HtC + 0.2 * D), "#6E5B4A", 2.2, HAB_O);
  o += raya(c, gr([[-16, 0.2], [0, 0.5]], Y), 2.4, "#5A4630") + raya(c, gr([[16, 0.2], [0, 0.5]], Y), 2.4, "#5A4630") + c.pega(0, 0.56 * Y, `<path d="M-5 -16H5V-6H14V4H5V22H-5V4H-14V-6H-5Z" fill="#A8743F" stroke="#4A2E18" stroke-width="3" stroke-linejoin="round"/><path d="M-2 -13V18" stroke="#D9A774" stroke-width="2" stroke-linecap="round" opacity="0.8"/>`);
  o += puntada(c, gr([[-70, 0.2], [-30, 0.26], [0, 0.315], [30, 0.26], [70, 0.2]], Y), HAB_C, 1.4, "4 4.6 5 3.8") + toque(c, gr([[-40, 0.1], [-20, 0.2]], Y), 3, HAB_C, 0.5) + toque(c, gr([[26, 0.08], [18, 0.2]], Y), 3, HAB_O, 0.5);
  [[-48, 0.4, -42, 0.6], [40, 0.4, 36, 0.6], [-14, 0.42, -13, 0.6], [14, 0.72, 17, 1.0], [-36, 0.72, -40, 1.0], [56, 0.72, 60, 1.0], [110, 0.3, 106, 0.6], [180, 0.3, 184, 0.6], [250, 0.3, 254, 0.6]].forEach(([a, y0, b, y1]) => { o += toque(c, gr([[a, y0], [(a + b) / 2 + 1.5, (y0 + y1) / 2], [b, y1]], Y), 3.8, HAB_O, 0.55); });
  o += toque(c, gr([[-36, 0.4], [-33, 0.52], [-35, 0.6]], Y), 6, HAB_C, 0.45) + toque(c, gr([[-34, 0.74], [-32, 0.95]], Y), 5, HAB_C, 0.35);

  o += parche(c, rect(-180 * r, 180 * r, 0.62 * Y, 0.675 * Y), "#EFE6D2", 2.4, "#8C7C60", 8, 3) + rayasV(c, -180 * r, 180 * r, 0.62 * Y, 0.675 * Y, 44, "#A8987A", 0.3, 0.9);
  [[28, 0.69, 30, 1.0], [36, 0.69, 39, 0.92]].forEach(([a, y0, b, y1]) => { o += raya(c, gr([[a, y0], [b, y1]], Y), 6.4, "#8C7C60") + raya(c, gr([[a, y0], [b, y1]], Y), 3.2, "#EFE6D2"); });
  [[29, 0.82], [30, 0.95], [38, 0.86]].forEach(([a, y]) => { o += c.pega(a * r, y * Y, `<circle r="5" fill="#EFE6D2" stroke="#8C7C60" stroke-width="2"/>`); });
  o += parche(c, gr([[24, 0.6], [42, 0.6], [43, 0.7], [23, 0.7]], Y), "#EFE6D2", 2.4, "#8C7C60", 8, 2.5);
  return o; };
export const cura: Personaje = {
  nombre: "cura",
  cabeza: { forma: bola("cura", 0.02, 0.96),
    pinta: (c, cara) => pelo(c, gr([[-180, 0.6], [-102, 0.6], [-90, 0.1], [-78, -0.12], [-60, -0.2], [-40, -0.2], [-20, -0.185], [0, -0.21], [20, -0.19], [40, -0.205], [60, -0.2], [78, -0.12], [90, 0.1], [102, 0.6], [180, 0.6], [180, -0.7], [-180, -0.7]], D), "#7A5638", "#4A3220", "#B08458", [1, 13]) +
      c.pega(0, -0.355 * D, `<ellipse rx="${0.25 * D}" ry="${0.075 * D}" fill="#FCF7F4" stroke="#4A3220" stroke-width="3"/><path d="M${-0.15 * D} ${-0.02 * D}Q${-0.05 * D} ${-0.05 * D} ${0.06 * D} ${-0.04 * D}" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/>`) +
      toque(c, gr([[130, -0.2], [140, 0.2]], D), 3, "#4A3220", 0.7) + toque(c, gr([[225, -0.2], [218, 0.2]], D), 3, "#4A3220", 0.7) +
      rasgos(c, cara, { yOjos: -0.05, yBoca: 0.16, semilla: "cura" }), },
  torso: { forma: judia(curaT, "cura"), base: HAB, pinta: habito(HtC), sombra: "#1C140E", brillo: "#FFEFD6" },
  piernas: 1.16, brazos: 0.9, solapa: 0.1, arqueo: 0.03,
};

const qh = (cx: number, ky: number, pts: [number, number][]): P[] => pts.map(([x, y]) => [x * D + cx, y * D * ky] as P);
const tocado = (d: string, color: string, sombra: string, dentro: string) => trazo(d, 0.085 * D, TINTA, 'stroke-linejoin="round"') + relleno(d, color) + dentroDe(d, `<path d="${d}" fill="${sombra}" opacity="0.5" transform="translate(${0.2 * D} ${0.06 * D})"/>` + dentro);
const pliegues = (c: Cil, Y: number, color: string, l: number[][]) => l.map(([a, y0, b, y1]) => toque(c, gr([[a, y0], [(a + b) / 2 + 1.5, (y0 + y1) / 2], [b, y1]], Y), 3.6, color, 0.55)).join("");
const nuca = (c: Cil, osc: string, cla: string) => toque(c, gr([[150, -0.3], [158, 0.05], [152, 0.32]], D), 3, osc, 0.65) + toque(c, gr([[205, -0.32], [200, 0], [207, 0.3]], D), 3, osc, 0.65) + toque(c, gr([[178, -0.42], [182, -0.12]], D), 5, cla, 0.5);

const mozoT = { ancho0: 0.6, ancho1: 0.68, alto: 0.97, tuerce: 0.012 }, HtM = mozoT.alto * D;
const mozoTorso = (c: Cil): string => { const Y = HtM; let o = "";
  o += motas(c, -180 * r, 180 * r, 0.04 * Y, Y, 24, 16, 2, "#7FC2C4", 0.3);
  o += parche(c, rect(-180 * r, 180 * r, 0.8 * Y, 1.2 * Y), "#6A4A30") + raya(c, [[-180 * r, 0.8 * Y], [180 * r, 0.8 * Y]], 3) + puntada(c, [[-180 * r, 0.77 * Y], [180 * r, 0.77 * Y]], "#BFE6E4", 1.4);
  o += parche(c, gr([[-20, 0.08], [20, 0.08], [0, 0.34]], Y), "#EFE4CC", 3) + raya(c, gr([[-9, 0.17], [9, 0.21]], Y), 2, "#7A5A3A") + raya(c, gr([[9, 0.17], [-9, 0.21]], Y), 2, "#7A5A3A");
  o += parche(c, rect(-180 * r, 180 * r, 0.56 * Y, 0.64 * Y), "#8A5A30", 2.6, "#4A2E18") + puntada(c, [[-180 * r, 0.6 * Y], [180 * r, 0.6 * Y]], "#E6C79A", 1.3) + hebilla(c, 8 * r, 0.6 * Y, 13, 12);
  o += parche(c, gr([[-52, 0.3], [-30, 0.29], [-29, 0.45], [-51, 0.46]], Y), "#D98A3A", 2.4) + puntada(c, gr([[-49, 0.32], [-32, 0.31], [-31, 0.43], [-49, 0.44], [-49, 0.32]], Y), "#FFF0C8", 1.3, "3 3");
  o += pliegues(c, Y, "#1E5458", [[-40, 0.38, -37, 0.54], [26, 0.36, 23, 0.54], [50, 0.66, 54, 0.78], [-48, 0.66, -51, 0.78], [110, 0.3, 106, 0.54], [180, 0.3, 183, 0.54], [250, 0.3, 254, 0.54]]);
  o += raya(c, gr([[180, 0.06], [180, 0.56]], Y), 2, "#1E5458") + toque(c, gr([[-34, 0.12], [-31, 0.3], [-33, 0.5]], Y), 6, "#BDF0EE", 0.4);
  return o; };
const greña = (cx: number, ky: number) => { const d = suave(qh(cx, ky, [[-0.34, -0.4], [-0.42, -0.5], [-0.24, -0.5], [-0.2, -0.61], [-0.03, -0.55], [0.1, -0.64], [0.2, -0.54], [0.4, -0.53], [0.33, -0.42], [0, -0.47]]), true, 0.85);
  return trazo(d, 0.07 * D, TINTA, 'stroke-linejoin="round"') + relleno(d, "#D2652A") + dentroDe(d, pincel(qh(cx, ky, [[-0.2, -0.5], [-0.05, -0.6], [0.1, -0.58]]), 5, "#F6A868", 0.85) + pincel(qh(cx, ky, [[0.1, -0.5], [0.24, -0.52]]), 6, "#8A3410", 0.5)); };
export const mozo: Personaje = {
  nombre: "mozo",
  cabeza: { forma: bola("mozo", 0.02, 0.84),
    pinta: (c, cara) => pelo(c, gr([[-180, 0.6], [-100, 0.6], [-88, 0.08], [-74, -0.12], [-60, -0.1], [-48, -0.22], [-30, -0.17], [-16, -0.27], [0, -0.2], [14, -0.28], [30, -0.2], [46, -0.25], [60, -0.12], [76, -0.14], [90, 0.1], [102, 0.6], [180, 0.6], [180, -0.7], [-180, -0.7]], D * 0.86), "#D2652A", "#8A3410", "#F6A868", [1, 17]) +
      nuca(c, "#8A3410", "#F6A868") + [[-30, 0.06], [-22, 0.1], [-26, 0.13], [-16, 0.07], [22, 0.06], [30, 0.1], [18, 0.11], [26, 0.14]].map(([a, y]) => c.pega(a * r, y * D, `<circle r="2.2" fill="#C8763E" opacity="0.9"/>`)).join("") +
      rasgos(c, cara, { yOjos: -0.05, yBoca: 0.15, semilla: "mozo" }),
    encima: (c, giro) => greña(0.04 * D * Math.sin(-giro), 0.86) },
  torso: { forma: judia(mozoT, "mozo"), base: "#2F8388", pinta: mozoTorso, sombra: "#0E2A30", brillo: "#D8FFF8" },
  piernas: 1.16, brazos: 0.86, arqueo: 0,
};

const campT = { ancho0: 0.56, ancho1: 0.72, alto: 1.2, n: 2.8, tuerce: -0.012 }, HtCa = campT.alto * D;
const campTorso = (c: Cil): string => { const Y = HtCa; let o = "";
  o += motas(c, -180 * r, 180 * r, 0.5 * Y, Y, 22, 14, 2, "#F4D878", 0.35);
  o += parche(c, rect(-180 * r, 180 * r, 0, 0.47 * Y), "#3F6B45", 2.4, "#1E3A24");
  o += parche(c, gr([[-17, 0.06], [17, 0.06], [12, 0.47], [-12, 0.47]], Y), "#F3EBDA", 2.4, "#8C7C60");
  [0.16, 0.25, 0.34, 0.42].forEach((t) => { o += raya(c, gr([[-13, t - 0.03], [13, t + 0.03]], Y), 2, "#7A2A22") + raya(c, gr([[13, t - 0.03], [-13, t + 0.03]], Y), 2, "#7A2A22"); });
  o += parche(c, rect(-180 * r, 180 * r, 0.47 * Y, 0.52 * Y), "#B5402E", 2.4, "#6E2014");
  o += parche(c, gr([[-44, 0.52], [44, 0.52], [48, 0.93], [-48, 0.93]], Y), "#F3EBDA", 2.6, "#8C7C60", 10, 3) + puntada(c, gr([[-46, 0.89], [46, 0.89]], Y), "#B5402E", 1.6) + raya(c, gr([[-20, 0.66], [-22, 0.86]], Y), 2, "#B9AE98") + raya(c, gr([[16, 0.64], [18, 0.86]], Y), 2, "#B9AE98");
  o += parche(c, gr([[-30, 0.62], [-12, 0.62], [-12, 0.74], [-30, 0.74]], Y), "#F3EBDA", 2, "#8C7C60") + puntada(c, gr([[-29, 0.64], [-13, 0.64]], Y), "#B5402E", 1.2, "3 3");
  o += pliegues(c, Y, "#8A6410", [[-70, 0.56, -74, 0.9], [66, 0.56, 70, 0.9], [110, 0.56, 106, 0.95], [150, 0.56, 153, 0.95], [210, 0.56, 207, 0.95], [250, 0.56, 254, 0.95]]) + pliegues(c, Y, "#1E3A24", [[-50, 0.12, -47, 0.4], [50, 0.12, 48, 0.4], [180, 0.06, 181, 0.45]]);
  o += parche(c, gr([[172, 0.47], [188, 0.47], [196, 0.6], [164, 0.6]], Y), "#F3EBDA", 2.2, "#8C7C60") + toque(c, gr([[-36, 0.1], [-33, 0.3]], Y), 5, "#A8D8A8", 0.4);
  return o; };
const panuelo = (cx: number, ky: number) => { const d = suave(qh(cx, ky, [[-0.53, 0.02], [-0.56, -0.3], [-0.36, -0.52], [0, -0.59], [0.36, -0.52], [0.56, -0.3], [0.53, 0.02], [0.4, -0.14], [0.2, -0.25], [0, -0.28], [-0.2, -0.25], [-0.4, -0.14]]), true, 0.8);
  const nudo = suave(qh(cx, ky, [[0.44, 0.0], [0.62, -0.04], [0.74, 0.1], [0.66, 0.2], [0.6, 0.12], [0.56, 0.3], [0.46, 0.26], [0.5, 0.12]]), true, 0.8);
  return tocado(nudo, "#F4EFE4", "#B5AC98", "") + tocado(d, "#F4EFE4", "#B5AC98", pincel(qh(cx, ky, [[-0.4, -0.3], [-0.2, -0.47], [0.05, -0.52]]), 7, "#FFFFFF", 0.9) +
    trazo("M" + qh(cx, ky, [[-0.5, -0.08], [-0.37, -0.2], [-0.2, -0.3], [0, -0.335], [0.2, -0.3], [0.37, -0.2], [0.5, -0.08]]).map((p) => f(p[0]) + " " + f(p[1])).join("L"), 0.016 * D, "#B5402E") +
    [-0.3, -0.1, 0.12, 0.3].map((x) => pincel(qh(cx, ky, [[x, -0.5], [x * 1.1, -0.36]]), 2.2, "#B5AC98", 0.6)).join("")); };
export const campesina: Personaje = {
  nombre: "campesina",
  cabeza: { forma: bola("campesina", 0.018, 0.87),
    pinta: (c, cara) => pelo(c, gr([[-180, 0.6], [-104, 0.6], [-92, 0.16], [-80, -0.02], [-60, -0.14], [-30, -0.2], [-4, -0.25], [4, -0.25], [30, -0.2], [60, -0.14], [80, -0.02], [92, 0.16], [104, 0.6], [180, 0.6], [180, -0.7], [-180, -0.7]], D * 0.88), "#5A3A26", "#2E1C10", "#9A7050", [1, 14]) +
      nuca(c, "#2E1C10", "#9A7050") + [-1, 1].map((s) => c.pega(s * 34 * r, 0.1 * D, `<ellipse rx="${0.05 * D}" ry="${0.028 * D}" fill="#F2A7A0" opacity="0.6"/>`)).join("") +
      rasgos(c, cara, { yOjos: -0.03, yBoca: 0.16, semilla: "campesina" }),
    encima: (c, giro) => panuelo(0.04 * D * Math.sin(-giro), 0.89) },
  torso: { forma: judia(campT, "campesina"), base: "#D9A62E", pinta: campTorso, sombra: "#3A2408", brillo: "#FFF2C0" },
  piernas: 0.92, brazos: 0.84, arqueo: 0,
};

const moliT = { ancho0: 0.66, ancho1: 0.72, alto: 0.9, n: 2.9, tuerce: 0.008 }, HtMo = moliT.alto * D;
const moliTorso = (c: Cil): string => { const Y = HtMo; let o = "";
  o += motas(c, -180 * r, 180 * r, 0.03 * Y, Y, 26, 16, 2.4, "#FFFFFF", 0.55);
  o += parche(c, rect(-180 * r, 180 * r, 0.84 * Y, 1.2 * Y), "#5E6470") + raya(c, [[-180 * r, 0.84 * Y], [180 * r, 0.84 * Y]], 3);
  o += parche(c, gr([[-36, 0.3], [36, 0.3], [42, 0.86], [-42, 0.86]], Y), "#8494AA", 2.6, "#4A5668", 10, 3) + raya(c, gr([[-30, 0.3], [-14, 0.04]], Y), 6, TINTA) + raya(c, gr([[-30, 0.3], [-14, 0.04]], Y), 3, "#8494AA") + raya(c, gr([[30, 0.3], [14, 0.04]], Y), 6, TINTA) + raya(c, gr([[30, 0.3], [14, 0.04]], Y), 3, "#8494AA");
  o += parche(c, gr([[-16, 0.5], [16, 0.5], [15, 0.68], [-15, 0.68]], Y), "#8494AA", 2.2, "#4A5668") + puntada(c, gr([[-14, 0.53], [14, 0.53]], Y), "#E6ECF4", 1.3) + puntada(c, gr([[-40, 0.82], [40, 0.82]], Y), "#E6ECF4", 1.4);
  o += parche(c, rect(-180 * r, 180 * r, 0.42 * Y, 0.47 * Y), "#CDB58A", 2.2, "#7A6238") + rayasV(c, -180 * r, 180 * r, 0.42 * Y, 0.47 * Y, 44, "#7A6238", 0.3, 0.9);
  o += borron(c, -24 * r, 0.6 * Y, 16, 10, "#FFFFFF", 0.6) + borron(c, 22 * r, 0.76 * Y, 12, 8, "#FFFFFF", 0.5) + borron(c, 58 * r, 0.2 * Y, 10, 12, "#FFFFFF", 0.5);
  o += pliegues(c, Y, "#9A9078", [[-62, 0.1, -58, 0.38], [62, 0.1, 59, 0.38], [110, 0.1, 106, 0.4], [180, 0.06, 182, 0.4], [250, 0.1, 254, 0.4], [-66, 0.52, -70, 0.8], [66, 0.52, 70, 0.8]]);
  o += parche(c, gr([[170, 0.42], [190, 0.42], [198, 0.56], [162, 0.56]], Y), "#8494AA", 2.2, "#4A5668");
  return o; };
const gorroBlando = (cx: number, ky: number) => { const d = suave(qh(cx, ky, [[-0.5, -0.2], [-0.53, -0.4], [-0.32, -0.6], [0.04, -0.67], [0.42, -0.62], [0.68, -0.46], [0.74, -0.24], [0.6, -0.16], [0.5, -0.27], [0.2, -0.31], [-0.1, -0.3], [-0.36, -0.25]]), true, 0.8);
  return tocado(d, "#F5F1E6", "#B8B09C", pincel(qh(cx, ky, [[-0.38, -0.4], [-0.2, -0.55], [0.1, -0.6]]), 8, "#FFFFFF", 0.95) + pincel(qh(cx, ky, [[0.3, -0.56], [0.52, -0.4], [0.6, -0.26]]), 3, "#B8B09C", 0.7) + pincel(qh(cx, ky, [[0.1, -0.62], [0.2, -0.45], [0.18, -0.33]]), 2.6, "#B8B09C", 0.6) +
    trazo("M" + qh(cx, ky, [[-0.5, -0.24], [-0.34, -0.3], [-0.1, -0.345], [0.2, -0.355], [0.5, -0.31]]).map((p) => f(p[0]) + " " + f(p[1])).join("L"), 0.05 * D, "#D9D2C0") + trazo("M" + qh(cx, ky, [[-0.5, -0.275], [-0.34, -0.335], [-0.1, -0.38], [0.2, -0.39], [0.5, -0.345]]).map((p) => f(p[0]) + " " + f(p[1])).join("L"), 0.01 * D, "#8C846E")); };
export const molinero: Personaje = {
  nombre: "molinero",
  cabeza: { forma: bola("molinero", 0.016, 0.92),
    pinta: (c, cara) => pelo(c, gr([[-180, 0.6], [-102, 0.6], [-92, 0.1], [-84, -0.1], [-76, -0.3], [-60, -0.6], [60, -0.6], [76, -0.3], [84, -0.1], [92, 0.1], [102, 0.6], [180, 0.6], [180, -0.7], [-180, -0.7]], D * 0.93), "#A8A29A", "#6E6860", "#E2DED6", [1, 10]) +
      nuca(c, "#6E6860", "#E2DED6") + borron(c, -34 * r, 0.1 * D, 9, 6, "#FFFFFF", 0.0) + rasgos(c, cara, { yOjos: -0.06, yBoca: 0.2, kBoca: 0.8, semilla: "molinero" }) + bigote(c, "#B4AEA6", "#6E6860", 0.24, 0.09),
    encima: (c, giro) => gorroBlando(0.05 * D * Math.sin(-giro), 0.93) },
  torso: { forma: judia(moliT, "molinero"), base: "#E6DFCC", pinta: moliTorso, sombra: "#4A4030", brillo: "#FFFFFF", velo: 0.3, borde: 0.075 },
  piernas: 1.1, brazos: 1.0, arqueo: 0,
};

const monaT = { ancho0: 0.6, ancho1: 0.68, alto: 0.87, tuerce: -0.01 }, HtMn = monaT.alto * D;
const monaTorso = (c: Cil): string => { const Y = HtMn; let o = "";
  o += parche(c, rect(-180 * r, 180 * r, 0.1 * Y, 0.62 * Y), "#F7F3EA", 2.4, "#9A917C");
  for (let a = -176; a < 180; a += 16) o += parche(c, gr([[a, 0.62], [a + 16, 0.62], [a + 8, 0.71]], Y), "#F7F3EA", 2, "#9A917C", 4);
  o += puntada(c, [[-180 * r, 0.57 * Y], [180 * r, 0.57 * Y]], "#C9BFA6", 1.4, "2.5 3") + puntada(c, [[-180 * r, 0.15 * Y], [180 * r, 0.15 * Y]], "#C9BFA6", 1.4, "2.5 3");
  o += c.pega(0, 0.36 * Y, `<path d="M-4 -13H4V-5H12V3H4V17H-4V3H-12V-5H-4Z" fill="#D8A93A" stroke="#7A5A12" stroke-width="2.4" stroke-linejoin="round"/>`);
  [0.78, 0.88].forEach((t) => { o += metal(c, 0, t * Y, 4.4); });
  o += raya(c, gr([[0, 0.72], [0, 1.0]], Y), 2, "#6E1614") + pliegues(c, Y, "#C9BFA6", [[-46, 0.2, -43, 0.5], [44, 0.2, 41, 0.5], [-16, 0.2, -15, 0.3], [110, 0.2, 106, 0.55], [180, 0.14, 182, 0.56], [250, 0.2, 254, 0.55]]) + pliegues(c, Y, "#6E1614", [[-40, 0.76, -43, 0.96], [38, 0.76, 41, 0.96], [150, 0.76, 153, 0.96], [210, 0.76, 207, 0.96]]);
  o += parche(c, gr([[-22, 0.02], [22, 0.02], [14, 0.12], [-14, 0.12]], Y), "#B5302E", 2.2, "#6E1614");
  return o; };
export const monaguillo: Personaje = {
  nombre: "monaguillo",
  cabeza: { forma: bola("monaguillo", 0.02, 0.83),
    pinta: (c, cara) => pelo(c, gr([[-180, 0.6], [-102, 0.6], [-94, 0.12], [-88, -0.14], [-60, -0.17], [-30, -0.185], [0, -0.17], [30, -0.185], [60, -0.17], [88, -0.14], [94, 0.12], [102, 0.6], [180, 0.6], [180, -0.7], [-180, -0.7]], D * 0.85), "#2E2622", "#120E0C", "#6A5E56", [1, 11]) +
      nuca(c, "#120E0C", "#6A5E56") + [-1, 1].map((s) => c.pega(s * 36 * r, 0.1 * D, `<ellipse rx="${0.062 * D}" ry="${0.036 * D}" fill="#F29C96" opacity="0.7"/>`)).join("") +
      rasgos(c, cara, { yOjos: -0.02, yBoca: 0.16, semilla: "monaguillo" }) },
  torso: { forma: judia(monaT, "monaguillo"), base: "#B5302E", pinta: monaTorso, sombra: "#2A0A0C", brillo: "#FFD9C9" },
  piernas: 1.0, brazos: 0.8, arqueo: 0,
};

export const rico = poderoso;
export const TODOS: Record<string, Personaje> = { herrero, cura, rico, poderoso, herrera, viejo, vecino, mozo, campesina, molinero, monaguillo };
