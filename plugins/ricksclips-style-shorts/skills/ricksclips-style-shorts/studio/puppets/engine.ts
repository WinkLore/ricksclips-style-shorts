// engine.ts - vector engine: SVG as text, no React (works in node and inside Remotion).
// Shapes: suave (smooth closed curve through points), aro (ink ring with the paint clipped inside), palo (ink stick), bolita (ball),
// huso / pincel (strokes that taper), piel (flat white skin with a lilac edge shadow), luzTela (painted cloth light), plus gradients, clips and blurs
// registered once in <defs>. TINTA is the warm dark ink; PIEL / LILA the face.
export type P = [number, number];
export const TINTA = "#1E1419";
export const PIEL = "#FCF7F4", LILA = "#E4D7E5";
export const f = (v: number) => Math.round(v * 10) / 10;

const DEFS = new Map<string, string>();
const hash = (s: string) => { let h = 5381; for (let i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0; return (h >>> 0).toString(36); };
export const def = (pre: string, cuerpo: (id: string) => string, clave: string): string => { const id = pre + hash(clave) + clave.length; if (!DEFS.has(id)) DEFS.set(id, cuerpo(id)); return id; };
export const defs = () => `<defs>${[...DEFS.values()].join("")}</defs>`;
export const limpia = () => DEFS.clear();
export type Parada = [number, string, number?];
const paradas = (ps: Parada[]) => ps.map(([o, c, a]) => `<stop offset="${o}" stop-color="${c}"${a === undefined ? "" : ` stop-opacity="${a}"`}/>`).join("");

export const lineal = (p1: P, p2: P, ps: Parada[]): string => `url(#${def("l", (id) => `<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${f(p1[0])}" y1="${f(p1[1])}" x2="${f(p2[0])}" y2="${f(p2[1])}">${paradas(ps)}</linearGradient>`, JSON.stringify([p1, p2, ps]))})`;
export const radial = (c: P, r: number, ps: Parada[], foco?: P, esc?: P): string => `url(#${def("r", (id) => `<radialGradient id="${id}" gradientUnits="userSpaceOnUse" cx="${f(c[0])}" cy="${f(c[1])}" r="${f(r)}"${foco ? ` fx="${f(foco[0])}" fy="${f(foco[1])}"` : ""}${esc ? ` gradientTransform="translate(${f(c[0])} ${f(c[1])}) scale(${esc[0]} ${esc[1]}) translate(${f(-c[0])} ${f(-c[1])})"` : ""}>${paradas(ps)}</radialGradient>`, JSON.stringify([c, r, ps, foco, esc]))})`;
export const recorte = (d: string): string => `url(#${def("c", (id) => `<clipPath id="${id}"><path d="${d}"/></clipPath>`, d)})`;
export const difumina = (sd: number): string => `url(#${def("b", (id) => `<filter id="${id}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="${sd}"/></filter>`, "" + sd)})`;

export type PE = [number, number, number?];
export const suave = (pts: PE[], cerrada = true, t = 1): string => {
  const n = pts.length; if (n < 2) return "";
  const g = (i: number) => cerrada ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))];
  let d = `M${f(pts[0][0])} ${f(pts[0][1])}`;
  const m = cerrada ? n : n - 1;
  for (let i = 0; i < m; i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2);
    const k1 = p1[2] ? 0 : t / 6, k2 = p2[2] ? 0 : t / 6;
    d += `C${f(p1[0] + (p2[0] - p0[0]) * k1)} ${f(p1[1] + (p2[1] - p0[1]) * k1)} ${f(p2[0] - (p3[0] - p1[0]) * k2)} ${f(p2[1] - (p3[1] - p1[1]) * k2)} ${f(p2[0])} ${f(p2[1])}`;
  }
  return d + (cerrada ? "Z" : "");
};
export const poli = (pts: P[], cerrada = true) => "M" + pts.map((p) => `${f(p[0])} ${f(p[1])}`).join("L") + (cerrada ? "Z" : "");

export const desplaza = (pts: P[], w: number | number[]): P[] => {
  const n = pts.length; let area = 0;
  for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n]; area += a[0] * b[1] - b[0] * a[1]; }
  const s = area > 0 ? 1 : -1;
  return pts.map((p, i) => { const a = pts[(i - 1 + n) % n], b = pts[(i + 1) % n]; const tx = b[0] - a[0], ty = b[1] - a[1], l = Math.hypot(tx, ty) || 1;
    const ww = typeof w === "number" ? w : w[i]; return [p[0] + (ty / l) * ww * s, p[1] - (tx / l) * ww * s] as P; });
};
export const mueve = (pts: P[], dx: number, dy: number, s = 1, c: P = [0, 0]): P[] => pts.map((p) => [c[0] + (p[0] - c[0]) * s + dx, c[1] + (p[1] - c[1]) * s + dy]);
export const caja = (pts: P[]) => { const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]); return { x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) }; };

export const g = (h: string, attr = "") => `<g ${attr}>${h}</g>`;
export const relleno = (d: string, color: string, extra = "") => `<path d="${d}" fill="${color}" ${extra}/>`;
export const trazo = (d: string, w: number, color = TINTA, extra = "") => `<path d="${d}" fill="none" stroke="${color}" stroke-width="${f(w)}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`;
export const dentroDe = (d: string, h: string) => `<g clip-path="${recorte(d)}">${h}</g>`;
export const elipse = (c: P, rx: number, ry: number, color: string, extra = "") => `<ellipse cx="${f(c[0])}" cy="${f(c[1])}" rx="${f(rx)}" ry="${f(ry)}" fill="${color}" ${extra}/>`;

export const mancha = (c: P, rx: number, ry: number, color: string, op: number, rot = 0, sd?: number) =>
  `<ellipse cx="${f(c[0])}" cy="${f(c[1])}" rx="${f(rx)}" ry="${f(ry)}" fill="${color}" opacity="${op}" ${rot ? `transform="rotate(${rot} ${f(c[0])} ${f(c[1])})"` : ""} filter="${difumina(sd ?? Math.min(rx, ry) * 0.45)}"/>`;

export interface Aro { dentro: P[]; w: number | number[]; color: string; pintura?: string; tinta?: string; t?: number }
export const aroD = (a: Aro) => ({ din: suave(a.dentro, true, a.t ?? 1), dout: suave(desplaza(a.dentro, a.w), true, a.t ?? 1) });
export const aro = (a: Aro): string => { const { din, dout } = aroD(a);
  return relleno(dout, a.tinta ?? TINTA) + relleno(din, a.color) + (a.pintura ? dentroDe(din, a.pintura) : ""); };

export const piel = (din: string, c: P, d: number, lado = 0, fuerza = 1): string =>
  relleno(din, LILA) + `<g filter="${difumina(d * 0.028)}"><path d="${din}" fill="${PIEL}" transform="translate(${f(c[0] + lado * d * 0.02)} ${f(c[1] - d * 0.05 * fuerza)}) scale(${0.955 - 0.01 * fuerza} 0.95) translate(${f(-c[0])} ${f(-c[1])})"/></g>`;

export const luzTela = (x0: number, x1: number, y0: number, y1: number, sombra: string, brillo: string, izq = true, k = 1): string => { const a = izq ? x0 : x1, b = izq ? x1 : x0, t = `M${x0 - 60} ${y0 - 60}H${x1 + 60}V${y1 + 60}H${x0 - 60}Z`;
  return relleno(t, lineal([a, 0], [b, 0], [[0, sombra, 0.34 * k], [0.1, sombra, 0.1 * k], [0.2, brillo, 0.14 * k], [0.34, brillo, 0.1 * k], [0.5, sombra, 0], [0.74, sombra, 0.24 * k], [0.9, sombra, 0.5 * k], [1, sombra, 0.72 * k]])) +
    relleno(t, lineal([0, y0], [0, y1], [[0, sombra, 0.3 * k], [0.12, sombra, 0], [0.78, sombra, 0], [1, sombra, 0.36 * k]])); };

export const palo = (pts: P[], w: number, color = TINTA) => trazo(suave(pts, false), w, color);
export const bolita = (c: P, r: number, color = TINTA) => `<circle cx="${f(c[0])}" cy="${f(c[1])}" r="${f(r)}" fill="${color}"/>`;

export const huso = (pts: P[], w: number, color = TINTA, punta = 0.25): string => {
  const n = pts.length, izq: P[] = [], der: P[] = [];
  for (let i = 0; i < n; i++) { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)]; const tx = b[0] - a[0], ty = b[1] - a[1], l = Math.hypot(tx, ty) || 1;
    const u = i / (n - 1), e = Math.min(1, Math.min(u, 1 - u) / 0.28), ww = (w / 2) * (punta + (1 - punta) * Math.sqrt(e));
    izq.push([pts[i][0] + (ty / l) * ww, pts[i][1] - (tx / l) * ww]); der.push([pts[i][0] - (ty / l) * ww, pts[i][1] + (tx / l) * ww]); }
  return relleno(suave([...izq, ...der.reverse()], true), color);
};
export const svg = (w: number, h: number, cuerpo: string, fondo?: string) =>
  `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${defs()}${fondo ? `<rect width="${w}" height="${h}" fill="${fondo}"/>` : ""}${cuerpo}</svg>`;

export const denso = (pts: P[], n = 6, t = 1): P[] => { const N = pts.length, o: P[] = [];
  for (let i = 0; i < N; i++) { const p0 = pts[(i - 1 + N) % N], p1 = pts[i], p2 = pts[(i + 1) % N], p3 = pts[(i + 2) % N];
    const c1: P = [p1[0] + ((p2[0] - p0[0]) * t) / 6, p1[1] + ((p2[1] - p0[1]) * t) / 6], c2: P = [p2[0] - ((p3[0] - p1[0]) * t) / 6, p2[1] - ((p3[1] - p1[1]) * t) / 6];
    for (let k = 0; k < n; k++) { const u = k / n, a = (1 - u) ** 3, b = 3 * (1 - u) ** 2 * u, c = 3 * (1 - u) * u * u, d = u ** 3; o.push([a * p1[0] + b * c1[0] + c * c2[0] + d * p2[0], a * p1[1] + b * c1[1] + c * c2[1] + d * p2[1]]); } }
  return o; };

export const oscuro = (hex: string, k = 0.45): string => { const n = parseInt(hex.slice(1), 16), r = (n >> 16) & 255, g2 = (n >> 8) & 255, b = n & 255;
  const m = (v: number, t: number) => Math.round(v * k + t * (1 - k) * 0.35); return "#" + [m(r, 58), m(g2, 41), m(b, 49)].map((v) => v.toString(16).padStart(2, "0")).join(""); };

export const pulso = (d: string, w: number, color: string) => trazo(d, w * 0.72, color) + trazo(d, w * 1.22, color, 'stroke-dasharray="31 47 58 39"');

export const pincel = (pts: P[], w: number, color: string, op = 1) => huso(pts, w, color, 0.02).replace("/>", ` opacity="${op}"/>`);
export const SOMBRA = "#2B1526";
