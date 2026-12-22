// Abre la página en modo prueba (sin bucle en vivo) con Chromium sin GPU. Lo usan cuadros.mjs y video.mjs.
import { createRequire } from "node:module";
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const requerir = createRequire(resolve(process.cwd(), "package.json"));
let chromium;
for (const p of ["playwright", "@playwright/test"]) {
  try { ({ chromium } = requerir(p)); if (chromium) break; } catch { /* siguiente */ }
}
if (!chromium) {
  console.error("Falta Playwright en este proyecto: npm i -D playwright && npx playwright install chromium");
  process.exit(1);
}

export async function abrir(html, ancho, alto, escala = 1) {
  if (!existsSync(html)) { console.error(`No existe ${html}`); process.exit(1); }
  const navegador = await chromium.launch({
    args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
  });
  const pagina = await navegador.newPage({ viewport: { width: ancho, height: alto }, deviceScaleFactor: escala });
  const errores = [];
  pagina.on("pageerror", (e) => errores.push(e.message));
  pagina.on("console", (m) => {
    if (m.type() === "error" || /THREE\.WebGLProgram/.test(m.text())) errores.push(m.text().slice(0, 1200));
  });
  // Sin salida a internet: usa la copia local si existe (npm i three@0.160.0)
  const local = resolve(process.cwd(), "node_modules/three/build/three.min.js");
  if (existsSync(local)) {
    await pagina.route("**/three.min.js", (r) => r.fulfill({ body: readFileSync(local), contentType: "text/javascript" }));
  }
  await pagina.addInitScript(() => { window.PRUEBA = true; });
  await pagina.goto(pathToFileURL(resolve(html)).href);
  try {
    await pagina.waitForFunction(() => window.P3D, null, { timeout: 60000 });
  } catch {
    console.error("La página no expuso window.P3D.\n" + errores.join("\n"));
    await navegador.close();
    process.exit(1);
  }
  return { navegador, pagina, errores };
}
