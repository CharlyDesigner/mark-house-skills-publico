#!/usr/bin/env node
// Graba la página cuadro por cuadro a MP4 (determinista: no depende de la velocidad de la máquina).
//
//   node video.mjs <pagina.html> <salida.mp4> [--seg 8] [--fps 30] [--tam 1080x1920] [--voz voz.json --quien Nombre] [--audio voz.wav] [--subs voz.ass]
//
// --voz mueve la boca con lo que sacó voz.py; --quien elige la voz si hay varias (por omisión, la primera).
// Sin GPU cuesta 1–2.5 s por cuadro en 1080x1920: lánzalo en segundo plano. Requiere Playwright y ffmpeg.
import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";
import { abrir } from "./comun.mjs";

const [html, salida, ...resto] = process.argv.slice(2);
if (!html || !salida) { console.error("Uso: node video.mjs <pagina.html> <salida.mp4> [--seg 8] [--fps 30] [--tam 1080x1920] [--voz voz.json --quien Nombre] [--audio voz.wav] [--subs voz.ass]"); process.exit(1); }
const op = {};
for (let i = 0; i < resto.length; i += 2) op[resto[i].replace(/^--/, "")] = resto[i + 1];
const fps = Number(op.fps ?? 30), total = Math.round(Number(op.seg ?? 8) * fps);
const [ancho, alto] = (op.tam ?? "1080x1920").split("x").map(Number);
const escala = Math.max(ancho, alto) > 1280 ? 1.5 : 1; // el encuadre y el bloom se ven como en un teléfono, no como en un monitor
const { navegador, pagina, errores } = await abrir(html, Math.round(ancho / escala), Math.round(alto / escala), escala);
if (op.voz) {
  const v = JSON.parse(readFileSync(op.voz, "utf8")), quien = op.quien ?? Object.keys(v)[0];
  if (!v[quien]) { console.error(`No hay voz de "${quien}". Hay: ${Object.keys(v).join(", ")}`); await navegador.close(); process.exit(1); }
  await pagina.evaluate((e) => P3D.voz(e), v[quien]);
}
const sub = op.subs ? `,ass=filename='${op.subs.replace(/\\/g, "/").replace(/:/g, "\\:")}'` : "";
const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "-",
  ...(op.audio ? ["-i", op.audio, "-c:a", "aac", "-b:a", "192k"] : []),
  // hqdn3d quita el grano fino: sin él, el mismo video pesa varias veces más
  "-vf", "hqdn3d=1.5:1.5:3:3" + sub, "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", String(total / fps), salida],
  { stdio: ["pipe", "inherit", "inherit"] });
const fin = new Promise((ok) => ff.on("close", ok));
const t0 = Date.now();
for (let i = 0; i < total; i++) {
  const d = await pagina.evaluate(([dt, t]) => {
    P3D.avanzar(dt); P3D.girar(4 * Math.sin(t * 0.7)); P3D.dibujar();
    return document.querySelector("canvas").toDataURL("image/jpeg", 0.96);
  }, [1 / fps, i / fps]);
  if (!ff.stdin.write(Buffer.from(d.split(",")[1], "base64"))) await new Promise((ok) => ff.stdin.once("drain", ok));
  if (i % 30 === 29) console.log(`${i + 1}/${total} · ${((Date.now() - t0) / (i + 1) / 1000).toFixed(2)} s por cuadro`);
}
ff.stdin.end();
const codigo = await fin;
await navegador.close();
console.log(errores.length ? `ERRORES:\n${errores.join("\n")}` : `listo: ${salida}`);
process.exit(errores.length || codigo ? 2 : 0);
