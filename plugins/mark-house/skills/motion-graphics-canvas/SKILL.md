---
name: motion-graphics-canvas
description: 'Videos verticales de motion graphics hechos 100% con código - Canvas 2D en Chrome headless, render determinista por cuadro, ffmpeg - sincronizados por compases con una pista de música real (Suno u otra) o sintetizada, voz en off TTS por frase, subtítulos con palabra activa, partículas que forman texto, motion blur, glitch, grano y exportes por destino (Shorts/Reels/Facebook y estados de WhatsApp). Incluye scripts probados (analizar la música, extenderla por compases, tiempos de cada palabra sin transcribir, ducking, SFX sintetizados, render en paralelo y exportes en dos pasadas) y una plantilla del motor. Úsala cuando pidan "video de presentación", "video para mis estados", "intro animada con voz y música", "motion graphic con código", "video tipo Opus", "anima esto sin Remotion" o un video donde imagen, voz y música deban ir pegadas al beat. Para proyectos con React usa motion-graphics-remotion; para producto 3D, kit-video-producto.'
argument-hint: "[qué presentar, duración, destinos]"
---

# Motion graphics con Canvas (sincronizado por compases)

Todo se dibuja con Canvas 2D en una página HTML; `render.py` pide cada cuadro por índice a Chrome headless, `exportar.py` arma los MP4. Sin React, sin dependencias de build: una página, un `data.js` y tres scripts.

```
proyecto.json ─▶ preparar_audio.py armar ─▶ mezcla.wav + data.js
                                              │
index.html (copia de plantilla.html) ◀────────┘
      └─▶ render.py ─▶ frames/*.jpg ─▶ exportar.py ─▶ *_9x16.mp4 + *_WhatsApp.mp4
```

Dependencias: `pip install librosa soundfile scipy numpy playwright`, Chrome o `python -m playwright install chromium`, ffmpeg, y para fuentes `npm i @fontsource/poppins @fontsource/freeman @fontsource/jetbrains-mono` en la carpeta del proyecto.

## 1. Guion primero, en frases cortas
- Una frase = un archivo de voz (así cada una se coloca en su compás). ~14 caracteres por segundo de voz.
- 30–40 s para que sirva en Shorts, Reels y estados de WhatsApp (estados: máx. 60 s).
- Estructura que funcionó: **gancho** (pregunta, 3–4 s) → **quién** (nombre + rol + lugar) → 4–5 bloques de **qué hago** (uno por escena) → **cierre** con el nombre cayendo en el golpe final.
- Escribe el texto con la puntuación donde quieres pausas: los subtítulos se anclan a esa puntuación.
- Redes personales: sin llamados a comprar; el cierre es nombre + 3 palabras + sitio pequeño.

## 2. Voz y música
Genera voz (una frase por archivo) y música con la herramienta disponible (con Studio Mark IA, ver `studio-mark-ia`). Pide a la música un BPM exacto (120 es buen default), intro corta, drop y final con golpe. Después:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/preparar_audio.py analizar musica.mp3
```
Lee tempo, beat y la energía de graves por tiempo: el **downbeat** es el tiempo donde los graves suben de golpe (entrada del kick o primer golpe). La energía cada 0.25 s muestra el **golpe final** (acorde largo al final). No confíes en la duración ni en el BPM pedidos: Suno ha entregado pistas de ~30 s y de ~90 s, a 120, 123, 126 y 161 BPM pidiendo 120. Si el tracker da saltos de fase en pistas largas, verifica la rejilla con los ataques del bombo (graves < 120 Hz) al inicio y al final.

## 3. proyecto.json
```json
{
  "fps": 30, "musica": "audio/musica.mp3",
  "beat": 0.49925, "downbeat": 4.04, "compas_del_downbeat": 2, "compases_total": 17,
  "extender": [{"desde": 20.03, "hasta": 24.02}],
  "quitar": [],
  "voces": [
    {"archivo": "audio/v1.wav", "inicio": 0.35, "texto": "¿Qué hago? Convierto ideas… en cosas reales."},
    {"archivo": "audio/v7.wav", "golpe_compas": 16, "golpe_seg": 3.717, "texto": "Diseño, código e IA. Soy Carlos."}
  ],
  "sfx": {"impactos": [{"compas": 2, "g": 0.55}, {"compas": 16, "g": 0.75, "dur": 2.2}],
          "whooshes": [4, 5, 7], "blips": [{"compas": 6, "tiempo": 0, "f": 1500, "g": 0.12}]},
  "silencio_antes_de_compas": 16, "duck_db": -7
}
```
| Campo | Qué hace |
|---|---|
| `downbeat` + `compas_del_downbeat` | Fija la rejilla: compás n empieza en `downbeat + (n − compas_del_downbeat) · 4 · beat`. |
| `compases_total` | Duración del video en compases (de aquí salen segundos y cuadros). |
| `quitar` | Borra `orig[desde:hasta]` (crossfade 12 ms). Úsalo para saltar del inicio de una canción larga a su final y que el golpe final caiga donde quieres. Corta en compases de la rejilla medida. |
| `extender` | Repite `orig[desde:hasta]` justo en `hasta` (crossfade 12 ms). Corta en tiempos con kick, en múltiplos de compás. Úsalo para mover el golpe final a donde cae la frase de cierre. |
| `voces[].inicio` | Segundo donde empieza el archivo. |
| `voces[].golpe_compas` + `golpe_seg` | Alternativa: la palabra que empieza en `golpe_seg` del archivo cae exacto en ese compás (mide `golpe_seg` con `silencedetect`). |
| `silencio_antes_de_compas` | 0.1 s de silencio total antes del clímax (el golpe se siente el doble). |

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/preparar_audio.py armar proyecto.json
```
Imprime el tiempo de cada palabra: revisa que las palabras con coma/punto terminen antes de las pausas. Escribe `mezcla.wav` (voz con RMS parejo, música con ducking −7 dB y release 250 ms, SFX) y `data.js` con `rms`, `low`, `voice`, `spec` (16 bandas) por cuadro y `words`.

**Colocar las voces sin encimarlas**: deja ≥ 0.3 s entre el final hablado de una y el inicio hablado de la siguiente; mide los silencios de cada archivo con `ffmpeg -i v.wav -af silencedetect=n=-40dB:d=0.15 -f null -`. Calcula hacia atrás desde el golpe final.

## 4. Animar: copia la plantilla
```bash
cp ${CLAUDE_SKILL_DIR}/scripts/plantilla.html index.html
```
Edita `CFG` (textos, paleta, fuentes) y `EV` (compás donde empieza cada escena), y agrega escenas como funciones `drawX(c, t)` que salen de inmediato fuera de su ventana. El motor ya trae: fondo con manchas de color + suelo en perspectiva que reacciona al `rms`, partículas que forman texto → esfera → explotan, título con barras de color y letras escalonadas, sección con tarjetas por tiempo, final con partículas que convergen al nombre, subtítulos con palabra activa, cámara con "punch" en cada corte, motion blur, glitch, grano, viñeta, HUD y flash. Detalle de cada pieza y escenas probadas: [motor.md](motor.md).

Reglas:
- **Cortes en downbeats.** Una escena por 1–2 compases; algo cambia cada 1–3 s.
- **Todo el tiempo sale de la rejilla**: `bar(n)`, `BEAT`, palabras de `DATA.words`. Nada de milisegundos a ojo.
- **Reactivo de verdad**: `kick(t)` en los compases con kick, `dat('rms',t)`, `DATA.spec[frame]` para ecualizadores, `dat('voice',t)` para que un orbe o avatar "hable".
- **Determinista**: `rng(seed)` en vez de `Math.random()`; nada de `requestAnimationFrame` ni CSS animado.
- **Zonas seguras 9:16**: contenido entre y≈260 y y≈1420; subtítulos en y≈1490; nada abajo de y≈1540; HUD arriba es decorativo.
- **Easing**: expoOut para lo que llega, backOut para lo que aparece, bounceOut para lo que cae; lineal nunca.

## 5. Revisar antes de renderizar todo
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/render.py index.html --frames 30,75,129,258,366,450 --out prueba
```
Arma una hoja de contacto (ver `revision-visual`) y busca: escena vacía justo después de un golpe (entra tarde), elementos que se salen de su panel, texto tapado por subtítulos, partículas ilegibles. Ajusta y repite solo esos cuadros.

## 6. Render y exportes
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/render.py index.html            # todos -> frames/
python3 ${CLAUDE_SKILL_DIR}/scripts/exportar.py frames mezcla.wav --nombre MiVideo
```
| Archivo | Para | Bitrate | Peso medido |
|---|---|---|---|
| `MiVideo_9x16.mp4` | YouTube Shorts, Reels, Facebook | 12 Mbps · AAC 256k | 52 MB en 34 s |
| `MiVideo_WhatsApp.mp4` | Estados de WhatsApp | 3.4 Mbps · AAC 160k | 15 MB en 34 s |

Audio normalizado a −14 LUFS / −1.5 dBTP. Verifica con `ffmpeg -i MiVideo_9x16.mp4 -af ebur128=peak=true -f null -` y un último vistazo a 6 cuadros del MP4.

## Trampas ya pagadas
- **CRF con grano = archivos enormes** (163 MB en 34 s con CRF 17): por eso `exportar.py` usa dos pasadas con bitrate objetivo.
- **`librosa.effects.split` (top_db relativo) no detecta las pausas de una voz TTS**; `preparar_audio.py` usa umbral absoluto −38 dBFS y ancla pausas a la puntuación.
- **Parámetro por defecto olvidado en JS** (`lh` sin default → `0*undefined = NaN`) deja el muestreo de texto vacío y truena `resample`: los errores de la página salen al final de `render.py`.
- **Escena que arranca después del golpe**: en el compás del golpe ya debe haber algo grande en pantalla en ≤ 0.1 s (barras, flash, partículas), aunque el texto entre después.
- **La música generada no siempre respeta el BPM pedido**: de dos variantes de Suno, una salió a 120 BPM y la otra a ~161; elige la que se pueda medir con una rejilla estable.
- Render medido: 1020 cuadros 1080×1920 en ~75 s con 2 workers (JPEG 0.96); en pixel art, 987 cuadros en ~27 s.
- `exportar.py` puede imprimir `slice=P but 2pass stats say B` de x264: es un aviso, el archivo sale bien (peso y LUFS verificados).
- **Tiempos escritos dos veces se desfasan**: expón en la página `getMeta()` (escenas, golpes, inicio de cada voz) y que el script de audio lo lea; nada de copiar segundos a mano.
- **Video largo o a 60 fps**: renderiza por tramos de cuadros en paralelo y une con `ffmpeg -f concat -c copy`. El dibujo debe depender solo del número de cuadro.
- **Siglas y modelos en la voz**: escríbelos como suenan ("E S P treinta y dos, S tres") y deja el texto correcto en los subtítulos.
- **Esquema técnico ilustrativo** (chip, motor): datos de la hoja oficial y la nota "representación, no es el diseño real".
- Para estética retro usa `pixel-art-animado` (misma rejilla y scripts, otra plantilla).
