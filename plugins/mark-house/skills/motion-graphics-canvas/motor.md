# Motor de la plantilla y escenas probadas

Todo vive en `scripts/plantilla.html`. Cada pieza es una función pura de `t` (segundos) o del índice de cuadro, así el render es determinista.

## Orden de dibujo de cada cuadro
1. `renderScene` → fondo + escenas, dentro de la cámara (escala y rotación de "punch" en cada corte + pulso de kick).
2. Motion blur (solo cerca de cortes): 10 sub-cuadros repartidos en ±½ cuadro; cada uno se compone sobre un acumulador con `globalAlpha = 1/(k+1)`, que da el promedio exacto. Con menos de 10 se ven escalones.
3. Subtítulos (encima del blur, siempre nítidos).
4. Flash blanco en golpes y negro durante el silencio antes del clímax.
5. Glitch: separación RGB (R +dx, B −dx) + franjas horizontales desplazadas, semilla por cuadro, 0.12–0.22 s en golpes. `getImageData` a 1080×1920 cuesta ~15 ms: úsalo solo en esas ventanas.
6. Grano: textura de ruido 256×256 con desplazamiento aleatorio por cuadro (nunca fijo) en `overlay` al 7% + viñeta radial.
7. HUD (CN · REC · timecode) con `difference`, al final para que no lo afecte nada.

## Piezas reutilizables
| Pieza | Cómo |
|---|---|
| Partículas que forman texto | `sampleText(líneas, tamaño, cy, paso, interlineado)` dibuja en un canvas oculto y lee píxeles con alfa > 128; `resample` lleva cualquier forma al mismo número de puntos (2400). Cadena de destinos con `lerp` y retraso por partícula (0–0.28 s). Ordena por color para cambiar `fillStyle` pocas veces y usa `fillRect` + `lighter`. |
| Esfera de puntos | Esfera de Fibonacci, rotación en Y y X, proyección `s = f/(f+z·R)`. |
| Morph de formas | Mismo número de puntos (240) por forma (círculo, cuadrado, triángulo, estrella por radio en función del ángulo); interpola punto a punto con backOut, una forma por tiempo. |
| 3D de alambre | Toro paramétrico 26×12, proyección manual, color por profundidad; suelo de viewport y gizmo de ejes con la misma `proj()`. |
| Ecualizador real | `DATA.spec[cuadro]`: 16 bandas log de 45 Hz a 14 kHz, en espejo a 32 barras. |
| Orbe que habla | Anillos con radio `R·k + sin(a·n + t)·(10 + 60·voice)`. |
| Borde animado | `createConicGradient(t·2, cx, cy)` relleno detrás de un panel redondeado. |
| Texto que se escribe | Líneas de tokens `[texto, color]`; corta el total de caracteres con un progreso cubicOut y dibuja cursor. |
| Zoom hacia la pantalla antes del drop | Escala 1 → 3.6 con expoIn en el último ~0.75 s + flash al cortar. |
| Subtítulos | Trozos de ≤ 3 palabras cortados en puntuación; palabra activa con píldora de color y backOut; las que faltan, al 55%. |

## Escenas de un video de presentación (34 s, 17 compases a 120 BPM)
| Compás | Escena | Detalle que funcionó |
|---|---|---|
| 0–2 | Gancho | Partículas: dispersas → "¿?" → "IDEAS" → esfera con órbita → explotan en el golpe. |
| 2–4 | Nombre | Barras de la paleta barren en diagonal (0.5 s), letras con máscara y rotación, subrayado de gradiente, chips de rol y ubicación (pin con bounceOut). |
| 4–5 | Diseño | Artboard con asas, barra de herramientas que cambia por tiempo, morph de formas por tiempo, trazo de pluma con anclas, paleta con bounceOut. |
| 5–6 | Código | Editor que se escribe solo y zoom hacia la pantalla para el drop. |
| 6–7 | Drop: dispositivos | Navegador, teléfono y laptop entran uno por tiempo con backOut; mini-UI dentro. |
| 7–9 | IA | Panel con borde cónico, prompt que se escribe, cuadrícula 2×2 con brillo de carga y revelado circular uno por tiempo. |
| 9–10 | Asistente | Orbe reactivo a la voz, burbujas de chat, tarjeta de servidor activo. |
| 10–11 | 3D | Toro de alambre + suelo de viewport + gizmo. |
| 11–12 | Juego | Parallax, héroe que salta en cada tiempo con squash, monedas, HUD y PRESS START parpadeando. |
| 12–13 | Música/stream | Ecualizador real + EN VIVO + piano roll que corre. |
| 13–14 | Academia | Tarjetas que entran escalonadas con barras de progreso. |
| 14–16 | Breakdown | Palabras gigantes al ritmo de la voz, columnas de repos de GitHub en parallax, gráfica de contribuciones llenándose; se aleja y va a negro 0.1 s. |
| 16–17 | Final | Ondas de choque + partículas convergen al nombre + tagline. |
