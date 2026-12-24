// out.ts - sale(name, w, h, body) writes <name>.html (transparent page) and <name>.svg in the current folder and prints "name w h";
// make.mjs reads that list and turns every page into a PNG with a headless browser.
import * as fs from "fs";
import { svg, limpia } from "./engine";

export const sale = (nombre: string, w: number, h: number, cuerpo: string, fondo?: string) => {
  const s = svg(w, h, cuerpo, fondo); limpia();
  fs.writeFileSync(nombre + ".html", `<!doctype html><html><body style="margin:0;background:transparent;overflow:hidden">${s}</body></html>`);
  fs.writeFileSync(nombre + ".svg", s);
  console.log(`${nombre} ${w} ${h}`);
};
