// Formas para personas y ropa. NO es un módulo: pega lo que uses al final de la sección 3 de plantilla.html
// (usa cl, mix, ss, smax, malla, T y scene de la plantilla).

// Medidas → superficie. filas = [[y, a, b, c…], …] de menor a mayor y; devuelve y => [y, a, b, c…] interpolado sin escalones.
const tabla = (F) => { let uy = NaN, v = null; const n = F.length; return (y) => { if (y === uy) return v; uy = y;
  const yy = cl(y, F[0][0], F[n - 1][0]); let i = 0; while (i < n - 2 && F[i + 1][0] < yy) i++;
  const A = F[Math.max(0, i - 1)], P = F[i], C = F[i + 1], E = F[Math.min(n - 1, i + 2)], h = C[0] - P[0], u = (yy - P[0]) / h, u2 = u * u, u3 = u2 * u;
  v = P.map((_, k) => { const m1 = (C[k] - A[k]) / Math.max(1e-6, C[0] - A[0]) * h, m2 = (E[k] - P[k]) / Math.max(1e-6, E[0] - P[0]) * h;
    return (2 * u3 - 3 * u2 + 1) * P[k] + (u3 - 2 * u2 + u) * m1 + (-2 * u3 + 3 * u2) * C[k] + (u3 - u2) * m2; }); return v; }; };

// Volumen por rebanadas: filas [y, radio x, centro z, radio z]. p = 2 elipse, 2.2–2.6 más cuadrado (caras, torsos).
const rebanadas = (F, p = 2.15) => { const Q = tabla(F), y0 = F[0][0], y1 = F[F.length - 1][0]; return (x, y, z) => { const t = Q(y), a = Math.abs(x / t[1]), b = Math.abs((z - t[2]) / t[3]);
  return Math.max((Math.pow(Math.pow(a, p) + Math.pow(b, p), 1 / p) - 1) * Math.min(t[1], t[3]) * .85, y - y1, y0 - y); }; };

// Mechón, bigote, cola…: distancia a una curva suave de grosor variable. P = [[x, y, z, radio], …]
// Busca el punto más cercano de la curva CONTINUA; con puntos sueltos o tramos rectos salen anillos.
const mechon = (P) => { const N = P.length - 1, n = N * 4, o = [0, 0, 0, 0];
  const en = (u, o) => { const f = cl(u) * N, k = Math.min(N - 1, f | 0), t = f - k, t2 = t * t, t3 = t2 * t, A = P[Math.max(0, k - 1)], B = P[k], C = P[k + 1], E = P[Math.min(N, k + 2)];
    for (let j = 0; j < 3; j++) o[j] = (2 * t3 - 3 * t2 + 1) * B[j] + (t3 - 2 * t2 + t) * (C[j] - A[j]) * .5 + (3 * t2 - 2 * t3) * C[j] + (t3 - t2) * (E[j] - B[j]) * .5;
    o[3] = mix(B[3], C[3], t); return o; }; // el radio va lineal: con curva se pasa de cero y salen bolitas en la punta
  const q = []; for (let i = 0; i <= n; i++) q.push(en(i / n, [0, 0, 0, 0]));
  const lo = [9, 9, 9], hi = [-9, -9, -9]; q.forEach((p) => { for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[k] - p[3]); hi[k] = Math.max(hi[k], p[k] + p[3]); } });
  return (x, y, z) => { const c = Math.hypot(Math.max(lo[0] - x, x - hi[0], 0), Math.max(lo[1] - y, y - hi[1], 0), Math.max(lo[2] - z, z - hi[2], 0)); if (c > .07) return c; // lejos: caja, baratísimo
    const d = (u) => { en(u, o); return Math.hypot(x - o[0], y - o[1], z - o[2]) - o[3]; };
    let m = 9, bi = 0; for (let i = 0; i <= n; i++) { const e = q[i], v = Math.hypot(x - e[0], y - e[1], z - e[2]) - e[3]; if (v < m) { m = v; bi = i; } }
    let u = bi / n, h = 1 / n; for (let k = 0; k < 5; k++) { const a = d(u - h), e = d(u + h), b = d(u), w = a - 2 * b + e; if (w > 1e-9) u = cl(u + cl(.5 * (a - e) / w, -1, 1) * h); h *= .45; }
    return Math.min(m, d(u)); }; };

// Contorno plano (ceja, logo, parche) como distancia 2D con signo. pts = [[x, y], …] cerrado.
const contorno = (pts) => (x, y) => { let d = 1e9, s = 1; const n = pts.length; for (let i = 0, j = n - 1; i < n; j = i++) {
  const ex = pts[j][0] - pts[i][0], ey = pts[j][1] - pts[i][1], wx = x - pts[i][0], wy = y - pts[i][1], t = cl((wx * ex + wy * ey) / (ex * ex + ey * ey)), bx = wx - ex * t, by = wy - ey * t;
  d = Math.min(d, bx * bx + by * by); const a = y >= pts[i][1], b = y < pts[j][1], c = ex * wy > ey * wx; if ((a && b && c) || (!a && !b && !c)) s = -s; } return s * Math.sqrt(d); };

// Pantalón de UNA malla que dobla con la cadera sin despegarse de los pies: arriba sigue al torso, abajo a cada pie.
// Llámala cuando ya existan torso, root y pies. yA = altura que manda el torso, yB = altura que manda el pie.
function ponerPantalon(geo, material, yA, yB) {
  const p = geo.attributes.position, si = [], sw = [];
  for (let i = 0; i < p.count; i++) { const w = ss(yA, yB, p.getY(i)); si.push(0, p.getX(i) < 0 ? 1 : 2, 0, 0); sw.push(1 - w, w, 0, 0); }
  geo.setAttribute('skinIndex', new T.Uint16BufferAttribute(si, 4)); geo.setAttribute('skinWeight', new T.Float32BufferAttribute(sw, 4));
  const cadera = new T.Bone(); torso.add(cadera);
  const abajo = pies.map((f) => { const h = new T.Bone(); h.position.copy(f.g.position); root.add(h); return h; });
  const m = new T.SkinnedMesh(geo, material); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; root.add(m);
  scene.updateMatrixWorld(true); m.bind(new T.Skeleton([cadera, ...abajo])); return { m, abajo }; // si los pies se mueven, copia su posición a `abajo` en pose()
}

// Cola, aleta, listón o cuerda que se recalcula en cada cuadro. N tramos a lo largo, M alrededor.
// seccion(s, v) => [lado, arriba, normalLado, normalArriba], con s = 0..1 a lo largo y v = 0..1 alrededor.
// Úsala: const c = cadena(48, 20, seccion); malla con c.g y frustumCulled = false; en pose(): c.pon((s, o) => mueve(s, curva.getPoint(s, o)), new T.Vector3(1, 0, 0))
function cadena(N, M, seccion) {
  const g = new T.BufferGeometry(), n = (N + 1) * (M + 1), P = new Float32Array(n * 3), Q = new Float32Array(n * 3), A = new Float32Array(n), I = [];
  for (let i = 0; i <= N; i++) for (let j = 0; j <= M; j++) A[i * (M + 1) + j] = i / N;
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; I.push(a, a + 1, b, b, a + 1, b + 1); }
  g.setIndex(I); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(Q, 3));
  g.setAttribute('aU', new T.BufferAttribute(A, 1)); // para pintar a lo largo: mat(…, {vhead:'attribute float aU;varying float vU;', vert:'vU=aU;', head:'varying float vU;'})
  const p = new T.Vector3(), q = new T.Vector3(), t = new T.Vector3(), l = new T.Vector3(), u = new T.Vector3();
  return { g, pon(curva, lado) {
    for (let i = 0; i <= N; i++) { const s = i / N; curva(s, p); curva(Math.min(1, s + .01), q); curva(Math.max(0, s - .01), t);
      t.subVectors(q, t).normalize(); l.copy(lado).addScaledVector(t, -lado.dot(t)).normalize(); u.crossVectors(t, l);
      for (let j = 0; j <= M; j++) { const c = seccion(s, j / M), k = (i * (M + 1) + j) * 3;
        P[k] = p.x + l.x * c[0] + u.x * c[1]; P[k + 1] = p.y + l.y * c[0] + u.y * c[1]; P[k + 2] = p.z + l.z * c[0] + u.z * c[1];
        Q[k] = l.x * c[2] + u.x * c[3]; Q[k + 1] = l.y * c[2] + u.y * c[3]; Q[k + 2] = l.z * c[2] + u.z * c[3]; } }
    g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true; } }; }
const curva = (P) => new T.CatmullRomCurve3(P.map((p) => new T.Vector3(...p)), false, 'centripetal');

// Correa que rodea un cuerpo y se le pega. f = SDF del cuerpo; linea(x, z) => altura y del plano (p. ej. 1.1 - .7 * x). Devuelve geometría: usa material con side: 2.
function correa(f, linea, ancho = .03, grosor = .012, N = 140) {
  const M = 10, P = [], e = .004, pos = [], id = [];
  for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); let lo = .03, hi = 2;
    for (let k = 0; k < 28; k++) { const m = (lo + hi) / 2, x = c * m, z = s * m; if (f(x, linea(x, z), z) < .004) lo = m; else hi = m; }
    P.push(new T.Vector3(c * lo, linea(c * lo, s * lo), s * lo)); }
  for (let k = 0; k < 3; k++) { const Q = P.map((p, i) => p.clone().multiplyScalar(2).add(P[(i + 1) % N]).add(P[(i + N - 1) % N]).multiplyScalar(.25)); Q.forEach((p, i) => P[i].copy(p)); }
  P.forEach((p, i) => { const t = P[(i + 1) % N].clone().sub(P[(i + N - 1) % N]).normalize(), f0 = f(p.x, p.y, p.z);
    const n = new T.Vector3(f(p.x + e, p.y, p.z) - f0, f(p.x, p.y + e, p.z) - f0, f(p.x, p.y, p.z + e) - f0); n.addScaledVector(t, -n.dot(t)).normalize();
    const w = new T.Vector3().crossVectors(t, n), r = (v) => Math.sign(v) * Math.abs(v) ** .45; // sección de rectángulo redondeado
    for (let j = 0; j < M; j++) { const u = j / M * Math.PI * 2; const g = p.clone().addScaledVector(w, r(Math.cos(u)) * ancho).addScaledVector(n, r(Math.sin(u)) * grosor + grosor * .65); pos.push(g.x, g.y, g.z); } });
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * M + j, b = i * M + (j + 1) % M, c = ((i + 1) % N) * M + j, d = ((i + 1) % N) * M + (j + 1) % M; id.push(a, b, c, b, d, c); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(id); g.computeVertexNormals(); return g;
}
