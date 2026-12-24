// figure.ts - the parametric puppet. figura(character, pose) returns the SVG of one drawing plus the boxes of its pieces.
// Unit: D = width of the head skin (inside the ink ring). Origin on the floor between the feet; y points down.
// Build: ball head and bean body, each a closed ink ring with everything painted INSIDE the ring; arms and legs are ink sticks; ball hands.
// TURNING: the silhouette (ball and bean) never changes. What is painted lives in (angle, y) coordinates on an invisible cylinder and slides,
// squeezing towards the edges; what faces backwards is not painted. Angle 0 is the chest (or the face).
// Pose fields: giro (body turn, degrees), giroCabeza (head turn), dx / inclina / dobla / baja (hip shift, lean, bend, crouch), cabeza {rot, dx, dy},
// cara {ojos, boca, cejas, mira} (eyes, mouth, brows, gaze), mI / mD (left / right hand: en [x, y] in D, codo = elbow side, delante = in front),
// pI / pD (feet), manos "sin" | "solo" (draw without the hands / only the hands, for the two card layers).
import { denso, oscuro, pulso, pincel, SOMBRA, difumina, piel as pintaPiel, luzTela, P, TINTA, f, suave, poli, desplaza, relleno, trazo, dentroDe, palo, bolita, huso, lineal, radial, g, caja } from "./engine";

export const D = 200;
const H = Math.PI / 2, rad = Math.PI / 180;
const norm = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));

export const azar = (semilla: string) => { let h = 2166136261; for (let i = 0; i < semilla.length; i++) { h ^= semilla.charCodeAt(i); h = Math.imul(h, 16777619); }
  return () => { h ^= h << 13; h ^= h >>> 17; h ^= h << 5; return ((h >>> 0) % 100000) / 100000; }; };

// Head outline: an ellipse 1 wide and 0.94 high with seeded low-frequency noise (1.4 %), 32 points, y up. Every character then adds its own wobble in bola().
const SKULL: P[] = [[0.506,-0.007], [0.494,0.091], [0.458,0.182], [0.41,0.259], [0.348,0.33], [0.277,0.388], [0.196,0.435], [0.104,0.465], [0.012,0.473], [-0.093,0.458], [-0.176,0.426], [-0.259,0.38], [-0.331,0.326], [-0.394,0.262], [-0.445,0.184], [-0.481,0.095], [-0.494,-0.001], [-0.486,-0.095], [-0.454,-0.193], [-0.405,-0.268], [-0.338,-0.338], [-0.261,-0.392], [-0.178,-0.429], [-0.09,-0.454], [0.006,-0.467], [0.102,-0.46], [0.196,-0.437], [0.278,-0.395], [0.348,-0.341], [0.415,-0.265], [0.465,-0.182], [0.495,-0.093]];

export const bola = (semilla: string, irregular = 0.02, alto = 1): P[] => { const r = azar(semilla), f1 = r() * 6.28, f2 = r() * 6.28, f3 = r() * 6.28;
  const base = SKULL.filter((_, i) => i % 2 === 0).map(([x, y]) => { const a = Math.atan2(y, x), k = 1 + irregular * (Math.sin(2 * a + f1) + 0.7 * Math.sin(3 * a + f2) + 0.35 * Math.sin(5 * a + f3)) + (r() - 0.5) * 0.022;
    return [x * k * D, -y * k * D * alto] as P; });
  return denso(base, 6, 0.86); };

export interface Judia { ancho0: number; ancho1: number; alto: number; n?: number; tuerce?: number }
export const judia = (j: Judia, semilla: string): P[] => { const r = azar(semilla + "t"), f1 = r() * 6.28, f2 = r() * 6.28, n = j.n ?? 3.0, K = 14, o: P[] = [];
  const medio = (t: number) => { const w = (j.ancho0 + (j.ancho1 - j.ancho0) * Math.pow(t, 0.8)) / 2; const u = Math.abs(2 * t - 1); return w * Math.pow(Math.max(0, 1 - Math.pow(u, n)), 1 / n); };
  const eje = (t: number) => (j.tuerce ?? 0) * Math.sin(t * Math.PI);
  for (let i = 0; i <= K; i++) { const t = (1 - Math.cos((i / K) * Math.PI)) / 2; o.push([(eje(t) + medio(t) * (1 + 0.02 * Math.sin(5 * t + f1))) * D, t * j.alto * D]); }
  for (let i = K - 1; i >= 1; i--) { const t = (1 - Math.cos((i / K) * Math.PI)) / 2; o.push([(eje(t) - medio(t) * (1 + 0.02 * Math.sin(5 * t + f2))) * D, t * j.alto * D]); }
  const fino = o.filter((_, i) => i % 2 === 0).map((q) => [q[0] + (r() - 0.5) * 0.02 * D, q[1] + (r() - 0.5) * 0.012 * D] as P);
  const b = caja(fino); return denso(fino, 6, 0.9).map((q) => [q[0], ((q[1] - b.y0) / (b.y1 - b.y0)) * j.alto * D] as P); };

export const tinta = (pts: P[], luz = 135, media = 0.0445, k = 1, abajo = 0.012): number[] => { const b = caja(pts), cx = (b.x0 + b.x1) / 2, cy = (b.y0 + b.y1) / 2;
  return pts.map((p) => { const a = Math.atan2(-(p[1] - cy), p[0] - cx); return D * k * Math.max(0.024, Math.min(0.07, media + 0.0174 * Math.cos(a - (luz + 180) * rad) - 0.0046 * Math.sin(a) + abajo * Math.max(0, -Math.sin(a)))); }); };

const limites = (pts: P[]) => { const b = caja(pts);
  return (y: number): [number, number] => { const yy = Math.max(b.y0 + 0.5, Math.min(b.y1 - 0.5, y)); let xl = Infinity, xr = -Infinity;
    for (let i = 0; i < pts.length; i++) { const a = pts[i], c = pts[(i + 1) % pts.length]; if ((a[1] - yy) * (c[1] - yy) > 0 || a[1] === c[1]) continue;
      const x = a[0] + ((yy - a[1]) / (c[1] - a[1])) * (c[0] - a[0]); xl = Math.min(xl, x); xr = Math.max(xr, x); }
    return xl > xr ? [0, 0] : [xl, xr]; }; };
export type Cil = ReturnType<typeof cil>;

export const cil = (cont: P[], giro: number, curva = 0, infla = 1) => {
  const lim = limites(cont);
  const en = (a: number, y: number): P => { const [xl, xr] = lim(y), cx = (xl + xr) / 2, hw = ((xr - xl) / 2) * infla, c = Math.max(-H, Math.min(H, a)); return [cx + hw * Math.sin(c), y + curva * hw * Math.cos(c)]; };
  const pt = (th: number, y: number): P => en(norm(th - giro), y);
  const ve = (th: number) => Math.cos(th - giro);

  const cara = (pts: P[], sub = 8): string => { const n = pts.length, cen = pts.reduce((t, p) => t + p[0], 0) / n - giro, d0 = norm(cen) - cen; let d = "";
    for (const vuelta of [-2 * Math.PI, 0, 2 * Math.PI]) { const an = pts.map((p) => p[0] - giro + d0 + vuelta); if (Math.min(...an) >= H - 0.01 || Math.max(...an) <= -H + 0.01) continue;
      const o: P[] = [];
      for (let i = 0; i < n; i++) { const j = (i + 1) % n, ns = Math.max(sub, Math.ceil(Math.abs(pts[j][1] - pts[i][1]) / 5)); for (let k = 0; k < ns; k++) { const t = k / ns; o.push(en(an[i] + (an[j] - an[i]) * t, pts[i][1] + (pts[j][1] - pts[i][1]) * t)); } }
      d += poli(o); }
    return d; };

  const linea = (pts: P[], sub = 8): string => { let d = "", abierto = false;
    for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1];
      for (let k = 0; k <= sub; k++) { const t = k / sub, th = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t;
        if (ve(th) < 0.03) { abierto = false; continue; } const p = pt(th, y); d += `${abierto ? "L" : "M"}${f(p[0])} ${f(p[1])}`; abierto = true; } }
    return d; };
  const tramos = (pts: P[], sub = 8): P[][] => { const o: P[][] = []; let cur: P[] = [];
    for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1];
      for (let k = i ? 1 : 0; k <= sub; k++) { const t = k / sub, th = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t;
        if (ve(th) < 0.03) { if (cur.length > 1) o.push(cur); cur = []; continue; } cur.push(pt(th, y)); } }
    if (cur.length > 1) o.push(cur); return o; };

  const pega = (th: number, y: number, h: string, min = 0.12): string => { const c = ve(th); if (c < min) return ""; const p = pt(th, y); return g(h, `transform="translate(${f(p[0])} ${f(p[1])}) scale(${f(Math.max(c, 0.05) * 100) / 100} 1)"`); };
  return { pt, ve, cara, linea, tramos, pega, lim, giro };
};

export const parche = (c: Cil, pts: P[], color: string, w = 0, linea?: string, sub = 8, sombra = 0) => { const d = c.cara(pts, sub); if (!d) return "";
  return (sombra ? `<path d="${d}" fill="${SOMBRA}" opacity="0.3" transform="translate(${f(sombra * 0.55)} ${sombra})"/>` : "") + relleno(d, color) + (w ? pulso(d, w, linea ?? oscuro(color)) : ""); };

export const raya = (c: Cil, pts: P[], w: number, color = TINTA, extra = "") => { if (extra) { const d = c.linea(pts); return d ? trazo(d, w, color, extra) : ""; }
  return c.tramos(pts).map((t) => huso(t, w * 1.2, color, 0.3)).join(""); };

export const toque = (c: Cil, pts: P[], w: number, color: string, op = 1) => c.tramos(pts).map((t) => pincel(t, w, color, op)).join("");
export const puntada = (c: Cil, pts: P[], color: string, w = 2, paso = "5.5 4 6.5 3.4 4.6 4.4") => raya(c, pts, w, color, `stroke-dasharray="${paso}" stroke-linecap="butt"`);
export const rect = (th0: number, th1: number, y0: number, y1: number): P[] => [[th0, y0], [th1, y0], [th1, y1], [th0, y1]];
export const boton = (c: Cil, th: number, y: number, r: number, color = "#F4F1EE", ojales = true) => c.pega(th, y,
  `<circle r="${r}" fill="${color}" stroke="${TINTA}" stroke-width="${f(r * 0.42)}"/>` + (ojales ? `<circle cx="${-r * 0.32}" r="${r * 0.16}" fill="${TINTA}"/><circle cx="${r * 0.32}" r="${r * 0.16}" fill="${TINTA}"/>` : `<circle cx="${-r * 0.25}" cy="${-r * 0.3}" r="${r * 0.28}" fill="#FFFFFF" opacity="0.75"/>`));
export const metal = (c: Cil, th: number, y: number, r: number, claro = "#FFF2A8", medio = "#EBC955", oscuro = "#B88A1E") => c.pega(th, y,
  `<circle r="${r}" fill="${radial([-r * 0.3, -r * 0.35], r * 1.3, [[0, claro], [0.35, medio], [1, oscuro]])}" stroke="${TINTA}" stroke-width="${f(r * 0.4)}"/>`);
export const hebilla = (c: Cil, th: number, y: number, w: number, h: number, rot = 0, color = "#E2BD3A") => c.pega(th, y,
  g(`<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="1.5" fill="${color}" stroke="${TINTA}" stroke-width="2.4"/><rect x="${-w / 2 + 3.4}" y="${-h / 2 + 3}" width="${w - 6.8}" height="${h - 6}" rx="1" fill="#F3E08A" stroke="#8C6A1C" stroke-width="1.4"/>`, `transform="rotate(${rot})"`));

export const rayasV = (c: Cil, th0: number, th1: number, y0: number, y1: number, n: number, color: string, lleno = 0.5, op = 1) => { let o = ""; const paso = (th1 - th0) / n;
  for (let i = 0; i < n; i++) o += parche(c, rect(th0 + paso * i, th0 + paso * (i + lleno), y0, y1), color, 0, TINTA, 3); return g(o, `opacity="${op}"`); };
export const canale = (c: Cil, th0: number, th1: number, y0: number, y1: number, n: number, color: string, w = 1.3, op = 0.5) => { let o = "";
  for (let i = 0; i <= n; i++) { const th = th0 + ((th1 - th0) * i) / n; o += raya(c, [[th, y0], [th, y1]], w, color); } return g(o, `opacity="${op}"`); };
export const cuadros = (c: Cil, th0: number, th1: number, y0: number, y1: number, nx: number, ny: number, color: string, w = 2, op = 0.4) => { let o = canale(c, th0, th1, y0, y1, nx, color, w, 1);
  for (let j = 0; j <= ny; j++) { const y = y0 + ((y1 - y0) * j) / ny; o += raya(c, [[th0, y], [th1, y]], w, color); } return g(o, `opacity="${op}"`); };
export const motas = (c: Cil, th0: number, th1: number, y0: number, y1: number, nx: number, ny: number, r: number, color: string, op = 0.3) => { let o = "";
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) o += c.pega(th0 + ((th1 - th0) * (i + 0.5 + (j % 2) * 0.5)) / nx, y0 + ((y1 - y0) * (j + 0.5)) / ny, `<path d="M0 ${-r}L${r * 0.4} ${-r * 0.4}L${r} 0L${r * 0.4} ${r * 0.4}L0 ${r}L${-r * 0.4} ${r * 0.4}L${-r} 0L${-r * 0.4} ${-r * 0.4}Z" fill="${color}"/>`, 0.2);
  return g(o, `opacity="${op}"`); };

export type Ojos = "luna" | "arco" | "punto" | "cerrado" | "OO" | "duro" | "media" | "plato" | "blanco" | "guino";
export type Boca = "grito" | "panico" | "neutra" | "sonrisa" | "mueca" | "abierta" | "seria" | "risa" | "o" | "dientes" | "pena" | "bostezo" | "lengua" | "sopla" | "silba" | "baja";
export interface Cara { ojos?: Ojos; boca?: Boca; cejas?: [number, number, number?, number?]; mira?: number; ojoI?: Ojos; ojoD?: Ojos; roja?: number }
const ojoLuna = (rx: number, d: number) => `<path d="M${-rx} 0H${rx}C${rx} ${d} ${-rx} ${d} ${-rx} 0Z" fill="${TINTA}"/>`;
export const rasgos = (c: Cil, cara: Cara, extra?: { sepOjos?: number; yOjos?: number; sinBoca?: boolean; semilla?: string; kBoca?: number; yBoca?: number }): string => {
  let o = ""; const U = D, sep = (extra?.sepOjos ?? 0.29) / 2, yO = (extra?.yOjos ?? -0.03) * U, thO = Math.asin(Math.min(0.9, sep / 0.49));
  const cj = cara.cejas ?? [0, 0, 0, 0], ojos = cara.ojos ?? "luna", rz = azar((extra?.semilla ?? "x") + "cara"), des = [0, 1].map(() => [0.94 + rz() * 0.14, (rz() - 0.5) * 0.016 * U, (rz() - 0.5) * 5]);
  ([-1, 1] as const).forEach((s, i) => { const th = s * thO;

    const inc = (cj[i] ?? 0) * s + des[i][2], sube = (cj[i + 2] ?? 0) * U + des[i][1], L = 0.09 * U * des[i][0], k = des[i][0];
    o += c.pega(th * 1.02, yO - 0.15 * U - sube, g(huso([[-L, 0.01 * U], [-L * 0.5, -0.004 * U], [0, -0.009 * U], [L * 0.5, -0.005 * U], [L, 0.007 * U]], 0.05 * U, TINTA, 0.86), `transform="rotate(${-inc})"`));
    const oj = (i === 0 ? cara.ojoI : cara.ojoD) ?? ojos, mr = (cara.mira ?? 0) * 0.024 * U;
    if (oj === "luna" || oj === "duro") o += c.pega(th, yO, `<g transform="translate(${mr} 0)">` + ojoLuna(0.052 * U * k, (oj === "duro" ? 0.085 : 0.108) * U * k) + "</g>" + trazo(`M${-0.098 * U} ${0.003 * U}L${0.098 * U} ${-0.003 * U * s}`, 0.027 * U));
    else if (oj === "arco") o += c.pega(th, yO + 0.02 * U, trazo(`M${-0.06 * U} ${0.02 * U}Q0 ${-0.065 * U} ${0.06 * U} ${0.02 * U}`, 0.024 * U));
    else if (oj === "punto") o += c.pega(th, yO + 0.02 * U, `<ellipse rx="${0.034 * U}" ry="${0.042 * U}" fill="${TINTA}"/>`);
    else if (oj === "cerrado") o += c.pega(th, yO + 0.015 * U, trazo(`M${-0.075 * U} 0Q0 ${0.03 * U} ${0.075 * U} 0`, 0.022 * U));
    else if (oj === "media") o += c.pega(th, yO + 0.012 * U, `<g transform="translate(${mr} 0)">` + ojoLuna(0.052 * U * k, 0.066 * U * k) + "</g>" + trazo(`M${-0.102 * U} ${0.002 * U}L${0.102 * U} ${-0.002 * U * s}`, 0.036 * U));
    else if (oj === "plato") o += c.pega(th, yO + 0.005 * U, `<circle r="${0.083 * U}" fill="#FFFFFF" stroke="${TINTA}" stroke-width="${0.018 * U}"/><circle cx="${(cara.mira ?? 0) * 0.02 * U}" r="${0.014 * U}" fill="${TINTA}"/>`);
    else if (oj === "blanco") o += c.pega(th, yO + 0.01 * U, `<circle r="${0.064 * U}" fill="#FFFFFF" stroke="${TINTA}" stroke-width="${0.016 * U}"/><path d="M${-0.03 * U} ${-0.05 * U}Q0 ${-0.026 * U} ${0.03 * U} ${-0.05 * U}" fill="none" stroke="${TINTA}" stroke-width="${0.014 * U}" stroke-linecap="round"/>`);
    else if (oj === "guino") o += c.pega(th, yO + 0.012 * U, trazo(`M${s * 0.055 * U} ${-0.04 * U}L${-s * 0.045 * U} 0L${s * 0.055 * U} ${0.04 * U}`, 0.025 * U, TINTA, 'stroke-linejoin="round"'));
    else if (oj === "OO") o += c.pega(th, yO + 0.01 * U, `<circle r="${0.062 * U}" fill="#FFFFFF" stroke="${TINTA}" stroke-width="${0.016 * U}"/><circle cx="${(cara.mira ?? 0) * 0.02 * U}" r="${0.017 * U}" fill="${TINTA}"/>`);
  });
  const yB = (extra?.yBoca ?? 0.175) * U, b = cara.boca ?? "neutra", w = U * 1.18 * (extra?.kBoca ?? 1);
  const bocas: Record<Boca, string> = {
    grito: `<g transform="translate(${-0.02 * w} 0) scale(0.84 1)"><path d="M${-0.1 * w} ${-0.05 * w}C${-0.05 * w} ${-0.1 * w} ${0.05 * w} ${-0.1 * w} ${0.1 * w} ${-0.05 * w}C${0.12 * w} ${0.05 * w} ${0.07 * w} ${0.15 * w} 0 ${0.15 * w}C${-0.07 * w} ${0.15 * w} ${-0.12 * w} ${0.05 * w} ${-0.1 * w} ${-0.05 * w}Z" fill="#3B1E27" stroke="${TINTA}" stroke-width="${0.02 * w}"/><path d="M${-0.085 * w} ${-0.05 * w}Q0 ${-0.085 * w} ${0.085 * w} ${-0.05 * w}L${0.082 * w} ${-0.015 * w}Q0 ${-0.045 * w} ${-0.082 * w} ${-0.015 * w}Z" fill="#FFFFFF"/><path d="M${-0.052 * w} ${0.118 * w}Q0 ${0.05 * w} ${0.052 * w} ${0.118 * w}Q0 ${0.15 * w} ${-0.052 * w} ${0.118 * w}Z" fill="#D8566C"/></g>`,
    panico: `<path d="M${-0.1 * w} ${0.035 * w}Q${-0.06 * w} ${-0.05 * w} ${-0.02 * w} ${-0.012 * w}Q${0.03 * w} ${-0.06 * w} ${0.1 * w} ${0.03 * w}Q${0.05 * w} ${0.07 * w} 0 ${0.05 * w}Q${-0.05 * w} ${0.075 * w} ${-0.1 * w} ${0.035 * w}Z" fill="#3B1E27" stroke="${TINTA}" stroke-width="${0.02 * w}" stroke-linejoin="round"/><path d="M${-0.07 * w} ${0.022 * w}Q${-0.05 * w} ${-0.02 * w} ${-0.02 * w} ${0.004 * w}Q${0.03 * w} ${-0.03 * w} ${0.075 * w} ${0.02 * w}Z" fill="#FFFFFF"/>`,
    neutra: relleno(`M${-0.052 * w} 0Q0 ${-0.034 * w} ${0.052 * w} 0Q0 ${0.03 * w} ${-0.052 * w} 0Z`, TINTA) + trazo(`M${-0.052 * w} 0Q0 ${-0.034 * w} ${0.052 * w} 0Q0 ${0.03 * w} ${-0.052 * w} 0Z`, 0.008 * w),
    seria: trazo(`M${-0.055 * w} ${0.004 * w}Q0 ${-0.008 * w} ${0.055 * w} ${0.004 * w}`, 0.022 * w),
    sonrisa: trazo(`M${-0.085 * w} ${-0.02 * w}Q0 ${0.06 * w} ${0.085 * w} ${-0.02 * w}`, 0.022 * w),
    mueca: trazo(`M${-0.07 * w} ${0.012 * w}Q${0.01 * w} ${0.03 * w} ${0.085 * w} ${-0.04 * w}`, 0.022 * w),
    pena: trazo(`M${-0.07 * w} ${0.02 * w}Q0 ${-0.035 * w} ${0.07 * w} ${0.02 * w}`, 0.022 * w),
    abierta: relleno(`M${-0.09 * w} ${0.005 * w}C${-0.06 * w} ${-0.05 * w} ${0.03 * w} ${-0.06 * w} ${0.09 * w} ${-0.015 * w}C${0.07 * w} ${0.05 * w} ${0.02 * w} ${0.065 * w} ${-0.02 * w} ${0.06 * w}C${-0.06 * w} ${0.055 * w} ${-0.085 * w} ${0.03 * w} ${-0.09 * w} ${0.005 * w}Z`, "#3B1E27", `stroke="${TINTA}" stroke-width="${0.012 * w}" stroke-linejoin="round"`),
    risa: relleno(`M${-0.1 * w} ${-0.02 * w}H${0.1 * w}C${0.1 * w} ${0.1 * w} ${-0.1 * w} ${0.1 * w} ${-0.1 * w} ${-0.02 * w}Z`, "#3B1E27", `stroke="${TINTA}" stroke-width="${0.014 * w}" stroke-linejoin="round"`) + relleno(`M${-0.05 * w} ${0.05 * w}Q0 ${0.02 * w} ${0.05 * w} ${0.05 * w}Q0 ${0.075 * w} ${-0.05 * w} ${0.05 * w}Z`, "#D9777A"),
    o: `<ellipse rx="${0.032 * w}" ry="${0.04 * w}" fill="#3B1E27" stroke="${TINTA}" stroke-width="${0.012 * w}"/>`,
    bostezo: `<ellipse cy="${0.03 * w}" rx="${0.07 * w}" ry="${0.105 * w}" fill="#3B1E27" stroke="${TINTA}" stroke-width="${0.016 * w}"/><ellipse cy="${0.09 * w}" rx="${0.042 * w}" ry="${0.03 * w}" fill="#D9777A"/><path d="M${-0.05 * w} ${-0.045 * w}Q0 ${-0.075 * w} ${0.05 * w} ${-0.045 * w}Q0 ${-0.03 * w} ${-0.05 * w} ${-0.045 * w}Z" fill="#FFFFFF"/>`,
    lengua: `<ellipse rx="${0.066 * w}" ry="${0.036 * w}" fill="#3B1E27" stroke="${TINTA}" stroke-width="${0.014 * w}"/><path d="M${-0.015 * w} ${0.004 * w}C${-0.03 * w} ${0.1 * w} ${0.075 * w} ${0.125 * w} ${0.062 * w} ${0.012 * w}Z" fill="#E0707A" stroke="${TINTA}" stroke-width="${0.013 * w}" stroke-linejoin="round"/><path d="M${0.022 * w} ${0.03 * w}Q${0.03 * w} ${0.06 * w} ${0.028 * w} ${0.085 * w}" fill="none" stroke="#A8444E" stroke-width="${0.008 * w}" stroke-linecap="round"/>`,
    sopla: `<ellipse cx="${-0.02 * w}" rx="${0.024 * w}" ry="${0.03 * w}" fill="#3B1E27" stroke="${TINTA}" stroke-width="${0.013 * w}"/>` + [-0.03, 0, 0.03].map((y, i) => `<path d="M${-0.075 * w} ${y * w}Q${-0.12 * w} ${(y * 1.5 - 0.008) * w} ${(-0.17 - (i === 1 ? 0.03 : 0)) * w} ${y * 2 * w}" fill="none" stroke="#8FA6B8" stroke-width="${0.011 * w}" stroke-linecap="round" opacity="0.9"/>`).join(""),
    silba: `<ellipse cx="${-0.03 * w}" cy="${0.004 * w}" rx="${0.017 * w}" ry="${0.021 * w}" fill="#3B1E27" stroke="${TINTA}" stroke-width="${0.015 * w}"/>`,
    baja: trazo(`M${-0.085 * w} ${0.04 * w}Q0 ${-0.055 * w} ${0.085 * w} ${0.04 * w}`, 0.024 * w),
    dientes: `<rect x="${-0.085 * w}" y="${-0.03 * w}" width="${0.17 * w}" height="${0.062 * w}" rx="${0.02 * w}" fill="#FFFFFF" stroke="${TINTA}" stroke-width="${0.016 * w}"/>` + trazo(`M${-0.08 * w} 0H${0.08 * w}M${-0.03 * w} ${-0.028 * w}V${0.03 * w}M${0.03 * w} ${-0.028 * w}V${0.03 * w}`, 0.01 * w),
  };
  if (!extra?.sinBoca) o += c.pega(0, yB, bocas[b]);
  return o;
};

export interface Mano { en: P; codo?: 1 | -1; delante?: boolean; sobreCabeza?: boolean; dedo?: number; abre?: number; rigido?: number; tipo?: "venda" | "ascua" }
export interface Pose {
  giro?: number; giroCabeza?: number;
  sol?: number;
  dobla?: number;
  dx?: number; baja?: number; inclina?: number;
  cabeza?: { dx?: number; dy?: number; rot?: number };
  mI?: Mano; mD?: Mano;
  sombraCara?: number;
  giroPies?: number;
  pI?: P; pD?: P;
  cara?: Cara;
  tenso?: number; tocadoDy?: number; hombrosFijos?: boolean; piernasRectas?: boolean; brazosRectos?: boolean; abreBrazos?: number; mojado?: boolean;
  manos?: "sin" | "solo";
  objeto?: (mano: P, ang: number) => string; objMano?: "I" | "D"; objAng?: number;
}
export interface Personaje {
  nombre: string; luz?: number;
  cabeza: { forma: P[]; pinta: (c: Cil, cara: Cara, giro: number) => string; encima?: (c: Cil, giro: number, forma: P[]) => string; detras?: (c: Cil, giro: number, forma: P[]) => string; lila?: number };
  torso: { forma: P[]; base: string; pinta: (c: Cil, giro: number) => string; sombra?: string; brillo?: string; curva?: number; velo?: number; borde?: number }
  piernas: number; brazos: number; grosor?: number; mano?: number; pie?: number; caderas?: number; solapa?: number; hombro?: number; arqueo?: number;
}
const ik = (a: P, b: P, L: number, lado: number): P => { const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.min(Math.hypot(dx, dy), L * 0.999) || 1, h = Math.sqrt(Math.max(0, (L / 2) ** 2 - (d / 2) ** 2));
  return [a[0] + dx / 2 - (dy / d) * h * lado, a[1] + dy / 2 + (dx / d) * h * lado]; };
const corta = (a: P, b: P, L: number): P => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]); return d <= L ? b : [a[0] + ((b[0] - a[0]) * L) / d, a[1] + ((b[1] - a[1]) * L) / d]; };

export interface Dibujo { svg: string; piezas: { n: string; capa?: number; c?: P; ang?: number; caja: [number, number, number, number] }[] }
export const figura = (p: Personaje, pose: Pose = {}): Dibujo => {
  if (pose.dobla) { const b0 = caja(p.torso.forma), h0 = b0.y1 - b0.y0, k = pose.dobla * D;
    p = { ...p, torso: { ...p.torso, forma: p.torso.forma.map(([x, y]) => { const t = (y - b0.y0) / h0; return [x + k * (1 - (2 * t - 1) ** 2) - k * 0.5, y] as P; }) } }; }
  const giro = (pose.giro ?? 0) * rad, giroC = (pose.giroCabeza ?? pose.giro ?? 0) * rad, luz = p.luz ?? 135;
  const W = (p.grosor ?? 0.06) * D, rM = (p.mano ?? 0.064) * D, Lp = p.piernas * D, Lb = p.brazos * D;
  const tb = caja(p.torso.forma), Ht = tb.y1 - tb.y0, hb = caja(p.cabeza.forma);
  const cad: P = [(pose.dx ?? 0) * D, -Lp + (pose.baja ?? 0) * D];
  const inc = pose.inclina ?? 0;
  const piezas: Dibujo["piezas"] = [];

  const tT = `translate(${f(cad[0])} ${f(cad[1])}) rotate(${inc}) translate(0 ${f(-Ht + W * 0.2)})`;
  const aMundo = (q: P): P => { const x = q[0], y = q[1] - Ht + W * 0.2, c = Math.cos(inc * rad), s = Math.sin(inc * rad); return [cad[0] + x * c - y * s, cad[1] + x * s + y * c]; };
  const cT = cil(p.torso.forma, giro, p.torso.curva ?? 0.1), limT = cT.lim;

  const sepC = (p.caderas ?? 0.16) * D * Math.cos(giro), dirPie = -Math.sin(giro);
  let piernas = "";
  (["I", "D"] as const).forEach((l, i) => { const s = i ? 1 : -1, c0 = aMundo([s * sepC, Ht - W * 0.9]); const pieDef: P = [cad[0] + s * 0.075 * Math.cos(giro) * D + dirPie * 0.03 * D * (i ? 1 : -1), 0];
    const obj = (l === "I" ? pose.pI : pose.pD); const pie = corta(c0, obj ? [obj[0] * D, obj[1] * D] : pieDef, Lp * 1.02 + 0.2 * D);
    const lejos = pose.piernasRectas || Math.hypot(pie[0] - c0[0], pie[1] - c0[1]) > Lp * 0.985;
    const rod = lejos ? [(c0[0] + pie[0]) / 2 + s * (p.arqueo ?? 0.012) * D * (Math.abs(Math.cos(giro)) + 0.3), (c0[1] + pie[1]) / 2] as P : ik(c0, pie, Lp, dirPie >= 0 ? -1 : 1);
    piernas += palo([c0, rod, pie], W);

    const gF = pose.giroPies !== undefined ? pose.giroPies * rad : giro, dF = -Math.sin(gF);
    const Lf = (p.pie ?? 0.15) * D, ac = Math.abs(Math.cos(gF)), ext = Lf;
    const sc = s * Math.cos(gF), punta = pie[0] + sc * Lf * 0.75 + dF * Lf * (1 - ac * 0.6), talon = pie[0] - sc * Lf * 0.1 - dF * Lf * 0.28;
    piernas += palo([[talon, pie[1]], [punta, pie[1]]], W * 1.12);
    piezas.push({ n: "pie_" + l.toLowerCase(), capa: 1, caja: [pie[0] - ext, pie[1] - W, pie[0] + ext, pie[1] + W] });
  });

  const brazo = (l: "I" | "D") => { const s = l === "I" ? -1 : 1, m = l === "I" ? pose.mI : pose.mD; const yH = Ht * (p.hombro ?? 0.13), [xl, xr] = limT(yH), cx = (xl + xr) / 2, hw = (xr - xl) / 2;
    const prof = s * Math.sin(giro);
    const cg = pose.hombrosFijos ? 1 : Math.cos(giro);
    const hom = aMundo([cx + s * hw * cg * 0.96, yH]);
    const ab = (pose.abreBrazos ?? 0) * rad;
    const cuelga: P = ab ? [hom[0] + s * cg * Math.sin(ab) * Lb * 0.985, hom[1] + Math.cos(ab) * Lb * 0.985] : [hom[0] + s * cg * 0.045 * D + Math.sin(inc * rad) * -0.1 * D, hom[1] + Lb * 0.985];
    const mano = corta(hom, m ? [m.en[0] * D, m.en[1] * D] : cuelga, Lb * (pose.tenso ?? 0.995));
    const codo = ik(hom, mano, Lb, m?.codo ?? (s as 1 | -1));
    const recto = (!!ab && !m) || (pose.tenso === undefined && Math.hypot(mano[0] - hom[0], mano[1] - hom[1]) > Lb * 0.97);
    let curva: P[] = recto ? [hom, [(hom[0] + mano[0]) / 2 + s * (ab ? cg : 1) * 0.03 * D, (hom[1] + mano[1]) / 2], mano] : [hom, codo, mano];
    if (pose.brazosRectos && !recto) curva = [hom, [(hom[0] + mano[0]) / 2 + s * 0.02 * D, (hom[1] + mano[1]) / 2], mano];
    if (m?.rigido) { const w = Math.min(1, m.rigido), d0 = Math.hypot(mano[0] - hom[0], mano[1] - hom[1]) || 1, k = Lb * 0.975 / d0;
      const mr: P = [hom[0] + (mano[0] - hom[0]) * k, hom[1] + (mano[1] - hom[1]) * k], cr: P = [(hom[0] + mr[0]) / 2 - (mr[1] - hom[1]) / (Lb * 0.975) * (m.codo ?? s) * 0.02 * D, (hom[1] + mr[1]) / 2 + (mr[0] - hom[0]) / (Lb * 0.975) * (m.codo ?? s) * 0.02 * D];
      mano[0] += (mr[0] - mano[0]) * w; mano[1] += (mr[1] - mano[1]) * w; const c0 = curva[1]; curva = [hom, [c0[0] + (cr[0] - c0[0]) * w, c0[1] + (cr[1] - c0[1]) * w], mano]; }
    piezas.push({ n: "hombro_" + l.toLowerCase(), capa: 0, c: [hom[0], hom[1]], caja: [hom[0], hom[1], hom[0], hom[1]] });
    const ang = Math.atan2(mano[1] - curva[1][1], mano[0] - curva[1][0]) / rad;
    let h = palo(curva, W);
    if (pose.objeto && (pose.objMano ?? "D") === l) h += pose.objeto(mano, pose.objAng ?? ang);

    let bm = bolita(mano, rM); if (m?.dedo !== undefined) { const a = m.dedo * rad; bm = palo([mano, [mano[0] + Math.cos(a) * (rM + 0.05 * D), mano[1] + Math.sin(a) * (rM + 0.05 * D)], [mano[0] + Math.cos(a) * (rM + 0.1 * D), mano[1] + Math.sin(a) * (rM + 0.1 * D)]], W * 0.9) + bm; }
    if (m?.abre !== undefined) { const a = m.abre * rad, R = rM * 1.28, q = 46 * rad, e = (t: number, r: number) => `${f(mano[0] + Math.cos(t) * r)} ${f(mano[1] + Math.sin(t) * r)}`;
      bm = `<path d="M${e(a + q, R)}A${f(R)} ${f(R)} 0 1 1 ${e(a - q, R)}L${e(a + Math.PI, R * 0.12)}Z" fill="${TINTA}" stroke="${TINTA}" stroke-width="${f(rM * 0.34)}" stroke-linejoin="round"/>`; }
    if (m?.tipo === "venda") bm = `<circle cx="${f(mano[0])}" cy="${f(mano[1])}" r="${f(rM * 1.14)}" fill="#F7F2E6" stroke="${TINTA}" stroke-width="${f(rM * 0.34)}"/>` + g(`<path d="M${f(-rM * 0.95)} ${f(-rM * 0.25)}Q0 ${f(-rM * 0.6)} ${f(rM * 0.95)} ${f(-rM * 0.1)}M${f(-rM * 0.9)} ${f(rM * 0.35)}Q0 ${f(rM * 0.05)} ${f(rM * 0.92)} ${f(rM * 0.5)}" fill="none" stroke="#B5A88C" stroke-width="${f(rM * 0.16)}" stroke-linecap="round"/><path d="M${f(-rM * 0.5)} ${f(-rM * 0.7)}Q${f(-rM * 0.1)} ${f(-rM * 0.85)} ${f(rM * 0.3)} ${f(-rM * 0.75)}" fill="none" stroke="#FFFFFF" stroke-width="${f(rM * 0.2)}" stroke-linecap="round"/>`, `transform="translate(${f(mano[0])} ${f(mano[1])})"`);
    if (m?.tipo === "ascua") bm = `<circle cx="${f(mano[0])}" cy="${f(mano[1])}" r="${f(rM * 2.3)}" fill="#FF8A2A" opacity="0.34" filter="${difumina(rM * 0.7)}"/><circle cx="${f(mano[0])}" cy="${f(mano[1])}" r="${f(rM * 1.1)}" fill="#F56A16" stroke="#8E2408" stroke-width="${f(rM * 0.3)}"/><circle cx="${f(mano[0] - rM * 0.12)}" cy="${f(mano[1] - rM * 0.15)}" r="${f(rM * 0.62)}" fill="#FFC24A"/><circle cx="${f(mano[0] - rM * 0.22)}" cy="${f(mano[1] - rM * 0.28)}" r="${f(rM * 0.28)}" fill="#FFF3C4"/>`;
    if (pose.manos === "solo") h = bm; else if (pose.manos !== "sin") h += bm;
    const del = m?.delante ?? (pose.hombrosFijos ? false : prof > -0.2), sob = !!m?.sobreCabeza;
    piezas.push({ n: "mano_" + l.toLowerCase(), capa: sob ? 6 : del ? 4 : 2, c: [mano[0], mano[1]], ang, caja: [mano[0] - rM, mano[1] - rM, mano[0] + rM, mano[1] + rM] });
    return { h, delante: del, sobre: sob };
  };
  const bI = brazo("I"), bD = brazo("D");

  const tw = tinta(p.torso.forma, luz, 0.055, 1, 0.002), din = suave(p.torso.forma), dout = suave(desplaza(p.torso.forma, tw));
  const solX = pose.sol ?? (Math.cos(luz * rad) < 0 ? -0.7 : 0.7), izq = solX < 0, tOff = 0.56 - 0.52 * Math.min(1, Math.abs(solX)), xa = izq ? tb.x0 : tb.x1, xb = izq ? tb.x1 : tb.x0, sm = p.torso.sombra ?? "#1B1420", br = p.torso.brillo ?? "#FFFFFF";
  const todo = `M${tb.x0 - 40} ${tb.y0 - 40}H${tb.x1 + 40}V${tb.y1 + 40}H${tb.x0 - 40}Z`;

  const dir = izq ? 1 : -1, term: P[] = [], borde: P[] = [], reb: P[] = [], clara: P[] = [];
  for (let i = 0; i <= 12; i++) { const t = i / 12, y = tb.y0 - 4 + (Ht + 8) * t, [xl, xr] = limT(y), cx = (xl + xr) / 2, hw = (xr - xl) / 2, lejos = izq ? xr : xl, cerca = izq ? xl : xr;
    term.push([cx + dir * hw * (tOff + 0.16 * Math.sin(Math.PI * t) - 0.1 * t), y]); borde.push([lejos + dir * 14, y]); reb.push([lejos - dir * hw * 0.16, y]); clara.push([cerca + dir * hw * 0.5 * (0.7 + 0.3 * Math.sin(Math.PI * t)), y]); }
  let velo = `<path d="${poli([...term, ...borde.slice().reverse()])}" fill="${sm}" opacity="${p.torso.velo ?? 0.4}" filter="${difumina((p.torso.borde ?? 0.022) * D)}"/>`;
  velo += `<path d="${poli([...reb, ...borde.slice().reverse()])}" fill="${br}" opacity="0.13" filter="${difumina(0.03 * D)}"/>`;
  velo += `<path d="${poli([...clara, ...clara.map((q) => [q[0] - dir * 200, q[1]] as P).reverse()])}" fill="${br}" opacity="0.1" filter="${difumina(0.03 * D)}"/>`;

  const hbx = caja(p.cabeza.forma), hOff: P = [(pose.cabeza?.dx ?? 0) * D + dir * 0.035 * D, -hbx.y1 + (p.solapa ?? 0.1) * D + (pose.cabeza?.dy ?? 0) * D + 0.1 * D];
  velo += `<path d="${poli(p.cabeza.forma.map((q) => [q[0] * 1.04 + hOff[0], q[1] + hOff[1]] as P))}" fill="${sm}" opacity="0.36" filter="${difumina(0.012 * D)}"/>`;
  velo += relleno(todo, lineal([0, tb.y0 + Ht * 0.8], [0, tb.y1], [[0, sm, 0], [1, sm, 0.3]]));
  const vt: P[] = []; for (let i = 0; i <= 8; i++) { const y = tb.y0 + Ht * (0.2 + 0.42 * (i / 8)), [xl, xr] = limT(y); vt.push([izq ? xl + 0.04 * D : xr - 0.04 * D, y]); }
  velo += pincel(vt, 0.034 * D, br, 0.75);
  const mojaT = pose.mojado ? `<rect x="${-D}" y="${-0.2 * D}" width="${2 * D}" height="${2 * D}" fill="#16263E" opacity="0.26"/>` + [[-0.2, 0.1, 0.34], [-0.06, 0.2, 0.5], [0.1, 0.08, 0.3], [0.2, 0.3, 0.6], [-0.14, 0.5, 0.78], [0.04, 0.62, 0.84]].map(([x, y0, y1]) => `<path d="M${f(x * D)} ${f(y0 * D)}Q${f((x + 0.012) * D)} ${f(((y0 + y1) / 2) * D)} ${f((x - 0.006) * D)} ${f(y1 * D)}" fill="none" stroke="#D5ECFA" stroke-width="3.4" stroke-linecap="round" opacity="0.6"/><circle cx="${f((x - 0.006) * D)}" cy="${f(y1 * D + 5)}" r="3.6" fill="#D5ECFA" opacity="0.75"/>`).join("") : "";
  const torso = g(relleno(dout, TINTA) + relleno(din, p.torso.base) + dentroDe(din, p.torso.pinta(cT, giro) + velo + (pose.mojado ? mojaT : "")) + trazo(din, 1.8, TINTA), `transform="${tT}"`);
  { const b = caja(desplaza(p.torso.forma, tw)), a = aMundo([b.x0, b.y0]), c = aMundo([b.x1, b.y1]); piezas.push({ n: "torso", capa: 3, caja: [Math.min(a[0], c[0]), a[1], Math.max(a[0], c[0]), c[1]] }); }

  const cuello = aMundo([0, 0]), sol = (p.solapa ?? 0.1) * D;
  const cc: P = [cuello[0] + (pose.cabeza?.dx ?? 0) * D + Math.sin(inc * rad) * hb.y1 * 0.4, cuello[1] - hb.y1 + sol + (pose.cabeza?.dy ?? 0) * D];
  const cH = cil(p.cabeza.forma, giroC, 0), cw = tinta(p.cabeza.forma, luz, 0.056);
  const hin = suave(p.cabeza.forma), hout = suave(desplaza(p.cabeza.forma, cw));
  const lx = izq ? 1 : -1;
  const sc = pose.sombraCara;
  const piel = sc === undefined ? pintaPiel(hin, [0, 0], D, lx * 0.5, 1) : relleno(hin, "#D9CEE8") + `<g filter="${difumina(D * 0.03)}"><path d="${hin}" fill="#FCF6F3" transform="translate(${f(sc * D * 0.042)} ${f(-D * 0.045)}) scale(0.92 0.95)"/></g>`;
  const gota = (x: number, y: number, k = 1) => `<path d="M${f(x)} ${f(y - 9 * k)}C${f(x + 6 * k)} ${f(y - 1 * k)} ${f(x + 5 * k)} ${f(y + 6 * k)} ${f(x)} ${f(y + 6 * k)}C${f(x - 5 * k)} ${f(y + 6 * k)} ${f(x - 6 * k)} ${f(y - 1 * k)} ${f(x)} ${f(y - 9 * k)}Z" fill="#BFE3F7" stroke="#4F88AE" stroke-width="1.6"/><circle cx="${f(x - 1.6 * k)}" cy="${f(y + 1.5 * k)}" r="${f(1.5 * k)}" fill="#FFFFFF"/>`;
  const mojaC = pose.mojado ? gota(-0.33 * D, -0.02 * D) + gota(0.3 * D, 0.1 * D, 0.9) + gota(-0.2 * D, 0.26 * D, 0.8) + gota(0.12 * D, -0.24 * D, 0.75) + gota(0.36 * D, -0.1 * D, 0.7) : "";
  const mojaF = pose.mojado ? gota(-0.12 * D, hb.y1 + 0.1 * D, 0.9) + gota(0.2 * D, hb.y1 + 0.2 * D, 0.7) : "";
  const cab = g((p.cabeza.detras ? p.cabeza.detras(cH, giroC, p.cabeza.forma) : "") + relleno(hout, TINTA) + relleno(hin, "#FCF6F3") + dentroDe(hin, piel + (pose.cara?.roja ? `<path d="${hin}" fill="#E4472F" opacity="${f(pose.cara.roja * 0.62)}"/>` : "") + p.cabeza.pinta(cH, pose.cara ?? {}, giroC) + mojaC) + trazo(hin, 1.8, TINTA) + (p.cabeza.encima ? (pose.tocadoDy ? g(p.cabeza.encima(cH, giroC, p.cabeza.forma), `transform="translate(0 ${pose.tocadoDy * D})"`) : p.cabeza.encima(cH, giroC, p.cabeza.forma)) : "") + mojaF,
    `transform="translate(${f(cc[0])} ${f(cc[1])}) rotate(${pose.cabeza?.rot ?? 0})"`);
  piezas.push({ n: "cabeza", capa: 5, caja: [cc[0] + hb.x0 - 0.06 * D, cc[1] + hb.y0 - 0.06 * D, cc[0] + hb.x1 + 0.06 * D, cc[1] + hb.y1 + 0.07 * D] });
  const capas = [bI, bD];
  const svg = pose.manos === "solo" ? bI.h + bD.h : capas.filter((b) => !b.delante && !b.sobre).map((b) => b.h).join("") + piernas + torso + capas.filter((b) => b.delante && !b.sobre).map((b) => b.h).join("") + cab + capas.filter((b) => b.sobre).map((b) => b.h).join("");
  return { svg, piezas };
};

export const sombraGiro = (giroCabeza: number) => Math.max(-1.1, Math.min(0.6, -0.55 + 1.5 * Math.sin(giroCabeza * Math.PI / 180)));
export const altura = (p: Personaje) => { const tb = caja(p.torso.forma), hb = caja(p.cabeza.forma); return p.piernas * D + (tb.y1 - tb.y0) - (p.solapa ?? 0.1) * D + (hb.y1 - hb.y0); };
