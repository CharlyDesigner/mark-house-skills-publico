---
name: pixel-art-animado
description: 'Videos y animaciones en pixel art hechos por código - lienzo de baja resolución (270x480) escalado x4 sin suavizado, fondos con dithering Bayer, íconos y sprites definidos como texto, personaje robot con pantalla y expresiones, cuadros de diálogo RPG con texto a máquina sincronizado a la voz, menús de misiones, transición de bloques, scanlines y subtítulos pixel con palabra activa. Trae una plantilla probada que se renderiza con motion-graphics-canvas. Úsala cuando pidan "pixel art", "estilo retro", "estilo videojuego", "8 bits", "16 bits", "tipo RPG", "intro pixel", "mi avatar pixel" o un video vertical con estética de juego indie.'
argument-hint: "[qué contar y con qué personaje]"
---

# Pixel art animado por código

Se apoya en `motion-graphics-canvas`: ahí están `preparar_audio.py` (rejilla de compases, voces, tiempos de palabra, `data.js`), `render.py` y `exportar.py`. Esta skill cambia solo la página que dibuja.

```bash
cp ${CLAUDE_SKILL_DIR}/scripts/plantilla-pixel.html index.html
npm i @fontsource/press-start-2p @fontsource/pixelify-sans
```
Edita `CFG` (textos, nombre del personaje, qué líneas de voz son del personaje y cuáles llevan subtítulos) y `EV` (compás de cada escena). Trae 4 escenas de ejemplo: cuarto de noche con el personaje que enciende y habla, tarjeta de personaje con stats, menú de misiones con palomitas, final con ondas y confeti.

**¿El personaje viene de una foto o ilustración?** Genera el arte base con IA una sola vez, pásalo a pixel real (cuadrícula nativa y paleta limitada) con `${CLAUDE_SKILL_DIR}/scripts/pixelizar.py` y anímalo con `${CLAUDE_SKILL_DIR}/scripts/escena_pixel.py`: ver [kit-desde-ia.md](kit-desde-ia.md) y [prompts-kit.md](prompts-kit.md).

## Reglas del estilo
| Regla | Cómo |
|---|---|
| Dos capas | El arte va en `L` (270×480) con enteros; se escala ×4 con `imageSmoothingEnabled=false`. El texto va en la capa grande `X`, en posiciones múltiplos de 4. |
| Nada de subpíxeles | `px()` redondea todo. El movimiento avanza por píxeles enteros: así se ve "a mano". Sin motion blur. |
| Degradados | `ditherBG(c1,c2,c3)`: 6 bandas con matriz Bayer 4×4, precalculado una vez por combinación. |
| Íconos y sprites | Arreglos de texto (`IC.bell`, una letra = un color de `MAP`, `.` = vacío) dibujados con `bmp(c, filas, x, y, escala)`. Para agregar uno, escribe las filas del mismo largo. |
| Líneas | `line()` es Bresenham con guiones animables (`dash`, `off = -t*20` para que "corran" paquetes). |
| 3D | Proyecta los 8 vértices de una caja y únelos con `line()`: aristas de atrás punteadas y en otro color. |
| Personaje | `drawBot(c,x,y,escala,{eyes,talk,color,cam,t})`: ojos `open/blink/happy/surprised/love/wink/boot/off`; `talk: dat('voice',t)` mueve la boca con la voz real; `idleEyes(t)` parpadea solo. |
| Golpes | `pulse(t)` sale de los graves reales de la música: úsalo para rebotes de 1–3 px. Sacudida (`HITS`) de 2–4 px en cortes fuertes. |
| Cortes | Transición de bloques en diagonal (0.16 s de cada lado del corte, en downbeats). La capa de texto se oculta ±0.1 s del corte. |
| Acabado | Scanlines (una línea oscura por píxel bajo), viñeta, flash blanco en el golpe final y negro 0.1 s antes. |

## Texto
- **Press Start 2P no trae acentos, ¿ ni ¡** (sale "D±AS"). `txt()` cambia sola a Pixelify Sans 700 (×1.45) si el texto tiene algo fuera de ASCII. Usa PS2P para títulos sin acentos (nombres, números, "CAP. 1").
- Voz de un personaje → cuadro de diálogo RPG (`dialog(t, línea, nombre)`), con el texto a máquina al ritmo de sus palabras. No le pongas además subtítulos.
- Voz del narrador → subtítulos pixel en y≈1500, trozos de ≤ 3 palabras, palabra activa con bloque de color y sombra dura de 8 px.
- Encabezados a y≈330 (alta); HUD a y≈140; nada del arte importante debajo de y≈360 en baja (1440 en alta) porque ahí van los subtítulos.

## Ideas de escena que funcionaron (video de 33 s)
Cuarto de noche con ventana y ciudad, donde el personaje enciende la pantalla (línea CRT que se abre) y saluda en diálogo · título con palabras medidas una por una y la palabra clave en grande con sacudida · tarjeta de personaje tipo RPG (nombre, clase, nivel, barras que se llenan por medio tiempo) · servidor con contador que sube con la palabra que lo dice ("24/7") · ranuras punteadas que se llenan con cada dispositivo cuando se nombra, con cables de paquetes · flujo vertical en zigzag con nodos que se encienden por frase · menú "misiones de hoy" con palomitas y notificaciones que bajan · plano azul "próximamente" con cara a color, cámara y carcasa en alambre girando · botón "SÍGUEME" que se hunde en cada tiempo · final con ondas, confeti y el personaje brincando.

## Checklist
- [ ] Ninguna escena vacía más de ~1 s: si lo que se nombra llega tarde, deja ranuras o una pregunta en pantalla desde el corte.
- [ ] Los índices de palabra (`lineW(n)[i]`) contados contra el texto real: un índice fuera de rango truena el cuadro (`Cannot read properties of undefined (reading 's')`).
- [ ] Sprites y diálogo no tapan los subtítulos.
- [ ] Revisa 8–14 cuadros clave con `render.py --frames` antes del render completo (1000 cuadros tardan ~30 s).
