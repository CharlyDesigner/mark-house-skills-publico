#!/usr/bin/env node
// Encuentra los ángulos del brazo de la plantilla para que un punto de la mano llegue a donde quieres.
//
//   node ik.mjs '[[0.95,1.95,0.45]]'                     un punto (x,y,z en unidades del modelo, brazo derecho de la pantalla)
//   node ik.mjs '[[x,y,z],[x,y,z],...]'                   una trayectoria: cada pose parte de la anterior, sin saltos
//   opcional 2º argumento: {"hombro":[0.70,1.22,0.04],"punta":[0.55,0,0],"cuerpo":[0,0,0.92,0.78]} (JSON: 0.55, no .55)
//     palma = hacia dónde mira la palma, p. ej. [-1,0,0] para apoyarla en algo que está a la izquierda
//     punta = punto en el espacio de la muñeca (punta del dedo, pincel…) · cuerpo = [x, z, radioX+holgura, radioZ+holgura] que no se atraviesa
//
// Imprime {ra,fw,tw,el,wr} en grados por punto y el error. Para el brazo izquierdo usa x en espejo: mismos ángulos.
const metas = JSON.parse(process.argv[2] ?? "null");
if (!Array.isArray(metas)) { console.error("Uso: node ik.mjs '[[x,y,z],...]' ['{\"punta\":[0.55,0,0]}']"); process.exit(1); }
const op = { hombro: [0.70, 1.22, 0.04], punta: [0.55, 0, 0], cuerpo: [0, 0, 0.92, 0.78], ...JSON.parse(process.argv[3] ?? "{}") };
const J = [0, 0.10, 0.19, 0.28, 0.45], D = Math.PI / 180;       // igual que JX en plantilla.html
const NOMBRES = ["ra", "fw", "tw", "el", "wr"], LIM = [[-75, 75], [-15, 85], [-60, 135], [0, 125], [-50, 50]];
let semilla = 5; const azar = () => (semilla = (semilla * 16807) % 2147483647) / 2147483647;

function cadena([ra, fw, tw, el, wr]) {                          // puntos: codo, muñeca, palma, punta
  const giro = (x, y, z) => {                                    // orden ZYX de three.js: Rz(ra)·Ry(-fw)·Rx(tw)
    let c = Math.cos(tw * D), s = Math.sin(tw * D); [y, z] = [y * c - z * s, y * s + z * c];
    c = Math.cos(-fw * D); s = Math.sin(-fw * D); [x, z] = [x * c + z * s, -x * s + z * c];
    c = Math.cos(ra * D); s = Math.sin(ra * D); [x, y] = [x * c - y * s, x * s + y * c];
    return [x + op.hombro[0], y + op.hombro[1], z + op.hombro[2]];
  };
  let x = 0, y = 0, a = 0; const p = [[0, 0]];
  for (let i = 1; i < 5; i++) { x += Math.cos(a) * (J[i] - J[i - 1]); y += Math.sin(a) * (J[i] - J[i - 1]); a += (i < 4 ? el / 3 : wr) * D; p.push([x, y]); }
  const [m, n] = p[4], loc = ([u, v, w]) => giro(m + Math.cos(a) * u - Math.sin(a) * v, n + Math.sin(a) * u + Math.cos(a) * v, w);
  return { codo: giro(...p[2], 0), muneca: giro(m, n, 0), palma: loc([0.18, 0, 0]), punta: loc(op.punta), frente: loc([0, 0, 1]) }; // la palma mira a +z de la mano
}
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const mira = (c) => { const n = Math.hypot(...op.palma); return [0, 1, 2].reduce((s, i) => s + (c.frente[i] - c.muneca[i]) * op.palma[i] / n, 0); }; // 1 = de frente, 0 = de canto
function costo(p, meta, previa) {
  const c = cadena(p); let k = dist(c.punta, meta) * 34;
  for (const q of [c.muneca, c.palma]) k += Math.max(0, 1.05 - Math.hypot((q[0] - op.cuerpo[0]) / op.cuerpo[2], (q[2] - op.cuerpo[1]) / op.cuerpo[3])) * 8;
  p.forEach((v, i) => { k += Math.max(0, LIM[i][0] - v, v - LIM[i][1]) * 0.05; });
  if (op.palma) k += (1 - mira(c)) * 6;
  if (previa) p.forEach((v, i) => { k += ((v - previa[i]) / 22) ** 2 * 0.1; });
  return k;
}
function resolver(meta, previa, intentos) {
  let mejor, mc = Infinity;
  for (let r = 0; r < intentos; r++) {
    let p = previa ? previa.slice() : LIM.map(([a, b]) => a + azar() * (b - a)), c = costo(p, meta, previa);
    for (let i = 0; i < 4000; i++) {
      const s = (previa ? 14 : 40) * 0.003 ** (i / 4000), q = p.map((v) => v + (azar() - 0.5) * s), d = costo(q, meta, previa);
      if (d < c) { p = q; c = d; }
    }
    if (c < mc) { mc = c; mejor = p; }
  }
  return mejor;
}
let previa = null, peor = 0;
for (const meta of metas) {
  previa = resolver(meta, previa, previa ? 6 : 60);
  const c = cadena(previa), e = dist(c.punta, meta); peor = Math.max(peor, e);
  console.log(JSON.stringify(Object.fromEntries(NOMBRES.map((n, i) => [n, +previa[i].toFixed(1)]))), ` error ${e.toFixed(3)}${op.palma ? ` palma ${mira(c).toFixed(2)}` : ""}`);
}
if (peor > 0.03) console.log(`OJO: error máximo ${peor.toFixed(3)}. El punto queda fuera de alcance o detrás del cuerpo: acércalo o cambia "punta".`);
