// make.mjs - draws a sheet of puppets to PNG cards.
//   node make.mjs <sheet.ts> --out <folder> [--only <regex>] [--no-png] [--jobs N] [--keep] [-- arguments for the sheet]
// 1. esbuild bundles the sheet (TypeScript) into one file.  2. node runs it inside <folder>: the sheet writes <name>.html / .svg / .json
// and prints "name width height" per drawing.  3. a headless Chrome turns every page into <name>.png with a transparent background.
// Browser: STUDIO_CHROME (path) > the headless shell Remotion already downloaded > one downloaded here (Chrome for Testing) > Chrome / Edge installed.
import fs from "fs"; import os from "os"; import path from "path"; import { fileURLToPath, pathToFileURL } from "url"; import { spawn, spawnSync } from "child_process"; import { createRequire } from "module";
const HERE = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(import.meta.url), A = process.argv.slice(2);
const cut = A.indexOf("--"), mine = cut < 0 ? A : A.slice(0, cut), rest = cut < 0 ? [] : A.slice(cut + 1);
const opt = (k, d) => { const i = mine.indexOf("--" + k); return i < 0 ? d : mine[i + 1]; }, flag = (k) => mine.includes("--" + k);
const sheet = path.resolve(mine[0] && !mine[0].startsWith("--") ? (fs.existsSync(mine[0]) ? mine[0] : path.join(HERE, mine[0])) : "");
if (!mine[0] || !fs.existsSync(sheet)) { console.error("usage: node make.mjs <sheet.ts> --out <folder> [--only <regex>] [--no-png] [--jobs N] [--keep] [-- sheet arguments]"); process.exit(2); }
const OUT = path.resolve(opt("out", "cards")), only = opt("only", null) ? new RegExp(opt("only")) : null, jobs = Math.max(1, +opt("jobs", Math.min(4, Math.max(1, Math.floor(os.cpus().length / 2)))));
fs.mkdirSync(OUT, { recursive: true });

function findEsbuild() {
  for (const base of [HERE, path.join(HERE, "..", "..", "starter")]) { try { return createRequire(path.join(base, "x.js"))("esbuild"); } catch { /* next */ } }
  console.error("esbuild is missing: run  npm install  inside " + HERE); process.exit(3);
}
function walk(dir, name, depth = 5) { if (depth < 0 || !fs.existsSync(dir)) return null;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) { const p = path.join(dir, e.name);
    if (e.isFile() && (e.name === name || e.name === name + ".exe")) return p;
    if (e.isDirectory()) { const r = walk(p, name, depth - 1); if (r) return r; } }
  return null; }
async function findChrome() {
  if (process.env.STUDIO_CHROME && fs.existsSync(process.env.STUDIO_CHROME)) return process.env.STUDIO_CHROME;
  const cache = path.join(HERE, ".browser");
  for (const d of [cache, path.join(HERE, "node_modules", ".remotion"), path.join(HERE, "..", "..", "starter", "node_modules", ".remotion")]) { const r = walk(d, "chrome-headless-shell"); if (r) return r; }
  try { const plat = process.platform === "win32" ? "win64" : process.platform === "darwin" ? (process.arch === "arm64" ? "mac-arm64" : "mac-x64") : "linux64";
    const j = await (await fetch("https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json")).json();
    const url = j.channels.Stable.downloads["chrome-headless-shell"].find((d) => d.platform === plat).url, zip = path.join(cache, "shell.zip");
    console.log("downloading a headless Chrome (once, about 100 MB)..."); fs.mkdirSync(cache, { recursive: true }); fs.writeFileSync(zip, Buffer.from(await (await fetch(url)).arrayBuffer()));
    let un = process.platform === "win32" ? spawnSync(path.join(process.env.SystemRoot || "C:/Windows", "System32", "tar.exe"), ["-xf", zip, "-C", cache]) : spawnSync("unzip", ["-q", "-o", zip, "-d", cache]);
    if (un.status !== 0 && process.platform === "win32") un = spawnSync("powershell", ["-NoProfile", "-Command", `Expand-Archive -Force -LiteralPath '${zip}' -DestinationPath '${cache}'`]);
    fs.rmSync(zip, { force: true }); const r = walk(cache, "chrome-headless-shell"); if (un.status === 0 && r) { if (process.platform !== "win32") fs.chmodSync(r, 0o755); return r; } throw new Error("could not unpack it");
  } catch (e) { console.log("could not download a headless Chrome (" + String(e.message || e).slice(0, 120) + "); looking for an installed browser"); }
  const sys = process.platform === "win32" ? ["Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"].flatMap((p) => [process.env["PROGRAMFILES"], process.env["PROGRAMFILES(X86)"], process.env["LOCALAPPDATA"]].filter(Boolean).map((b) => path.join(b, p)))
    : process.platform === "darwin" ? ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    : ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/snap/bin/chromium"];
  for (const p of sys) if (fs.existsSync(p)) return p;
  console.error("No Chrome found. Install Google Chrome, or set STUDIO_CHROME to a Chrome / chrome-headless-shell executable."); process.exit(3);
}
const esbuild = findEsbuild(), bundle = path.join(OUT, "_" + path.basename(sheet, ".ts") + ".cjs");
await esbuild.build({ entryPoints: [sheet], bundle: true, platform: "node", format: "cjs", outfile: bundle, logLevel: "warning" });
const run = spawnSync(process.execPath, [bundle, ...rest], { cwd: OUT, encoding: "utf8", maxBuffer: 1 << 28, env: process.env });
if (run.status !== 0) { console.error(run.stderr || run.stdout); process.exit(run.status || 1); }
const list = run.stdout.split(/\r?\n/).map((l) => l.trim().split(/\s+/)).filter((p) => p.length === 3 && +p[1] > 0).map(([n, w, h]) => ({ n, w: +w, h: +h }));
const todo = flag("no-png") ? [] : list.filter((e) => !only || only.test(e.n));
if (todo.length) { const chrome = await findChrome(), t0 = Date.now(); let k = 0, bad = 0;
  const shoot = (e) => new Promise((ok) => { const png = path.join(OUT, e.n + ".png"); fs.rmSync(png, { force: true });
    const p = spawn(chrome, ["--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--default-background-color=00000000", "--no-first-run", `--window-size=${e.w},${e.h}`, `--screenshot=${png}`, pathToFileURL(path.join(OUT, e.n + ".html")).href], { stdio: "ignore" });
    p.on("error", () => ok(false)); p.on("exit", () => ok(fs.existsSync(png))); });
  const worker = async () => { while (k < todo.length) { const e = todo[k++]; let good = await shoot(e); if (!good) good = await shoot(e); if (!good) { bad++; console.error("FAILED " + e.n); } } };
  await Promise.all(Array.from({ length: Math.min(jobs, todo.length) }, worker));
  console.log(`${todo.length - bad} cards -> ${OUT} (${((Date.now() - t0) / 1000).toFixed(0)} s, ${jobs} at a time)`); if (bad) process.exit(4); }
else console.log(`${list.length} drawings described, no PNG asked -> ${OUT}`);
if (!flag("keep")) { for (const e of list) for (const x of [".html", ".svg"]) fs.rmSync(path.join(OUT, e.n + x), { force: true }); fs.rmSync(bundle, { force: true }); }
