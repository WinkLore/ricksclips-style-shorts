// Keyframe channels for acting. A key is [frame, value, held?]: held keys arrive with zero speed (a pose that settles),
// free keys keep the speed of the curve through them (an arc that passes by). ev(keys, frame) gives the value at any frame.
export type K = [number, number, boolean?];
export const ev = (ks: K[], f: number): number => { if (f <= ks[0][0]) return ks[0][1]; const n = ks.length; if (f >= ks[n - 1][0]) return ks[n - 1][1];
  let i = 0; while (f > ks[i + 1][0]) i++; const a = ks[i], b = ks[i + 1], h = b[0] - a[0], t = (f - a[0]) / h;
  const tg = (j: number) => { const k = ks[j]; if (k[2] || j === 0 || j === n - 1) return 0; const p = ks[j - 1], q = ks[j + 1]; const s = (q[1] - p[1]) / (q[0] - p[0]); return (k[1] - p[1]) * (q[1] - k[1]) <= 0 ? 0 : s; };
  const m0 = tg(i) * h, m1 = tg(i + 1) * h, t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * a[1] + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * b[1] + (t3 - t2) * m1; };
