#!/usr/bin/env node
// Renderiza solo los cuadros que quieres ver, sin esperar tiempo real.
//
//   node cuadros.mjs <pagina.html> <carpeta> --tiempos 0.8,1.5,2.6,4 [--giro 0] [--tam 540x960]
//   node cuadros.mjs <pagina.html> <carpeta> --ficha 0,45,90,180 [--tam 900x640]
//
// --tiempos: segundos desde el arranque. --ficha: T-pose sobre fondo verde liso, casi ortográfica, en esos giros
// (para comparar.py). Requiere Playwright en el proyecto; con three@0.160.0 instalado no usa internet.
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { abrir } from "./comun.mjs";

const [html, carpeta, ...resto] = process.argv.slice(2);
const op = {};
for (let i = 0; i < resto.length; i += 2) op[resto[i].replace(/^--/, "")] = resto[i + 1];
if (!html || !carpeta || (!op.tiempos && !op.ficha)) {
  console.error("Uso: node cuadros.mjs <pagina.html> <carpeta> --tiempos 0.8,1.5 | --ficha 0,45,90,180 [--giro 0] [--tam 540x960]");
  process.exit(1);
}
const [ancho, alto] = (op.tam ?? (op.ficha ? "900x640" : "540x960")).split("x").map(Number);
mkdirSync(carpeta, { recursive: true });
const { navegador, pagina, errores } = await abrir(html, ancho, alto);
const foto = async (nombre) => {
  const d = await pagina.evaluate(() => { P3D.dibujar(); return document.querySelector("canvas").toDataURL("image/png"); });
  const ruta = join(carpeta, nombre);
  writeFileSync(ruta, Buffer.from(d.split(",")[1], "base64"));
  console.log(ruta);
};
if (op.ficha) {
  await pagina.evaluate(() => P3D.ficha(true));
  for (const g of op.ficha.split(",").map(Number)) {
    await pagina.evaluate((g) => P3D.girar(g, 0), g);
    await foto(`ficha-${g}.png`);
  }
} else {
  let ya = 0;
  await pagina.evaluate((g) => P3D.girar(g), Number(op.giro ?? 0));
  for (const s of op.tiempos.split(",").map(Number)) {
    await pagina.evaluate((d) => P3D.avanzar(d), Math.max(0, s - ya));
    ya = s;
    await foto(`t-${s.toFixed(2)}.png`);
  }
}
await navegador.close();
console.log(errores.length ? `ERRORES:\n${errores.join("\n")}` : "sin errores");
process.exit(errores.length ? 2 : 0);
